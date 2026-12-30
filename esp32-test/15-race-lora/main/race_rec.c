#ifdef ESP_PLATFORM
#include "selftest.h"
#endif
#include "geo_heading.h"
#include "field_link.h"
#include "race_capture.h"
#include "race_rec.h"
#include "race_store.h"
#include "record_light.h"
#include "buttons.h"
#include "wireless.h"
#ifdef ESP_PLATFORM
#include "driver/sdspi_host.h"
#include "esp_vfs_fat.h"
#include "esp_mac.h"
#include "esp_heap_caps.h"
#endif
#include "race_ring.h"
#include "race_intent.h"
#include <math.h>
#include <stdatomic.h>
#include <string.h>

static portMUX_TYPE lock=portMUX_INITIALIZER_UNLOCKED;
static uint8_t phase=SD_CHECKING, revision, request, approved;
static TaskHandle_t controller_task, writer_task;
static uint32_t selected_cid;
static atomic_bool intent_error,reading;
enum { PROBE_MEDIA=1, WRITE_SESSION=2 };
static uint32_t nav_ok,imu_ok,synced_at;
static atomic_uint dropped;
static atomic_bool stop;
static race_ring_t ring;
static bool external;
static atomic_uint retries,remounts;
static uint32_t started;
static unsigned recovered,max_sync_gap;
static capture_t capture;
static capture_stats_t reported;
static sensor_extras_t vectors,latest;
typedef struct {
    axis_t axis[2];
    struct {
        float temp,hpa,vb,ma;
        uint32_t at;
        bool seen;
    } slow;
    gnss_diag_t gps;
    bno_diag_t bno;
    display_data_t data;
    float mag[3];
    uint32_t at;
} inputs_t;
static inputs_t inputs;
static portMUX_TYPE input_lock=portMUX_INITIALIZER_UNLOCKED;
static void sample_clock(void *arg);
static unsigned saved_session;
static const char *const names[]={"CHECKING","READY","STARTING","ACTIVE","STOPPING","CLOSED",
                                 "NO_CARD","OPEN_ERROR","WRITE_ERROR","STALLED"};

static uint32_t ticks(void) { return xTaskGetTickCount()*portTICK_PERIOD_MS; }

static uint8_t current(uint32_t now)
{
    return (phase==SD_ACTIVE || phase==SD_STARTING) && (int32_t)(now-synced_at)>=3000 ? SD_STALLED:phase;
}
static void snapshot(uint8_t *out)
{
    uint32_t now=ticks();
    portENTER_CRITICAL(&lock);
    uint8_t state=current(now);
    if(request==SD_START || approved==SD_START) state=SD_STARTING;
    if(request==SD_STOP || approved==SD_STOP) state=SD_STOPPING;
    if(state==SD_STARTING && (request==SD_START || approved==SD_START))
        sd_status(out,state,revision,0,0,0);
    else sd_status(out,state,revision,nav_ok,imu_ok,atomic_load(&dropped));
    portEXIT_CRITICAL(&lock);
}
static bool submit(const uint8_t *cmd)
{
    uint32_t now=ticks();
    portENTER_CRITICAL(&lock);
    bool ok=controller_task && !request && !approved && sd_valid_command(current(now),revision,cmd);
    if(ok) request=cmd[1];
    portEXIT_CRITICAL(&lock);
    if(ok) xTaskNotifyGive(controller_task);
    return ok;
}
const sd_link_t race_control={.snapshot=snapshot,.request=submit};

static void finish(uint8_t result)
{
    portENTER_CRITICAL(&lock);
    phase=result;
    portEXIT_CRITICAL(&lock);
}

static void show_saved(unsigned nav,unsigned imu)
{
    uint32_t now=ticks();
    portENTER_CRITICAL(&lock);
    unsigned gap=now-synced_at;
    if(gap>max_sync_gap) max_sync_gap=gap;
    if(phase==SD_STALLED || gap>=3000) ++recovered;
    nav_ok=nav;
    imu_ok=imu;
    synced_at=now;
    if((phase==SD_STARTING || phase==SD_STALLED) && (nav_ok||imu_ok)) phase=SD_ACTIVE;
    portEXIT_CRITICAL(&lock);
}

