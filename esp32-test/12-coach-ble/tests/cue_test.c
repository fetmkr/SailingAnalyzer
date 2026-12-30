#include <assert.h>
#include <stdio.h>
#include "sensor_alignment.h"
#include "calibration_profile.h"

static quat_t upright(float degrees)
{
    float half=degrees*0.00872664626f;
    float c=cosf(half)*0.70710678f,s=sinf(half)*0.70710678f;
    return (quat_t){c,-s,-s,c};
}

static int setting,call_count,fail_at;
static int exchange(int cmd)
{
    if (cmd!=ME_GET) setting=cmd;
    return ++call_count==fail_at?-1:setting;
}

static void check_profiles(void)
{
    uint8_t p[16]={0};
    me_payload(p,ME_GET);assert(!memcmp(p,(uint8_t[]){0,0,0,1,0,0},6));
    me_payload(p,ME_PRE);assert(!memcmp(p,(uint8_t[]){1,0,1,0,0,1},6));
    me_payload(p,ME_MAG);assert(!memcmp(p,(uint8_t[]){0,0,1,0,0,0},6));
    for (int i=0;i<32;i++) {
        for (int j=0;j<5;j++) p[6+j]=(i>>j)&1;
        assert(me_reply(p)==i);
        for (int mounted=0;mounted<=1;mounted++) for (int f=0;f<=5;f++) {
            me_session_t session={0};
            setting=i;fail_at=f;call_count=0;
            bool ok=me_start(&session,exchange,mounted);
            assert(ok==(f==0 || f>=4));
            if (ok) assert(setting==(mounted?ME_MAG:ME_PRE));
            assert(me_restore(&session,exchange)==(f!=5));
            assert(setting==i && session.pending==(f==5));
        }
    }
    p[10]=2;assert(me_reply(p)<0);
    p[10]=1;p[5]=1;assert(me_reply(p)<0);
    puts("PASS all ME combinations, mag alone, settings readback, lost ACK and restore failures");
}

static unsigned ms;
static void pose(coach_heading_t *h,quat_t q,unsigned duration,int quality,int mag)
{
    for (unsigned t=0;t<duration;t+=20) {
        ms+=20;
        if (quality>=0 && ms%200==0) {
            guide_sensor(&h->guide,ms,1,quality);
            guide_sensor(&h->guide,ms,2,quality);
        }
        guide_field(&h->guide,ms,mag);
        hc_motion(h,ms,q);
        hc_advance(h,ms,false,true);
    }
}
static void check_pre(void)
{
    coach_heading_t h={.mode=HC_PRE,.phase=HC_MOVE};
    guide_t *g=&h.guide;
    const quat_t flat={0,0,0,1}, down={1,0,0,0},side={0,-0.70710678f,0,0.70710678f};
    const quat_t turns[]={{0,0.70710678f,-0.70710678f,0},{-0.70710678f,0,0,0.70710678f},
                          {0,0.70710678f,0.70710678f,0}};
    guide_begin_pre(g,ms);
    pose(&h,flat,1400,0,3); pose(&h,down,1400,1,3);
    pose(&h,side,1400,1,3); pose(&h,upright(0),1900,1,3);
    assert(g->stage==PRE_ACCEL && g->step==GUIDE_UPRIGHT && !hc_ready(&h,ms,true));
    pose(&h,upright(0),100,2,3);
    assert(g->stage==PRE_GYRO && guide_grade(g,ms)==255);
    guide_sensor(g,ms,0x13,3); // merely hand-held
    pose(&h,flat,4000,3,3);
    assert(g->stage==PRE_GYRO && !g->progress);
    guide_sensor(g,ms,0x13,1);
    pose(&h,flat,2800,3,3);
    guide_sensor(g,ms,0x13,4);
    assert(!g->progress);
    guide_sensor(g,ms,0x13,1);
    pose(&h,flat,2600,3,3);
    pose(&h,down,400,3,3);
    pose(&h,flat,2500,3,3);
    pose(&h,flat,800,-1,3);
    assert(!g->progress && guide_grade(g,ms)==255);
    pose(&h,flat,2900,3,3);
    assert(g->stage==PRE_GYRO);
    pose(&h,flat,700,1,3);
    assert(g->stage==PRE_GYRO && !hc_ready(&h,ms,true));
    pose(&h,flat,300,2,3);
    assert(g->stage==PRE_MAG && g->step==GUIDE_UPRIGHT);
    pose(&h,upright(0),1400,3,3);
    assert(g->step==GUIDE_ROLL);
    for(int i=0;i<3;i++) {
        pose(&h,turns[i],500,3,1);
        pose(&h,upright(0),800,3,1);
        assert(!hc_ready(&h,ms,true));
    }
    pose(&h,upright(0),1200,3,1); assert(g->step==GUIDE_CHECK);
    pose(&h,upright(0),1100,3,2);
    assert(h.phase==HC_HOLD && hc_ready(&h,ms,true));
    pose(&h,upright(0),200,3,0);assert(!hc_ready(&h,ms,true));
    puts("PASS four poses, three separate stages, no moving, hand-held, stale or low-grade passes, no auto-save");
}

