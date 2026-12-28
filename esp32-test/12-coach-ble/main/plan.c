#include "selftest.h"
#include "wireless.h"
#include "gateway.h"

static const c42_module_t *const probes[] = { &button_probe, NULL };
const c42_plan_t plan = {
    .name = "COACH-BLE",
    .quiet_start = true,
    .compass_probe = true,
    .check_heading_first = true,
    .board = &coach_can,
    .extras = probes,
    .rx_isr = coach_receive,
    .vector = coach_vector,
    .start_stream = wireless_start,
    .publish = wireless_publish,
    .link_status = coach_report,
};
