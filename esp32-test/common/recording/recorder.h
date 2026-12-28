#pragma once
#include "plan.h"
#include "log_file.h"

typedef struct {
    const char *prefix;
    void (*water)(log_water_t *out);
} recording_config_t;

extern const recording_config_t recording_config;
extern const c42_module_t sd_log;
void record_sample(const display_data_t *data);
bool recording_led(void);
bool recording_pulse(void);
