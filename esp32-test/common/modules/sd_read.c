#include "selftest.h"
#include "driver/sdspi_host.h"
#include "sdmmc_cmd.h"
#include "esp_attr.h"

// No card-detect wire. A timeout cannot distinguish an empty socket from a
// wiring issue. Read LBA 0 once without mounting, formatting or logging data.
static DMA_ATTR uint8_t block[512];
static esp_err_t result = ESP_ERR_INVALID_STATE;
static const char *step = "SPI";
static unsigned capacity_mib;

static void start(void)
{
    const spi_bus_config_t bus = {
        .mosi_io_num = C42_SD_MOSI, .miso_io_num = C42_SD_MISO,
        .sclk_io_num = C42_SD_SCK, .quadwp_io_num = -1, .quadhd_io_num = -1,
        .max_transfer_sz = sizeof block
    };
    sdmmc_host_t host = SDSPI_HOST_DEFAULT();
    host.max_freq_khz = 4000;
    sdspi_device_config_t dev = SDSPI_DEVICE_CONFIG_DEFAULT();
    dev.host_id = SPI2_HOST;
    dev.gpio_cs = C42_SD_CS;
    sdspi_dev_handle_t slot;
    sdmmc_card_t card = {0};
    result = spi_bus_initialize(SPI2_HOST, &bus, SPI_DMA_CH_AUTO);
    if (result != ESP_OK) return;
    step = "HOST";
    result = sdspi_host_init();
    if (result == ESP_OK) {
        step = "DEVICE";
        result = sdspi_host_init_device(&dev, &slot);
        if (result == ESP_OK) {
            host.slot = slot;
            step = "CARD";
            result = sdmmc_card_init(&host, &card);
            if (result == ESP_OK) {
                step = "SECTOR";
                if (card.csd.sector_size != sizeof block || card.csd.capacity <= 0)
                    result = ESP_ERR_INVALID_SIZE;
                else {
                    capacity_mib = (unsigned)card.csd.capacity / 2048u;
                    result = sdmmc_read_sectors(&card, block, 0, 1);
                }
            }
            sdspi_host_remove_device(slot);
        }
        sdspi_host_deinit();
    }
    spi_bus_free(SPI2_HOST);
}

static void report(void)
{
    if (result == ESP_OK)
        printf("BOOT SD READ_OK MiB=%u\n", capacity_mib);
    else
        printf("BOOT SD CHECK step=%s err=%s\n", step, esp_err_to_name(result));
}

const c42_module_t sd_read = { .start = start, .report = report };
