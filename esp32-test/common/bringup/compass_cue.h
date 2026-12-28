#pragma once
#include <stdbool.h>
#include <stdint.h>

// Sample once per 250 ms app frame. Require three seconds of strong rotation
// reports and tolerate brief fluctuations in the independent field quality.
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
    if (c->count<12 || now-c->since<3000 || !field_ok) return false;
    if (__builtin_popcount((unsigned)c->good_field)<9) return false;
    c->complete=true;
    return true;
}

// Physical LED order, starting with REC, clockwise.
static inline uint8_t cue_led(uint32_t frame)
{
    return (uint8_t)(1u<<(frame%4));
}
