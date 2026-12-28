#pragma once
#include <stdbool.h>
#include <stdint.h>

// Sensor owner only. Ages start when the UART parser / SH-2 reader received
// each report, not at the physical measurement instant. UINT32_MAX = unseen.
typedef struct {
    unsigned rx_bytes,rmc_utc,rmc_step100,rmc_fix;
    unsigned gps_l1,gps_l5,gps_gsv,gps_sig;
    uint32_t rmc_seq, rmc_age_ms, gga_age_ms;
    int utc_ms; // RMC milliseconds since UTC midnight or -1
    double lat_deg, lon_deg; // NAN unless the latest validated RMC has a fix
    uint32_t utc_midnight; // Unix seconds, 0 if no valid RMC date
} gnss_diag_t;
typedef struct {
    unsigned rotations,fields;
    uint32_t rotation_age_ms, field_age_ms;
    unsigned bus_errors, header_errors, mismatches, no_edge, max_read_delay;
    int field_quality;
    bool cal_ack, cal_done;
} bno_diag_t;
extern uint8_t gnss_rate;
extern char gnss_bands[92]; // immutable after boot
gnss_diag_t gnss_diag(uint32_t now);
bno_diag_t bno_diag(uint32_t now);
