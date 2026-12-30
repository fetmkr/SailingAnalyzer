#pragma once
#include <stdbool.h>
#include <stdint.h>

// SH-2 6.4.6. Runtime ME settings only. Save DCD is a separate sensor command.
enum {
    ME_GET=-1, ME_ACCEL=1, ME_HAND_GYRO=2, ME_MAG=4, ME_PLANAR=8, ME_TABLE=16,
    ME_PRE=ME_ACCEL|ME_MAG|ME_TABLE
};
static inline void me_payload(uint8_t *p,int settings)
{
    p[3]=settings==ME_GET;
    if (settings==ME_GET) settings=0;
    for (int i=0;i<5;i++) p[i+(i>=3)]=(settings>>i)&1;
}
static inline int me_reply(const uint8_t *p)
{
    if (p[5]) return -1;
    int settings=0;
    for (int i=0;i<5;i++) {
        if (p[6+i]>1) return -1;
        settings|=p[6+i]<<i;
    }
    return settings;
}
typedef int (*me_exchange_t)(int request);
typedef struct { int previous; bool pending; } me_session_t;

static inline bool me_start(me_session_t *s,me_exchange_t exchange,bool mounted)
{
    if (s->pending) return false;
    int target=mounted?ME_MAG:ME_PRE;
    s->previous=exchange(ME_GET);
    if (s->previous<0) return false;
    // A lost reply can still mean the setting changed. Always restore on exit.
    s->pending=true;
    return exchange(target)==target && exchange(ME_GET)==target;
}
static inline bool me_restore(me_session_t *s,me_exchange_t exchange)
{
    if (!s->pending) return true;
    exchange(s->previous);
    if (exchange(ME_GET)!=s->previous) return false;
    s->pending=false;
    return true;
}
