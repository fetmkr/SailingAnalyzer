#include "selftest.h"
#include "wireless.h"
#include "recorder.h"
#if !CONFIG_BT_NIMBLE_ENABLED || !CONFIG_ESP_WIFI_ENABLED
#error "The wireless test requires Wi-Fi and NimBLE"
#endif

const link_config_t link_config = { .role = "C42", .start_dashboard = wifi_dashboard_start };

static void vector(uint32_t ms, const uint8_t *report)
{
    radio_vector(&radio_input, ms, report);
}

const recording_config_t recording_config={ .prefix="RC" };
static const c42_module_t *const probes[]={ &button_probe, &sd_log, NULL };

static void publish(const display_data_t *data)
{
    record_sample(data);
    wireless_publish(data);
}

const c42_plan_t plan = {
    .name = "RACE-LOG",
    .quiet_start = true,
    .compass_probe = true,
    .board = &race_adc,
    .extras = probes,
    .rec_led = recording_led,
    .vector = vector,
    .start_stream = wireless_start,
    .publish = publish,
    .link_status = wireless_status,
};
