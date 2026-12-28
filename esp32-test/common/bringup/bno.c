#include "selftest.h"
#include "heading.h"
#include <stdatomic.h>
#include <string.h>
#include "compass_cue.h"
#include "nav_diag.h"

char imu_result[160] = "IMU init failed";
static i2c_master_dev_handle_t bno[2];
static i2c_master_bus_handle_t imu_bus;

// CEVA BNO08X v1.17, pp. 13-15, 22-24, 43: I2C SHTP, product ID then magnetic rotation vector.
// Leave the independent UI bus, GNSS reset and current enable settings alone.
static bool setup_imu(void)
{
    const gpio_config_t intr = {
        .pin_bit_mask = 1ULL << C42_BNO_INT_N,
        .mode = GPIO_MODE_INPUT, .pull_up_en = GPIO_PULLUP_ENABLE,
        .intr_type = GPIO_INTR_DISABLE,
    };
    const i2c_master_bus_config_t cfg = {
        .i2c_port = I2C_NUM_1,
        .sda_io_num = C42_BNO_SDA, .scl_io_num = C42_BNO_SCL,
        .clk_source = I2C_CLK_SRC_DEFAULT, .glitch_ignore_cnt = 7,
        .flags.enable_internal_pullup = false,
    };
    if (gpio_config(&intr) != ESP_OK || i2c_new_master_bus(&cfg, &imu_bus) != ESP_OK)
        return false;
    for (int i = 0; i < 2; ++i) {
        const i2c_device_config_t dev = {
            .dev_addr_length = I2C_ADDR_BIT_LEN_7,
            .device_address = C42_BNO086_ADDR + i,
            .scl_speed_hz = plan.fast_sample ? 400000:100000, .scl_wait_us = 15000,
        };
        if (i2c_master_bus_add_device(imu_bus, &dev, &bno[i]) != ESP_OK) return false;
    }
    return true;
}

static uint8_t packet[1024];
static unsigned frames, products, part, major, minor, failures;
static int last_channel = -1, last_report = -1;

static esp_err_t last_rx;
static unsigned last_length;
// H_INT_N and acquisition use the same ms clock as HLG. Consume one
// interrupt edge per cargo, before beginning the bus transfer.
static atomic_uint irq_stamp;
static unsigned no_edge,max_read_delay;
static void bno_ready(void *arg)
{
    atomic_store_explicit(&irq_stamp,xTaskGetTickCountFromISR()*portTICK_PERIOD_MS+1,memory_order_release);
}

static i2c_master_dev_handle_t live_imu;
static TickType_t last_attitude;
enum { FIELD=3, ROTATION=5, GAME=8, SAVE_DCD=6, ME_CAL=7 };
static guide_t guide;
static bool guiding;
static bool cal_ack, have_attitude;
static compass_startup_t cue;
static coach_heading_t manual;
static float field_ut;
static unsigned rotation_count,field_count, bus_errors, header_errors, mismatches;
static uint32_t field_ms;
static uint8_t field_status;
static uint8_t ctrl_seq=1, cmd_seq, pending_cmd, pending_seq;
static int reply=-1;

static uint32_t millis(void)
{
    return (uint32_t)xTaskGetTickCount() * portTICK_PERIOD_MS;
}

