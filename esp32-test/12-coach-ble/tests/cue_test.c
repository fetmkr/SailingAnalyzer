#include <assert.h>
#include <stdio.h>
#include "coach_heading.h"

static int starts, saves;
static bool start_ok=true, ack=true;
static bool enable(void) { ++starts; return start_ok; }
static bool save(void) { ++saves; return ack; }
static void check_manual(void)
{
    coach_heading_t h={0};
    uint8_t status[]={1,HC_IDLE,255,3,2,7}, cmd[]={1,0};
    assert(hc_accept(status,cmd));
    cmd[1]=255;
    assert(!hc_accept(status,cmd));
    cmd[1]=0;
    status[1]=HC_MOVE;
    assert(!hc_accept(status,cmd));
    for(unsigned t=0;t<10000;t+=250)
        assert(hc_tick(&h,t,false,t>4000,true,enable,save)==CUE_IDLE);
    assert(starts==0 && saves==0);
    for(int run=1;run<=2;run++) {
        ack=run==1;
        uint32_t start=UINT32_MAX-2250;
        assert(hc_tick(&h,start,true,true,true,enable,save)==CUE_START && h.run==run);
        for(unsigned i=1;i<=20;i++) {
            hc_motion(&h,0,1,0);
            assert(hc_tick(&h,start+i*250,true,true,true,enable,save)==CUE_CHASE);
        }
        assert(h.phase==HC_MOVE && saves==run-1);
        hc_motion(&h,0,0,1);
        for(unsigned i=21;i<=40;i++)
            assert(hc_tick(&h,start+i*250,false,i!=28,true,enable,save)==CUE_CHASE);
        assert(hc_tick(&h,start+10250,false,true,true,enable,save)==(ack?CUE_FINISH:CUE_SKIP));
        assert(h.phase==(ack?HC_SAVED:HC_UNCONFIRMED));
        assert(hc_tick(&h,start+10500,false,true,true,enable,save)==CUE_IDLE);
        assert(starts==run && saves==run);
    }
    assert(hc_tick(&h,0,true,false,false,enable,save)==CUE_START);
    assert(hc_tick(&h,HC_LIMIT_MS,false,true,true,enable,save)==CUE_SKIP && h.phase==HC_TIMEOUT);
    start_ok=false;
    assert(hc_tick(&h,1,true,true,true,enable,save)==CUE_IDLE && h.phase==HC_START_FAILED);
    assert(starts==4 && saves==2);
    puts("PASS coach manual only, motion, fresh hold, save once, no false success, timeout, rollover");
}

static void check_startup(void)
{
    // A late first report and tick rollover must not spoil a good coach boot.
    uint32_t start=UINT32_MAX-500;
    compass_startup_t s=cue_begin(true,start);
    for (unsigned i=0;i<15;i++)
        assert(cue_sample(&s,start+i*250,i>=3,i>=3)==CUE_CHECK);
    assert(cue_sample(&s,start+3750,true,true)==CUE_SKIP);
    assert(cue_sample(&s,start+4000,false,false)==CUE_IDLE);
    // Fresh early reports can still be inaccurate. Uneven app frame periods can
    // also mean too few samples at three seconds. Neither should trigger a prompt.
    s=cue_begin(true,0);
    for(unsigned t=0;t<4000;t+=250)
        assert(cue_sample(&s,t,t>=1000,true)==CUE_CHECK);
    assert(cue_sample(&s,4000,true,true)==CUE_SKIP);
    s=cue_begin(true,0);
    for(unsigned i=0;i<11;i++)
        assert(cue_sample(&s,i*310,true,true)==CUE_CHECK);
    assert(cue_sample(&s,3410,true,true)==CUE_SKIP);
    // A low, missing or stale stream cannot silently pass. After a prompt
    // only a new full window can trigger the single completion note.
    for (int mode=0;mode<4;mode++) {
        s=cue_begin(true,0);
        unsigned end=6000;
        for(unsigned t=0;t<=end;t+=250) {
            bool rv=mode!=0 && mode!=1 && !(mode==3 && (t==2000 || t==4250));
            bool field=mode!=0 && mode!=2;
            assert(cue_sample(&s,t,rv,field)==(t==end?CUE_START:CUE_CHECK));
        }
        for (unsigned i=1;i<=12;i++) assert(cue_sample(&s,end+i*250,true,true)==CUE_CHASE);
        assert(cue_sample(&s,end+3250,true,true)==CUE_FINISH);
        assert(cue_sample(&s,end+3500,true,true)==CUE_IDLE);
    }
    s=cue_begin(false,0);
    for (unsigned i=0;i<12;i++) assert(cue_sample(&s,i*250,true,true)==CUE_CHASE);
    assert(cue_sample(&s,3000,true,true)==CUE_FINISH);
    assert(cue_sample(&s,3250,true,true)==CUE_IDLE);
    puts("PASS coach silent startup, delayed data, rollover, weak or absent sensor, race immediate cues");
}

int main(void)
{
    check_startup();
    check_manual();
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
