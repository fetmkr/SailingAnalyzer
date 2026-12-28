#pragma once
#include <stdint.h>
#include <stdbool.h>
#include <string.h>

// One fixed sampling clock. 17,16,17 ms represents three slots in 50 ms.
// Use the last actual report from each axis independently. A fresh report
// with identical numerical values is still a new measurement.
enum { IMU_HZ=60, NAV_DIV=6, HOLD_LIMIT_MS=100 };
typedef struct {
    float v[3];
    uint32_t rx_ms;
    unsigned received,gaps;
    uint8_t seq;
} axis_t;
typedef struct {
    unsigned held[2],late_nav,late_imu,missing,full,peak,max_lag;
    unsigned nav,imu;
} capture_stats_t;
typedef struct {
    uint32_t epoch;
    unsigned index;
    unsigned used[2];
    capture_stats_t stats;
} capture_t;
static inline unsigned capture_drops(const capture_stats_t *s)
{
    return s->late_nav+s->late_imu+s->missing+s->full;
}
static inline void capture_axis(axis_t *a,uint8_t seq,uint32_t rx_ms,const float v[3])
{
    if(a->received && a->seq==seq) return;
    if(a->received) a->gaps+=(uint8_t)(seq-a->seq-1);
    ++a->received;
    a->seq=seq;
    a->rx_ms=rx_ms;
    memcpy(a->v,v,sizeof a->v);
}
static inline uint32_t sample_offset(unsigned index)
{
    return (index/IMU_HZ)*1000u+((index%IMU_HZ)*1000u+IMU_HZ/2)/IMU_HZ;
}
static inline uint32_t next_slot(const capture_t *c)
{
    return c->epoch+sample_offset(c->index);
}
// Called once at a deadline. Never fill missed slots with future data.
static inline uint32_t take_slot(capture_t *c,uint32_t now,bool *nav)
{
    uint32_t elapsed=now-c->epoch;
    unsigned i=(elapsed/1000u)*IMU_HZ+((elapsed%1000u)*IMU_HZ+(IMU_HZ-1)/2)/1000u;
    if(i<c->index) i=c->index;
    unsigned missed=i-c->index;
    c->stats.late_imu+=missed;
    c->stats.late_nav+=(i+NAV_DIV-1)/NAV_DIV-(c->index+NAV_DIV-1)/NAV_DIV;
    uint32_t due=c->epoch+sample_offset(i);
    unsigned lag=now-due;
    if(lag>c->stats.max_lag) c->stats.max_lag=lag;
    *nav=(i%NAV_DIV)==0;
    c->index=i+1;
    // Keep arithmetic local over arbitrarily long recordings.
    if(c->index>=IMU_HZ) {
        c->epoch+=1000u*(c->index/IMU_HZ);
        c->index%=IMU_HZ;
    }
    return due;
}
static inline bool sample_axes(capture_t *c,const axis_t a[2],uint32_t now)
{
    for(unsigned i=0;i<2;i++) {
        if(!a[i].received || now-a[i].rx_ms>HOLD_LIMIT_MS) {
            ++c->stats.missing;
            return false;
        }
    }
    for(unsigned i=0;i<2;i++) {
        if(c->used[i]==a[i].received) ++c->stats.held[i];
        c->used[i]=a[i].received;
    }
    return true;
}
