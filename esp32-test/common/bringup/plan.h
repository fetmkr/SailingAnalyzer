#pragma once
#include "screen.h"

// Each image links one board role plus optional independent probes. Drivers
// never ask which boat they are on. A missing module has no callbacks or IO.
typedef struct {
    void (*start)(void);
    void (*sample)(void);
    void (*report)(void);
} c42_module_t;

typedef struct {
    const char *name;
    bool quiet_start;
    bool compass_probe; // headless, live calibration status only, never saves DCD
    void (*rx_isr)(uint32_t tick, uint32_t id, const uint8_t payload[8]);
    const c42_module_t *board;
    const c42_module_t *const *extras; // optional, NULL-terminated
    void (*guide)(void);
    void (*vector)(uint32_t ms, const uint8_t *report);
    void (*start_stream)(const display_data_t *data);
    void (*publish)(const display_data_t *data);
    void (*link_status)(void);
    bool (*rec_led)(void); // optional D1 owner after the calibration chase
} c42_plan_t;

extern const c42_module_t race_adc, coach_can, button_probe, sd_read;
extern const c42_plan_t plan;
