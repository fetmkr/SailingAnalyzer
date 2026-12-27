#include <stdbool.h>
#include <stdio.h>
#include "esp_rom_sys.h"
#include "driver/ledc.h"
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
static i2c_master_dev_handle_t tca;

static bool setup_leds(void)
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
    // Set the latch before switching the three pins to outputs at startup.
    return update_led_bits(OUT0, leds) && update_led_bits(CFG0, 0);
}

static volatile unsigned rec_transitions;
static void heartbeat(void *arg)
{
    TickType_t next = xTaskGetTickCount();
    for (;;) {
        gpio_set_level(C42_REC_LED, (rec_transitions & 1u) == 0);
        ++rec_transitions;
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
    bool leds = setup_leds() && show(LED_MASK);
    // U3 DIN stays low until the two-second sweep, then returns low.
    const ledc_timer_config_t timer = {
        .speed_mode = LEDC_LOW_SPEED_MODE, .timer_num = LEDC_TIMER_0,
        .duty_resolution = LEDC_TIMER_10_BIT, .freq_hz = 1000,
        .clk_cfg = LEDC_AUTO_CLK,
    };
    const ledc_channel_config_t tone = {
        .gpio_num = C42_BUZZ_PWM, .speed_mode = LEDC_LOW_SPEED_MODE,
        .channel = LEDC_CHANNEL_0, .timer_sel = LEDC_TIMER_0,
        .intr_type = LEDC_INTR_DISABLE, .duty = 0, .hpoint = 0,
    };
    ESP_ERROR_CHECK(ledc_timer_config(&timer));
    ESP_ERROR_CHECK(ledc_channel_config(&tone));
    gpio_input_enable(C42_BUZZ_PWM);
    vTaskDelay(pdMS_TO_TICKS(2000));
    unsigned changes = 0, steps = 0, first = 0, mid = 0, last = 0;
    TickType_t start = xTaskGetTickCount(), next = start;
    esp_err_t result = ledc_set_duty(tone.speed_mode, tone.channel, 512);
    if (result == ESP_OK) result = ledc_update_duty(tone.speed_mode, tone.channel);
    // 201 settings in 2000 ms. The first, middle and last are 1, 2.5 and 4 kHz.
    for (unsigned i = 0; i <= 200 && result == ESP_OK; ++i) {
        result = ledc_set_freq(timer.speed_mode, timer.timer_num, 1000 + 15*i);
        if (result != ESP_OK) break;
        unsigned hz = ledc_get_freq(timer.speed_mode, timer.timer_num);
        if (i == 0) first = hz;
        if (i == 100) mid = hz;
        last = hz;
        ++steps;
        int prev = gpio_get_level(C42_BUZZ_PWM);
        for (int j = 0; j < 32; ++j) {
            esp_rom_delay_us(25);
            int level = gpio_get_level(C42_BUZZ_PWM);
            changes += (level != prev);
            prev = level;
        }
        TickType_t until = start + pdMS_TO_TICKS(((i+1)*2000u)/201u);
        xTaskDelayUntil(&next, until - next);
    }
    ledc_stop(tone.speed_mode, tone.channel, 0);
    unsigned duration = (unsigned)(xTaskGetTickCount()-start) * portTICK_PERIOD_MS;
    for (;;) {
        printf("BUZZ sweep=%s steps=%u ms=%u freq=%u/%u/%u edges=%u idle=%d leds=%d rec=%u\n",
               esp_err_to_name(result), steps, duration, first, mid, last, changes,
               gpio_get_level(C42_BUZZ_PWM), leds, rec_transitions);
        fflush(stdout);
        vTaskDelay(pdMS_TO_TICKS(1000));
    }
}