static void reserve_buffer(void)
{
    if(ring.bytes) return;
    for(unsigned n=4u*1024*1024;n>=64*1024;n/=2) {
        uint8_t *p=heap_caps_malloc(n,MALLOC_CAP_SPIRAM|MALLOC_CAP_8BIT);
        if(p) { ring_init(&ring,p,n); external=true;return; }
    }
    uint8_t *p=heap_caps_malloc(64*1024,MALLOC_CAP_INTERNAL|MALLOC_CAP_8BIT);
    if(p) ring_init(&ring,p,64*1024);
}

typedef struct {
    unsigned nav,imu,previous,first_ms;
    uint32_t cid;
} session_t;

// Retry on the same card only. A failed file stays unclosed. Data since the
// last confirmed sync stays in the ring, even when the card accepted a short
// write. A partially committed tail can therefore overlap the new file.
static uint8_t write_log(session_t *session)
{
    race_store_t file;
    uint8_t mac[6];
    if(esp_read_mac(mac,ESP_MAC_WIFI_STA)!=ESP_OK ||
       !race_continue(&file,"/sd/LOGS",mac,session->first_ms,session->previous))
        return SD_OPEN_ERROR;
    portENTER_CRITICAL(&lock);
    saved_session=file.meta.session;
    portEXIT_CRITICAL(&lock);
    session->previous=file.meta.session;
    const unsigned nav_base=session->nav,imu_base=session->imu;
    unsigned cursor=atomic_load(&ring.tail);
    uint32_t sync_time=ticks(),write_time=sync_time;
    bool ok=true;
    unsigned since_yield=0;
    for(;;) {
        race_row_t row;
        bool ending=atomic_load(&stop);
        bool received=ring_read(&ring,&cursor,&row);
        if(received) {
            file.meta.dropped=atomic_load(&dropped);
            if(!race_append(&file,&row)) {ok=false;break;}
        }
        uint32_t now=ticks();
        bool done=ending && !received;
        // Sync regularly even while catching up. Publish only durable rows.
        if(cursor!=atomic_load(&ring.tail) &&
           (done || now-sync_time>=1000 || cursor-atomic_load(&ring.tail)>=16384)) {
            if(!race_sync(&file)) {ok=false;break;}
            ring_commit(&ring,cursor);
            session->nav=nav_base+file.meta.nav;
            session->imu=imu_base+file.meta.imu;
            show_saved(session->nav,session->imu);
            sync_time=write_time=ticks();
        } else if(file.used && now-write_time>=500) {
            if(!race_flush(&file)) {ok=false;break;}
            write_time=ticks();
        }
        if(done) break;
        if(!received || ++since_yield>=128) {
            since_yield=0;
            vTaskDelay(pdMS_TO_TICKS(received?1:10));
        }
    }
    file.meta.dropped=atomic_load(&dropped);
    bool closed=race_close(&file,ticks(),ok);
    atomic_fetch_add(&retries,file.retries);
    if(!ok) return SD_WRITE_ERROR;
    return closed?SD_CLOSED:SD_WRITE_ERROR;
}

static uint8_t access_media(session_t *session,bool (*reader)(void *),void *arg)
{
    const spi_bus_config_t bus={
        .mosi_io_num=C42_SD_MOSI,.miso_io_num=C42_SD_MISO,.sclk_io_num=C42_SD_SCK,
        .quadwp_io_num=-1,.quadhd_io_num=-1,.max_transfer_sz=4096,
    };
    sdmmc_host_t host=SDSPI_HOST_DEFAULT();
    host.slot=SPI2_HOST;
    host.max_freq_khz=4000;
    sdspi_device_config_t dev=SDSPI_DEVICE_CONFIG_DEFAULT();
    dev.host_id=SPI2_HOST;
    dev.gpio_cs=C42_SD_CS;
    const esp_vfs_fat_mount_config_t cfg={.format_if_mount_failed=false,.max_files=2};
    sdmmc_card_t *card=NULL;
    uint8_t result=SD_NO_CARD;
    esp_err_t rc=spi_bus_initialize(SPI2_HOST,&bus,SPI_DMA_CH_AUTO);
    if(rc==ESP_OK) {
        rc=esp_vfs_fat_sdspi_mount("/sd",&host,&dev,&cfg,&card);
        if(rc==ESP_OK) {
            if(reader) {
                if(card->cid.serial==selected_cid && !race_busy())
                    result=reader(arg)?SD_READY:SD_OPEN_ERROR;
            } else if(!session) {
                portENTER_CRITICAL(&lock);
                selected_cid=card->cid.serial;
                portEXIT_CRITICAL(&lock);
                result=SD_READY;
            } else if(session->cid==card->cid.serial) {
                result=write_log(session);
            }
            if(esp_vfs_fat_sdcard_unmount("/sd",card)!=ESP_OK) result=SD_WRITE_ERROR;
        }
        if(spi_bus_free(SPI2_HOST)!=ESP_OK) result=SD_WRITE_ERROR;
    }
    return result;
}

