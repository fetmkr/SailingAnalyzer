#include <assert.h>
#include <stdio.h>
#include "field_nav.h"
#include "field_link.h"
#include "field_power.h"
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
static void check_sim_gps(void)
{
    uint32_t start=UINT32_MAX-6000;
    sim_clock_t clock={0};
    assert(!sim_active(&clock,start));
    assert(!sim_change(&clock,start,1,1) && !sim_change(&clock,start,0,2));
    assert(sim_change(&clock,start,0,1) && clock.revision==1);
    assert(!sim_change(&clock,start+100,1,1));
    assert(sim_active(&clock,start+SIM_LIMIT_MS-1));
    assert(!sim_active(&clock,start+SIM_LIMIT_MS) && clock.revision==2);
    assert(sim_change(&clock,123,2,1) && sim_change(&clock,150,3,0));
    sim_fix_t home=sim_track(true,0),previous=home;
    assert(home.lat==375614375 && home.lon==1268845625 && !home.speed);
    uint16_t top=0;
    double meters=0;
    range_stats_t r={.ready=true};
    for(uint32_t t=0;t<=2*SIM_LEG_MS;t+=100){
        sim_fix_t p=sim_track(true,t);
        assert(p.speed<=600);
        if(p.speed>top) top=p.speed;
        if(t==SIM_LEG_MS) assert(p.lat==375702300 && p.lon==1268616600 && p.speed==0);
        if(p.speed) assert(t<SIM_LEG_MS ? p.course>2800&&p.course<3100 : p.course>1000&&p.course<1300);
        double dx,dy;
        race_fix_t f={p.lat,p.lon,p.speed,RACE_NA,1,(t/1000)%8,true},decoded;
        race_delta(previous.lat,previous.lon,&f,&dx,&dy);
        assert(hypot(dx,dy)<0.323);
        meters+=hypot(dx,dy);
        previous=p;
        if(t%1000)continue;
        uint8_t frame[13],position[17],own[20];
        assert(race_pack(frame,&f) && frame[0]==0x82);
        assert(race_unpack(frame,13,&decoded)&&decoded.simulated);
        assert(range_accept(&r,t,&decoded,-77,4));
        assert(position_encode(position,&r,t) && position[2]==3 && geo_get(position+3)==(uint32_t)p.lat);
        sim_fix_t coach=sim_track(false,t);
        assert(coach.speed<=120);
        sim_encode(own,coach,t);
        assert(own[0]==5 && u16(own+16)==coach.speed && u16(own+18)==coach.course);
        if(t==30000){
            fprintf(stderr,"sim_own=");
            for(int i=0;i<20;++i)fprintf(stderr,"%02x",own[i]);
            fprintf(stderr," sim_fleet=");
            for(int i=0;i<17;++i)fprintf(stderr,"%02x",position[i]);
            fprintf(stderr,"\n");
        }
    }
    assert(previous.lat==home.lat && previous.lon==home.lon && meters>4400 && meters<4600);
    assert(!sim_track(true,SIM_LIMIT_MS-1).speed);
    race_fix_t real=race_make(1,1,35,129,6,33);
    assert(range_accept(&r,2*SIM_LEG_MS+1000,&real,-75,5)&&r.cog==MISSING);
    fprintf(stderr,"PASS Gayang return %.0fm in 27min peak %.2fkn, 45min expiry, reset, mixed fixes\n",meters,top/100.);
}

// The installed board points its -Z axis forward. Build test quaternions
// in the same ENU frame as the two SH-2 reports, including the north wrap.
static void write_i16(uint8_t *p,int n)
{
    p[0]=(uint8_t)n;
    p[1]=(uint16_t)n>>8;
}

static void make_vector(uint8_t p[14],int id,float bearing,unsigned quality,float err)
{
    memset(p,0,14);
    p[0]=id; p[2]=quality;
    float half=bearing*0.00872664626f;
    int c=lroundf(11585.24f*cosf(half)),s=lroundf(-11585.24f*sinf(half));
    write_i16(p+4,c);write_i16(p+6,s);write_i16(p+8,s);write_i16(p+10,c);
    write_i16(p+12,lroundf(err*71.48869f));
}

