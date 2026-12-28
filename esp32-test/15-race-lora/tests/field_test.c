#include <assert.h>
#include <stdio.h>
#include "field_nav.h"
#include "rmc_position.h"

static unsigned u16(const uint8_t *b) { return b[0]+256u*b[1]; }
static void emit(const uint8_t *b)
{
    for(unsigned i=0;i<RANGE_BYTES;i++) printf("%02x",b[i]);
    putchar('\n');
}
int main(void)
{
    assert(fabs(rmc_degrees("3723.2475,N,",true)-37.38745833333)<1e-8);
    assert(fabs(rmc_degrees("12158.3416,W,",false)+121.97236)<1e-8);
    assert(isnan(rmc_degrees("123.2475,N,",true)));
    assert(isnan(rmc_degrees("12660.000,E,",false)));
    assert(isnan(rmc_degrees("9060.000,S,",true)));
    assert(isnan(rmc_degrees("3723.2475,",true)));
    assert(isnan(rmc_degrees("3744.00,E,",true)));
    uint8_t p[9], out[20];
    race_fix_t back;
    for(int i=0;i<10000;++i) {
        race_fix_t f={ (i*12547)%1048575-524287, (i*21207)%1048575-524287,
                       i%4095,i%3600,1+i%30,i%8 };
        assert(race_pack(p,&f));
        assert(race_unpack(p,sizeof p,&back) && !race_unpack(p,8,&back));
        assert(back.boat==f.boat && back.sequence==f.sequence && back.heading==f.heading &&
               back.speed==f.speed && back.east==f.east && back.north==f.north);
    }
    race_fix_t bad={CM_NA,0,RACE_NA,0,1,0};
    assert(!race_pack(p,&bad));
    race_origin_t ref={0};
    display_data_t d={.fix=true,.hdg=359.99f,.sog=4.51f,.accuracy=3};
    gnss_diag_t g={.lat_deg=37,.lon_deg=127,.rmc_age_ms=230,.utc_ms=86399000};
    bno_diag_t b={.rotation_age_ms=28};
    uint32_t now=UINT32_MAX-300;
    field_nav_t n=field_sample(&ref,now,&g,&b,&d);
    assert(n.point.valid && n.point.east==0 && n.point.north==0);
    race_fix_t f=field_frame(&n,now,-1,7);
    assert(f.heading==0 && f.speed==451 && f.sequence==7);
    assert(field_frame(&n,now,86399000,8).east==CM_NA);
    assert(field_frame(&n,now+1500,-1,8).east==CM_NA);
    assert(field_frame(&n,now+800,-1,8).heading==RACE_NA);
    assert(race_make(1,0,&ref,37.1,127,4,270).east==CM_NA);
    range_stats_t s={.ready=true};
    local_point_t own={-30000,40000,now,true};
    range_encode(out,&s,&own,now);
    assert(out[1]==9 && u16(out+5)==MISSING); emit(out);
    assert(race_pack(p,&f) && race_unpack(p,9,&back));
    assert(range_accept(&s,now,&back,-115,-4.25));
    range_stats_t timing=s;
    race_fix_t near=back;
    assert(range_accept(&timing,now+40,&near,-100,4)); // Same number and payload
    assert(timing.received==2 && timing.expected==2 && timing.uncertain==1);
    near.sequence=0;
    assert(range_accept(&timing,now+80,&near,-100,4)); // 40 ms, 7→0
    assert(timing.received==3 && timing.expected==3 && timing.longest==0);
    near.sequence=1;
    assert(range_accept(&timing,now+1800,&near,-100,4)); // 1720 ms, still consecutive
    assert(timing.received==4 && timing.expected==4 && timing.longest==0);
    near.sequence=3;
    assert(range_accept(&timing,now+1980,&near,-100,4));
    assert(timing.received==5 && timing.expected==6 && timing.longest==1);
    near.sequence=6;
    assert(range_accept(&timing,now+12000,&near,-100,4));
    assert(timing.received==6 && timing.expected==7 && timing.uncertain==2);
    range_encode(out,&s,&own,now+100);
    assert(u16(out+12)==500 && u16(out+18)==MISSING); emit(out);
    now+=1000;
    own.measured_ms=now;
    g.utc_ms=0; g.lon_deg+=200/ref.east_scale;
    n=field_sample(&ref,now,&g,&b,&d);
    f=field_frame(&n,now,86399000,8);
    assert(race_pack(p,&f) && race_unpack(p,9,&back));
    assert(range_accept(&s,now,&back,-104,-3));
    range_encode(out,&s,&own,now);
    assert(u16(out+18)==900 && u16(out+9)==2); emit(out);
    range_encode(out,&s,&own,now+3200);
    assert(u16(out+9)==2 && out[11]==0 && u16(out+12)==MISSING);
    now+=3000;
    d.fix=false; d.accuracy=0;
    n=field_sample(&ref,now,&g,&b,&d);
    f=field_frame(&n,now,-1,11);
    assert(f.east==CM_NA && f.speed==RACE_NA && f.heading==RACE_NA);
    assert(race_pack(p,&f) && race_unpack(p,9,&back));
    back.boat=2; assert(!range_accept(&s,now,&back,-118,-8));
    back.boat=1; assert(range_accept(&s,now,&back,-118,-8));
    range_encode(out,&s,&own,now);
    assert(out[11]==2 && u16(out+7)==3 && u16(out+9)==5); emit(out);
    back.sequence=4;
    assert(range_accept(&s,now+4000,&back,-118,-8));
    range_encode(out,&s,&own,now+4000);
    assert(out[11]==2 && u16(out+7)==4 && u16(out+9)==6); emit(out);
    range_encode(out,&s,&own,now+70000000);
    assert(u16(out+9)==6 && out[11]==2 && u16(out+5)==65534);
    s.expected=100000; s.received=90000;
    range_encode(out,&s,&own,now+70000000);
    assert((out[1]&16) && u16(out+9)==65535 && u16(out+7)==58982);
    fprintf(stderr,"PASS RMC, 10000 frames, UTC and tick wrap, range, loss and GNSS expiry\n");
}
