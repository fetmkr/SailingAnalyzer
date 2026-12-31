#pragma once
#include <stdint.h>
#include <stdbool.h>
#include <string.h>
#include <math.h>

// 0D. One request per measurement, never reuse a previous packet's RSSI.
enum { NF_LEGACY_BYTES=12, NOISE_BYTES=16, NOISE_MS=10000, NOISE_MIN_SAMPLES=500 };
// 0D v2: automatic per-second receiver statistics (separate from v1 requests).
enum { NF_LIVE_BYTES=20, NF_PERIOD_MS=1000, NF_GUARD_MS=40, NF_MIN_LIVE=50 };
enum { NF_IDLE, NF_SAMPLING, NF_DONE, NF_PACKET, NF_ERROR, NF_CLIPPED };
typedef struct {
    uint16_t bins[256], count, removed, packets;
    uint32_t start;
} noise_window_t;

static inline void noise_begin(noise_window_t *w, uint32_t now) {
    memset(w,0,sizeof *w);
    w->start=now;
}
static inline void noise_add(noise_window_t *w, uint8_t raw) {
    ++w->bins[raw];
    ++w->count;
}
// Raw codes run in reverse order. P95 is the loud end of the distribution.
static inline uint8_t noise_percentile(const noise_window_t *w, unsigned pct) {
    unsigned rank=(pct*w->count+99)/100;
    for(int i=255;i>=0;--i) {
        if(rank<=w->bins[i]) return (uint8_t)i;
        rank-=w->bins[i];
    }
    return 0;
}
static inline uint8_t noise_mean(const noise_window_t *w) {
    double sum=0;
    for(int i=1;i<256;++i)
        if(w->bins[i]) sum+=w->bins[i]*pow(10.0,-i/20.0);
    return (uint8_t)lround(-20.0*log10(sum/w->count));
}
static inline void noise_encode(const noise_window_t *w,uint16_t token,uint8_t status,
                                uint32_t now,uint8_t out[NOISE_BYTES]) {
    memset(out,0,NOISE_BYTES);
    out[0]=1; out[1]=(uint8_t)token; out[2]=(uint8_t)(token>>8);
    uint32_t elapsed=now-w->start;
    out[4]=elapsed>=NOISE_MS?100:(uint8_t)(elapsed/100);
    out[5]=(uint8_t)w->count; out[6]=(uint8_t)(w->count>>8);
    out[12]=(uint8_t)w->removed; out[13]=(uint8_t)(w->removed>>8);
    out[14]=(uint8_t)w->packets; out[15]=(uint8_t)(w->packets>>8);
    if(status==NF_DONE) {
        if(elapsed<NOISE_MS || w->count<NOISE_MIN_SAMPLES) status=NF_ERROR;
        else if(2u*w->bins[255]>=w->count) status=NF_CLIPPED;
        else {
            out[7]=noise_percentile(w,50); out[8]=noise_percentile(w,95);
            out[9]=noise_percentile(w,100); out[10]=noise_mean(w);
            out[11]=(uint8_t)((100u*w->bins[255])/w->count);
        }
    }
    out[3]=status;
}
#ifdef __cplusplus
extern "C" {
#endif
bool coach_noise_live(bool enabled, uint8_t out[NF_LIVE_BYTES]);
bool coach_noise_request(uint16_t token,uint8_t version);
void coach_noise_read(uint8_t out[NOISE_BYTES]);
#ifdef __cplusplus
}
#endif
