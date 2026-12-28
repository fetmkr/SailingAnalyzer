#include "selftest.h"
#include "wireless.h"
#include "gateway.h"
#include "recorder.h"

static void publish(const display_data_t *data)
{
    record_sample(data);
    wireless_publish(data);
}

static const c42_module_t *const probes[] = { &button_probe, &sd_log, NULL };
const c42_plan_t plan = {
    .name = "COACH-LOG",
    .quiet_start = true,
    .compass_probe = true,
    .board = &coach_can,
    .extras = probes,
    .rx_isr = coach_receive,
    .vector = coach_vector,
    .start_stream = wireless_start,
    .publish = publish,
    .rec_led = recording_led,
    .link_status = coach_report,
};
