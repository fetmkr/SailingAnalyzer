#include "selftest.h"
#include "geo_heading.h"
#include "heading_session.h"
#include "calibration_profile.h"
#include "sensor_alignment.h"
#include <stdlib.h>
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
enum { FIELD=3, ROTATION=5, GAME=8, GEOMAG=9, MAG_BIAS=15, STABILITY=0x13, SAVE_DCD=6, ME_CAL=7 };
static guide_t guide;
static bool guiding;
static bool cal_ack, have_attitude;
static compass_startup_t cue;
static geo_assist_t assist;
static coach_heading_t manual;
static hc_frs_t frs;
static int16_t alignment10=HC_NO_ANGLE;
static float guide_y,guide_w=1;
static bool restart_needed, restore_failed;
static me_session_t cal_settings;
static int me_received;

static uint32_t millis(void);
static void calibration_motion(quat_t q)
{
    if (manual.mode==HC_PRE) {
        // Undo the sensor's installed yaw mapping only for physical USB/PCB gestures.
        q=(quat_t){q.x*guide_w-q.z*guide_y,q.w*guide_y+q.y*guide_w,
                   q.x*guide_y+q.z*guide_w,q.w*guide_w-q.y*guide_y};
    }
    uint32_t now=millis();
    const guide_t *g=&manual.guide;
    unsigned stage=g->stage,step=g->step,grade=guide_grade(g,now);
    bool table=g->on_table;
    unsigned held=g->holding?(unsigned)(now-g->hold_since):0;
    hc_motion(&manual,now,q);
    if (manual.mode==HC_PRE && (stage!=g->stage || step!=g->step))
        printf("CAL motion ms=%u stage=%u step=%u grade=%u table=%d hold=%u next=%u/%u\n",
            (unsigned)now,stage,step,grade,table,held,g->stage,g->step);
}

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

