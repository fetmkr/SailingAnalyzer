#pragma once
#include <stdbool.h>
#include <stdint.h>
#include <math.h>
#include <string.h>

enum { WIND_PGN=130306, WIND_TIMEOUT=3000, WIND_IDLE=0, WIND_DEMO=1, WIND_REAL=2,
       WIND_MAGNETIC=1, WIND_APPARENT=2, WIND_SIZE=14 };
typedef struct {
    uint8_t raw[8];
    uint32_t received;
    bool present, demo;
    uint32_t start;
} wind_state_t;

static inline uint16_t wind_u16(const uint8_t *p)
{
    return p[0] | ((uint16_t)p[1]<<8);
}
static inline void wind_put(uint8_t *p, uint16_t n)
{
    p[0]=(uint8_t)n;
    p[1]=(uint8_t)(n>>8);
}

// PGN 130306. Integer-only, called under the coach CAN ISR lock.
// Invalid frames do not extend the age of a previous observation.
static inline void wind_receive(wind_state_t *s, uint32_t ms, const uint8_t b[8])
{
    if (wind_u16(b+1)>=0xfffd || wind_u16(b+3)>62831 || (b[5]&7)>4) return;
    s->demo=false;
    s->present=true;
    s->received=ms;
    memcpy(s->raw,b,8);
}

static inline bool wind_fresh(wind_state_t *s, uint32_t ms)
{
    if (ms-s->received>=WIND_TIMEOUT) s->present=false;
    return s->present;
}

static inline bool wind_set(wind_state_t *s, uint32_t ms, bool on)
{
    if (on && wind_fresh(s,ms)) return false;
    if (on && !s->demo) s->start=ms;
    s->demo=on;
    return true;
}

static inline float wind_wave(uint32_t elapsed, uint32_t period)
{
    return sinf(6.28318530718f * (elapsed%period) / period);
}

// Runs in the application task on a snapshot. Never transmit on CAN.
// At rest the wind-from angle at the bow equals magnetic direction minus heading.
static inline void wind_frame(wind_state_t s, uint32_t now, float heading, uint8_t out[WIND_SIZE])
{
    memset(out,0xff,WIND_SIZE);
    out[0]=1;
    out[1]=WIND_IDLE;
    bool hdg=isfinite(heading) && heading>=0 && heading<360;
    if (hdg) wind_put(out+12,lroundf(heading*10)%3600);
    uint8_t *b=out+2;
    if (wind_fresh(&s,now)) {
        out[1]=WIND_REAL;
        memcpy(b,s.raw,8);
    } else if (s.demo) {
        out[1]=WIND_DEMO;
        uint32_t elapsed=now-s.start;
        float from=340+10*wind_wave(elapsed,120000);
        float gust=fmaxf(0,wind_wave(elapsed,23000));
        float kn=9+4.65f*wind_wave(elapsed,57000)+0.35f*wind_wave(elapsed,13000)
                  +gust*gust*gust*gust;
        float angle=hdg ? from-heading : from;
        if (angle<0) angle+=360;
        b[0]=(elapsed/500)%253;
        wind_put(b+1,lroundf(kn*1852/36));
        wind_put(b+3,lroundf(angle*174.5329252f)%62832);
        b[5]=0xf8 | (hdg?WIND_APPARENT:WIND_MAGNETIC);
        wind_put(out+10,lroundf(from*10));
    }
}
