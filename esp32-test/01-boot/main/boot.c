#include "esp_err.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "c42_pins.h"

#if !CONFIG_ESP_CONSOLE_NONE || !CONFIG_ESP_CONSOLE_SECONDARY_NONE || \
    CONFIG_BOOTLOADER_LOG_LEVEL || CONFIG_LOG_DEFAULT_LEVEL || \
    CONFIG_ESP_WIFI_ENABLED || CONFIG_BT_ENABLED
#error "01-boot requires the silent, radio-free test configuration"
#endif

// D1 is connected directly to the ESP32-S3. Leave the expander and all buses alone.
void app_main(void)
{
    const gpio_config_t led = {
        .pin_bit_mask = 1ULL << C42_REC_LED,
        .mode = GPIO_MODE_OUTPUT,
        .intr_type = GPIO_INTR_DISABLE,
    };
    ESP_ERROR_CHECK(gpio_config(&led));
    TickType_t next = xTaskGetTickCount();
    for (;;) {
        ESP_ERROR_CHECK(gpio_set_level(C42_REC_LED, 1));
        xTaskDelayUntil(&next, pdMS_TO_TICKS(500));
        ESP_ERROR_CHECK(gpio_set_level(C42_REC_LED, 0));
        xTaskDelayUntil(&next, pdMS_TO_TICKS(500));
    }
}