static void check_geo_heading(void)
{
    geo_assist_t a={0};
    display_data_t d={0};
    uint8_t rv[14],g[14],wire[RACE_BYTES];
    uint32_t now=UINT32_MAX-150;
    make_vector(rv,5,359,1,48);
    a.rv_bearing=heading_report(&d,rv);
    make_vector(g,9,1,2,20);
    for(int i=0;i<3;++i) {
        geo_update(&a,g,now);
        geo_select(&a,&d,now,now,now,2);
        if(i<2){assert(!d.hdg_from_geo && isnan(d.hdg));now+=100;}
    }
    assert(d.hdg_from_geo && fabsf(d.hdg-1)<.1f && d.accuracy==1 && d.geo_accuracy==2);
    assert(fabsf(d.heading_error_deg-48)<.1f && fabsf(d.geo_error_deg-20)<.1f);
    {
        geo_assist_t probe=a;
        display_data_t copy=d;
        make_vector(g,9,1,0,180);
        geo_update(&probe,g,now+20);
        geo_select(&probe,&copy,now+20,now,now,2);
        assert(!probe.streak && !copy.hdg_from_geo && isnan(copy.hdg));
        make_vector(g,9,359,2,19);
        geo_update(&probe,g,now+40);
        geo_select(&probe,&copy,now+40,now,now,2);
        assert(copy.hdg_from_geo && fabsf(copy.hdg-359)<.1f);
        make_vector(g,9,0,0,180);
        geo_update(&probe,g,now+60);
        make_vector(g,9,5,2,19);
        geo_update(&probe,g,now+80);
        assert(probe.streak==1);
        probe=a;
        make_vector(g,9,1,0,180);
        geo_update(&probe,g,now+20);
        make_vector(g,9,1,2,20);
        geo_update(&probe,g,now+121);
        assert(probe.streak==1);
    }
    gnss_diag_t gps={.utc_ms=-1};
    bno_diag_t b={.rotation_age_ms=5};
    field_nav_t nav=field_sample(now,&gps,&b,&d);
    race_fix_t f=field_frame(&nav,now,-1,3),back;
    assert(f.lat==GEO_NA && f.heading==10 && race_pack(wire,&f) && race_unpack(wire,sizeof wire,&back) && back.heading==10);
    assert(field_frame(&nav,now+351,-1,3).heading==RACE_NA);
    assert(field_sample(now+351,&gps,&b,&d).heading==RACE_NA);
    geo_select(&a,&d,now,now,now,1); assert(isnan(d.hdg));
    geo_select(&a,&d,now,now,now-351,3); assert(isnan(d.hdg));
    geo_select(&a,&d,now,now-351,now,3); assert(isnan(d.hdg));
    geo_select(&a,&d,now+351,now+351,now+351,2); assert(isnan(d.hdg));
    geo_select(&a,&d,now,now,now,3); assert(d.hdg_from_geo);
    make_vector(rv,5,123,3,6);
    a.rv_bearing=heading_report(&d,rv);
    geo_select(&a,&d,now,now,now,3);
    assert(!d.hdg_from_geo && d.accuracy==3 && fabsf(d.hdg-123)<.1f);
    make_vector(rv,5,25,1,45);
    a.rv_bearing=heading_report(&d,rv);
    geo_select(&a,&d,now,now,now,3);assert(isnan(d.hdg));
    make_vector(rv,5,1,0,45);
    a.rv_bearing=heading_report(&d,rv);
    geo_select(&a,&d,now,now,now,3);assert(isnan(d.hdg));
    make_vector(rv,5,1,1,181);
    a.rv_bearing=heading_report(&d,rv);
    geo_select(&a,&d,now,now,now,3);assert(isnan(d.hdg));
    memset(rv,0,14);rv[0]=5;rv[2]=1;write_i16(rv+10,16384);
    a.rv_bearing=heading_report(&d,rv);
    geo_select(&a,&d,now,now,now,3);assert(isnan(d.hdg));
    make_vector(rv,5,1,1,45);
    a.rv_bearing=heading_report(&d,rv);
    make_vector(g,9,1,2,30);geo_update(&a,g,now);
    geo_select(&a,&d,now,now,now,3);assert(isnan(d.hdg) && !a.streak);
    make_vector(g,9,1,1,10);geo_update(&a,g,now);assert(!a.streak);
    make_vector(g,9,1,2,20);geo_update(&a,g,now);geo_update(&a,g,now+100);
    make_vector(g,9,25,2,20);geo_update(&a,g,now+200);assert(a.streak==1);
    make_vector(g,9,25,2,20);geo_update(&a,g,now+600);assert(a.streak==1);
    heading_expire(&d);assert(!d.hdg_from_geo && isnan(d.hdg) && !d.accuracy);
    fprintf(stderr,"PASS geomagnetic heading selection, expiry, north wrap, dropouts, RV recovery, LoRa round trip\n");
}

