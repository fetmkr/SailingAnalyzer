#pragma once
#include "water.h"

void coach_receive(uint32_t tick, uint32_t id, const uint8_t bytes[8]);
uint32_t coach_snapshot(water_t *s);
void coach_report(void);
void coach_vector(uint32_t ms, const uint8_t *report);
