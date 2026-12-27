#pragma once
#include <stdbool.h>
#include <stdint.h>
typedef struct {
    float hdg, heel, pitch, cog, sog, vb, ma, temp, hpa, ehpe_m;
    float heading_error_deg;
    int accuracy;
} display_data_t;
void render_screen(uint8_t fb[1024], const display_data_t *d);