static uint8_t attempt(session_t *session)
{
    return access_media(session,NULL,NULL);
}

bool race_read_files(bool (*reader)(void *),void *arg)
{
    // Take the lease under the same lock as submit(). START is never
    // refused due to a download. The sampler can fill its ring at once.
    portENTER_CRITICAL(&lock);
    bool idle=reader && !request && !approved && !atomic_load(&reading) &&
              (phase==SD_READY || phase==SD_CLOSED);
    if(idle) atomic_store(&reading,true);
    portEXIT_CRITICAL(&lock);
    if(!idle) return false;
    uint8_t result=access_media(NULL,reader,arg);
    atomic_store(&reading,false);
    return result==SD_READY;
}

static void run_session(void)
{
    portENTER_CRITICAL(&lock);
    session_t session={.first_ms=started,.cid=selected_cid};
    portEXIT_CRITICAL(&lock);
    // START has already made phase non-idle, so no new reader can enter.
    while(atomic_load(&reading)) vTaskDelay(1);
    unsigned attempts=0;
    for(;;) {
        uint8_t state=attempt(&session);
        if(state==SD_CLOSED) {finish(state);break;}
        // After STOP no samples are added, but never discard pending rows.
        // If only the header/close failed, flag it rather than create an
        // empty session and claim success.
        bool draining=atomic_load(&stop);
        if(draining && !ring_used(&ring)) {
            finish(SD_WRITE_ERROR);
            break;
        }
        portENTER_CRITICAL(&lock);
        if(phase!=SD_STOPPING) phase=SD_STALLED;
        portEXIT_CRITICAL(&lock);
        atomic_fetch_add(&remounts,1);
        // Three quick retries, then back off. Remain cancellable while the
        // card is absent. Sampling never waits for a new mount.
        ++attempts;
        for(unsigned i=0;i<(attempts<=3?30u:100u);++i) {
            vTaskDelay(pdMS_TO_TICKS(100));
            if(!draining && atomic_load(&stop)) break;
        }
        unsigned from=atomic_load(&ring.tail);
        race_row_t first_row;
        if(ring_read(&ring,&from,&first_row)) memcpy(&session.first_ms,first_row.bytes+1,4);
        else session.first_ms=ticks();
    }
}

// Allocate the writer once, never from a sampling deadline. There is only
// one request in flight. Only the writer publishes an idle/closed state.
static void worker(void *arg)
{
    for(;;) {
        uint32_t op=ulTaskNotifyTake(pdTRUE,portMAX_DELAY);
        if(op==WRITE_SESSION) run_session();
        if(op==PROBE_MEDIA) finish(attempt(NULL));
    }
}

static void launch(void)
{
    atomic_store(&ring.tail,0);
    atomic_store(&ring.head,0);
    atomic_store(&stop,false);
    atomic_store(&retries,0);
    atomic_store(&remounts,0);
    portENTER_CRITICAL(&lock);
    started=capture.epoch;
    portEXIT_CRITICAL(&lock);
    xTaskNotify(writer_task,WRITE_SESSION,eSetValueWithOverwrite);
}

static void wait_inputs(void)
{
    // The logger boots before the sensor tasks. A missing IMU must not
    // prevent navigation data from being recorded indefinitely.
    uint32_t start=ticks();
    while(ticks()-start<3000) {
        uint32_t now=ticks();
        portENTER_CRITICAL(&input_lock);
        bool ready=inputs.at && inputs.axis[0].received && inputs.axis[1].received &&
            now-inputs.axis[0].rx_ms<=HOLD_LIMIT_MS && now-inputs.axis[1].rx_ms<=HOLD_LIMIT_MS;
        portEXIT_CRITICAL(&input_lock);
        if(ready) break;
        vTaskDelay(pdMS_TO_TICKS(10));
    }
}