// CEVA SH-2 v1.9 sections 6.5.16/18/19/20. A single input can contain several
// reports after its base timestamp. Never guess the length of an unknown ID.
static void reports(const uint8_t *p, unsigned n, uint32_t host_ms)
{
    int64_t base=0;
    while(n) {
        unsigned size;
        switch (p[0]) {
        case 0xfb: case 0xfa: size=5; break;
        case 1: case 2: case FIELD: size=10; break;
        case MAG_BIAS: size=16; break;
        case STABILITY: size=6; break;
        case GAME: size=12; break;
        case ROTATION: case GEOMAG: size=14; break;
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
        if (hc_active(manual.phase)) {
            if (manual.mode==HC_PRE && (p[0]==1 || p[0]==2 || p[0]==STABILITY))
                guide_sensor(&manual.guide,millis(),p[0],p[0]==STABILITY?p[4]:p[2]&3);
            if (p[0]==FIELD) guide_field(&manual.guide,millis(),p[2]&3);
            if (p[0]==MAG_BIAS) hc_bias(&manual,millis(),p);
            if (p[0]==GAME)
                calibration_motion((quat_t){q14(p+4),q14(p+6),q14(p+8),q14(p+10)});
        }
        if (p[0]==FIELD && guiding) guide_field(&guide,millis(),p[2]&3);
        if (p[0]==GAME && guiding)
            guide_motion(&guide,millis(),(quat_t){q14(p+4),q14(p+6),q14(p+8),q14(p+10)});
        if (p[0]==GEOMAG && plan.geo_assist && !guiding)
            geo_update(&assist,p,millis());
        if (p[0]==ROTATION && !guiding) {
            ++rotation_count;
            assist.rv_bearing=heading_report(sensor_data,p);
            last_attitude = xTaskGetTickCount();
            have_attitude = true;
        }
        p+=size; n-=size;
    }
    if (plan.geo_assist && !guiding)
        geo_select(&assist,sensor_data,millis(),last_attitude*portTICK_PERIOD_MS,field_ms,field_status);
}

// Match both SH-2 command and command sequence. A successful I2C write
// alone says nothing about the nonvolatile save (SH-2 sections 6.4.5/6).
static void response(const uint8_t *p, unsigned n)
{
    // The hub can batch control replies on one SHTP channel.
    while (n) {
        unsigned len=p[0]==0xfc?17:p[0]==0xf5?4:
                     p[0]==0xf1 || p[0]==0xf3 || p[0]==0xf8?16:0;
        if (!len || len>n) return;
        if (p[0]==0xf1 && pending_cmd && p[2]==pending_cmd && p[3]==pending_seq) {
            reply=p[5];
            if (pending_cmd==ME_CAL) me_received=me_reply(p);
        } else hc_frs_response(&frs,p,len);
        n-=len; p+=len;
    }
}
// CEVA SHTP 1.10 §2.3.1: reading past the cargo yields padding.
// At high report rates avoid the gap between a header-only request and
// its payload. The common accel+gyro+field+rotation frame fits in 53 bytes.
// With geo the same frame needs 67 bytes. Leave space for two more axes.
// A longer cargo must be reassembled before any of its reports are emitted.
static bool live_read(i2c_master_dev_handle_t dev,unsigned *length)
{
    // GAME and uncalibrated field may arrive in the same cargo.
    const unsigned WINDOW=(plan.geo_assist ? 88u : 56u)+(hc_active(manual.phase)?28u:0u);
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

static bool send_command(uint8_t id,int settings)
{
    pending_seq=cmd_seq++;
    pending_cmd=id;
    reply=-1;
    uint8_t cmd[16]={16,0,2,ctrl_seq++,0xf2,pending_seq,id};
    if (id==ME_CAL) {
        me_received=-1;
        me_payload(cmd+7,settings);
    }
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

static int me_exchange(int settings)
{
    int observed=send_command(ME_CAL,settings)?me_received:-1;
    if (plan.manual_heading)
        printf("CAL me ms=%u request=%d reply=%d flags=%d\n",
            (unsigned)millis(),settings,reply,observed);
    return observed;
}

static bool command(uint8_t id)
{
    if (id!=ME_CAL) return send_command(id,0);
    // Standalone bring-up guide. The BLE workflow uses me_start instead.
    int setting=ME_ACCEL|ME_MAG|(plan.manual_heading?ME_TABLE:0);
    return me_exchange(setting)==setting;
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

static int orientation_exchange(uint8_t *buf,size_t size,bool read)
{
    buf[0]=size;
    buf[2]=2;
    buf[3]=ctrl_seq++;
    frs=(hc_frs_t){.reading=read,.writing=!read,.result=-1,
        .final_words=!read && buf[4]==0xf6 && buf[6]==2};
    if (live_imu && i2c_master_transmit(live_imu,buf,size,100)==ESP_OK) {
        uint32_t t=millis();
        while (frs.result==-1 && millis()-t<1800) {
            poll_imu(4);
            monitor_gnss();
            if (plan.fast_sample) plan.fast_sample();
            vTaskDelay(pdMS_TO_TICKS(3));
        }
    }
    frs.reading=frs.writing=false;
    return frs.result;
}

static bool orientation_read(hc_orientation_t *target)
{
    uint8_t req[12]={0,0,0,0,0xf4,0,0,0,0x3e,0x2d,0,0};
    if (orientation_exchange(req,sizeof req,true)!=3) return false;
    *target=frs.record;
    return true;
}

static void orientation_load(void)
{
    hc_orientation_t q;
    if (orientation_read(&q)) {
        alignment10=hc_angle(q);
        if (alignment10!=HC_NO_ANGLE && (q.y || q.w)) {
            guide_y=q.y/(float)HC_Q30;
            guide_w=q.w/(float)HC_Q30;
        }
    }
}

// CEVA SH-2 4.1: FRS edits apply on restart. Report readback separately
// from activation. Do not silently reset the hub, or add any offset to HDG.
static hc_phase_t orientation_store(int16_t value)
{
    hc_orientation_t previous,desired=hc_mapping(value),verify;
    if (restart_needed || alignment10==HC_NO_ANGLE || !orientation_read(&previous) ||
        hc_angle(previous)!=alignment10) return HC_UNCONFIRMED;
    if (!plan.manual_heading->connected()) return HC_CANCELLED;
    if (plan.record_busy && plan.record_busy()) return HC_BUSY;
    if (alignment10==value) return HC_SAVED;
    // Once the write begins, an interrupted acknowledgement is ambiguous.
    // Require a fresh boot read before any other alignment in that case.
    restart_needed=true;
    alignment10=HC_NO_ANGLE;
    uint8_t req[10]={0,0,0,0,0xf7,0,4,0,0x3e,0x2d};
    int result=orientation_exchange(req,sizeof req,false);
    for (int word=0;word<4;word+=2) {
        if (result!=4 && result!=0) return HC_UNCONFIRMED;
        uint8_t part[16]={0,0,0,0,0xf6,0,(uint8_t)word,0};
        memcpy(part+8,(const uint8_t*)&desired+4*word,8);
        result=orientation_exchange(part,sizeof part,false);
    }
    if (result!=3 || !orientation_read(&verify) || frs.empty ||
        memcmp(&desired,&verify,sizeof verify)) return HC_UNCONFIRMED;
    alignment10=hc_angle(verify);
    return HC_RESTART;
}


void start_heading(void)
{
    if (plan.manual_heading && live_imu) {
        orientation_load();
        printf("CAL protocol=%u trace=1 angle10=%d\n",HC_VERSION,alignment10);
    }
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
    if (plan.geo_assist && !feature(GEOMAG,20000)) ++failures;
}

void monitor_bno(void)
{
    if (!live_imu) return;
    poll_imu(16);
    if (xTaskGetTickCount()-last_attitude>pdMS_TO_TICKS(1000)) {
        heading_expire(sensor_data);
        assist.streak=0;
        assist.locked=false;
    } else if (plan.geo_assist && sensor_data->hdg_from_geo) {
        geo_select(&assist,sensor_data,millis(),last_attitude*portTICK_PERIOD_MS,field_ms,field_status);
    }
}

static void close_cal_streams(uint8_t mode)
{
    if (live_imu) {
        if (!feature(GAME,0)) ++failures;
        if (!feature(mode==HC_PRE?STABILITY:MAG_BIAS,0)) ++failures;
        // FIELD, ACCEL and GYRO stay at their normal streaming rates.
    }
    if (cal_settings.pending && (!live_imu || !me_restore(&cal_settings,me_exchange))) {
        restore_failed=true;
        restart_needed=true;
    }
}

static void start_calibration(uint8_t mode)
{
    // Pre-mount follows CEVA 1000-4044 §2.2. Mounted mode learns mag only.
    cal_ack=live_imu && me_start(&cal_settings,me_exchange,mode==HC_MOUNTED);
    if (!cal_ack || !feature(FIELD,20000) || !feature(GAME,20000) ||
        !feature(mode==HC_PRE?STABILITY:MAG_BIAS,100000)) {
        manual.phase=HC_START_FAILED;
        close_cal_streams(mode);
        return;
    }
    manual.start=millis();
    if (mode==HC_PRE) guide_begin_pre(&manual.guide,manual.start);
    manual.phase=HC_MOVE;
}

static cue_event_t field_calibration(uint32_t now,bool fresh,bool attitude,bool log_status)
{
    uint8_t cmd[HC_CMD]={0};
    bool request=plan.manual_heading->take(cmd);
    bool busy=plan.record_busy && plan.record_busy();
    bool active=hc_active(manual.phase);
    bool alignable=alignment10!=HC_NO_ANGLE && !restart_needed && attitude && fresh && field_status>=2 && !sensor_data->hdg_from_geo &&
        sensor_data->accuracy>=2 && sensor_data->heading_error_deg<10 && isfinite(sensor_data->hdg) && isfinite(assist.rv_bearing);
    hc_advance(&manual,now,busy,plan.manual_heading->connected());
    if (request) {
        uint8_t op=cmd[2];
        manual.run=cmd[1];
        if (active) {
            if (op==HC_CANCEL) manual.phase=HC_CANCELLED;
            else if (op==HC_FINISH && hc_ready(&manual,now,fresh && field_status>=2) &&
                     plan.manual_heading->connected()) {
                // Explicit user action only. Do not treat a write as an ACK.
                manual.phase=command(SAVE_DCD)?HC_SAVED:HC_UNCONFIRMED;
                printf("CAL save ms=%u cmd=6 seq=%u reply=%d\n",(unsigned)millis(),pending_seq,reply);
            }
        } else {
            manual=(coach_heading_t){.run=cmd[1],.mode=op,.phase=HC_START_FAILED};
            if (busy) manual.phase=HC_BUSY;
            else if (!plan.manual_heading->connected()) manual.phase=HC_CANCELLED;
            else if (op==HC_PRE || op==HC_MOUNTED) start_calibration(op);
            else if (op==HC_ALIGN || op==HC_CLEAR) {
                uint16_t sample=hc_read(cmd+5);
                int16_t offset=op==HC_CLEAR?0:hc_difference(hc_read(cmd+3),sample);
                // Do not compute a new value against a different direction
                // while the user was reading and confirming the reference.
                if (op==HC_ALIGN && (!alignable ||
                    abs(hc_difference(sample,hc_tenths(assist.rv_bearing)))>20))
                    manual.phase=HC_MOVED;
                else {
                    manual.phase=orientation_store(op==HC_CLEAR?0:hc_difference(alignment10+offset,0));
                }
            }
        }
    }
    bool running=hc_active(manual.phase);
    if (active && !running) close_cal_streams(manual.mode);
    now=millis();
    fresh=field_count && now-field_ms<500;
    attitude=have_attitude && now-last_attitude*portTICK_PERIOD_MS<=400;
    float err=sensor_data->heading_error_deg;
    bool pre=manual.mode==HC_PRE;
    unsigned progress=pre?manual.guide.progress:manual.turn.full?100:(unsigned)(fabsf(manual.turn.net)/3.6f);
    uint8_t s[HC_BYTES]={HC_VERSION,manual.phase,manual.run,
        attitude?sensor_data->accuracy:HC_UNKNOWN,fresh?field_status:HC_UNKNOWN,
        attitude && isfinite(err) && err>=0 && err<=254?(uint8_t)ceilf(err):HC_UNKNOWN,
        manual.mode,pre?manual.guide.step:0,progress>100?100:progress,0};
    if (hc_ready(&manual,now,fresh && field_status>=2)) s[9]|=HC_READY;
    if (alignable && attitude && fresh && !running && !busy && !restart_needed) s[9]|=HC_ALIGNABLE;
    if (busy) s[9]|=HC_RECORDING;
    if (restart_needed) s[9]|=HC_REBOOT;
    if (restore_failed) s[9]|=HC_RESTORE_FAILED;
    hc_put(s+10,attitude && !sensor_data->hdg_from_geo && isfinite(sensor_data->hdg) &&
        isfinite(assist.rv_bearing)?hc_tenths(assist.rv_bearing):UINT16_MAX);
    hc_put(s+12,(uint16_t)alignment10);
    hc_put(s+14,fresh?(uint16_t)lroundf(field_ut*10):UINT16_MAX);
    bool bias_ok=manual.have_bias && (!running || now-manual.bias_ms<=500);
    if (manual.mode==HC_MOUNTED) hc_put(s+7,bias_ok?hc_bias_magnitude(&manual):UINT16_MAX);
    if (bias_ok && memcmp(manual.bias,manual.bias0,sizeof manual.bias)) s[9]|=HC_BIAS_CHANGED;
    if (pre) {
        s[16]=manual.guide.stage;
        s[17]=running?guide_grade(&manual.guide,now):HC_UNKNOWN;
        s[18]=running && manual.guide.on_table;
    } else {
        hc_put(s+16,bias_ok?hc_bias_change(&manual):UINT16_MAX);
        hc_put(s+18,(uint16_t)fminf(360.0f,floorf(fabsf(manual.turn.net))));
    }
    plan.manual_heading->publish(s);
    // The race sensor task calls compass_complete(false). Report changes and
    // short snapshots while active without enabling the unrelated debug stream.
    static uint32_t trace_ms;
    static uint8_t prev_step,prev_stage,prev_flags,prev_table;
    if (running && (request || now-trace_ms>=500 || s[9]!=prev_flags ||
                   (pre && (s[7]!=prev_step || s[16]!=prev_stage || s[18]!=prev_table)))) {
        printf("CAL live ms=%u mode=%u phase=%u stage=%u step=%u pct=%u grade=%u table=%d mag=%u rv=%u flags=%u\n",
            (unsigned)now,s[6],s[1],pre?s[16]:0,pre?s[7]:0,progress,pre?s[17]:s[4],
            pre?s[18]:0,s[4],s[3],s[9]);
        prev_step=s[7];prev_stage=s[16];prev_flags=s[9];prev_table=s[18];trace_ms=now;
    }
    if (request || (active && !running) || (log_status && running))
        printf("COMPASS mode=%u phase=%u rev=%u rv=%u mag=%u err=%u stage=%u grade=%u table=%u turn=%u bias10=%u flags=%u\n",
            s[6],s[1],s[2],s[3],s[4],s[5],pre?s[16]:0,pre?s[17]:HC_UNKNOWN,
            pre?s[18]:0,pre?0:hc_read(s+18),pre?UINT16_MAX:hc_read(s+16),s[9]);
    if (running) return active?CUE_CHASE:CUE_START;
    if (active) return manual.phase==HC_SAVED && !restore_failed?CUE_FINISH:CUE_SKIP;
    return CUE_IDLE;
}

cue_event_t compass_complete(bool log_status)
{
    uint32_t now=millis(), age=now-field_ms;
    bool fresh=field_count && age<500;
    bool attitude=have_attitude && xTaskGetTickCount()-last_attitude<=pdMS_TO_TICKS(400);
    bool rotation_ok=attitude && !sensor_data->hdg_from_geo && sensor_data->accuracy==3 && isfinite(sensor_data->hdg) &&
                     sensor_data->heading_error_deg<=10.0f;
    if (plan.manual_heading) return field_calibration(now,fresh,attitude,log_status);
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
        .cal_ack=cal_ack, .cal_done=plan.manual_heading ? (manual.phase==HC_SAVED && !restore_failed && manual.mode<=HC_MOUNTED) : cue.quality.complete,
    };
}