int main(void)
{
    check_geo_heading();
    check_sim_gps();
    assert(power_allowed(1,TX_LORA,22,20) && !power_allowed(1,TX_LORA,23,20));
    assert(power_allowed(1,TX_WIFI,20,20) && !power_allowed(1,TX_WIFI,21,20));
    assert(power_allowed(1,TX_BLE,20,20) && power_allowed(2,TX_BLE,20,0));
    assert(!power_allowed(2,TX_BLE,21,20));
    check_telit();
    field_power_t tx={.role=1,.dbm={8,20,9},.wifi_max=20};
    uint8_t status[POWER_LEN];
    assert(!power_request(&tx,(uint8_t[]){1,1,1,6}));
    assert(!power_request(&tx,(uint8_t[]){1,0,0,0}));
    assert(!power_request(&tx,(uint8_t[]){1,0,4,6}));
    assert(!power_request(&tx,(uint8_t[]){1,0,1,24}));
    assert(!power_request(&tx,(uint8_t[]){1,0,2,19}));
    assert(!power_request(&tx,(uint8_t[]){1,0,3,8}));
    assert(!power_allowed(1,TX_WIFI,20,18));
    assert(power_request(&tx,(uint8_t[]){1,0,1,0}));
    assert(!power_request(&tx,(uint8_t[]){1,0,1,2}));
    power_encode(status,&tx);
    assert(!memcmp(status,(uint8_t[]){1,1,0,8,20,9,1,0,20,0},POWER_LEN));
    field_power_t rx={.role=2,.dbm={255,255,9}};
    assert(!power_request(&rx,(uint8_t[]){1,0,1,8}));
    assert(!power_request(&rx,(uint8_t[]){1,0,2,2}));
    assert(power_request(&rx,(uint8_t[]){1,0,3,0}));
    fprintf(stderr,"PASS race/coach power roles, revision, range and busy guards\n");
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
    uint8_t p[FIELD_LEN], out[20];
    race_fix_t back;
    for(int i=0;i<10000;++i) {
        race_fix_t f={ (i*12547)%1048575-524287, (i*21207)%1048575-524287,
                       i%4095,i%3600,1+i%30,i%8,!!(i%2) };
        assert(race_pack(p,&f));
        assert(race_unpack(p,sizeof p,&back) && !race_unpack(p,8,&back));
        assert(back.boat==f.boat && back.sequence==f.sequence && back.heading==f.heading &&
               back.simulated==f.simulated && back.speed==f.speed && back.lat==f.lat && back.lon==f.lon);
    }
    assert(!race_unpack(p,9,&back));
    p[0]=1;
    assert(!race_unpack(p,sizeof p,&back));
    race_fix_t south=race_make(1,1,-34.125,-179.9999f,0,90);
    assert(race_pack(p,&south) && race_unpack(p,sizeof p,&back));
    assert(back.lat==south.lat && back.lon==south.lon && back.speed==0);
    double dx,dy;
    race_delta(back.lat,1799999000,&back,&dx,&dy);
    assert(dx>15 && dx<22 && dy==0);
    race_fix_t bad={GEO_NA,0,RACE_NA,0,1,0,false};
    assert(!race_pack(p,&bad));

    display_data_t d={.fix=true,.hdg=359.99f,.sog=4.51f,.accuracy=3};
    gnss_diag_t g={.lat_deg=37,.lon_deg=127,.rmc_age_ms=230,.utc_ms=86399000};
    bno_diag_t b={.rotation_age_ms=28};
    uint32_t now=UINT32_MAX-300;
    field_nav_t n=field_sample(now,&g,&b,&d);
    assert(n.point.valid && n.point.lat==370000000 && n.point.lon==1270000000);
    race_fix_t f=field_frame(&n,now,-1,7);
    assert(f.heading==0 && f.speed==451 && f.sequence==7);
    assert(field_frame(&n,now,86399000,8).lat==GEO_NA);
    assert(field_frame(&n,now+1500,-1,8).lat==GEO_NA);
    assert(field_frame(&n,now+800,-1,8).heading==RACE_NA);
    assert(race_make(1,0,37.1,127,4,270).lat==371000000);
    range_stats_t s={.ready=true};
    local_point_t own={370045054,1270000000,now,true};
    range_encode(out,&s,&own,now);
    assert(out[1]==9 && u16(out+5)==MISSING); emit(out);
    assert(race_pack(p,&f) && race_unpack(p,sizeof p,&back));
    assert(range_accept(&s,now,&back,-115,-4.25));
    uint8_t pos[POSITION_BYTES];
    own_encode(pos,&own,now+125);
    assert(pos[0]==4 && pos[1]==0 && pos[2] && u16(pos+11)==125 && geo_get(pos+3)==370045054);
    own_encode(pos,&own,now+1501);
    assert(!pos[2] && u16(pos+11)==65535);
    assert(position_encode(pos,&s,now+100));
    assert(pos[0]==4 && pos[1]==1 && pos[2]==1 && geo_get(pos+3)==370000000 &&
           geo_get(pos+7)==1270000000 && u16(pos+11)==100 && geo_get(pos+13)==1);
    fprintf(stderr,"fleet=");
    for(unsigned i=0;i<POSITION_BYTES;i++) fprintf(stderr,"%02x",pos[i]);
    fprintf(stderr,"\n");
    assert(position_encode(pos,&s,now+2500) && !pos[2] && (int32_t)geo_get(pos+3)==GEO_NA);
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
    g.utc_ms=0; g.lon_deg+=0.0000225;
    n=field_sample(now,&g,&b,&d);
    f=field_frame(&n,now,86399000,8);
    assert(race_pack(p,&f) && race_unpack(p,sizeof p,&back));
    assert(range_accept(&s,now,&back,-104,-3));
    range_encode(out,&s,&own,now);
    assert(u16(out+18)==900 && u16(out+9)==2); emit(out);
    range_encode(out,&s,&own,now+3200);
    assert(u16(out+9)==2 && out[11]==0 && u16(out+12)==MISSING);
    now+=3000;
    d.fix=false; d.accuracy=0;
    n=field_sample(now,&g,&b,&d);
    f=field_frame(&n,now,-1,11);
    assert(f.lat==GEO_NA && f.speed==RACE_NA && f.heading==RACE_NA);
    assert(race_pack(p,&f) && race_unpack(p,sizeof p,&back));
    back.boat=2; assert(!range_accept(&s,now,&back,-118,-8));
    back.boat=1; assert(range_accept(&s,now,&back,-118,-8));
    range_encode(out,&s,&own,now);
    assert(position_encode(pos,&s,now) && !pos[2] && geo_get(pos+13)==3);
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