// Flash work runs only at boot or a control transition. The sampler sees
// START/STOP only after durable readback. On STOP failure keep recording.
static void restore_intent(void)
{
    race_intent_t v={0};
    while(nvs_flash_init()!=ESP_OK || !intent_load(&v)) {
        atomic_store(&intent_error,true);
        finish(SD_OPEN_ERROR);
        vTaskDelay(pdMS_TO_TICKS(3000));
    }
    atomic_store(&intent_error,false);
    if(v.wanted) {
        wait_inputs();
        // Invalidate a STOP from the previous connection. If flash is
        // read-only, the previously committed START still wins.
        ++v.revision;
        if(!intent_save(v)) atomic_store(&intent_error,true);
    }
    portENTER_CRITICAL(&lock);
    phase=SD_CHECKING;
    revision=v.revision;
    selected_cid=v.cid;
    request=0;
    if(v.wanted) approved=SD_START;
    portEXIT_CRITICAL(&lock);
    if(!v.wanted) xTaskNotify(writer_task,PROBE_MEDIA,eSetValueWithOverwrite);
}

static void apply_request(void)
{
    portENTER_CRITICAL(&lock);
    uint8_t op=request;
    race_intent_t next={.wanted=op==SD_START,.revision=(uint8_t)(revision+1),
                        .cid=op==SD_START?selected_cid:0};
    portEXIT_CRITICAL(&lock);
    if(op==SD_RECHECK) {
        portENTER_CRITICAL(&lock);
        request=0;
        phase=SD_CHECKING;
        ++revision;
        portEXIT_CRITICAL(&lock);
        xTaskNotify(writer_task,PROBE_MEDIA,eSetValueWithOverwrite);
        return;
    }
    if(op!=SD_START && op!=SD_STOP) return;
    while(!intent_save(next)) {
        atomic_store(&intent_error,true);
        // A failed commit may already have reached flash. Retry the
        // identical decision. Don't publish a false idle/active state.
        vTaskDelay(pdMS_TO_TICKS(1000));
    }
    atomic_store(&intent_error,false);
    portENTER_CRITICAL(&lock);
    request=0;
    approved=op;
    portEXIT_CRITICAL(&lock);
}

static void controller(void *arg)
{
    restore_intent();
    for(;;) {
        ulTaskNotifyTake(pdTRUE,portMAX_DELAY);
        apply_request();
    }
}

static void probe(void)
{
    reserve_buffer();
    // Block incoming commands until the persistent intent is known.
    request=SD_RECHECK;
    if(!ring.bytes ||
       xTaskCreatePinnedToCore(worker,"race_sd",12288,NULL,5,&writer_task,0)!=pdPASS ||
       xTaskCreatePinnedToCore(sample_clock,"race_clock",6144,NULL,9,NULL,1)!=pdPASS ||
       xTaskCreatePinnedToCore(controller,"race_ctl",4096,NULL,4,&controller_task,0)!=pdPASS) {
        puts("LOG no buffer or recording task");
        finish(SD_OPEN_ERROR);
    }
}

bool race_busy(void)
{
    portENTER_CRITICAL(&lock);
    bool busy=request==SD_START || approved==SD_START || phase==SD_STARTING || phase==SD_ACTIVE || phase==SD_STOPPING || phase==SD_STALLED;
    portEXIT_CRITICAL(&lock);
    return busy;
}

bool race_blink(void)
{
    static record_light_t led;
    uint32_t now=ticks();
    portENTER_CRITICAL(&lock);
    bool on=record_light_step(&led,phase==SD_ACTIVE,nav_ok+imu_ok,now-synced_at);
    portEXIT_CRITICAL(&lock);
    return on;
}

