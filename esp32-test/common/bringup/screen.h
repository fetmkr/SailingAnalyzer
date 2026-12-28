#pragma once
#include <stdbool.h>
#include <stdint.h>
typedef struct {
    float hdg, heel, pitch, cog, sog, vb, ma, temp, hpa, ehpe_m;
    float heading_error_deg;
    int accuracy;
    bool fix;
    uint8_t satellites;
    float hdop;
    unsigned gnss_good, gnss_bad;
} display_data_t;
void render_screen(uint8_t fb[1024], const display_data_t *d);
