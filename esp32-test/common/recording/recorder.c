#include "selftest.h"
#include "buttons.h"
#include "record_key.h"
#include "record_light.h"
#include "log_file.h"
#include "recorder.h"
#include "wireless.h"
#include "driver/sdspi_host.h"
#include "esp_vfs_fat.h"
#include "freertos/queue.h"
#include <stdatomic.h>
#include <string.h>
#include <unistd.h>

enum log_state { STARTING, WRITING, CLOSING, CLOSED, INIT_FAIL, MOUNT_FAIL, OPEN_FAIL, IO_FAIL };
static const char *const names[] = {
    "STARTING", "WRITING", "CLOSING", "CLOSED", "INIT_FAIL", "MOUNT_FAIL", "OPEN_FAIL", "IO_FAIL"
};
static atomic_int state;
static atomic_bool stop_requested;
static atomic_uint saved, last_sync;
static QueueHandle_t pending;
static unsigned seq, drops;  // single producer, app_main

static uint32_t ticks_ms(void)
{
    return (uint32_t)xTaskGetTickCount()*portTICK_PERIOD_MS;
}

static bool checkpoint(int fd, unsigned count)
{
    if (fsync(fd)!=0) return false;
    atomic_store(&last_sync,ticks_ms());
    atomic_store(&saved,count);
    return true;
}

static bool write_rows(int fd)
{
    field_sample_t s;
    unsigned count=0;
    for (;;) {
        if (xQueueReceive(pending,&s,pdMS_TO_TICKS(250))==pdTRUE) {
            if (!log_append(fd,&s)) return false;
            count++;
            if (count%4==0 && !checkpoint(fd,count)) return false;
        } else if (atomic_load(&stop_requested) && !uxQueueMessagesWaiting(pending)) {
            atomic_store(&state,CLOSING);
            return checkpoint(fd,count);
        } else if (count!=atomic_load(&saved) && !checkpoint(fd,count)) return false;
    }
}

static enum log_state session(void)
{
    const spi_bus_config_t bus = {
        .mosi_io_num=C42_SD_MOSI, .miso_io_num=C42_SD_MISO,
        .sclk_io_num=C42_SD_SCK, .quadwp_io_num=-1, .quadhd_io_num=-1,
        .max_transfer_sz=4096,
    };
    sdmmc_host_t host=SDSPI_HOST_DEFAULT();
    host.slot=SPI2_HOST;
    host.max_freq_khz=4000;
    sdspi_device_config_t dev=SDSPI_DEVICE_CONFIG_DEFAULT();
    dev.host_id=SPI2_HOST;
    dev.gpio_cs=C42_SD_CS;
    const esp_vfs_fat_mount_config_t cfg = {
        .format_if_mount_failed=false, .max_files=1,
    };
    sdmmc_card_t *card=NULL;
    esp_err_t rc=spi_bus_initialize(SPI2_HOST,&bus,SPI_DMA_CH_AUTO);
    if (rc!=ESP_OK) return INIT_FAIL;
    rc=esp_vfs_fat_sdspi_mount("/sd",&host,&dev,&cfg,&card);
    enum log_state result=MOUNT_FAIL;
    if (rc==ESP_OK) {
        char path[LOG_PATH_BYTES];
        int fd=log_create("/sd",recording_config.prefix,path);
        result=OPEN_FAIL;
        if (fd>=0) {
            printf("LOG new=%s\n",path);
            atomic_store(&state,WRITING);
            bool ok=write_rows(fd);
            if (close(fd)!=0) ok=false;
            result=ok ? CLOSED : IO_FAIL;
        }
        if (esp_vfs_fat_sdcard_unmount("/sd",card)!=ESP_OK) result=IO_FAIL;
    } else printf("LOG mount=%s\n",esp_err_to_name(rc));
    if (spi_bus_free(SPI2_HOST)!=ESP_OK) result=IO_FAIL;
    return result;
}

static void writer(void *arg)
{
    enum log_state result=session();
    atomic_store(&state,result);
    // Producer can still hold a reference. Leave the bounded queue allocated
    // until reboot and never retry a failed card in the middle of a run.
    vTaskDelete(NULL);
}

static void start(void)
{
    // CLOSED is published only after the final fsync, close and unmount.
    // Reuse the empty queue only on an explicit new button gesture.
    if (!pending) pending=xQueueCreate(24,sizeof(field_sample_t));
    atomic_store(&state,STARTING);
    atomic_store(&saved,0);
    atomic_store(&stop_requested,false);
    seq=drops=0;
    if (!pending || xTaskCreate(writer,"field_sd",8192,NULL,1,NULL)!=pdPASS)
        atomic_store(&state,INIT_FAIL);
}

void record_sample(const display_data_t *data)
{
    static record_key_t key;
    unsigned buttons=buttons_held();
    bool toggle=record_toggle(&key,(buttons & 1u)!=0,ticks_ms());
    int st=atomic_load(&state);
    if (st==CLOSED && toggle) {
        start();
        return;
    }
    if ((st!=STARTING && st!=WRITING) || atomic_load(&stop_requested)) return;
    field_sample_t s={
        .seq=++seq, .data=*data, .drops=drops,
        .buttons=buttons, .b1=button_presses(0), .b2=button_presses(1),
        .water={NAN,NAN,NAN,NAN},
    };
    if (recording_config.water) recording_config.water(&s.water);
    s.ms=ticks_ms();
    s.gps=gnss_diag(s.ms);
    s.imu=bno_diag(s.ms);
    memcpy(s.field,radio_input.xyz[2],sizeof s.field);
    if (!xQueueSend(pending,&s,0)) ++drops;
    if (toggle) atomic_store(&stop_requested,true);
}

bool recording_led(void)
{
    int st=atomic_load(&state);
    if (st==CLOSING || (st==WRITING && atomic_load(&stop_requested))) return true;
    return st==WRITING && atomic_load(&saved) && ticks_ms()-atomic_load(&last_sync)<3000;
}

bool recording_pulse(void)
{
    static record_light_t led;
    int st=atomic_load(&state);
    unsigned count=atomic_load(&saved);
    uint32_t sync_ms=atomic_load(&last_sync);
    return record_light_step(&led,st==WRITING && !atomic_load(&stop_requested),
                             count,ticks_ms()-sync_ms);
}

static void report(void)
{
    printf("LOG state=%s synced=%u dropped=%u stop=%d\n",
           names[atomic_load(&state)],atomic_load(&saved),drops,atomic_load(&stop_requested));
}

const c42_module_t sd_log={ .start=start, .report=report };
