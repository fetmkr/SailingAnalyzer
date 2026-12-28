#pragma once
#include <stdint.h>

// RMC ddmmyy. Use the same UTC-derived week/tow convention as the desktop.
static inline uint32_t rmc_midnight(const char *s)
{
    int n=0;
    for(int i=0;i<6;i++) {
        if(s[i]<'0'||s[i]>'9') return 0;
        n=n*10+s[i]-'0';
    }
    if(s[6] && s[6]!=',') return 0;
    int d=n/10000, m=n/100%100, y=2000+n%100;
    const int lengths[]={31,28,31,30,31,30,31,31,30,31,30,31};
    if(m<1||m>12||d<1||d>lengths[m-1]+(m==2 && y%4==0)) return 0;
    uint32_t days=10957;
    for(int a=2000;a<y;a++) days+=365+(a%4==0);
    for(int a=1;a<m;a++) days+=lengths[a-1]+(a==2 && y%4==0);
    return (days+d-1)*86400u;
}