static void report(void)
{
    uint32_t now=ticks();
    portENTER_CRITICAL(&lock);
    unsigned nav=nav_ok,imu=imu_ok;
    uint8_t state=current(now);
    unsigned session=saved_session;
    unsigned pending_cmd=request;
    unsigned recoveries=recovered,max_gap=max_sync_gap;
    unsigned age=(state==SD_ACTIVE || state==SD_STARTING || state==SD_STALLED || state==SD_STOPPING)
        && (int32_t)(now-synced_at)>0 ? now-synced_at:0;
    capture_stats_t s=reported;
    portEXIT_CRITICAL(&lock);
    portENTER_CRITICAL(&input_lock);
    inputs_t x=inputs;
    portEXIT_CRITICAL(&input_lock);
    bno_diag_t b=x.bno;
    field_tx_diagnostics();
    if(atomic_load(&intent_error)) printf("LOG intent flash error pending=%u\n",pending_cmd);
    printf("LOG GNSS bands=%s GPS-GSV=%u withID=%u CNo3s L1=%u L5=%u\n",
        gnss_bands,x.gps.gps_gsv,x.gps.gps_sig,x.gps.gps_l1,x.gps.gps_l5);
    printf("LOG BNO rotation=%u magnetic=%u quality=%d/%d age=%u/%u\n",
        b.rotations,b.fields,x.data.accuracy,b.field_quality,(unsigned)b.rotation_age_ms,(unsigned)b.field_age_ms);
    printf("LOG rate bytes=%u UTC=%u delta100=%u fixed=%u\n",
        x.gps.rx_bytes,x.gps.rmc_utc,x.gps.rmc_step100,x.gps.rmc_fix);
    printf("LOG state=%s nav=%u imu=%u dropped=%u session=%u\n",names[state],nav,imu,atomic_load(&dropped),session);
    printf("LOG monitor ms=%u rmc=%u valid=%d received=%u/%u seqGap=%u/%u bus=%u/%u/%u\n",
        (unsigned)x.at,(unsigned)x.gps.rmc_seq,x.data.fix,x.axis[0].received,x.axis[1].received,
        x.axis[0].gaps,x.axis[1].gaps,b.bus_errors,b.header_errors,b.mismatches);
    printf("LOG timing nav=%u imu=%u missed=%u/%u stale=%u held=%u/%u full=%u lagMax=%u readLag=%u noINT=%u\n",
        s.nav,s.imu,s.late_nav,s.late_imu,s.missing,s.held[0],s.held[1],s.full,s.max_lag,b.max_read_delay,b.no_edge);
    printf("LOG ram=%s bytes=%u pending=%u peak=%u retry=%u remount=%u syncAge=%u maxSyncGap=%u recoveries=%u\n",
        external?"PSRAM":"internal",(unsigned)ring.size,ring.bytes?ring_used(&ring):0,s.peak,
        atomic_load(&retries),atomic_load(&remounts),age,max_gap,recoveries);
}
const c42_module_t race_log={.start=probe,.report=report};

// Single owner on core 1. UI and BLE may skip frames without affecting SD.
static uint32_t last_button;
static bool first;
static uint32_t env_epoch;
static float held_voltage;

// The slow task already read ADC and BMP581. Never wait for either bus in
// the sample clock. The fast sensor task owns inputs.data, not inputs.slow.
void race_exchange_frame(const display_data_t *data)
{
    uint32_t now=ticks();
    portENTER_CRITICAL(&input_lock);
    inputs.slow.temp=data->temp;
    inputs.slow.hpa=data->hpa;
    inputs.slow.vb=data->vb;
    inputs.slow.ma=data->ma;
    inputs.slow.at=now;
    inputs.slow.seen=true;
    portEXIT_CRITICAL(&input_lock);
    portENTER_CRITICAL(&lock);
    radio_input=latest;
    portEXIT_CRITICAL(&lock);
}

static void enqueue(const race_row_t *row)
{
    if(!ring_push(&ring,row)) ++capture.stats.full;
    unsigned n=ring_used(&ring);
    if(n>capture.stats.peak) capture.stats.peak=n;
}

void race_vector(uint32_t ms,const uint8_t *p)
{
    radio_vector(&vectors,ms,p);
    if(p[0]<1 || p[0]>2) return;
    unsigned i=p[0]-1;
    uint32_t rx=ticks();
    portENTER_CRITICAL(&input_lock);
    capture_axis(&inputs.axis[i],p[1],rx,vectors.xyz[i]);
    portEXIT_CRITICAL(&input_lock);
}

// Only this task and the sensor callbacks update the latest measurements.
// No card access, notification or display operations on either timing path.
void race_poll(void)
{
    static uint32_t next_rx,next_field;
    uint32_t now=ticks();
    if((int32_t)(now-next_rx)>=0) {
        monitor_gnss();
        next_rx+=((now-next_rx)/5+1)*5;
        now=ticks();
    }
    gnss_diag_t g=gnss_diag(now);
    bno_diag_t b=bno_diag(now);
    portENTER_CRITICAL(&input_lock);
    inputs.gps=g;
    inputs.bno=b;
    inputs.data=*sensor_data;
    inputs.at=now;
    memcpy(inputs.mag,vectors.xyz[2],sizeof inputs.mag);
    portEXIT_CRITICAL(&input_lock);
    if((int32_t)(now-next_field)>=0) {
        next_field+=((now-next_field)/100+1)*100;
        field_publish(sensor_data);
        portENTER_CRITICAL(&lock);
        latest=vectors;
        portEXIT_CRITICAL(&lock);
    }
}

