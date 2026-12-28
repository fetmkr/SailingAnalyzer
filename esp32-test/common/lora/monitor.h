#pragma once
#include "race9.h"

// 1 Hz, one transmitter, no retries. Every valid reception counts.
// The last three bits track completed transmissions, independent of GNSS.
enum { FIELD_ID=1, STALE_MS=2500, MISSING=65535, RANGE_BYTES=20 };
typedef struct {
    race_fix_t fix;
    uint32_t last_ms, received, expected, uncertain;
    uint16_t cog;
    int rssi, snr4;
    uint8_t longest;
    bool ready;
} range_stats_t;
typedef struct {
    int32_t east, north;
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
    if(s->received && !ambiguous && advance==1 && elapsed<STALE_MS &&
       s->fix.east!=CM_NA && v->east!=CM_NA) {
        double dx=v->east-s->fix.east, dy=v->north-s->fix.north;
        if(hypot(dx,dy)>=150 && v->speed!=RACE_NA && v->speed>=100)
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
    bool fix=fresh && s->fix.east!=CM_NA;
    bool local=own->valid && now-own->measured_ms<=1500;
    unsigned distance=MISSING;
    if(fix && local)
        distance=(unsigned)lround(hypot(s->fix.east-own->east,s->fix.north-own->north)/100.);
    // The age field already shows a live outage. Only the next reception
    // can establish a sequence gap. Silence alone cannot establish a loss.
    uint32_t expected=s->expected;
    out[0]=RACE_V1;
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
