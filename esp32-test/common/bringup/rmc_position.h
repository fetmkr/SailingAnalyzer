#pragma once
#include <stdbool.h>
#include <math.h>
#include <string.h>

// Accept only NMEA ddmm.m... / dddmm.m... fields, followed by one hemisphere.
static inline double rmc_degrees(const char *p, bool lat)
{
    unsigned deg=0, minute=0;
    int width=lat ? 2:3;
    for(int i=0;i<width+2;i++) {
        if(*p<'0' || *p>'9') return NAN;
        if(i<width) deg=deg*10+(*p-'0');
        else minute=minute*10+(*p-'0');
        ++p;
    }
    if(minute>=60) return NAN;
    double m=minute;
    if(*p=='.') {
        ++p;
        if(*p<'0'||*p>'9') return NAN;
        for(double f=0.1; *p>='0' && *p<='9'; ++p,f*=0.1) m+=f*(*p-'0');
    }
    if(*p!=',' || !p[1] || p[2]!=',') return NAN;
    double v=deg+m/60.0;
    if(v>(lat?90:180)) return NAN;
    if(p[1]==(lat?'S':'W')) return -v;
    return p[1]==(lat?'N':'E') ? v:NAN;
}
