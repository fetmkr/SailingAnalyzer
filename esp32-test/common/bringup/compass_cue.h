#pragma once
#include <stdbool.h>
#include <stdint.h>

// Sample once per 250 ms app frame. Require three seconds of strong rotation
// reports and tolerate brief fluctuations in the independent field quality.
enum { CUE_HOLD_MS=3000, CUE_CHECK_LIMIT_MS=2*CUE_HOLD_MS };

typedef struct {
    uint32_t since, previous;
    uint16_t good_field;
    uint8_t count;
    bool complete;
} compass_cue_t;

static inline bool cue_update(compass_cue_t *c, uint32_t now,
                              bool rotation_ok, bool field_ok)
{
    if (c->complete) return false;
    if (!rotation_ok || now-c->previous>550) *c=(compass_cue_t){0};
    if (!rotation_ok) return false;
    if (!c->count) c->since=now;
    c->previous=now;
    c->good_field=((c->good_field<<1)|field_ok)&0xfffu;
    if (c->count<12) c->count++;
    if (c->count<12 || now-c->since<CUE_HOLD_MS || !field_ok) return false;
    if (__builtin_popcount((unsigned)c->good_field)<9) return false;
    c->complete=true;
    return true;
}

// Keep the LED and buzzer quiet while collecting the first full quality window.
// The strict hold starts when the heading becomes good, not on the first raw
// report. Allow up to two windows for sensor startup and uneven frame intervals.
typedef enum { CUE_CHECK, CUE_SKIP, CUE_START, CUE_CHASE, CUE_FINISH, CUE_IDLE } cue_event_t;
typedef struct {
    compass_cue_t quality;
    uint32_t start_ms;
    bool checking;
} compass_startup_t;

static inline compass_startup_t cue_begin(bool check_first, uint32_t now)
{
    return (compass_startup_t){ .start_ms=now, .checking=check_first };
}

static inline cue_event_t cue_sample(compass_startup_t *s, uint32_t now,
                                     bool rotation_ok, bool field_ok)
{
    if (s->quality.complete) return CUE_IDLE;
    if (cue_update(&s->quality, now, rotation_ok, field_ok))
        return s->checking ? CUE_SKIP : CUE_FINISH;
    if (!s->checking) return CUE_CHASE;
    if (now-s->start_ms<CUE_CHECK_LIMIT_MS) return CUE_CHECK;
    s->checking=false;
    s->quality=(compass_cue_t){0};
    return CUE_START;
}

// Physical LED order, starting with REC, clockwise.
static inline uint8_t cue_led(uint32_t frame)
{
    return (uint8_t)(1u<<(frame%4));
}
