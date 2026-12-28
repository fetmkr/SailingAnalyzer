#include "selftest.h"
#if CONFIG_ESP_WIFI_ENABLED || CONFIG_BT_ENABLED
#error "Coach solder test must stay offline"
#endif

// GPIO1 -> R72 -> CAN RX. No battery divider or current amplifier on this board.
static const c42_module_t *const probes[] = { &button_probe, &sd_read, NULL };
const c42_plan_t plan = {
    .name = "COACH-USB",
    .board = &coach_can,
    .extras = probes,
};
