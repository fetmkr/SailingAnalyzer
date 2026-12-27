// CEVA 1000-4044 v1.6 §2.2. All timestamps are unsigned milliseconds.
// Use Game RV exclusively for gestures so a compass correction cannot fake a turn.
#include "guide.h"
#include <math.h>

static float dot(quat_t a, quat_t b)
{
    return a.x*b.x+a.y*b.y+a.z*b.z+a.w*b.w;
}

static void enter(guide_t *g, guide_step_t step, uint32_t now)
{
    g->step=step;
    g->since=now;
    g->holding=false;
    g->progress=0;
}

void guide_begin(guide_t *g, uint32_t now)
{
    *g=(guide_t){.mag=-1};
    enter(g, GUIDE_FLAT, now);
}

void guide_field(guide_t *g, uint32_t now, unsigned status)
{
    if (!g->good || now-g->last_mag>180) g->good_since=now;
    g->good=(status==2 || status==3);
    g->last_mag=now;
    g->mag=(int)status;
    ++g->mag_samples;
}

bool guide_mag_ready(const guide_t *g, uint32_t now)
{
    return g->good && now-g->last_mag<=180 && now-g->good_since>=800;
}

// Vector part of inverse(start) * current. At a half-turn the component
// along the requested board axis approaches +/-1, even across a q -> -q flip.
static float turn_axis(guide_step_t step, quat_t a, quat_t b)
{
    switch (step) {
    case GUIDE_ROLL:  return a.w*b.z-a.z*b.w-a.x*b.y+a.y*b.x;
    case GUIDE_PITCH: return a.w*b.x-a.x*b.w-a.y*b.z+a.z*b.y;
    case GUIDE_YAW:   return a.w*b.y-a.y*b.w-a.z*b.x+a.x*b.z;
    default: return 0;
    }
}

void guide_motion(guide_t *g, uint32_t now, quat_t q)
{
    float norm=dot(q,q);
    if (!(norm>0.85f && norm<1.15f)) return;
    float k=1.0f/sqrtf(norm);
    q=(quat_t){q.x*k,q.y*k,q.z*k,q.w*k};
    if (now-g->last_motion>180) g->holding=false;
    g->last_motion=now;
    ++g->samples;
    if (g->step>=GUIDE_CHECK || now-g->since<250) return;

    // Local up, with the PCB viewed from the parts side and USB at the bottom.
    float ux=2*(q.x*q.z-q.w*q.y), uy=2*(q.y*q.z+q.w*q.x);
    float uz=1-2*(q.x*q.x+q.y*q.y);
    bool ok=false;
    unsigned need=1000;
    switch (g->step) {
    case GUIDE_FLAT:    ok=uz>0.94f; need=3000; break;
    case GUIDE_DOWN:    ok=uz< -0.91f; break;
    case GUIDE_SIDE:    ok=ux>0.90f; break; // USB on right edge
    case GUIDE_UPRIGHT: ok=uy>0.93f; break;
    case GUIDE_ROLL: case GUIDE_PITCH: case GUIDE_YAW:
        ok=fabsf(turn_axis(g->step,g->start,q))>0.945f;
        need=80;
        break;
    case GUIDE_UNROLL: case GUIDE_UNPITCH: case GUIDE_UNYAW:
        ok=fabsf(dot(g->start,q))>0.955f && uy>0.90f;
        need=350;
        break;
    default: return;
    }
    if (!ok) {g->holding=false;g->progress=0;return;}
    // Restart on movement during a held pose. Allow a little hand tremor.
    float stable=(g->step==GUIDE_FLAT)?0.9995f:0.9945f;
    if (!g->holding || (g->step<=GUIDE_UPRIGHT && fabsf(dot(q,g->rest))<stable)) {
        g->holding=true;
        g->hold_since=now;
        g->rest=q;
    }
    unsigned elapsed=now-g->hold_since;
    g->progress=elapsed*100/need;
    if (elapsed<need) return;
    if (g->step==GUIDE_UPRIGHT || g->step==GUIDE_UNROLL || g->step==GUIDE_UNPITCH)
        g->start=q;
    enter(g,(guide_step_t)(g->step+1),now);
}

void guide_tick(guide_t *g, uint32_t now)
{
    if (g->step>=GUIDE_SAVE) return;
    if ((g->samples ? now-g->last_motion : now-g->since)>2500 ||
        (g->mag_samples ? now-g->last_mag : now-g->since)>2500) {
        enter(g,GUIDE_ERROR,now);
    } else if (g->step==GUIDE_CHECK) {
        if (now-g->since>=1000 && guide_mag_ready(g,now)) enter(g,GUIDE_SAVE,now);
        else if (now-g->since>=3500)
            enter(g,++g->rounds<3 ? GUIDE_REPEAT : GUIDE_WEAK,now);
    } else if (g->step==GUIDE_REPEAT && now-g->since>=1800) {
        enter(g,GUIDE_UPRIGHT,now);
    } else if (now-g->since>180000) {
        enter(g,GUIDE_WEAK,now);
    }
}
