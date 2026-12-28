#pragma once
#include "compass_cue.h"

// Field boards. The phone requests the next run once. Reports are snapshots,
// including the last outcome until a new request or a cold start.
typedef enum {
    HC_IDLE, HC_MOVE, HC_HOLD, HC_SAVED, HC_START_FAILED, HC_UNCONFIRMED, HC_TIMEOUT
} hc_phase_t;
enum { HC_VERSION=1, HC_BYTES=6, HC_LIMIT_MS=120000, HC_UNKNOWN=255 };
typedef struct {
    compass_cue_t quality;
    uint32_t start;
    uint8_t run;
    hc_phase_t phase;
    bool have_reference;
    float up[3];
} coach_heading_t;

static inline bool hc_active(uint8_t phase)
{
    return phase==HC_MOVE || phase==HC_HOLD;
}

static inline bool hc_accept(const uint8_t status[HC_BYTES], const uint8_t cmd[2])
{
    return status[0]==HC_VERSION && cmd[0]==HC_VERSION &&
           cmd[1]==(uint8_t)(status[2]+1) && !hc_active(status[1]);
}

// Use the gravity direction, independent of changes to the north estimate.
// Require a real tilt of at least 60 degrees after the start command.
static inline void hc_motion(coach_heading_t *h, float x, float y, float z)
{
    if (h->phase!=HC_MOVE) return;
    if (!h->have_reference) {
        h->up[0]=x; h->up[1]=y; h->up[2]=z;
        h->have_reference=true;
    } else if (x*h->up[0]+y*h->up[1]+z*h->up[2]<=0.5f) {
        h->phase=HC_HOLD;
    }
}

static inline cue_event_t hc_tick(coach_heading_t *h, uint32_t now, bool request,
                                  bool rotation_ok, bool field_ok,
                                  bool (*enable)(void), bool (*save)(void))
{
    if (!hc_active(h->phase)) {
        if (!request) return CUE_IDLE;
        uint8_t next=(uint8_t)(h->run+1);
        *h=(coach_heading_t){.start=now,.run=next};
        if (!enable()) { h->phase=HC_START_FAILED; return CUE_IDLE; }
        h->phase=HC_MOVE;
        return CUE_START;
    }
    if (now-h->start>=HC_LIMIT_MS) { h->phase=HC_TIMEOUT; return CUE_SKIP; }
    if (h->phase==HC_HOLD && cue_update(&h->quality,now,rotation_ok,field_ok)) {
        h->phase=save()?HC_SAVED:HC_UNCONFIRMED;
        return h->phase==HC_SAVED?CUE_FINISH:CUE_SKIP;
    }
    return CUE_CHASE;
}

typedef struct {
    bool (*take)(void);
    void (*publish)(const uint8_t status[HC_BYTES]);
} coach_heading_link_t;
