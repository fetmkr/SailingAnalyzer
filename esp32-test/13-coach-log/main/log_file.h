#pragma once
#include <stddef.h>
#include "screen.h"
#include "nav_diag.h"
#include "water.h"

typedef struct {
    uint32_t ms, seq, drops;
    display_data_t data;
    gnss_diag_t gps;
    bno_diag_t imu;
    float field[3];
    water_t water;
} field_sample_t;

enum { LOG_LINE_BYTES=512, LOG_PATH_BYTES=32 };
extern const char log_header[];
int log_format(char *line, size_t cap, const field_sample_t *s);
int log_create(const char *dir, char path[LOG_PATH_BYTES]);
bool log_append(int fd, const field_sample_t *s);
