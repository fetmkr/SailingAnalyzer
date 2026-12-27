#pragma once
#include <stdbool.h>
#include <stdint.h>

typedef enum {
    GUIDE_FLAT, GUIDE_DOWN, GUIDE_SIDE, GUIDE_UPRIGHT,
    GUIDE_ROLL, GUIDE_UNROLL, GUIDE_PITCH, GUIDE_UNPITCH, GUIDE_YAW, GUIDE_UNYAW,
    GUIDE_CHECK, GUIDE_REPEAT, GUIDE_SAVE, GUIDE_DONE, GUIDE_WEAK,
    GUIDE_ERROR, GUIDE_UNSAVED, GUIDE_WAIT, GUIDE_COUNT
} guide_step_t;

typedef struct { float x,y,z,w; } quat_t;
typedef struct {
    guide_step_t step;
    uint32_t since, last_motion, last_mag, good_since, hold_since;
    unsigned samples, mag_samples, rounds, progress;
    int mag;
    bool holding, good;
    quat_t start, rest;
} guide_t;

void guide_begin(guide_t *g, uint32_t now);
void guide_motion(guide_t *g, uint32_t now, quat_t q);
void guide_field(guide_t *g, uint32_t now, unsigned status);
void guide_tick(guide_t *g, uint32_t now);
bool guide_mag_ready(const guide_t *g, uint32_t now);
void render_guide(uint8_t fb[1024], const guide_t *g, uint32_t now);
