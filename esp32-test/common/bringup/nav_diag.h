#pragma once
#include <stdbool.h>
#include <stdint.h>

// app_main only. Ages start when the UART parser / SH-2 reader received
// each report, not at the physical measurement instant. UINT32_MAX = unseen.
typedef struct {
    uint32_t rmc_seq, rmc_age_ms, gga_age_ms;
    int utc_ms; // RMC milliseconds since UTC midnight or -1
    double lat_deg, lon_deg; // NAN unless the latest validated RMC has a fix
} gnss_diag_t;
typedef struct {
    uint32_t rotation_age_ms, field_age_ms;
    unsigned bus_errors, header_errors, mismatches;
    int field_quality;
    bool cal_ack, cal_done;
} bno_diag_t;
gnss_diag_t gnss_diag(uint32_t now);
bno_diag_t bno_diag(uint32_t now);
