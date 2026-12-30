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
    bool telit_10hz; // opt in independently of the SD sampling task
    bool compass_probe; // headless heading reports and LED cues
    const coach_heading_link_t *manual_heading; // opt-in for the field transmitter and receiver
    bool geo_assist; // 0x09 as a guarded magnetic heading when 0x05 is low
    bool check_heading_first; // silent startup check before requesting calibration
    bool can_ack; // Participate in CAN acknowledgement only on an explicitly enabled board.
    // Optional length-aware decoder. Accept short NMEA data frames, but never route
    // them into existing decoders which require eight bytes.
    void (*can_tap)(uint32_t tick, uint32_t id, const uint8_t *payload, uint8_t length);
    void (*rx_isr)(uint32_t tick, uint32_t id, const uint8_t payload[8]);
    const c42_module_t *board;
    const c42_module_t *const *extras; // optional, NULL-terminated
    void (*guide)(void);
    void (*vector)(uint32_t ms, const uint8_t *report);
    void (*fast_sample)(void); // Optional dedicated acquisition task, also serviced during SH-2 commands
    void (*start_stream)(const display_data_t *data);
    void (*publish)(const display_data_t *data);
    void (*link_status)(void);
    bool (*record_busy)(void); // reduce screen traffic during capture
    bool (*rec_led)(void); // optional D1 owner after the calibration chase
    bool (*ble_led)(void); // optional D4 connection state
    bool (*lora_led)(void); // D3 pulses after a successful packet
} c42_plan_t;

extern const c42_module_t race_adc, coach_can, button_probe, sd_read;
extern const c42_plan_t plan;
