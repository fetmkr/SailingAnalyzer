#include "selftest.h"
#include "geo_heading.h"
#include <stdatomic.h>
#include "compass_cue.h"
static atomic_bool chasing;
#if !CONFIG_ESP_CONSOLE_USB_SERIAL_JTAG || !CONFIG_USJ_ENABLE_USB_SERIAL_JTAG || \
    CONFIG_BOOTLOADER_LOG_LEVEL || CONFIG_LOG_DEFAULT_LEVEL
#error "Keep USB diagnostics and native download available"
#endif
display_data_t data_now = {
    .geo_error_deg=NAN, .hdop=NAN, .ehpe_m=NAN, .heading_error_deg=NAN, .hdg=NAN, .heel=NAN, .pitch=NAN, .cog=NAN, .sog=NAN,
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
        if (!atomic_load(&chasing)) {
            if (plan.rec_led) gpio_set_level(C42_REC_LED, plan.rec_led());
            else {
                gpio_set_level(C42_REC_LED, (rec_transitions & 1u) == 0);
                ++rec_transitions;
            }
        }
        xTaskDelayUntil(&next, pdMS_TO_TICKS(500));
    }
}

static bool test_leds(void)
{
    if (!setup_leds() || !show(0)) return false;
    if (plan.compass_probe) return true;
    for (int i = 0; i < 3; ++i) {
        if (!show(1u << i)) return false;
        vTaskDelay(pdMS_TO_TICKS(500));
        if (!show(0)) return false;
        vTaskDelay(pdMS_TO_TICKS(150));
    }
    return show(LED_MASK & ~GPS_LED);
}

// GPIO41 receives the translated GNSS pulse. Keep I2C out of the ISR.
// PPS takes over Output 0 after the calibration chase. ADC and IMU use port 1.
static volatile unsigned pps_edges, pps_blinks, pps_errors;
static void pps_rising(void *arg)
{
    BaseType_t wake = pdFALSE;
    vTaskNotifyGiveFromISR((TaskHandle_t)arg, &wake);
    if (wake) portYIELD_FROM_ISR();
}

