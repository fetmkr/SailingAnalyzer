#pragma once
#include "plan.h"

extern const c42_module_t sd_log;
void record_sample(const display_data_t *data);
bool recording_led(void);