static void check_manual(void)
{
    uint8_t s[HC_BYTES]={HC_VERSION,HC_IDLE,255,3,2,7}, c[HC_CMD]={HC_VERSION,0,HC_PRE};
    assert(hc_accept(s,c));
    c[0]=2; assert(!hc_accept(s,c)); c[0]=HC_VERSION;
    c[1]=255; assert(!hc_accept(s,c));
    c[1]=0; c[2]=HC_MOUNTED; assert(hc_accept(s,c));
    s[9]=HC_RECORDING; assert(!hc_accept(s,c));
    s[9]=0; c[2]=HC_FINISH; assert(!hc_accept(s,c));
    s[1]=HC_MOVE; assert(!hc_accept(s,c));
    s[9]=HC_READY; assert(!hc_accept(s,c)); s[1]=HC_HOLD; assert(hc_accept(s,c));
    c[2]=HC_CANCEL; assert(hc_accept(s,c));
    c[2]=HC_ALIGN; s[9]=HC_ALIGNABLE; assert(!hc_accept(s,c));
    s[1]=HC_IDLE; hc_put(c+3,10);hc_put(c+5,3590); assert(hc_accept(s,c));
    assert(hc_difference(10,3590)==20&&hc_difference(3590,10)==-20);
    hc_put(c+3,3600); assert(!hc_accept(s,c));
    c[2]=HC_CLEAR; assert(!hc_accept(s,c));
    hc_put(c+3,0);hc_put(c+5,0);hc_put(s+12,HC_NO_ANGLE);assert(!hc_accept(s,c));
    hc_put(s+12,20); assert(hc_accept(s,c));
    s[9]=HC_REBOOT;assert(!hc_accept(s,c));

    for(int sign=-1;sign<=1;sign+=2) {
        coach_heading_t h={.mode=HC_MOUNTED,.phase=HC_MOVE};
        for(unsigned i=0;i<500;i++) hc_motion(&h,i*20,upright(i%2?10:-10));
        assert(!h.turn.full);
        for(unsigned i=0;i<=179;i++) hc_motion(&h,12000+i*20,upright(sign*(350+2*(int)i)));
        assert(!h.turn.full);
        hc_motion(&h,15600,upright(sign*711));
        hc_advance(&h,15600,false,true);
        assert(h.turn.full&&h.phase==HC_HOLD&&hc_ready(&h,15600,true));
        assert(!hc_ready(&h,15600,false)&&!hc_ready(&h,16200,true));
        uint8_t bias[16]={0};
        hc_put(bias+10,(uint16_t)-48);hc_put(bias+12,64);
        hc_bias(&h,15600,bias);
        assert(hc_bias_change(&h)==0 && hc_bias_magnitude(&h)==50);
        hc_put(bias+14,160);hc_bias(&h,15650,bias);assert(hc_bias_change(&h)==100);
        hc_advance(&h,15660,false,false);assert(h.phase==HC_CANCELLED);
    }
    coach_heading_t h={.mode=HC_PRE,.phase=HC_MOVE};
    guide_begin(&h.guide,0);
    assert(!hc_ready(&h,0,true));
    hc_advance(&h,200,true,true);assert(h.phase==HC_BUSY);
    h.phase=HC_MOVE;hc_advance(&h,600000,false,true);assert(h.phase==HC_TIMEOUT);
    for(int angle=-1800;angle<1800;angle++)assert(hc_angle(hc_mapping(angle))==angle);
    assert(hc_angle((hc_orientation_t){0})==0);
    assert(hc_angle((hc_orientation_t){.x=1,.w=HC_Q30})==HC_NO_ANGLE);
    hc_frs_t r={.reading=true,.result=-1};
    uint8_t packet[16]={0xf3,0x20};
    hc_frs_response(&r,packet,16);assert(r.count==0);
    hc_put(packet+12,HC_ORIENTATION);
    hc_orientation_t q=hc_mapping(-104);
    memcpy(packet+4,&q,8);hc_frs_response(&r,packet,16);
    assert(r.result==-1&&r.count==2);
    packet[1]=0x23;packet[2]=2;memcpy(packet+4,(uint8_t*)&q+8,8);
    hc_frs_response(&r,packet,16);
    assert(r.result==3&&hc_angle(r.record)==-104);
    r=(hc_frs_t){.reading=true,.result=-1};hc_frs_response(&r,packet,16);assert(r.result<0&&r.result!=-1);
    packet[1]=5;packet[2]=0;
    r=(hc_frs_t){.reading=true,.result=-1};hc_frs_response(&r,packet,16);
    assert(r.result==3&&r.empty&&hc_angle(r.record)==0);
    r=(hc_frs_t){.writing=true,.final_words=true,.result=-1};
    packet[0]=0xf5;packet[1]=0;hc_frs_response(&r,packet,4);assert(r.result==-1);
    packet[1]=8;
    hc_frs_response(&r,packet,4);assert(r.result==-1);
    packet[1]=3;hc_frs_response(&r,packet,4);assert(r.result==3);
    puts("PASS calibration v3, stale/recording gates, signed turns, bias, sensor-only orientation and readback");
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
    check_profiles();
    check_pre();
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