// CEVA SH-2 v1.9 sections 6.5.16/18/19. A single input can contain several
// reports after its base timestamp. Never guess the length of an unknown ID.
static void reports(const uint8_t *p, unsigned n, uint32_t host_ms)
{
    int64_t base=0;
    while(n) {
        unsigned size;
        switch (p[0]) {
        case 0xfb: case 0xfa: size=5; break;
        case 1: case 2: case FIELD: size=10; break;
        case GAME: size=12; break;
        case ROTATION: size=14; break;
        default: return;
        }
        if (size>n) return;
        // CEVA SH-2 normal input timing in units of 100 us, relative to
        // the host interrupt. Account for multiple reports in a single frame.
        if(p[0]==0xfb || p[0]==0xfa) {
            uint32_t t=(uint32_t)p[1]|(uint32_t)p[2]<<8|(uint32_t)p[3]<<16|(uint32_t)p[4]<<24;
            if(p[0]==0xfb) base=-(int64_t)t;
            else base+=(int32_t)t;
        }
        if(plan.vector && !guiding && p[0]>=1 && p[0]<=FIELD) {
            int64_t dt=base+((p[2]&0xfc)<<6)+p[3];
            uint32_t stamp=plan.fast_sample && dt>=-20000 && dt<=20000
                ? host_ms+(int32_t)((dt+(dt<0?-5:5))/10):millis();
            plan.vector(stamp,p);
        }
        if (p[0]==FIELD && plan.compass_probe) {
            float sum=0;
            for (unsigned i=4;i<10;i+=2) {
                float axis=(int16_t)(p[i]|(p[i+1]<<8))/16.0f;
                sum+=axis*axis;
            }
            field_ut=sqrtf(sum);
            field_status=p[2]&3;
            field_ms=millis();
            ++field_count;
        }
        if (p[0]==FIELD && guiding) guide_field(&guide,millis(),p[2]&3);
        if (p[0]==GAME && guiding)
            guide_motion(&guide,millis(),(quat_t){q14(p+4),q14(p+6),q14(p+8),q14(p+10)});
        if (p[0]==ROTATION && !guiding) {
            ++rotation_count;
            heading_report(sensor_data,p);
            if (manual.phase==HC_MOVE && isfinite(sensor_data->pitch)) {
                float x=q14(p+4),y=q14(p+6),z=q14(p+8),w=q14(p+10);
                float norm=x*x+y*y+z*z+w*w;
                hc_motion(&manual,2*(x*z-w*y)/norm,2*(y*z+w*x)/norm,1-2*(x*x+y*y)/norm);
            }
            last_attitude = xTaskGetTickCount();
            have_attitude = true;
        }
        p+=size; n-=size;
    }
}

// Match both SH-2 command and command sequence. A successful I2C write
// alone says nothing about the nonvolatile save (SH-2 sections 6.4.5/6).
static void response(const uint8_t *p, unsigned n)
{
    if (n<16 || !pending_cmd || p[0]!=0xf1 || p[2]!=pending_cmd || p[3]!=pending_seq)
        return;
    reply=p[5];
    if (pending_cmd==ME_CAL && (!p[6] || !p[8])) reply=256;
}

// CEVA SHTP 1.10 §2.3.1: reading past the cargo yields padding.
// At high report rates avoid the gap between a header-only request and
// its payload. The common accel+gyro+field+rotation frame fits in 53 bytes.
// A longer cargo must be reassembled before any of its reports are emitted.
static bool live_read(i2c_master_dev_handle_t dev,unsigned *length)
{
    enum { WINDOW=56 };
    last_rx=i2c_master_receive(dev,packet,WINDOW,20);
    if(last_rx!=ESP_OK) { ++bus_errors; return false; }
    unsigned len=packet[0]|((packet[1]&0x7f)<<8);
    *length=last_length=len;
    if(!len) return true;
    if(len<=4 || len>sizeof packet || packet[2]>5 || (packet[1]&0x80)) {
        ++header_errors;
        return false;
    }
    if(len<=WINDOW) return true;
    uint8_t more[sizeof packet];
    unsigned remaining=len-WINDOW;
    last_rx=i2c_master_receive(dev,more,remaining+4,40);
    if(last_rx!=ESP_OK) { ++bus_errors; return false; }
    if((more[0]|((more[1]&0x7f)<<8))!=(int)(remaining+4) || !(more[1]&0x80) ||
       more[2]!=packet[2] || more[3]!=(uint8_t)(packet[3]+1)) {
        ++mismatches;
        return false;
    }
    memcpy(packet+WINDOW,more+4,remaining);
    return true;
}

