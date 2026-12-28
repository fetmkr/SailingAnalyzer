// Exercise the actual recorder under a deterministic scheduler, replacing
// only the board drivers, RTOS and NVS. Real HLG files stay in the test dir.
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include <stdint.h>
#include <stdlib.h>
#include <unistd.h>
#include "race_store.h"
#include "wireless.h"
#include "record_control.h"

typedef int esp_err_t, nvs_handle_t, portMUX_TYPE, TaskHandle_t;
typedef unsigned TickType_t;
enum { ESP_OK=0, ESP_ERR_NVS_NOT_FOUND=1,NVS_READONLY,NVS_READWRITE,portMUX_INITIALIZER_UNLOCKED=0,
    portTICK_PERIOD_MS=1,pdTRUE=1,pdPASS=1,portMAX_DELAY=100000,eSetValueWithOverwrite,
    MALLOC_CAP_SPIRAM=1,MALLOC_CAP_8BIT=2,MALLOC_CAP_INTERNAL=4,ESP_MAC_WIFI_STA,
    C42_SD_MOSI,C42_SD_MISO,C42_SD_SCK,C42_SD_CS,SPI2_HOST,SPI_DMA_CH_AUTO };
#define portENTER_CRITICAL(l) ((void)(l))
#define portEXIT_CRITICAL(l) ((void)(l))
#define pdMS_TO_TICKS(n) (n)
static unsigned now_ms,writer_msg,commit_errors,read_errors,waits,card_attempts,absent;
static uint64_t flash,pending;
static bool present,opened,mac_error;
static void (*on_delay)(void);
static int nvs_flash_init(void){return 0;}
static int nvs_open(const char *name,int mode,nvs_handle_t *h){
    assert(!strcmp(name,"c42_race") && !opened);
    if(mode==NVS_READONLY && !present) return ESP_ERR_NVS_NOT_FOUND;
    opened=true;*h=mode;return 0;
}
static int nvs_set_u64(int h,const char *key,uint64_t w){
    assert(h==NVS_READWRITE && !strcmp(key,"record"));pending=w;return 0;
}
static int nvs_commit(int h){
    if(commit_errors){--commit_errors;return -1;}
    flash=pending;present=true;return 0;
}
static int nvs_get_u64(int h,const char *key,uint64_t *w){
    assert(h==NVS_READONLY && !strcmp(key,"record"));
    if(read_errors){--read_errors;return -1;}
    *w=flash;return 0;
}
static void nvs_close(int h){assert(opened);opened=false;}
static unsigned xTaskGetTickCount(void){return now_ms;}
static void vTaskDelay(unsigned n){now_ms+=n;assert(++waits<30000);if(on_delay) on_delay();}
static void xTaskDelayUntil(unsigned *a,unsigned n){vTaskDelay(n);}
static void xTaskNotify(int h,unsigned op,int mode){assert(h==1 && !writer_msg);writer_msg=op;}
static void xTaskNotifyGive(int h){assert(h==2);}
static int ulTaskNotifyTake(int a,int b){abort();}
static int xTaskCreatePinnedToCore(void (*f)(void *),const char *name,int stack,void *arg,int pr,int *h,int core){
    if(h)*h=pr==5?1:2;
    return pdPASS;
}
static void *heap_caps_malloc(size_t n,int m){return malloc(n);}
typedef struct { int mosi_io_num,miso_io_num,sclk_io_num,quadwp_io_num,quadhd_io_num,max_transfer_sz; } spi_bus_config_t;
typedef struct { int slot,max_freq_khz; } sdmmc_host_t;
typedef struct { int host_id,gpio_cs; } sdspi_device_config_t;
typedef struct { bool format_if_mount_failed; unsigned max_files; } esp_vfs_fat_mount_config_t;
typedef struct { struct {uint32_t serial;} cid; } sdmmc_card_t;
static sdmmc_card_t medium={.cid.serial=137};
#define SDSPI_HOST_DEFAULT() {0}
#define SDSPI_DEVICE_CONFIG_DEFAULT() {0}
static int spi_bus_initialize(int h,const spi_bus_config_t *b,int dma){return 0;}
static int spi_bus_free(int h){return 0;}
static int esp_read_mac(uint8_t *m,int type){memset(m,17,6);return mac_error?-1:0;}
static int esp_vfs_fat_sdspi_mount(const char *p,const sdmmc_host_t *host,const sdspi_device_config_t *d,
    const esp_vfs_fat_mount_config_t *cfg,sdmmc_card_t **card){
    assert(host->max_freq_khz==4000 && !cfg->format_if_mount_failed);
    ++card_attempts;
    if(absent){--absent;return -1;}
    *card=&medium;return 0;
}
static int esp_vfs_fat_sdcard_unmount(const char *p,sdmmc_card_t *card){return 0;}
static display_data_t data;
display_data_t *sensor_data=&data;
sensor_extras_t radio_input;
uint8_t gnss_rate=10;
char gnss_bands[92]="GPS,GPSL5";
void radio_vector(sensor_extras_t *s,uint32_t ms,const uint8_t *p){}
void field_tx_diagnostics(void){}
void field_publish(const display_data_t *d){}
unsigned button_presses(unsigned i){return 0;}
void monitor_gnss(void){}
gnss_diag_t gnss_diag(uint32_t now){return (gnss_diag_t){0};}
bno_diag_t bno_diag(uint32_t now){return (bno_diag_t){0};}
static bool continue_test(race_store_t *s,const char *dir,const uint8_t mac[6],uint32_t now,uint32_t prev){
    assert(!strcmp(dir,"/sd/LOGS"));
    return race_continue(s,"CONTROL",mac,now,prev);
}
#define race_continue continue_test
#include "../main/race_rec.c"
#undef race_continue

