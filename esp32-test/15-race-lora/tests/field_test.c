#include <assert.h>
#include <stdio.h>
#include "field_nav.h"
#include "field_link.h"
#include "record_light.h"
#include "rmc_position.h"
#include "telit_status.h"

static void check_query(const char *s)
{
    unsigned crc=0;
    assert(*s=='$');
    while(*++s && *s!='*') crc^=(unsigned char)*s;
    char expected[8];
    snprintf(expected,sizeof expected,"*%02X\r\n",crc);
    assert(!strcmp(s,expected));
}
static void check_telit(void)
{
    check_query(TELIT_BANDS_GET);
    check_query(TELIT_VERSION_GET);
    check_query(TELIT_RATE_GET);
    check_query(TELIT_RATE_10);
    telit_status_t cold={0};
    assert(!strcmp(telit_probe(&cold,4,true),TELIT_VERSION_GET));
    telit_status_line(&cold,"$PTWSVER,TELIT,V50-1.6.0-N115-0104",0);
    telit_status_line(&cold,"$PTWSMODE,CONST,GPS,GPSL5",1);
    telit_status_line(&cold,"$PTWSMODE,NAVRATE,1",2);
    for(unsigned i=0;i<11;i++) assert(!telit_probe(&cold,i,false));
    assert(cold.hz==1 && cold.bands[0]);
    assert(!strcmp(telit_probe(&cold,4,true),TELIT_RATE_10));
    telit_status_line(&cold,"$PTWSMODE,OK",3);
    assert(!cold.hz && !cold.bands[0]);
    assert(!strcmp(telit_probe(&cold,5,true),TELIT_RATE_GET));
    assert(!strcmp(telit_probe(&cold,6,true),TELIT_BANDS_GET));
    telit_status_line(&cold,"$PTWSMODE,CONST,GPS,GPSL5",4);
    telit_status_line(&cold,"$PTWSMODE,NAVRATE,10",5);
    assert(!telit_probe(&cold,7,true) && !telit_probe(&cold,4,true));
    telit_status_line(&cold,"$PTWSMODE,NAVRATE,1",6);
    assert(!strcmp(telit_probe(&cold,7,true),TELIT_RATE_10));
    telit_status_line(&cold,"$PTWSNOSUPPORT",7);
    assert(cold.rejected==1 && !cold.hz);
    assert(!strcmp(telit_probe(&cold,8,true),TELIT_RATE_GET));
    assert(!strcmp(telit_probe(&cold,9,true),TELIT_BANDS_GET));
    telit_status_line(&cold,"$PTWSMODE,NAVRATE,1",8);
    telit_status_line(&cold,"$PTWSMODE,CONST,GPS,GLO,GAL,BDSB1C,QZS,GPSL5,GALE5,BDSB2,QZSL5",9);
    assert(cold.hz==1 && !telit_probe(&cold,10,true));
    telit_status_line(&cold,"$PTWSVER,TELIT,V48-1.0.0",10);
    assert(!telit_probe(&cold,4,true) && !telit_probe(&cold,7,true));
    telit_status_line(&cold,"$PTWSVER,TELIT,V50-1.6.0-N115-0104",11);
    telit_status_line(&cold,"$PTWSMODE,NAVRATE,25",12);
    assert(!strcmp(telit_probe(&cold,4,true),TELIT_RATE_10));
    telit_status_t t={0};
    telit_status_line(&t,"$PTWSVER,TELIT,V50-1.0.0",1);
    telit_status_line(&t,"$PTWSMODE,CONST,GPS,GPSL5,GAL,GALE5",2);
    telit_status_line(&t,"$PTWSMODE,NAVRATE,10",3);
    assert(!strcmp(t.version,"V50-1.0.0") && t.hz==10);
    assert(!strcmp(t.bands,"GPS,GPSL5,GAL,GALE5") && !t.l1 && !t.l5);
    telit_status_line(&t,"$GPGSV,1,1,01,22,15,001,08",4);
    telit_status_line(&t,"$GPGSV,1,1,01,22,15,001,,8",5);
    assert(!t.l1 && !t.l5 && t.seen==2 && t.identified==1);
    telit_status_line(&t,"$GPGSV,1,1,01,22,15,001,28,1",6);
    assert(t.l1 && !t.l5 && t.last_l1==6);
    telit_status_line(&t,"$GPGSV,1,1,02,03,20,345,,22,15,001,21,8",7);
    assert(t.l5 && t.last_l5==7);
    fprintf(stderr,"PASS Telit queries, configured bands and per-signal tracking separated\n");
}

static unsigned u16(const uint8_t *b) { return b[0]+256u*b[1]; }
static void emit(const uint8_t *b)
{
    for(unsigned i=0;i<RANGE_BYTES;i++) printf("%02x",b[i]);
    putchar('\n');
}
int main(void)
{
    check_telit();
    assert(field_skip(1000,1000,1000)==0);
    assert(field_skip(1001,1000,1000)==1);
    assert(field_skip(4802,1000,1000)==4);
    assert(field_skip(UINT32_MAX-1,6,1000)==0);
    assert(field_skip(7,UINT32_MAX-2,1000)==1);
    record_light_t led={0};
    assert(!record_light_step(&led,true,0,0));
    assert(record_light_step(&led,true,4,300));
    assert(!record_light_step(&led,true,4,800));
    assert(!record_light_step(&led,true,4,1300));
    assert(record_light_step(&led,true,8,10));
    assert(!record_light_step(&led,true,9,20));
    assert(record_light_step(&led,true,12,25));
    assert(!record_light_step(&led,false,12,90));
    assert(!record_light_step(&led,true,16,1600));
    assert(!record_light_step(&led,false,0,0));
    assert(record_light_step(&led,true,4,100));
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
