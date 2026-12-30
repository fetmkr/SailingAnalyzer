#pragma once
#include <stdint.h>
#include <stdbool.h>
#include <math.h>
#include <string.h>

// Field radio v2. The two endpoints can boot anywhere, without sharing an origin.
enum { RACE_BYTES=13, RACE_NA=4095, RANGE_VERSION=1, GEO_VERSION=2 };
#define GEO_NA INT32_MIN
typedef struct {
    int32_t lat,lon; // signed degrees x 1e7
    uint16_t speed,heading;
    uint8_t boat,sequence;
    bool simulated;
} race_fix_t;

static inline bool race_valid(const race_fix_t *v)
{
    bool fix=v->lat>=-900000000 && v->lat<=900000000 &&
             v->lon>=-1800000000 && v->lon<=1800000000;
    return v->boat>=1 && v->boat<=30 && v->sequence<8 &&
           (fix || (v->lat==GEO_NA && v->lon==GEO_NA && v->speed==RACE_NA)) &&
           v->speed<=RACE_NA && (v->heading<=3599 || v->heading==RACE_NA);
}
static inline void geo_put(uint8_t *p,uint32_t n)
{
    for(int i=0;i<4;i++) p[i]=(uint8_t)(n>>(8*i));
}
static inline uint32_t geo_get(const uint8_t *p)
{
    return (uint32_t)p[0] | ((uint32_t)p[1]<<8) | ((uint32_t)p[2]<<16) | ((uint32_t)p[3]<<24);
}
static inline bool race_pack(uint8_t p[RACE_BYTES],const race_fix_t *v)
{
    if(!race_valid(v)) return false;
    p[0]=GEO_VERSION | (v->simulated?0x80:0);
    geo_put(p+1,v->lat);
    geo_put(p+5,v->lon);
    geo_put(p+9,((uint32_t)v->boat<<27) | ((uint32_t)v->speed<<15) |
               ((uint32_t)v->heading<<3) | v->sequence);
    return true;
}
static inline bool race_unpack(const uint8_t *p,size_t len,race_fix_t *v)
{
    if(len!=RACE_BYTES || (p[0]&0x7f)!=GEO_VERSION) return false;
    uint32_t word=geo_get(p+9);
    *v=(race_fix_t){(int32_t)geo_get(p+1),(int32_t)geo_get(p+5),
        (uint16_t)((word>>15)&4095),(uint16_t)((word>>3)&4095),(uint8_t)(word>>27),(uint8_t)(word&7),!!(p[0]&0x80)};
    return race_valid(v);
}
static inline bool race_coords(double lat,double lon)
{
    return isfinite(lat) && isfinite(lon) && fabs(lat)<=90 && fabs(lon)<=180;
}
static inline race_fix_t race_make(uint8_t id,uint32_t seq,double lat,double lon,float kn,float mag)
{
    race_fix_t v={GEO_NA,GEO_NA,RACE_NA,RACE_NA,id,(uint8_t)(seq&7),false};
    if(race_coords(lat,lon)){
        v.lat=lround(lat*1e7);
        v.lon=lround(lon*1e7);
        if(isfinite(kn) && kn>=0 && kn<40.945f) v.speed=lroundf(kn*100);
    }
    if(isfinite(mag) && mag>=0 && mag<360) v.heading=lroundf(mag*10)%3600;
    return v;
}
// Local metric displacement. Subtract in double and wrap across the dateline.
static inline void race_delta(int32_t lat,int32_t lon,const race_fix_t *b,double *x,double *y)
{
    double a=(lat+(double)b->lat)*0.5e-7*0.017453292519943295;
    *x=remainder((b->lon-(double)lon)*1e-7,360.)*(111412.84*cos(a)-93.5*cos(3*a)+0.118*cos(5*a));
    *y=(b->lat-(double)lat)*1e-7*(111132.92-559.82*cos(2*a)+1.175*cos(4*a));
}