static void sample_once(void)
{
    uint32_t now=ticks();
    portENTER_CRITICAL(&lock);
    uint8_t op=approved;
    approved=0;
    bool resume=op==SD_START && phase==SD_CHECKING;
    if(op && (resume || sd_allowed(current(now),op))) {
        if(!resume) ++revision;
        phase=op==SD_STOP?SD_STOPPING:op==SD_START?SD_STARTING:SD_CHECKING;
        if(op==SD_START) {
            nav_ok=imu_ok=saved_session=0;
            recovered=max_sync_gap=0;
            synced_at=now;
            reported=(capture_stats_t){0};
            atomic_store(&dropped,0);
        }
        if(op==SD_STOP) reported=capture.stats;
    } else op=0;
    bool sampling=phase==SD_STARTING || phase==SD_ACTIVE || phase==SD_STALLED;
    portEXIT_CRITICAL(&lock);
    if(op==SD_STOP) {
        atomic_store(&stop,true);
    } else if(op==SD_START) {
        first=true;
        memset(&capture,0,sizeof capture);
        last_button=button_presses(1);
        capture.epoch=now;
        launch();
    }
    if(!sampling) return;
    portENTER_CRITICAL(&input_lock);
    inputs_t x=inputs;
    portEXIT_CRITICAL(&input_lock);
    now=ticks();
    bool nav;
    uint32_t due=take_slot(&capture,now,&nav);
    if(nav) {
        uint32_t age=now-x.at;
        if(age>1000 || x.bno.rotation_age_ms>1000-age) heading_expire(&x.data);
        if(x.data.hdg_from_geo && (!geo_fresh(&x.data,now) ||
           age>GEO_MAX_AGE_MS || x.bno.rotation_age_ms>GEO_MAX_AGE_MS-age)) {
            x.data.hdg=NAN;
            x.data.hdg_from_geo=false;
        }
        if(age>2500 || x.gps.rmc_age_ms>2500-age) x.data.fix=false;
        unsigned mark=button_presses(1);
        race_row_t row={0};
        // Use the scheduled second, never the number of successful writes.
        // A missed first NAV slot is covered by the next NAV of that second.
        bool one_hz=first || env_epoch!=capture.epoch;
        uint32_t frame_age=now-x.slow.at;
        bool fresh=x.slow.seen && frame_age<1000;
        if(one_hz) {
            env_epoch=capture.epoch;
            held_voltage=fresh ? x.slow.vb : NAN;
        }
        x.data.vb=held_voltage;
        race_nav(&row,due,&x.data,&x.gps,age<500 && x.bno.field_age_ms<500-age?x.mag:NULL,first,mark!=last_button);
        if(one_hz) {
            row.env=(race_env_t){.temp=x.slow.temp,.hpa=x.slow.hpa,.ma=x.slow.ma,
                .age_ms=fresh ? (uint16_t)frame_age : UINT16_MAX,.due=true};
        }
        first=false;
        last_button=mark;
        enqueue(&row);
        ++capture.stats.nav;
    }
    if(sample_axes(&capture,x.axis,now)) {
        race_row_t row={0};
        race_imu(&row,due,x.axis[0].v,x.axis[1].v);
        enqueue(&row);
        ++capture.stats.imu;
    }
    atomic_store(&dropped,capture_drops(&capture.stats));
    portENTER_CRITICAL(&lock);
    reported=capture.stats;
    portEXIT_CRITICAL(&lock);
}

static void sample_clock(void *arg)
{
    for(;;) {
        sample_once();
        portENTER_CRITICAL(&lock);
        bool running=phase==SD_STARTING || phase==SD_ACTIVE || phase==SD_STALLED;
        portEXIT_CRITICAL(&lock);
        if(!running) {vTaskDelay(pdMS_TO_TICKS(10)); continue;}
        TickType_t base=xTaskGetTickCount();
        int32_t remaining=(int32_t)(next_slot(&capture)-base*portTICK_PERIOD_MS);
        if(remaining>0) xTaskDelayUntil(&base,pdMS_TO_TICKS(remaining));
    }
}