static bool receive_frame(i2c_master_dev_handle_t dev)
{
    uint32_t host_ms=millis();
    unsigned len;
    if(plan.fast_sample && live_imu) {
        unsigned stamp=atomic_exchange_explicit(&irq_stamp,0,memory_order_acq_rel);
        uint32_t delay=millis()-(stamp-1);
        if(!live_read(dev,&len)) return false;
        if(len==0) return true;
        if(stamp && delay<2000) {
            host_ms=stamp-1;
            if(delay>max_read_delay) max_read_delay=delay;
        } else ++no_edge;
    } else {
        uint8_t header[4];
        last_rx = i2c_master_receive(dev, header, 4, 100);
        if (last_rx != ESP_OK) { ++bus_errors; return false; }
        len = header[0] | ((header[1] & 0x7F) << 8);
        last_length = len;
        if (len == 0) return true; // BNO086 returns zero length when polled with no pending data.
        if (len <= 4 || len > sizeof packet || header[2] > 5) { ++header_errors; return false; }
        // A header-only read may advance the sequence. Validate the complete
        // transfer independently, including its announced size and report channel.
        last_rx = i2c_master_receive(dev, packet, len, 200);
        if (last_rx != ESP_OK) { ++bus_errors; return false; }
        unsigned actual = packet[0] | ((packet[1] & 0x7F) << 8);
        if ((!plan.fast_sample || !live_imu) && (frames < 6 || (actual != len && failures < 10))) {
            printf("BNO086 header=%02x%02x/%u/%u full=%02x%02x/%u/%u report=%02x\n",
                   header[0], header[1], header[2], header[3],
                   packet[0], packet[1], packet[2], packet[3], packet[4]);
        }
        if (actual != len || packet[2] != header[2] || packet[2] > 5) { ++mismatches; return false; }
    }
    if(packet[2]==3 && live_imu) reports(packet+4,len-4,host_ms);
    if(packet[2]==2 && live_imu) response(packet+4,len-4);
    ++frames;
    last_channel = packet[2];
    last_report = packet[4];
    if (len >= 18 && packet[2] == 2 && packet[4] == 0xF8) {
        major = packet[6];
        minor = packet[7];
        part = packet[8] | (packet[9] << 8) | (packet[10] << 16) | ((unsigned)packet[11] << 24);
        ++products;
    }
    return true;
}

static void drain(i2c_master_dev_handle_t dev, unsigned ms)
{
    const TickType_t start = xTaskGetTickCount();
    unsigned poll = 0;
    do {
        if ((!gpio_get_level(C42_BNO_INT_N) || (++poll % 10 == 0)) && !receive_frame(dev)) {
            ++failures;
            vTaskDelay(pdMS_TO_TICKS(10));
        }
        vTaskDelay(pdMS_TO_TICKS(2));
    } while (xTaskGetTickCount() - start < pdMS_TO_TICKS(ms));
}

// TCA9535 P11 controls only the IMU. Pulse low, then release to the board pull-up.
static bool reset_imu(void)
{
    uint8_t latch, cfg;
    if (!read_reg(3, &latch) || !read_reg(7, &cfg) || !(cfg & 2)) return false;
    const uint8_t low[] = {3, latch & ~2};
    const uint8_t drive[] = {7, cfg & ~2};
    const uint8_t release[] = {7, cfg};
    const uint8_t restore[] = {3, latch};
    if (i2c_master_transmit(tca, low, 2, TIMEOUT_MS) != ESP_OK) return false;
    bool pulsed = i2c_master_transmit(tca, drive, 2, TIMEOUT_MS) == ESP_OK;
    vTaskDelay(pdMS_TO_TICKS(10));
    esp_err_t result = i2c_master_transmit(tca, release, 2, TIMEOUT_MS);
    esp_err_t restored = i2c_master_transmit(tca, restore, 2, TIMEOUT_MS);
    return pulsed && result == ESP_OK && restored == ESP_OK;
}