static void pps_led(void *arg)
{
    bool radio_lit=false;
    int ble_lit=-1;
    for (;;) {
        uint32_t pulses=ulTaskNotifyTake(pdTRUE,(plan.lora_led || plan.ble_led)?pdMS_TO_TICKS(40):portMAX_DELAY);
        pps_edges += pulses;
        if (atomic_load(&chasing)) { radio_lit=false; ble_lit=-1; continue; } // count PPS without interrupting calibration
        // Keep ownership of OUT0 with one task after the calibration chase.
        if (plan.lora_led) {
            bool wanted=plan.lora_led();
            if (wanted!=radio_lit && update_led_bits(OUT0,0x02,wanted?0x02:0))
                radio_lit=wanted;
        }
        if (plan.ble_led) {
            int wanted=plan.ble_led();
            if (wanted!=ble_lit && update_led_bits(OUT0,0x04,wanted?0x04:0)) {
                ble_lit=wanted;
                printf("D4 BLE connected=%d\n",wanted);
            }
        }
        if (!pulses) continue;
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

// app_main retains the slow UI, power measurement, BLE and console. The
// independent I2C1/UART reader never waits for screen I/O, SD or BLE.
display_data_t *sensor_data=&data_now;
static display_data_t capture, latest;
static float battery;
static cue_event_t pending_cue=CUE_IDLE;
static portMUX_TYPE frame_lock=portMUX_INITIALIZER_UNLOCKED;

static void acquire(void *arg)
{
    TickType_t last_imu=xTaskGetTickCount(), last_cue=last_imu-pdMS_TO_TICKS(250);
    TickType_t last_frame=last_cue;
    for (;;) {
        TickType_t now=xTaskGetTickCount();
        if (!gpio_get_level(C42_BNO_INT_N) || now-last_imu>=pdMS_TO_TICKS(12)) {
            monitor_bno();
            last_imu=now;
        }
        plan.fast_sample();
        // Keep cue checks at 4 Hz. Refresh the snapshot independently so a
        // just-missed UI tick cannot add a second 250 ms of latency.
        bool cue_due=now-last_cue>=pdMS_TO_TICKS(250);
        if (cue_due || (plan.geo_assist && now-last_frame>=pdMS_TO_TICKS(40))) {
            last_frame=now;
            if (cue_due) last_cue=now;
            cue_event_t event=cue_due && plan.compass_probe ? compass_complete(false) : CUE_IDLE;
            portENTER_CRITICAL(&frame_lock);
            capture.vb=battery;
            latest=capture;
            // An edge (beep or end) must survive a slow UI frame.
            if (event!=CUE_IDLE && (event!=CUE_CHASE || pending_cue==CUE_IDLE))
                pending_cue=event;
            portEXIT_CRITICAL(&frame_lock);
        }
        // Allow the BNO086 to batch reports. Polling every ms with both
        // vectors enabled reduced measured accelerometer throughput below 60 Hz.
        vTaskDelay(plan.geo_assist ? pdMS_TO_TICKS(4) : 1);
    }
}

static cue_event_t take_frame(void)
{
    display_data_t slow=data_now;
    portENTER_CRITICAL(&frame_lock);
    battery=slow.vb;
    data_now=latest;
    cue_event_t event=pending_cue;
    pending_cue=CUE_IDLE;
    portEXIT_CRITICAL(&frame_lock);
    data_now.vb=slow.vb;
    data_now.ma=slow.ma;
    data_now.temp=slow.temp;
    data_now.hpa=slow.hpa;
    return event;
}

void app_main(void)
{
    printf("START C42 %s\n",plan.name);
    const gpio_config_t rec = {
        .pin_bit_mask = 1ULL << C42_REC_LED, .mode = GPIO_MODE_OUTPUT,
        .intr_type = GPIO_INTR_DISABLE,
    };
    atomic_store(&chasing,plan.compass_probe);
    bool rec_ok = gpio_config(&rec) == ESP_OK &&
        xTaskCreate(heartbeat, "rec", 2048, NULL, 2, NULL) == pdPASS;
    vTaskDelay(pdMS_TO_TICKS(100));
    TickType_t start = xTaskGetTickCount();
    bool leds = test_leds();
    oled_start(bus);
    // Keep the same power-up delay even if the expander is missing.
    xTaskDelayUntil(&start, pdMS_TO_TICKS(2000));
    if (plan.quiet_start) snprintf(tone_result, sizeof tone_result, "SKIP quiet start");
    else test_buzzer();
    test_bno();
    test_gnss();
    plan.board->start();
    for (const c42_module_t *const *m=plan.extras; m && *m; ++m)
        (*m)->start();
    test_bmp(bus);
    bool pps_ok = leds && start_pps();
    if (plan.start_stream) {
        if (plan.board->sample) plan.board->sample();
        monitor_gnss();
        plan.start_stream(&data_now);
    }
    if (plan.guide) plan.guide();
    if (plan.manual_heading) {
        if (leds && !update_led_bits(OUT0,LED_MASK,plan.ble_led?0:0x04)) ++pps_errors;
        atomic_store(&chasing,false);
    } else if (plan.compass_probe && !plan.check_heading_first) compass_beep(false);
    start_heading();
    if (plan.fast_sample) {
        capture=latest=data_now;
        battery=data_now.vb;
        sensor_data=&capture;
        // Never advertise a recording-capable build running the slow fallback.
        if (xTaskCreatePinnedToCore(acquire,"race_sensors",8192,NULL,7,NULL,1)!=pdPASS) {
            puts("FATAL no sensor task");
            abort();
        }
    }
    TickType_t refresh=xTaskGetTickCount();
    unsigned frame=0, chase_frame=0;
    for (;;) {
        if (plan.board->sample) plan.board->sample();
        for (const c42_module_t *const *m=plan.extras; m && *m; ++m)
            if ((*m)->sample) (*m)->sample();
        monitor_bmp();
        cue_event_t event=CUE_IDLE;
        if (plan.fast_sample) event=take_frame();
        else {
            monitor_bno();
            monitor_gnss();
            if (plan.compass_probe) event=compass_complete(frame%4==0);
        }
        if (plan.compass_probe) {
            if (event==CUE_SKIP || event==CUE_FINISH) {
                gpio_set_level(C42_REC_LED,0);
                if (leds && !update_led_bits(OUT0,LED_MASK,plan.ble_led?0:0x04)) ++pps_errors;
                atomic_store(&chasing,false);
                if (event==CUE_FINISH) compass_beep(true);
            } else if (event==CUE_START || event==CUE_CHASE) {
                if (event==CUE_START) {
                    atomic_store(&chasing,true);
                    chase_frame=0;
                    compass_beep(false);
                }
                uint8_t bit=cue_led(chase_frame++);
                if (bit!=1) gpio_set_level(C42_REC_LED,0);
                if (leds && !update_led_bits(OUT0,LED_MASK,bit>>1)) ++pps_errors;
                if (bit==1) gpio_set_level(C42_REC_LED,1);
            }
        }
        // A cached UI frame can lag the sensor task during beeps and I/O.
        if (data_now.hdg_from_geo && !geo_fresh(&data_now,xTaskGetTickCount()*portTICK_PERIOD_MS)) {
            data_now.hdg=NAN;
            data_now.hdg_from_geo=false;
        }
        if (plan.publish) plan.publish(&data_now);
        if (plan.link_status && frame%4==0) plan.link_status();
        // Skip only redraws. BLE and the calibration chase keep their cadence.
        bool refresh_panel=!plan.record_busy || frame%4==0 || !plan.record_busy();
        bool drawn=refresh_panel && draw_oled();
        if(frame%4==0){
            char power[48] = "";
            if (isfinite(data_now.vb) || isfinite(data_now.ma))
                snprintf(power, sizeof power, " V=%.3f mA=%.1f", data_now.vb, data_now.ma);
            printf("LIVE screen=%02x ok=%d frames=%u hdgM=%.1f heel=%.1f pitch=%.1f acc=%d errDeg=%.1f cogT=%.1f kn=%.1f accM=%.2f%s C=%.2f hPa=%.2f ppsReady=%d edges=%u flashes=%u ledErr=%u\n",
                panel_addr,drawn,frame,data_now.hdg,data_now.heel,data_now.pitch,
                data_now.accuracy,data_now.heading_error_deg,data_now.cog,data_now.sog,data_now.ehpe_m,
                power,data_now.temp,data_now.hpa,
                pps_ok,pps_edges,pps_blinks,pps_errors);
            if (plan.geo_assist)
                printf("HDG source=%s rv=%d rvErr=%.1f geo=%d geoErr=%.1f geoAge=%u rvRaw=%.1f geoRaw=%.1f streak=%u\n",
                    !isfinite(data_now.hdg)?"none":data_now.hdg_from_geo?"geo":"rv",
                    data_now.accuracy,data_now.heading_error_deg,data_now.geo_accuracy,
                    data_now.geo_error_deg,(unsigned)(xTaskGetTickCount()*portTICK_PERIOD_MS-data_now.geo_ms),
                    data_now.rv_projection,data_now.geo_projection,data_now.geo_streak);
            printf("BOOT rec=%d ticks=%u led_latches=%d\n", rec_ok, rec_transitions, leds);
            printf("BOOT BUZZ %s\nBOOT BNO086 %s\nBOOT GNSS %s\n", tone_result, imu_result, gps_result);
            printf("BOOT BMP581 %s\n", bmp_result);
            printf("C42 %s GNSS ok=%u bad=%u fix=%d sats=%u\n", plan.name, data_now.gnss_good,
                   data_now.gnss_bad, data_now.fix, data_now.satellites);
            plan.board->report();
            for (const c42_module_t *const *m=plan.extras; m && *m; ++m)
                (*m)->report();
            fflush(stdout);
        }
        frame++;
        // Other bring-up targets have no dedicated sensor owner.
        while (!plan.fast_sample && plan.compass_probe && xTaskGetTickCount()-refresh<pdMS_TO_TICKS(240)) {
            vTaskDelay(pdMS_TO_TICKS(8));
            if (!gpio_get_level(C42_BNO_INT_N)) monitor_bno();
            if (plan.telit_10hz) monitor_gnss();
        }
        if(xTaskGetTickCount()-refresh>=pdMS_TO_TICKS(250)) refresh=xTaskGetTickCount();
        xTaskDelayUntil(&refresh,pdMS_TO_TICKS(250));
    }
}
