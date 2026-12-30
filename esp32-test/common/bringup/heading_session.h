#pragma once
#include "coach_heading.h"
#include "guide.h"
#include <math.h>
#include <string.h>

// The turn is an operator workflow, NOT an SH-2 planar magnetometer mode.
// SH-2 Game RV has no magnetic reference. A magnetic jump cannot count as a turn.
typedef struct {
    uint32_t last;
    float angle, net;
    bool tracking, full;
} hc_turn_t;

static inline float hc_wrap(float x)
{
    x=fmodf(x,360.0f);
    return x<0 ? x+360.0f : x;
}
static inline float hc_delta(float x) { return hc_wrap(x+180.0f)-180.0f; }
static inline uint16_t hc_tenths(float x) { return (uint16_t)lroundf(hc_wrap(x)*10)%3600; }
static inline int16_t hc_difference(int reference,int raw)
{
    return (int16_t)((reference-raw+5400)%3600-1800);
}
static inline void hc_turn(hc_turn_t *t,uint32_t now,quat_t q)
{
    // C42 upright, bow along -Z, same projection as the magnetic RV.
    float x=q.x,y=q.y,z=q.z,w=q.w, norm=x*x+y*y+z*z+w*w;
    float e=-2*(x*z+w*y),n=2*(w*x-y*z);
    if (!(norm>0.85f && norm<1.15f && hypotf(e,n)>0.1f*norm)) {
        t->tracking=false;
        return;
    }
    float h=atan2f(e,n)*57.2957795f;
    if (!t->full) {
        float d=hc_delta(h-t->angle);
        // No credit for gaps, discontinuities or rocking back and forth.
        if (!t->tracking || now-t->last>500 || fabsf(d)>45) t->net=0;
        else t->net+=d;
        if (fabsf(t->net)>=360.0f) t->full=true;
    }
    t->angle=h; t->last=now; t->tracking=true;
}

typedef struct {
    hc_phase_t phase;
    uint8_t mode, run;
    uint32_t start, bias_ms;
    guide_t guide;
    hc_turn_t turn;
    int16_t bias0[3], bias[3]; // SH-2 6.5.17, hard iron estimate in Q4 uT
    bool have_bias;
} coach_heading_t;

static inline void hc_motion(coach_heading_t *h,uint32_t now,quat_t q)
{
    if (!hc_active(h->phase)) return;
    if (h->mode==HC_PRE) guide_motion(&h->guide,now,q);
    if (h->mode==HC_MOUNTED) hc_turn(&h->turn,now,q);
}
static inline void hc_bias(coach_heading_t *h,uint32_t now,const uint8_t *p)
{
    if (!hc_active(h->phase) || h->mode!=HC_MOUNTED) return;
    for (int i=0;i<3;++i) h->bias[i]=(int16_t)hc_read(p+10+2*i);
    if (!h->have_bias) memcpy(h->bias0,h->bias,sizeof h->bias);
    h->have_bias=true;
    h->bias_ms=now;
}
// Magnitude of SH-2's offset estimate. This is not a saturation or pass/fail limit.
static inline uint16_t hc_bias_magnitude(const coach_heading_t *h)
{
    if (!h->have_bias) return UINT16_MAX;
    float s=0;
    for (int i=0;i<3;++i) {
        float axis=h->bias[i]/16.0f;
        s+=axis*axis;
    }
    return (uint16_t)fminf(65534,roundf(sqrtf(s)*10));
}
static inline uint16_t hc_bias_change(const coach_heading_t *h)
{
    if (!h->have_bias) return UINT16_MAX;
    float s=0;
    for(int i=0;i<3;i++) {
        float delta=(h->bias[i]-h->bias0[i])/16.0f;
        s+=delta*delta;
    }
    return (uint16_t)fminf(65534,roundf(sqrtf(s)*10));
}
// Freshness is a transport guard. The field grade (not the RV grade)
// comes from CEVA 1000-4044 v1.6 2.2 steps 5b/c, 6.
static inline bool hc_ready(const coach_heading_t *h,uint32_t now,bool field_good)
{
    if (!hc_active(h->phase) || !field_good) return false;
    if (h->mode==HC_PRE)
        return h->guide.stage==PRE_MAG && h->guide.step==GUIDE_SAVE && now-h->guide.last_motion<=500 &&
               guide_mag_ready(&h->guide,now);
    return h->mode==HC_MOUNTED && h->turn.full && h->turn.tracking && now-h->turn.last<=500;
}
static inline void hc_advance(coach_heading_t *h,uint32_t now,bool busy,bool connected)
{
    if (!hc_active(h->phase)) return;
    if (!connected) h->phase=HC_CANCELLED;
    else if (busy) h->phase=HC_BUSY;
    else if (now-h->start>=600000u) h->phase=HC_TIMEOUT;
    else if (h->mode==HC_PRE) {
        guide_tick(&h->guide,now);
        if (h->guide.step==GUIDE_WEAK || h->guide.step==GUIDE_ERROR ||
            (h->guide.step==GUIDE_SAVE && now-h->guide.last_motion>2500)) h->phase=HC_SIGNAL;
        else h->phase=h->guide.step==GUIDE_SAVE ? HC_HOLD : HC_MOVE;
    } else if (now-(h->turn.tracking?h->turn.last:h->start)>2500) h->phase=HC_SIGNAL;
    else h->phase=h->turn.full ? HC_HOLD : HC_MOVE;
}