void test_bno(void)
{
    if (!setup_imu()) return;
    bool reset = tca && reset_imu();
    vTaskDelay(pdMS_TO_TICKS(400));
    esp_err_t ctrl = i2c_master_probe(imu_bus, 0x55, 100);
    esp_err_t a = i2c_master_probe(imu_bus, C42_BNO086_ADDR, 100);
    esp_err_t b = i2c_master_probe(imu_bus, C42_BNO086_ADDR + 1, 100);
    i2c_master_dev_handle_t dev = a == ESP_OK ? bno[0] : b == ESP_OK ? bno[1] : NULL;
    esp_err_t tx = ESP_ERR_NOT_FOUND;
    if (dev && ctrl == ESP_ERR_NOT_FOUND) {
        drain(dev, 110);
        unsigned before = products;
        const uint8_t request[] = {6, 0, 2, 0, 0xF9, 0};
        tx = i2c_master_transmit(dev, request, sizeof request, 100);
        if (tx == ESP_OK) drain(dev, 500);
        bool ok = products > before && tx == ESP_OK;
        if(ok) live_imu=dev;
        snprintf(imu_result, sizeof imu_result, "ID=%s reset=%d tx=%s ids=%u part=%u sw=%u.%u errors=%u",
                 ok ? "OK" : "FAIL", reset, esp_err_to_name(tx), products-before, part, major, minor, failures);
    } else {
        snprintf(imu_result, sizeof imu_result, "no valid device ctrl=%s a4A=%s a4B=%s",
                 esp_err_to_name(ctrl), esp_err_to_name(a), esp_err_to_name(b));
    }
}

// Control sequence 0 was used by the boot product-ID request.
static bool feature(uint8_t id, uint32_t period_us)
{
    uint8_t cfg[21]={21,0,2,ctrl_seq++,0xfd,id};
    for(int i=0;i<4;i++) cfg[9+i]=(uint8_t)(period_us>>(8*i));
    return i2c_master_transmit(live_imu,cfg,sizeof cfg,100)==ESP_OK;
}

static void poll_imu(unsigned budget)
{
    for(unsigned i=0;i<budget;i++){
        if(i && gpio_get_level(C42_BNO_INT_N)) break;
        if(!receive_frame(live_imu)){++failures;break;}
        if(!last_length) break;
        if(!plan.fast_sample) vTaskDelay(pdMS_TO_TICKS(1));
    }
}

static bool command(uint8_t id)
{
    pending_seq=cmd_seq++;
    pending_cmd=id;
    reply=-1;
    uint8_t cmd[16]={16,0,2,ctrl_seq++,0xf2,pending_seq,id};
    if (id==ME_CAL) cmd[7]=cmd[9]=1;  // accel + magnetic, no hand-only gyro mode
    if (i2c_master_transmit(live_imu,cmd,sizeof cmd,100)==ESP_OK) {
        uint32_t t=millis();
        while (reply<0 && millis()-t<2000) {
            poll_imu(6);
            monitor_gnss();
            if(plan.fast_sample) plan.fast_sample();
            vTaskDelay(pdMS_TO_TICKS(3));
        }
    }
    pending_cmd=0;
    if (!plan.fast_sample) printf("CAL command=%u seq=%u result=%d\n",id,pending_seq,reply);
    return reply==0;
}

