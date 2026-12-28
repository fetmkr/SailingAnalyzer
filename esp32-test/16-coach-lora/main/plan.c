#include "field_link.h"
#include "selftest.h"
#include "wireless.h"
#include "gateway.h"

static const c42_module_t *const probes[] = { &button_probe, NULL };
_Static_assert((int)FIELD_REPORT==(int)EXTRA_BYTES,"BLE report length");
static void start(const display_data_t *d)
{
    field_start(false);
    wireless_start_range(d,field_report);
}

static void publish(const display_data_t *d)
{
    field_publish(d);
    wireless_publish(d);
}

const c42_plan_t plan = {
    .name = "COACH-LORA",
    .quiet_start = true,
    .compass_probe = true,
    .manual_heading = &wireless_heading,
    .board = &coach_can,
    .extras = probes,
    .rx_isr = coach_receive,
    .vector = coach_vector,
    .start_stream = start,
    .lora_led = field_light,
    .publish = publish,
    .link_status = coach_report,
};
