// Run with: cc -std=c11 -I../common/bringup tests/guide_test.c ../common/bringup/guide.c -lm -o /tmp/test_guide && /tmp/test_guide
#include "guide.h"
#include <assert.h>
#include <math.h>
#include <stdio.h>

static uint32_t now;
static guide_t g;
static const quat_t flat={0,0,0,1}, down={1,0,0,0};
static const quat_t right={0,-0.70710678f,0,0.70710678f};
static const quat_t upright={0.70710678f,0,0,0.70710678f};
static const quat_t roll={0,0.70710678f,-0.70710678f,0};
static const quat_t pitch={-0.70710678f,0,0,0.70710678f};
static const quat_t yaw={0,0.70710678f,0.70710678f,0};

static void hold(quat_t q, unsigned ms, unsigned accuracy)
{
    for(unsigned i=0;i<ms;i+=20) {
        now+=20;
        guide_field(&g,now,accuracy);
        guide_motion(&g,now,q);
        guide_tick(&g,now);
    }
}
static void poses(void)
{
    guide_begin(&g,now);
    hold(down,4000,0);assert(g.step==GUIDE_FLAT);
    hold(flat,2500,0);hold(down,500,0);hold(flat,1400,1);
    assert(g.step==GUIDE_FLAT);
    hold(flat,1700,1);assert(g.step==GUIDE_DOWN);
    hold(down,1400,1);assert(g.step==GUIDE_SIDE);
    hold(upright,1700,1);assert(g.step==GUIDE_SIDE);
    hold(right,1400,1);assert(g.step==GUIDE_UPRIGHT);
}
static void turns(unsigned quality)
{
    hold(upright,1400,1);assert(g.step==GUIDE_ROLL);
    hold(yaw,600,1);hold(pitch,600,1);assert(g.step==GUIDE_ROLL);
    hold(roll,400,1);assert(g.step==GUIDE_UNROLL);
    hold((quat_t){-upright.x,0,0,-upright.w},700,1);assert(g.step==GUIDE_PITCH);
    hold(yaw,500,1);assert(g.step==GUIDE_PITCH);
    hold(pitch,400,1);assert(g.step==GUIDE_UNPITCH);
    hold(upright,700,1);assert(g.step==GUIDE_YAW);
    hold(roll,400,1);assert(g.step==GUIDE_YAW);
    hold(yaw,400,quality);assert(g.step==GUIDE_UNYAW);
    hold(upright,700,quality);assert(g.step==GUIDE_CHECK);
}
int main(void)
{
    now=UINT32_MAX-5000;
    poses(); turns(2);hold(upright,1100,2);assert(g.step==GUIDE_SAVE);
    assert(guide_mag_ready(&g,now));assert(!guide_mag_ready(&g,now+200));
    poses();turns(0);hold(upright,3600,0);assert(g.step==GUIDE_REPEAT);
    hold(upright,1800,0);turns(1);hold(upright,3600,1);assert(g.step==GUIDE_REPEAT);
    hold(upright,1800,1);turns(1);hold(upright,3600,1);assert(g.step==GUIDE_WEAK);
    guide_begin(&g,now);guide_tick(&g,now+3000);assert(g.step==GUIDE_ERROR);
    guide_begin(&g,now);hold((quat_t){0},3000,3);assert(g.step==GUIDE_ERROR);
    guide_begin(&g,now);hold(down,180100,3);assert(g.step==GUIDE_WEAK);
    puts("PASS poses, wrong axis, quaternion sign, all turns, quality, retry, stale data, timeouts, clock rollover");
}
