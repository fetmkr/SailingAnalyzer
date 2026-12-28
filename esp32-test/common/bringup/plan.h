#pragma once
#include "screen.h"
#include "coach_heading.h"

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
    bool compass_probe; // headless heading reports and LED cues
    const coach_heading_link_t *manual_heading; // opt-in for the field transmitter and receiver
    bool check_heading_first; // silent startup check before requesting calibration
    void (*rx_isr)(uint32_t tick, uint32_t id, const uint8_t payload[8]);
    const c42_module_t *board;
    const c42_module_t *const *extras; // optional, NULL-terminated
    void (*guide)(void);
    void (*vector)(uint32_t ms, const uint8_t *report);
    void (*start_stream)(const display_data_t *data);
    void (*publish)(const display_data_t *data);
    void (*link_status)(void);
    bool (*rec_led)(void); // optional D1 owner after the calibration chase
    bool (*lora_led)(void); // D3 pulses after a successful packet
} c42_plan_t;

extern const c42_module_t race_adc, coach_can, button_probe, sd_read;
extern const c42_plan_t plan;
