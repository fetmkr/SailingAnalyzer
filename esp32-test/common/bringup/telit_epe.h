// Telit 1VV0301544 Rev 7, tables 3/11/12, SE868SY-D (V50).
// Input: checksum-validated NMEA without the '*' and checksum.
#pragma once
#include <stdbool.h>
#include <stdint.h>
#include <math.h>
#include <stdlib.h>
#include <string.h>

#define TELIT_EPE_ON "$PTWSEPE,SET,ON*13\r\n"

typedef struct {
    unsigned reports;
    int ack;  // +1 accepted, -1 rejected, 0 unknown
    int time_s;
    float horizontal_m;
    uint32_t received_ms;
} telit_epe_t;

static inline int utc_seconds(const char *s)
{
    int v=0;
    for(int i=0;i<6;i++){
        if(s[i]<'0'||s[i]>'9') return -1;
        v=10*v+s[i]-'0';
    }
    if(s[6]=='.'){
        s+=7;
        if(*s<'0'||*s>'9') return -1;
        while(*s>='0' && *s<='9') ++s;
        if(*s!=',') return -1;
    } else if(s[6]!=',') return -1;
    int h=v/10000, m=v/100%100, sec=v%100;
    return h<24 && m<60 && sec<60 ? h*3600+m*60+sec : -1;
}

static inline int utc_millis(const char *s)
{
    int seconds=utc_seconds(s);
    if(seconds<0) return -1;
    int stamp=seconds*1000;
    if(s[6]=='.') {
        int scale=100;
        for(s+=7; scale && *s!=','; ++s, scale/=10)
            stamp+=(*s-'0')*scale;
    }
    return stamp;
}

static inline void telit_epe_parse(telit_epe_t *e, const char *line, uint32_t now)
{
    if(strncmp(line,"$PTWSEPE,",9)!=0) return;
    const char *s=line+9;
    if(!strcmp(s,"OK")) {e->ack=1;return;}
    if(!strncmp(s,"ERROR",5)) {e->ack=-1;e->time_s=-1;return;}
    e->time_s=-1;
    int utc=utc_seconds(s);
    if(utc<0) return;
    const char *a=strchr(s,',')+1, *p=a;
    if(*p<'0'||*p>'9') return;
    while(*p>='0' && *p<='9') ++p;
    if(*p=='.'){
        ++p;
        if(*p<'0'||*p>'9') return;
        while(*p>='0' && *p<='9') ++p;
    }
    if(*p!=',') return;
    float metres=strtof(a,NULL);
    if(!isfinite(metres) || metres<=0 || metres>999) return;
    e->time_s=utc;
    e->received_ms=now;
    e->horizontal_m=metres;
    ++e->reports;
}

static inline float telit_epe_read(const telit_epe_t *e, uint32_t now, int fix_utc)
{
    if(!e->reports || e->time_s<0 || fix_utc<0 || now-e->received_ms>2500) return NAN;
    // Allow adjacent UTC seconds when RMC and EPE straddle a frame, including midnight.
    int delta=abs(fix_utc-e->time_s);
    return (delta<=1 || delta==86399) ? e->horizontal_m : NAN;
}
