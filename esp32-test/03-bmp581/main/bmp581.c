#include <stdbool.h>
#include <stdio.h>
#include <stdint.h>
#include "driver/i2c_master.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "c42_pins.h"

#if !CONFIG_ESP_CONSOLE_USB_SERIAL_JTAG || !CONFIG_USJ_ENABLE_USB_SERIAL_JTAG || \
    CONFIG_BOOTLOADER_LOG_LEVEL || CONFIG_LOG_DEFAULT_LEVEL || \
    CONFIG_ESP_WIFI_ENABLED || CONFIG_BT_ENABLED
#error "Keep USB diagnostics and native download available, and radios off"
#endif

enum { OUT0 = 0x02, CFG0 = 0x06, LED_MASK = 0x07, TIMEOUT_MS = 50 };
static i2c_master_dev_handle_t tca, bmp, alternate;
static i2c_master_bus_handle_t bus;
volatile uint32_t bmp_diag[12]; // Last sample, readable via built-in JTAG.

static bool setup_bus(void)
{
    const i2c_master_bus_config_t cfg = {
        .i2c_port = I2C_NUM_0,
        .sda_io_num = C42_UI_SDA,
        .scl_io_num = C42_UI_SCL,
        .clk_source = I2C_CLK_SRC_DEFAULT,
        .glitch_ignore_cnt = 7,
        .flags.enable_internal_pullup = false, // test the external R48 and R49
    };
    i2c_device_config_t chip = {
        .dev_addr_length = I2C_ADDR_BIT_LEN_7,
        .device_address = C42_TCA9535_ADDR,
        .scl_speed_hz = 100000,
    };
    if (i2c_new_master_bus(&cfg, &bus) != ESP_OK ||
        i2c_master_bus_add_device(bus, &chip, &tca) != ESP_OK) return false;
    chip.device_address = C42_BMP581_ADDR;
    if (i2c_master_bus_add_device(bus, &chip, &bmp) != ESP_OK) return false;
    chip.device_address = 0x47;
    return i2c_master_bus_add_device(bus, &chip, &alternate) == ESP_OK;
}

static bool read_reg(uint8_t reg, uint8_t *out)
{
    return i2c_master_transmit_receive(tca, &reg, 1, out, 1, TIMEOUT_MS) == ESP_OK;
}

// Touch only P00..P02. Preserve the upper five latch bits and all of port 1.
static bool update_led_bits(uint8_t reg, uint8_t bits)
{
    uint8_t previous, check;
    if (!read_reg(reg, &previous)) return false;
    const uint8_t message[] = { reg, (previous & ~LED_MASK) | (bits & LED_MASK) };
    if (previous != message[1] &&
        i2c_master_transmit(tca, message, sizeof message, TIMEOUT_MS) != ESP_OK)
        return false;
    return read_reg(reg, &check) && check == message[1];
}

static bool show(uint8_t leds)
{
    // Set the latch before switching the three pins to outputs at startup.
    return update_led_bits(OUT0, leds) && update_led_bits(CFG0, 0);
}

enum { CHIP_ID = 0x01, BMP581_ID = 0x50, DATA = 0x1D, INT_STATUS = 0x27,
       OSR_CONFIG = 0x36, ODR_CONFIG = 0x37 };

static esp_err_t bmp_read(uint8_t reg, uint8_t *bytes, size_t count)
{
    return i2c_master_transmit_receive(bmp, &reg, 1, bytes, count, TIMEOUT_MS);
}

static esp_err_t bmp_write(uint8_t reg, uint8_t val)
{
    const uint8_t msg[] = {reg, val};
    return i2c_master_transmit(bmp, msg, sizeof msg, TIMEOUT_MS);
}

// C42 ties INT to ground. Poll the status register, never enable the INT pin.
static esp_err_t sample(uint8_t *data)
{
    esp_err_t err = bmp_write(ODR_CONFIG, 0x80); // standby
    if (err != ESP_OK) return err;
    vTaskDelay(pdMS_TO_TICKS(5));
    err = bmp_write(OSR_CONFIG, 0x40); // enable pressure, both channels 1x
    if (err != ESP_OK) return err;
    uint8_t status;
    err = bmp_read(INT_STATUS, &status, 1); // clear old data-ready
    if (err != ESP_OK) return err;
    err = bmp_write(ODR_CONFIG, 0x82); // one forced measurement
    if (err != ESP_OK) return err;
    for (int i = 0; i < 20; ++i) {
        vTaskDelay(pdMS_TO_TICKS(5));
        err = bmp_read(INT_STATUS, &status, 1);
        if (err != ESP_OK) return err;
        if (status & 1) return bmp_read(DATA, data, 6);
    }
    return ESP_ERR_TIMEOUT;
}

