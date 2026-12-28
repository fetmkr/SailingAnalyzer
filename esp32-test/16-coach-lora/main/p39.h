#pragma once
#include <stdbool.h>
#include <stdint.h>
#include <string.h>

// Supplemental data for the paddle wheel. The base water characteristic stays v1.
// All arithmetic here is bounded, integer only, with no IO in the CAN callback.
enum { P39_BYTES=20, P39_TTL=3000, P39_TEMP_TTL=4500, P39_BEAT_TTL=125000,
       P39_FRAGMENT_TTL=250 };
typedef struct {
    uint32_t started, total, trip;
    uint8_t next; // expected sequence + frame index, zero when idle
} p39_fragments_t;

typedef struct {
    p39_fragments_t pending;
    uint32_t speed_at, log_at, temp_at, beat_at;
    uint32_t total, trip, milli_kelvin;
    uint8_t source, direction, heartbeat[4], instance;
    bool selected, speed, log, temperature, beat;
} p39_t;

static inline uint32_t p39_le24(const uint8_t *b)
{
    return (uint32_t)b[0] | ((uint32_t)b[1]<<8) | ((uint32_t)b[2]<<16);
}

static inline void p39_put(uint8_t *out, uint32_t value, unsigned n)
{
    for (unsigned i=0;i<n;++i) out[i]=(uint8_t)(value>>(8*i));
}

static inline bool p39_log(p39_t *s,uint32_t now,const uint8_t *b,uint8_t n)
{
    // 128275 has 14 data bytes. Date/time in frame zero are NA on this unit.
    p39_fragments_t *f=&s->pending;
    uint8_t index=b[0]&31;
    if (index==0) {
        f->next=0;
        if (n==8 && b[1]==14) {
            f->started=now;
            f->next=b[0]+1;
        }
        return false;
    }
    if (!f->next || b[0]!=f->next || now-f->started>P39_FRAGMENT_TTL ||
        (index==1 && n!=8) || (index==2 && n<2)) {
        f->next=0;
        return false;
    }
    if (index==1) {
        f->total=p39_le24(b+1)|((uint32_t)b[4]<<24);
        f->trip=p39_le24(b+5);
        ++f->next;
        return false;
    }
    f->next=0;
    s->total=f->total;
    s->trip=f->trip|((uint32_t)b[1]<<24);
    s->log_at=now;
    s->log=true;
    return true;
}

static inline void p39_expire(p39_t *s,uint32_t now)
{
    if (now-s->speed_at>P39_TTL) s->speed=false;
    if (now-s->log_at>P39_TTL) s->log=false;
    if (now-s->temp_at>P39_TEMP_TTL) s->temperature=false;
    if (now-s->beat_at>P39_BEAT_TTL) s->beat=false;
    if (now-s->pending.started>P39_FRAGMENT_TTL) s->pending.next=0;
}

// Returns true only when a whole, relevant message was processed.
// Before the first paddle report, cache initial messages but publish nothing.
// A different source can take over only with its own paddle-wheel identification.
static inline bool p39_ingest(p39_t *s,uint32_t now,uint32_t pgn,uint8_t src,
                              const uint8_t *b,uint8_t n)
{
    if (src>=254 || n==0 || n>8 || (pgn!=128275 && n!=8)) return false;
    if (pgn!=128259 && pgn!=128275 && pgn!=130316 && pgn!=126993) return false;
    if ((pgn==128259 && b[5]!=0) || (pgn==130316 && b[2]!=0)) return false;
    p39_expire(s,now);
    if (s->source!=src) {
        if (s->speed || (s->selected && pgn!=128259)) return false;
        *s=(p39_t){.source=src};
    }
    switch (pgn) {
    case 128259:
        s->selected=s->speed=true;
        s->speed_at=now;
        s->direction=b[6]&15;
        break;
    case 128275:
        return p39_log(s,now,b,n);
    case 130316:
        if (s->temperature && s->instance!=b[1]) return false;
        s->instance=b[1];
        s->milli_kelvin=p39_le24(b+3);
        s->temperature=s->milli_kelvin<0xfffffd;
        s->temp_at=now;
        break;
    case 126993:
        memcpy(s->heartbeat,b,4);
        s->beat_at=now;
        s->beat=true;
        break;
    default: return false;
    }
    return true;
}

// Bytes 2..3 are temperature instance and direction. The selected type is
// always paddle wheel. A transmitted direction of 15 means "not available".
static inline void p39_encode(const p39_t *s,uint32_t now,uint8_t out[P39_BYTES])
{
    memset(out,0xff,P39_BYTES);
    out[0]=1;
    if (!s->selected) return;
    bool speed=s->speed && now-s->speed_at<=P39_TTL;
    bool log=s->log && now-s->log_at<=P39_TTL;
    bool temp=s->temperature && now-s->temp_at<=P39_TEMP_TTL;
    if (!speed && !temp && !log) return;
    out[1]=s->source;
    if (speed) out[3]=s->direction;
    if (log) {
        if (s->total<0xfffffffdU) p39_put(out+4,s->total,4);
        if (s->trip<0xfffffffdU) p39_put(out+8,s->trip,4);
    }
    if (temp) {
        out[2]=s->instance;
        p39_put(out+12,s->milli_kelvin,3);
    }
    if (s->beat && now-s->beat_at<=P39_BEAT_TTL) {
        memcpy(out+15,s->heartbeat,4);
        out[19]=(uint8_t)((now-s->beat_at)/1000);
    }
}
