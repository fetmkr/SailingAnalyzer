#pragma once
#include <stddef.h>
#include "screen.h"
#include "nav_diag.h"
typedef struct {
    float stw_kn, depth_m, offset_m, sea_c;
} log_water_t;

typedef struct {
    uint32_t ms, seq, drops;
    display_data_t data;
    gnss_diag_t gps;
    bno_diag_t imu;
    float field[3];
    log_water_t water;
    unsigned buttons, b1, b2;
} field_sample_t;

enum { LOG_LINE_BYTES=512, LOG_PATH_BYTES=32 };
extern const char log_header[];
int log_format(char *line, size_t cap, const field_sample_t *s);
int log_create(const char *dir, const char *prefix, char path[LOG_PATH_BYTES]);
bool log_append(int fd, const field_sample_t *s);