static void feed(void){
    inputs.at=now_ms;
    for(unsigned i=0;i<2;i++){
        inputs.axis[i].received++;
        inputs.axis[i].rx_ms=now_ms;
    }
}
static void simulate_boot(bool sensors){
    request=SD_RECHECK;approved=revision=writer_msg=0;phase=SD_CHECKING;
    nav_ok=imu_ok=saved_session=selected_cid=0;now_ms=100;
    memset(&inputs,0,sizeof inputs);
    atomic_store(&stop,false);
    atomic_store(&ring.head,0);atomic_store(&ring.tail,0);
    if(sensors) feed();
    restore_intent();
}
static void run_writer(void){
    unsigned op=writer_msg;writer_msg=0;
    if(op==PROBE_MEDIA)finish(attempt(NULL));
    else {assert(op==WRITE_SESSION);run_session();}
}
static bool command(uint8_t op,uint8_t rev){return submit((uint8_t[]){1,op,rev});}
static bool allow_read(void *arg){return true;}
static bool interrupt_read(void *arg){
    assert(!race_read_files(allow_read,NULL));
    assert(command(SD_START,revision) && race_busy());
    assert(!command(SD_START,revision));
    return false;
}
static void pending_stop_check(void){
    assert(!atomic_load(&stop) && race_busy());
    assert(!command(SD_START,revision) && !command(SD_STOP,revision));
}
static void stop_after_sync(void){
    if(phase!=SD_ACTIVE) return;
    assert(nav_ok && imu_ok && !atomic_load(&dropped));
    assert(command(SD_STOP,revision));
    assert(!command(SD_STOP,revision));
    on_delay=NULL;
    apply_request();
    sample_once();
}
int main(void){
    probe();assert(ring.size==4194304);
    race_intent_t v={0};
    simulate_boot(true);assert(!present && writer_msg==PROBE_MEDIA);
    absent=1;run_writer();assert(phase==SD_NO_CARD);
    assert(!command(SD_START,revision) && command(SD_RECHECK,revision));
    apply_request();run_writer();assert(phase==SD_READY);
    assert(race_read_files(allow_read,NULL));
    medium.cid.serial++;
    assert(!race_read_files(allow_read,NULL));
    medium.cid.serial--;
    assert(!race_read_files(interrupt_read,NULL));
    assert(!atomic_load(&reading) && !race_read_files(allow_read,NULL));
    simulate_boot(true);run_writer();assert(phase==SD_READY && !present); // cut before commit
    assert(command(SD_START,revision));
    commit_errors=1;read_errors=1;apply_request();
    assert(intent_load(&v) && v.wanted && v.cid==137 && approved==SD_START);
    uint8_t old=v.revision;
    read_errors=1;simulate_boot(true); // cut after commit, before first sample
    assert(approved==SD_START && revision!=old && !writer_msg);
    display_data_t slow={.temp=24.5f,.hpa=1018.25f,.ma=125.25f,.vb=4.1f};
    race_exchange_frame(&slow);
    feed();sample_once();assert(race_busy() && ring_used(&ring)==sizeof(race_row_t)+IMU_SIZE);
    assert(!command(SD_STOP,old) && !command(SD_START,revision));
    assert(!race_read_files(allow_read,NULL));
    // No BLE calls during acquisition. The same pending bytes survive an
    // absent card, a wrong card and an open failure.
    session_t session={.cid=selected_cid};
    absent=1;assert(attempt(&session)==SD_NO_CARD);
    medium.cid.serial=138;assert(attempt(&session)==SD_NO_CARD);
    medium.cid.serial=137;mac_error=true;assert(attempt(&session)==SD_OPEN_ERROR);
    mac_error=false;assert(!saved_session && ring_used(&ring)==sizeof(race_row_t)+IMU_SIZE);
    for(int i=1;i<210;i++){
        now_ms=next_slot(&capture);
        if(i==30) {
            slow=(display_data_t){.temp=-2.5f,.hpa=920.0f,.vb=4.0f,.ma=0.0f};
            race_exchange_frame(&slow);
        }
        if(i==180) {
            slow=(display_data_t){.temp=0,.hpa=NAN,.vb=4.15f,.ma=NAN};
            race_exchange_frame(&slow);
        }
        feed();sample_once();
    }
    // Delayed writer must see historical values. An intervening update
    // must not change the held NAV voltage for the rest of its second.
    unsigned cursor=0,navs=0;
    race_row_t row;
    while(ring_read(&ring,&cursor,&row)) {
        if(row.bytes[0]!=0xa1) continue;
        unsigned mv=row.bytes[27]+256u*row.bytes[28];
        assert(mv==(navs<10 ? 4100u : navs<20 ? 4000u : navs<30 ? 0u : 4150u));
        assert(row.env.due==(navs%10==0));
        ++navs;
    }
    assert(navs==35);
    assert(current(now_ms)==SD_STALLED && !atomic_load(&dropped));
    on_delay=stop_after_sync;run_writer();
    assert(phase==SD_CLOSED && nav_ok==35 && imu_ok==210 && !ring_used(&ring));
    FILE *txt=fopen("CONTROL/S00001.TXT","r");assert(txt);
    char line[400];unsigned count=0;
    const char *expected[]={"24.50,1018.25,4.100,125.25,0","-2.50,920.00,4.000,0.00,500",
                            "NA,NA,NA,NA,NA","0.00,NA,4.150,NA,0"};
    while(fgets(line,sizeof line,txt)) if(!strncmp(line,"ENV,",4)) {
        assert(count<4 && strstr(line,expected[count]));
        count++;
    }
    assert(count==4 && !fclose(txt));
    puts("PASS 1 Hz live frame capture, battery hold, zero, negative, stale and missing values");
    assert(intent_load(&v) && !v.wanted);
    simulate_boot(true);run_writer();assert(phase==SD_READY);
    assert(command(SD_START,revision));apply_request();sample_once();
    assert(command(SD_STOP,revision));
    simulate_boot(false); // old command not committed, no IMU
    assert(approved==SD_START && now_ms==3100);
    sample_once();assert(capture.stats.nav==1 && capture.stats.missing==1);
    assert(command(SD_STOP,revision));
    on_delay=pending_stop_check;commit_errors=2;apply_request();on_delay=NULL;
    assert(intent_load(&v) && !v.wanted);
    sample_once();assert(phase==SD_STOPPING && atomic_load(&stop));
    unsigned tries=card_attempts;
    absent=7;run_writer();
    assert(card_attempts-tries==8 && nav_ok==1 && !ring_used(&ring) && phase==SD_CLOSED);
    simulate_boot(true);run_writer();assert(phase==SD_READY);
    assert(command(SD_START,revision));apply_request();sample_once();
    assert(command(SD_STOP,revision));apply_request(); // cut after durable STOP before close
    simulate_boot(true);run_writer();assert(phase==SD_READY && !race_busy());
    flash^=UINT64_C(1)<<58;
    assert(!intent_load(&v)); // bad format is not interpreted as START or STOP
    for(unsigned r=0;r<256;r++){
        for(unsigned k=0;k<2;k++){
            v=(race_intent_t){.wanted=k,.revision=r,.cid=k?UINT32_MAX:0};
            assert(intent_save(v));race_intent_t w;assert(intent_load(&w));
            assert(intent_word(v)==intent_word(w));
        }
    }
    free(ring.bytes);
    puts("PASS recorder: boot/start/stop power cuts, absent and wrong media, stale/duplicate commands, no BLE, failed NVS, missing IMU, drain after 7 failures, 512 state roundtrips");
}
