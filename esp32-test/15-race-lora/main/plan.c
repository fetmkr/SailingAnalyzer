#include "field_link.h"
#include "selftest.h"
#include "wireless.h"
#include "race_rec.h"
#include "race_download.h"
#if !CONFIG_BT_NIMBLE_ENABLED || !CONFIG_ESP_WIFI_ENABLED
#error "The wireless test requires Wi-Fi and NimBLE"
#endif

const link_config_t link_config = {
    .role="C42", .start_dashboard=race_dashboard, .sd=&race_control,
    .desktop_command=race_desktop_command
};

static const c42_module_t *const probes[]={ &button_probe, &race_log, NULL };

static void publish(const display_data_t *data)
{
    race_exchange_frame(data);
    wireless_publish(data);
}

static void start(const display_data_t *d)
{
    field_start(true);
    wireless_start(d);
}

const c42_plan_t plan = {
    .name = "RACE-LORA",
    .quiet_start = true,
    .telit_10hz = true,
    .compass_probe = true,
    .geo_assist = true,
    .manual_heading = &wireless_heading,
    .board = &race_adc,
    .extras = probes,
    .record_busy = race_busy,
    .rec_led = race_blink,
    .vector = race_vector,
    .fast_sample = race_poll,
    .start_stream = start,
    .lora_led = field_light,
    .ble_led = wireless_connected,
    .publish = publish,
    .link_status = wireless_status,
};
