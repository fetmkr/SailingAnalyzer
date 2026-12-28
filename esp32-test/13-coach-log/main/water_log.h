#pragma once
#include "water.h"
#include "log_file.h"
#include <math.h>

static inline log_water_t water_for_log(const water_t *s, uint32_t ms)
{
    uint8_t flags=water_flags(s,ms);
    return (log_water_t) {
        .stw_kn=flags & WATER_STW ? s->speed.value*36.0f/1852.0f : NAN,
        .depth_m=flags & WATER_DEPTH ? s->depth.value/100.0f : NAN,
        .offset_m=flags & WATER_OFFSET ? s->offset_mm/1000.0f : NAN,
        .sea_c=flags & WATER_TEMP ? s->temperature.value/100.0f-273.15f : NAN,
    };
}
