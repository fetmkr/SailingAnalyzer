#pragma once
#include "sim_gps.h"
#include "field_link.h"

// 1 Hz, one transmitter, no retries. Every valid reception counts.
// The last three bits track completed transmissions, independent of GNSS.
enum { STALE_MS=2500, MISSING=65535, RANGE_BYTES=20 };
typedef struct {
    race_fix_t fix;
    uint32_t last_ms, received, expected, uncertain;
    uint16_t cog;
    int rssi, snr4;
    uint8_t longest;
    bool ready;
} range_stats_t;
typedef struct {
    int32_t lat, lon;
    uint32_t measured_ms;
    bool valid;
} local_point_t;

static inline uint8_t longest_gap(const range_stats_t *s,uint32_t gap)
{
    return gap>255 ? 255 : gap>s->longest ? gap:s->longest;
}
static inline bool range_accept(range_stats_t *s,uint32_t now,const race_fix_t *v,float rssi,float snr)
{
    if(!race_valid(v) || v->boat!=FIELD_ID || !isfinite(rssi) || !isfinite(snr)) return false;
    uint32_t elapsed=now-s->last_ms;
    unsigned advance=(v->sequence+8u-s->fix.sequence)&7u;
    // We cannot tell a full counter wrap from repeated sequence numbers
    // or a restarted sender. Keep the sample without inventing losses.
    bool ambiguous=s->received && (advance==0 || elapsed>=8000);
    if(ambiguous) ++s->uncertain;
    unsigned slots=s->received && !ambiguous ? advance : 1;
    s->cog=MISSING;
    if(s->received && s->fix.simulated==v->simulated && !ambiguous && advance==1 && elapsed<STALE_MS &&
       s->fix.lat!=GEO_NA && v->lat!=GEO_NA) {
        double dx,dy;
        race_delta(s->fix.lat,s->fix.lon,v,&dx,&dy);
        if(hypot(dx,dy)>=1.5 && v->speed!=RACE_NA && v->speed>=100)
            s->cog=(uint16_t)((lround(atan2(dx,dy)*572.9577951308232)+3600)%3600);
    }
    s->longest=longest_gap(s,slots-1);
    s->expected+=slots;
    ++s->received;
    s->last_ms=now;
    s->fix=*v;
    s->rssi=lroundf(fminf(0,fmaxf(-255,rssi)));
    s->snr4=lroundf(fminf(127,fmaxf(-128,snr*4)));
    return true;
}

static inline void field_put16(uint8_t *b,unsigned value)
{
    b[0]=(uint8_t)value; b[1]=(uint8_t)(value>>8);
}
// Little-endian ATT notification. Counts are scaled together past 65535
// expected slots. The ratio remains meaningful beyond an overnight run.
static inline void range_encode(uint8_t out[RANGE_BYTES],const range_stats_t *s,
                                const local_point_t *own,uint32_t now)
{
    bool seen=s->received!=0;
    uint32_t age=now-s->last_ms;
    bool fresh=s->ready && seen && age<STALE_MS;
    bool fix=fresh && s->fix.lat!=GEO_NA;
    bool local=own->valid && now-own->measured_ms<=1500;
    unsigned distance=MISSING;
    if(fix && local){
        double dx,dy;
        race_delta(own->lat,own->lon,&s->fix,&dx,&dy);
        double meters=hypot(dx,dy);
        if(meters<(double)MISSING) distance=(unsigned)lround(meters);
    }
    // The age field already shows a live outage. Only the next reception
    // can establish a sequence gap. Silence alone cannot establish a loss.
    uint32_t expected=s->expected;
    out[0]=RANGE_VERSION;
    out[1]=(s->ready?1:0)|(seen?2:0)|(fix?4:0)|(local?8:0)|(expected>65535?16:0);
    out[2]=seen?s->fix.boat:FIELD_ID;
    out[3]=(uint8_t)-s->rssi;
    out[4]=(uint8_t)s->snr4;
    field_put16(out+5,!seen ? MISSING:age/100>=MISSING ? MISSING-1:age/100);
    field_put16(out+7,expected>65535 ? (unsigned)lround(s->received*65535./expected):s->received);
    field_put16(out+9,expected>65535 ? 65535:expected);
    out[11]=s->longest;
    field_put16(out+12,distance);
    field_put16(out+14,fix && s->fix.speed!=RACE_NA ? s->fix.speed:MISSING);
    field_put16(out+16,fresh && s->fix.heading!=RACE_NA ? s->fix.heading:MISSING);
    field_put16(out+18,fix?s->cog:MISSING);
}

// Same clock as the range packet. Never turn a repeated BLE sample into a new fix.
enum { POSITION_BYTES=17 };
static inline bool position_encode(uint8_t out[POSITION_BYTES],const range_stats_t *s,uint32_t now)
{
    if(!s->received) return false;
    uint32_t age=now-s->last_ms;
    bool valid=s->ready && age<STALE_MS && s->fix.lat!=GEO_NA;
    out[0]=4;
    out[1]=s->fix.boat;
    out[2]=valid | (s->fix.simulated?2:0);
    geo_put(out+3,valid?s->fix.lat:GEO_NA);
    geo_put(out+7,valid?s->fix.lon:GEO_NA);
    field_put16(out+11,age>=MISSING?MISSING:age);
    geo_put(out+13,s->received);
    return true;
}

// Boat 0 is the coach. Timestamp is on the board tick clock, never UTC.
static inline void own_encode(uint8_t out[POSITION_BYTES],const local_point_t *p,uint32_t now)
{
    uint32_t age=now-p->measured_ms;
    bool valid=p->valid && age<=1500;
    out[0]=4;
    out[1]=0;
    out[2]=valid;
    geo_put(out+3,valid?p->lat:GEO_NA);
    geo_put(out+7,valid?p->lon:GEO_NA);
    field_put16(out+11,valid?age:MISSING);
    geo_put(out+13,p->measured_ms);
}

// Synthetic own position, speed and course. Keep raw GNSS and IMU telemetry intact.
static inline void sim_encode(uint8_t out[20],sim_fix_t p,uint32_t now)
{
    out[0]=5; out[1]=0;
    geo_put(out+2,p.lat); geo_put(out+6,p.lon);
    field_put16(out+10,0); geo_put(out+12,now);
    field_put16(out+16,p.speed); field_put16(out+18,p.course);
}