// The app task owns both the I2C receiver and the guide. While calibrating,
// poll every few ms instead of waiting for a normal 250 ms dashboard frame.
void run_guide(void)
{
    guide_begin(&guide,millis());
    if (!panel_addr) return;
    guiding=true;
    if (!live_imu || !command(ME_CAL) || !feature(GAME,20000) || !feature(FIELD,20000))
        guide.step=GUIDE_ERROR;
    guide.since=millis();
    guide_step_t prev=GUIDE_WAIT;
    uint32_t drawn=0, tone_start=0, logged=0;
    uint32_t published=0;
    bool sound=false;
    unsigned lost_display=0;
    while (guide.step<GUIDE_SAVE) {
        poll_imu(12);
        monitor_gnss();
        uint32_t now=millis();
        if (plan.publish && now-published>=250) {
            plan.publish(sensor_data);
            published=now;
        }
        guide_tick(&guide,now);
        if (guide.step>=GUIDE_SAVE) break;
        bool change=prev!=guide.step;
        if (sound && now-tone_start>=65) {guide_tone(0);sound=false;}
        if (change || now-drawn>=110) {
            if (draw_guide(&guide,now)) lost_display=0;
            else if (++lost_display>=3) {guide.step=GUIDE_ERROR;break;}
            drawn=now;
        }
        if (change) {
            prev=guide.step;
            bool back=prev==GUIDE_UNROLL || prev==GUIDE_UNPITCH || prev==GUIDE_UNYAW;
            guide_tone(back?1500:2700);
            sound=true;
            tone_start=millis();
        }
        if (change || now-logged>=1000) {
            printf("CAL step=%d progress=%u mag=%d motion=%u field=%u rxErrors=%u\n",
                   guide.step,guide.progress,guide.mag,guide.samples,guide.mag_samples,failures);
            fflush(stdout);
            if (plan.link_status) plan.link_status();
            logged=now;
        }
        vTaskDelay(pdMS_TO_TICKS(4));
    }
    guide_tone(0);
    if (guide.step==GUIDE_SAVE) {
        draw_guide(&guide,millis());
        poll_imu(12);
        if (!guide_mag_ready(&guide,millis())) guide.step=GUIDE_WEAK;
        else guide.step=command(SAVE_DCD) ? GUIDE_DONE : GUIDE_UNSAVED;
    }
    guiding=false;
    if (live_imu) {
        if(!feature(GAME,0)) ++failures;
        if(!feature(FIELD,0)) ++failures;
    }
    bool done=guide.step==GUIDE_DONE;
    guide.progress=done?100:0;
    draw_guide(&guide,millis());
    printf("CAL end=%d saved=%d mag=%d errors=%u\n",guide.step,done,guide.mag,failures);
    fflush(stdout);
    guide_tone(done?3000:1000);
    vTaskDelay(pdMS_TO_TICKS(100));
    guide_tone(0);
    if (done) {
        vTaskDelay(pdMS_TO_TICKS(90));
        guide_tone(3000);
        vTaskDelay(pdMS_TO_TICKS(100));
        guide_tone(0);
    }
    uint32_t t=millis();
    while (millis()-t<1500) {
        monitor_gnss();
        if(live_imu) poll_imu(4);
        vTaskDelay(pdMS_TO_TICKS(10));
    }
}

void start_heading(void)
{
    cue=cue_begin(plan.check_heading_first,millis());
    if (!live_imu) return;
    if (plan.compass_probe && !plan.manual_heading && !plan.check_heading_first) cal_ack=command(ME_CAL);
    if (plan.fast_sample) {
        esp_err_t rc=gpio_install_isr_service(0);
        if((rc!=ESP_OK && rc!=ESP_ERR_INVALID_STATE) ||
           gpio_set_intr_type(C42_BNO_INT_N,GPIO_INTR_NEGEDGE)!=ESP_OK ||
           gpio_isr_handler_add(C42_BNO_INT_N,bno_ready,NULL)!=ESP_OK) ++failures;
    }
    if (!feature(ROTATION,100000)) ++failures;
    if (!plan.vector) return;
    // Calibrated acceleration, gyro and field for the app, independent of HDG.
    for (int id=1;id<=3;++id) {
        uint32_t period=(id==FIELD && plan.compass_probe)?20000:200000;
        if(plan.fast_sample && id<=2) period=10000;
        if (!feature(id,period)) ++failures;
        vTaskDelay(pdMS_TO_TICKS(5));
    }
}

