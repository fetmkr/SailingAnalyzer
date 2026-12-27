#include <stdbool.h>
#include <stdint.h>
#include "driver/i2c_master.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "c42_pins.h"

#if !CONFIG_ESP_CONSOLE_NONE || !CONFIG_ESP_CONSOLE_SECONDARY_NONE || \
    CONFIG_BOOTLOADER_LOG_LEVEL || CONFIG_LOG_DEFAULT_LEVEL || \
    CONFIG_ESP_WIFI_ENABLED || CONFIG_BT_ENABLED
#error "Only the UI I2C bus and the D1 error indicator are used in this test"
#endif

enum { OUT0 = 0x02, CFG0 = 0x06, LED_MASK = 0x07, TIMEOUT_MS = 50 };
static i2c_master_dev_handle_t tca;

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
    const i2c_device_config_t chip = {
        .dev_addr_length = I2C_ADDR_BIT_LEN_7,
        .device_address = C42_TCA9535_ADDR,
        .scl_speed_hz = 100000,
    };
    i2c_master_bus_handle_t bus;
    return i2c_new_master_bus(&cfg, &bus) == ESP_OK &&
           i2c_master_bus_add_device(bus, &chip, &tca) == ESP_OK;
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
    // Clear the latch before switching the three pins to outputs at startup.
    return update_led_bits(OUT0, leds) && update_led_bits(CFG0, 0);
}

static void signal_error(void)
{
    for (int n = 0; n < 3; ++n) {
        gpio_set_level(C42_REC_LED, 1);
        vTaskDelay(pdMS_TO_TICKS(120));
        gpio_set_level(C42_REC_LED, 0);
        vTaskDelay(pdMS_TO_TICKS(140));
    }
    vTaskDelay(pdMS_TO_TICKS(1200));
}

void app_main(void)
{
    const gpio_config_t rec = {
        .pin_bit_mask = 1ULL << C42_REC_LED,
        .mode = GPIO_MODE_OUTPUT,
        .intr_type = GPIO_INTR_DISABLE,
    };
    ESP_ERROR_CHECK(gpio_config(&rec));
    ESP_ERROR_CHECK(gpio_set_level(C42_REC_LED, 0));
    vTaskDelay(pdMS_TO_TICKS(150));
    if (!setup_bus()) {
        for (;;) signal_error();
    }
    for (;;) {
        bool ok = show(0);
        for (unsigned i = 0; ok && i < 3; ++i) {
            ok = show(1u << i);  // D2 GPS, D3 LoRa, D4 BLE indicators only
            if (!ok) break;
            vTaskDelay(pdMS_TO_TICKS(500));
            ok = show(0);
            vTaskDelay(pdMS_TO_TICKS(150));
        }
        if (!ok) {
            (void)update_led_bits(OUT0, 0);
            signal_error();
        } else {
            vTaskDelay(pdMS_TO_TICKS(550));
        }
    }
}
