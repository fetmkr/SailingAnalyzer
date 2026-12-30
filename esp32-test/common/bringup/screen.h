#pragma once
#include <stdbool.h>
#include <stdint.h>
typedef struct {
    float hdg, heel, pitch, cog, sog, vb, ma, temp, hpa, ehpe_m;
    float heading_error_deg;
    int accuracy; // 0x05 only, including while hdg uses a 0x09 report
    bool hdg_from_geo;
    uint32_t geo_ms;
    float geo_error_deg, rv_projection, geo_projection;
    uint8_t geo_streak;
    uint8_t geo_accuracy;
    bool fix;
    uint8_t satellites;
    float hdop;
    unsigned gnss_good, gnss_bad;
} display_data_t;
void render_screen(uint8_t fb[1024], const display_data_t *d);
