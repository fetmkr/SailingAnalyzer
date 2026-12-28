#pragma once
#include <stdint.h>
#include <stdbool.h>
#include <math.h>
#include <string.h>

// C42 local field link. MSB first, fixed length, CRC appended by the radio.
enum { RACE_BYTES=9, RACE_NA=4095, CM_NA=-524288, RACE_V1=1 };
typedef struct {
    int32_t east, north;
    uint16_t speed, heading;
    uint8_t boat, sequence;
} race_fix_t;

static inline void race_put(uint8_t *p, unsigned *at, uint32_t n, unsigned width)
{
    while(width--) {
        unsigned k=(*at)++;
        p[k/8]|=((n>>width)&1u)<<(7-k%8);
    }
}
static inline unsigned race_get(const uint8_t *p, unsigned *at, unsigned width)
{
    unsigned n=0;
    while(width--) {
        unsigned k=(*at)++;
        n=n*2+((p[k/8]>>(7-k%8))&1u);
    }
    return n;
}
static inline int32_t race_signed(unsigned v)
{
    return v<524288u ? (int32_t)v : (int32_t)v-1048576;
}
static inline bool race_valid(const race_fix_t *v)
{
    return v->boat>=1 && v->boat<=30 && v->sequence<8 &&
           v->east>=CM_NA && v->east<=524287 && v->north>=CM_NA && v->north<=524287 &&
           ((v->east==CM_NA)==(v->north==CM_NA)) &&
           v->speed<=RACE_NA && (v->heading<=3599 || v->heading==RACE_NA) &&
           (v->east!=CM_NA || v->speed==RACE_NA);
}
static inline bool race_pack(uint8_t p[RACE_BYTES], const race_fix_t *v)
{
    if(!race_valid(v)) return false;
    memset(p,0,RACE_BYTES);
    unsigned k=0;
    race_put(p,&k,v->east,20); race_put(p,&k,v->north,20);
    race_put(p,&k,v->boat,5); race_put(p,&k,v->speed,12);
    race_put(p,&k,v->heading,12); race_put(p,&k,v->sequence,3);
    return k==72;
}
static inline bool race_unpack(const uint8_t *p, size_t len, race_fix_t *v)
{
    if(len!=RACE_BYTES) return false;
    unsigned k=0;
    v->east=race_signed(race_get(p,&k,20));
    v->north=race_signed(race_get(p,&k,20));
    v->boat=race_get(p,&k,5); v->speed=race_get(p,&k,12);
    v->heading=race_get(p,&k,12); v->sequence=race_get(p,&k,3);
    return race_valid(v);
}

// A field session starts with the two units together. Snap each initial fix
// to the same nearby geographic grid point. Freeze it until reboot. For a
// race, compile both endpoints with the same explicit start-line reference.
typedef struct { double lat,lon,east_scale,north_scale; bool ready; } race_origin_t;
static inline bool race_coords(double lat,double lon)
{
    return isfinite(lat) && isfinite(lon) && fabs(lat)<89 && fabs(lon)<=180;
}
static inline void race_origin_set(race_origin_t *o,double lat,double lon)
{
    if(!race_coords(lat,lon)) return;
    const double rad=lat*0.017453292519943295;
    o->lat=lat; o->lon=lon;
    o->north_scale=100*(111132.92-559.82*cos(2*rad)+1.175*cos(4*rad));
    o->east_scale=100*(111412.84*cos(rad)-93.5*cos(3*rad)+0.118*cos(5*rad));
    o->ready=true;
}
static inline bool race_xy(const race_origin_t *o,double lat,double lon,int32_t *e,int32_t *n)
{
    if(!o->ready || !race_coords(lat,lon)) return false;
    double x=round((lon-o->lon)*o->east_scale), y=round((lat-o->lat)*o->north_scale);
    if(fabs(x)>524287 || fabs(y)>524287) return false;
    *e=(int32_t)x; *n=(int32_t)y;
    return true;
}
static inline race_fix_t race_make(uint8_t id,uint32_t seq,const race_origin_t *o,
                                   double lat,double lon,float kn,float mag)
{
    race_fix_t v={CM_NA,CM_NA,RACE_NA,RACE_NA,id,(uint8_t)(seq&7)};
    if(race_xy(o,lat,lon,&v.east,&v.north) && isfinite(kn) && kn>=0 && kn<40.945f) {
        long s=lroundf(kn*100);
        if(s<RACE_NA) v.speed=(uint16_t)s;
    }
    if(isfinite(mag) && mag>=0 && mag<360) v.heading=lroundf(mag*10)%3600;
    return v;
}
