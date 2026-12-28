#include <assert.h>
#include <stdio.h>
#include "compass_cue.h"
int main(void)
{
    compass_cue_t s={0};
    const uint8_t expected[]={1,2,4,8,1,2,4,8};
    for (unsigned i=0;i<8;i++) assert(cue_led(i)==expected[i]);
    for(unsigned i=0;i<28;i++) assert(!cue_update(&s,i*250,true,false));
    for(unsigned i=28;i<39;i++) assert(!cue_update(&s,i*250,false,true));
    uint32_t start=UINT32_MAX-750;
    for (unsigned i=0;i<12;i++) assert(!cue_update(&s,start+i*250,true,i%4!=1));
    assert(cue_update(&s,start+3000,true,true));
    assert(s.complete);
    for(unsigned i=0;i<50;i++) assert(!cue_update(&s,3000+i*250,i>3,i>6));
    s=(compass_cue_t){0};
    for(unsigned i=0;i<12;i++) assert(!cue_update(&s,i*250,true,true));
    assert(!cue_update(&s,5000,true,true) && !s.complete);
    puts("PASS D1-D4 order, 3s hold, low quality, stale/rollover, one completion");
}
