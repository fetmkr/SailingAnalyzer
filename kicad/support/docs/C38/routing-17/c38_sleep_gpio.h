#pragma once
// C38, normal GNSS links (R108/109 fitted), R121 fitted, R74 open.
// ESP-IDF v6.1, ESP32-S3. The caller owns digital pad hold across the whole system.
// Complete SD writes, send 4 black pixels, wait for RMT completion and >280 us LOW.
// Drain GNSS TX. Stop the RMT and UART drivers and prevent console writes on GPIO43.
// Never call while another peripheral or external UART is driving these pins.
#include "sdkconfig.h"
#include "driver/gpio.h"
#if !defined(CONFIG_IDF_TARGET_ESP32S3)
#error "For the ESP32-S3 C38 board only"
#endif

static inline esp_err_t c38_set_sleep_idle(void)
{
    // Preload output latches before pin mux changes or releasing a previous hold.
    esp_err_t err = gpio_set_level(GPIO_NUM_43, 1);
    if (err != ESP_OK) return err;
    err = gpio_set_level(GPIO_NUM_42, 0);
    if (err != ESP_OK) return err;
    gpio_config_t cfg = {};
    cfg.pin_bit_mask = (1ULL << GPIO_NUM_42) | (1ULL << GPIO_NUM_43);
    cfg.mode = GPIO_MODE_OUTPUT;
    cfg.pull_up_en = GPIO_PULLUP_DISABLE;
    cfg.pull_down_en = GPIO_PULLDOWN_DISABLE;
    cfg.intr_type = GPIO_INTR_DISABLE;
    return gpio_config(&cfg);
}

// Call immediately before deep sleep. On failure, do not sleep. Restore UART/RMT.
static inline esp_err_t c38_hold_for_sleep(void)
{
    esp_err_t err = c38_set_sleep_idle();
    if (err != ESP_OK) return err;
    err = gpio_hold_en(GPIO_NUM_43);
    if (err != ESP_OK) return err;
    err = gpio_hold_en(GPIO_NUM_42);
    if (err != ESP_OK) {
        gpio_hold_dis(GPIO_NUM_43);
        return err;
    }
    gpio_deep_sleep_hold_en();
    return ESP_OK;
}

// At wake or on cancelled sleep, before reattaching UART/RMT. For projects with
// other held outputs, coordinate the global release in the power manager.
static inline esp_err_t c38_release_after_sleep(void)
{
    esp_err_t err = c38_set_sleep_idle();
    if (err != ESP_OK) return err;
    gpio_deep_sleep_hold_dis();
    esp_err_t tx = gpio_hold_dis(GPIO_NUM_43);
    esp_err_t led = gpio_hold_dis(GPIO_NUM_42);
    return tx != ESP_OK ? tx : led;
}