void monitor_bno(void)
{
    if (!live_imu) return;
    poll_imu(16);
    if (xTaskGetTickCount()-last_attitude>pdMS_TO_TICKS(1000))
        heading_expire(sensor_data);
}

static bool coach_enable(void)
{
    cal_ack=live_imu && command(ME_CAL);
    return cal_ack;
}

static bool coach_save(void)
{
    return live_imu && command(SAVE_DCD);
}

cue_event_t compass_complete(bool log_status)
{
    uint32_t now=millis(), age=now-field_ms;
    bool fresh=field_count && age<500;
    bool attitude=have_attitude && xTaskGetTickCount()-last_attitude<=pdMS_TO_TICKS(400);
    bool rotation_ok=attitude && sensor_data->accuracy==3 && isfinite(sensor_data->hdg) &&
                     sensor_data->heading_error_deg<=10.0f;
    if (plan.manual_heading) {
        bool start=plan.manual_heading->take();
        cue_event_t result=hc_tick(&manual,now,start,rotation_ok,fresh && field_status>=2,
                                   coach_enable,coach_save);
        float err=sensor_data->heading_error_deg;
        const uint8_t status[HC_BYTES]={HC_VERSION,manual.phase,manual.run,
            attitude?sensor_data->accuracy:HC_UNKNOWN,fresh?field_status:HC_UNKNOWN,
            attitude && isfinite(err) && err>=0 && err<=254?(uint8_t)ceilf(err):HC_UNKNOWN};
        plan.manual_heading->publish(status);
        if (!plan.fast_sample && (log_status || start || result==CUE_FINISH || result==CUE_SKIP))
            printf("COMPASS manual run=%u phase=%u rv=%u mag=%u err=%u calAck=%d\n",
                   manual.run,manual.phase,status[3],status[4],status[5],cal_ack);
        return result;
    }
    cue_event_t event=cue_sample(&cue,now,rotation_ok,fresh && field_status>=2);
    if (event==CUE_CHECK || event==CUE_START || event==CUE_SKIP)
        printf("COMPASS check ms=%u rv_ok=%d field_ok=%d held=%u count=%u\n",
               (unsigned)(now-cue.start_ms),rotation_ok,fresh && field_status>=2,
               cue.quality.count?(unsigned)(now-cue.quality.since):0u,(unsigned)cue.quality.count);
    if (event==CUE_START) {
        printf("COMPASS precheck insufficient, requesting calibration\n");
        if (live_imu) cal_ack=command(ME_CAL);
    } else if (event==CUE_SKIP) {
        printf("COMPASS precheck passed, no calibration request\n");
    }
    if (log_status || event==CUE_SKIP || event==CUE_FINISH)
        printf("MAG calAck=%d quality=%d uT=%.2f samples=%u age=%u rv=%d ready=%d rxErr=%u bus=%u hdr=%u mismatch=%u\n",
               cal_ack, fresh?(int)field_status:-1, fresh?field_ut:NAN,
               field_count,(unsigned)age,sensor_data->accuracy,cue.quality.complete,failures,
               bus_errors,header_errors,mismatches);
    return event;
}

bno_diag_t bno_diag(uint32_t now)
{
    return (bno_diag_t) {
        .rotations=rotation_count,.fields=field_count,
        .rotation_age_ms=have_attitude ? now-last_attitude*portTICK_PERIOD_MS : UINT32_MAX,
        .field_age_ms=field_count ? now-field_ms : UINT32_MAX,
        .field_quality=field_count ? (int)field_status : -1,
        .no_edge=no_edge, .max_read_delay=max_read_delay,
        .bus_errors=bus_errors, .header_errors=header_errors, .mismatches=mismatches,
        .cal_ack=cal_ack, .cal_done=plan.manual_heading ? manual.phase==HC_SAVED : cue.quality.complete,
    };
}
