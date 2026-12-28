#pragma once

#include <stdbool.h>
#include <stdint.h>

// Sampled every 500 ms by the LED task. Coalesce nearby flushes and always
// leave an off interval, even when several successful syncs arrive together.
typedef struct { unsigned seen; bool on; } record_light_t;

static inline bool record_light_step(record_light_t *led, bool writing, unsigned saved,
                                     uint32_t since_sync_ms)
{
    if (!writing || !saved || since_sync_ms >= 1000) {
        led->seen = saved;
        led->on = false;
    } else if (led->on) {
        led->on = false;
    } else if (led->seen != saved) {
        led->seen = saved;
        led->on = true;
    }
    return led->on;
}