static uint32_t le24(const uint8_t *p)
{
    return p[0] | (p[1] << 8) | (p[2] << 16);
}

static void heartbeat(void *arg)
{
    TickType_t next = xTaskGetTickCount();
    bool on = true;
    for (;;) {
        gpio_set_level(C42_REC_LED, on);
        on = !on;
        xTaskDelayUntil(&next, pdMS_TO_TICKS(500));
    }
}

void app_main(void)
{
    const gpio_config_t rec = {
        .pin_bit_mask = 1ULL << C42_REC_LED,
        .mode = GPIO_MODE_OUTPUT,
        .intr_type = GPIO_INTR_DISABLE,
    };
    ESP_ERROR_CHECK(gpio_config(&rec));
    if (xTaskCreate(heartbeat, "rec", 2048, NULL, 2, NULL) != pdPASS) return;
    vTaskDelay(pdMS_TO_TICKS(100));
    const bool bus_ok = setup_bus();
    bool leds = false;
    TickType_t start = xTaskGetTickCount();
    for (unsigned n = 1;; ++n) {
        if (bus_ok && !leds) leds = show(LED_MASK);
        // Address-only checks on the shared bus. Keep NACK separate from wrong ID.
        const esp_err_t ref = bus_ok ? i2c_master_probe(bus, C42_TCA9535_ADDR, TIMEOUT_MS) : ESP_ERR_INVALID_STATE;
        const esp_err_t primary = bus_ok ? i2c_master_probe(bus, C42_BMP581_ADDR, TIMEOUT_MS) : ESP_ERR_INVALID_STATE;
        const esp_err_t other = bus_ok ? i2c_master_probe(bus, 0x47, TIMEOUT_MS) : ESP_ERR_INVALID_STATE;
        uint8_t id[2] = {0}, state[2] = {0}, data[6] = {0};
        uint8_t reg = CHIP_ID;
        const esp_err_t alt = other == ESP_OK ?
            i2c_master_transmit_receive(alternate, &reg, 1, id+1, 1, TIMEOUT_MS) : other;
        const esp_err_t rd = primary == ESP_OK ? bmp_read(CHIP_ID, id, 1) : primary;
        const esp_err_t st = rd == ESP_OK ? bmp_read(INT_STATUS, state, 2) : rd;
        bmp_diag[0] = n;
        bmp_diag[1] = ref;
        bmp_diag[2] = primary;
        bmp_diag[3] = other;
        bmp_diag[4] = rd;
        bmp_diag[5] = id[0];
        bmp_diag[6] = alt;
        bmp_diag[7] = id[1];
        bmp_diag[8] = st;
        bmp_diag[9] = state[0];
        bmp_diag[10] = state[1];
        bmp_diag[11] = leds;
        printf("BMP581 n=%u leds=%d ref20=%s a46=%s a47=%s", n, leds,
               esp_err_to_name(ref), esp_err_to_name(primary), esp_err_to_name(other));
        if (other == ESP_OK && alt == ESP_OK) printf(" id47=0x%02X", id[1]);
        if (primary == ESP_OK) printf(" read46=%s", esp_err_to_name(rd));
        if (rd == ESP_OK) printf(" id46=0x%02X", id[0]);
        if (st == ESP_OK) printf(" int=0x%02X status=0x%02X", state[0], state[1]);
        if (st == ESP_OK && id[0] == BMP581_ID && (state[1] & 0x06) == 0x02) {
            esp_err_t err = sample(data);
            if (err == ESP_OK) {
                int32_t t = (int32_t)le24(data);
                if (t & 0x800000) t -= 0x1000000;
                printf(" temp=%.2fC pressure=%.2fhPa", t / 65536.0, le24(data+3) / 6400.0);
            } else {
                printf(" sample=%s", esp_err_to_name(err));
            }
        }
        putchar('\n');
        fflush(stdout);
        xTaskDelayUntil(&start, pdMS_TO_TICKS(1000));
    }
}
