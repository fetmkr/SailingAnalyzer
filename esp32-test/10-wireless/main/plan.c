#include "selftest.h"
#include "wireless.h"
#if !CONFIG_BT_NIMBLE_ENABLED || !CONFIG_ESP_WIFI_ENABLED
#error "The wireless test requires Wi-Fi and NimBLE"
#endif

const link_config_t link_config = { .role = "C42", .start_dashboard = wifi_dashboard_start };

static void vector(uint32_t ms, const uint8_t *report)
{
    radio_vector(&radio_input, ms, report);
}

const c42_plan_t plan = {
    .name = "RACE-WIRELESS",
    .quiet_start = true,
    .compass_probe = true,
    .board = &race_adc,
    .vector = vector,
    .start_stream = wireless_start,
    .publish = wireless_publish,
    .link_status = wireless_status,
};
