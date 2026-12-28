#include "selftest.h"
#if CONFIG_ESP_WIFI_ENABLED || CONFIG_BT_ENABLED
#error "Keep the standalone display test offline"
#endif

const c42_plan_t plan = {
    .name = "RACE-DISPLAY",
    .board = &race_adc,
    .guide = run_guide,
};
