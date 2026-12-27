#include "selftest.h"
#if !CONFIG_ESP_CONSOLE_USB_SERIAL_JTAG || !CONFIG_USJ_ENABLE_USB_SERIAL_JTAG || \
    CONFIG_BOOTLOADER_LOG_LEVEL || CONFIG_LOG_DEFAULT_LEVEL || \
    CONFIG_ESP_WIFI_ENABLED || CONFIG_BT_ENABLED
#error "Keep USB diagnostics and native download available, and radios off"
#endif

enum { OUT0 = 0x02, CFG0 = 0x06, LED_MASK = 0x07 };
i2c_master_dev_handle_t tca;
static i2c_master_bus_handle_t bus;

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
    return i2c_new_master_bus(&cfg, &bus) == ESP_OK &&
           i2c_master_bus_add_device(bus, &chip, &tca) == ESP_OK;
}

bool read_reg(uint8_t reg, uint8_t *out)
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

static bool test_leds(void)
{
    if (!setup_leds() || !show(0)) return false;
    for (int i = 0; i < 3; ++i) {
        if (!show(1u << i)) return false;
        vTaskDelay(pdMS_TO_TICKS(500));
        if (!show(0)) return false;
        vTaskDelay(pdMS_TO_TICKS(150));
    }
    return show(LED_MASK);
}

void app_main(void)
{
    const gpio_config_t rec = {
        .pin_bit_mask = 1ULL << C42_REC_LED, .mode = GPIO_MODE_OUTPUT,
        .intr_type = GPIO_INTR_DISABLE,
    };
    bool rec_ok = gpio_config(&rec) == ESP_OK &&
        xTaskCreate(heartbeat, "rec", 2048, NULL, 2, NULL) == pdPASS;
    vTaskDelay(pdMS_TO_TICKS(100));
    TickType_t start = xTaskGetTickCount();
    bool leds = test_leds();
    // Keep the same power-up delay even if the expander is missing.
    xTaskDelayUntil(&start, pdMS_TO_TICKS(2000));
    test_buzzer();
    test_bno();
    test_gnss();
    test_adc();
    test_bmp(bus);
    // Retain the results for late USB readers. Never repeat the hardware tests.
    for (;;) {
        printf("BOOT rec=%d ticks=%u led_latches=%d\n", rec_ok, rec_transitions, leds);
        printf("BOOT BUZZ %s\nBOOT BNO086 %s\nBOOT GNSS %s\n", tone_result, imu_result, gps_result);
        printf("BOOT ADC %s\nBOOT BMP581 %s\n", adc_result, bmp_result);
        fflush(stdout);
        vTaskDelay(pdMS_TO_TICKS(1000));
    }
}
