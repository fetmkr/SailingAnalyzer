#include "selftest.h"
#if !CONFIG_ESP_CONSOLE_USB_SERIAL_JTAG || !CONFIG_USJ_ENABLE_USB_SERIAL_JTAG || \
    CONFIG_BOOTLOADER_LOG_LEVEL || CONFIG_LOG_DEFAULT_LEVEL
#error "Keep USB diagnostics and native download available"
#endif
#ifdef C42_WIRELESS_TEST
#if !CONFIG_BT_NIMBLE_ENABLED || !CONFIG_ESP_WIFI_ENABLED
#error "The wireless test requires Wi-Fi and NimBLE"
#endif
#elif CONFIG_ESP_WIFI_ENABLED || CONFIG_BT_ENABLED
#error "Keep the standalone display test offline"
#endif

display_data_t data_now = {
    .ehpe_m=NAN, .heading_error_deg=NAN, .hdg=NAN, .heel=NAN, .pitch=NAN, .cog=NAN, .sog=NAN,
    .vb=NAN, .ma=NAN, .temp=NAN, .hpa=NAN,
};
enum { OUT0 = 0x02, CFG0 = 0x06, LED_MASK = 0x07, GPS_LED = 0x01, PPS_BLINK_MS = 100 };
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
static bool update_led_bits(uint8_t reg, uint8_t mask, uint8_t bits)
{
    uint8_t previous, check;
    if (!read_reg(reg, &previous)) return false;
    const uint8_t message[] = { reg, (previous & ~mask) | (bits & mask) };
    if (previous != message[1] &&
        i2c_master_transmit(tca, message, sizeof message, TIMEOUT_MS) != ESP_OK)
        return false;
    return read_reg(reg, &check) && check == message[1];
}

static bool show(uint8_t leds)
{
    // Set the latch before switching the three pins to outputs at startup.
    return update_led_bits(OUT0, LED_MASK, leds) && update_led_bits(CFG0, LED_MASK, 0);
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
    return show(LED_MASK & ~GPS_LED);
}

// GPIO41 receives the translated GNSS pulse. Keep I2C out of the ISR.
// After the startup chase only this task writes Output 0. ADC and IMU use port 1.
static volatile unsigned pps_edges, pps_blinks, pps_errors;
static void pps_rising(void *arg)
{
    BaseType_t wake = pdFALSE;
    vTaskNotifyGiveFromISR((TaskHandle_t)arg, &wake);
    if (wake) portYIELD_FROM_ISR();
}

static void pps_led(void *arg)
{
    for (;;) {
        pps_edges += ulTaskNotifyTake(pdTRUE, portMAX_DELAY);
        bool lit = update_led_bits(OUT0, GPS_LED, GPS_LED);
        if (lit) vTaskDelay(pdMS_TO_TICKS(PPS_BLINK_MS));
        else ++pps_errors;
        // Never leave D2 on after an I2C timeout or manufacture a missing PPS.
        while (!update_led_bits(OUT0, GPS_LED, 0)) {
            ++pps_errors;
            vTaskDelay(pdMS_TO_TICKS(100));
        }
        if (lit) ++pps_blinks;
    }
}

static bool start_pps(void)
{
    const gpio_config_t pin = {
        .pin_bit_mask = 1ULL << C42_GNSS_PPS, .mode = GPIO_MODE_INPUT,
        .intr_type = GPIO_INTR_DISABLE,
    };
    if (gpio_config(&pin) != ESP_OK) return false;
    esp_err_t rc = gpio_install_isr_service(0);
    if (rc != ESP_OK && rc != ESP_ERR_INVALID_STATE) return false;
    TaskHandle_t worker;
    if (xTaskCreate(pps_led, "pps_led", 3072, NULL, 3, &worker) != pdPASS)
        return false;
    if (gpio_set_intr_type(C42_GNSS_PPS, GPIO_INTR_POSEDGE) != ESP_OK ||
        gpio_isr_handler_add(C42_GNSS_PPS, pps_rising, worker) != ESP_OK) {
        vTaskDelete(worker);
        return false;
    }
    return true;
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
    oled_start(bus);
    // Keep the same power-up delay even if the expander is missing.
    xTaskDelayUntil(&start, pdMS_TO_TICKS(2000));
    test_buzzer();
    test_bno();
    test_gnss();
    test_adc();
    test_bmp(bus);
    bool pps_ok = leds && start_pps();
#ifdef C42_WIRELESS_TEST
    monitor_adc();
    monitor_gnss();
    wireless_start(&data_now);
#else
    // The offline calibration test retains the guided procedure.
    run_guide();
#endif
    start_heading();
    TickType_t refresh=xTaskGetTickCount();
    unsigned frame=0;
    for (;;) {
        monitor_adc();
        monitor_bmp();
        monitor_bno();
        monitor_gnss();
#ifdef C42_WIRELESS_TEST
        wireless_publish(&data_now);
        if (frame%4==0) wireless_status();
#endif
        bool drawn=draw_oled();
        if(frame%4==0){
            printf("LIVE screen=%02x ok=%d frames=%u hdgM=%.1f heel=%.1f pitch=%.1f acc=%d errDeg=%.1f cogT=%.1f kn=%.1f accM=%.2f V=%.3f mA=%.1f C=%.2f hPa=%.2f ppsReady=%d edges=%u flashes=%u ledErr=%u\n",
                panel_addr,drawn,frame,data_now.hdg,data_now.heel,data_now.pitch,
                data_now.accuracy,data_now.heading_error_deg,data_now.cog,data_now.sog,data_now.ehpe_m,
                data_now.vb,data_now.ma,data_now.temp,data_now.hpa,
                pps_ok,pps_edges,pps_blinks,pps_errors);
            printf("BOOT rec=%d ticks=%u led_latches=%d\n", rec_ok, rec_transitions, leds);
            printf("BOOT BUZZ %s\nBOOT BNO086 %s\nBOOT GNSS %s\n", tone_result, imu_result, gps_result);
            printf("BOOT ADC %s\nBOOT BMP581 %s\n", adc_result, bmp_result);
            fflush(stdout);
        }
        frame++;
        if(xTaskGetTickCount()-refresh>=pdMS_TO_TICKS(250)) refresh=xTaskGetTickCount();
        xTaskDelayUntil(&refresh,pdMS_TO_TICKS(250));
    }
}
