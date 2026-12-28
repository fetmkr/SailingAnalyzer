#pragma once
#include <stdint.h>
#include <string.h>
#include <stdlib.h>
#include <stdbool.h>

// SE868SY-D, 1VV0301544 rev 7, sections 3.1 & 3.3. Only NAVRATE may be changed.
#define TELIT_VERSION_GET "$PTWSVER,GET,TELIT*57\r\n"
#define TELIT_BANDS_GET "$PTWSMODE,CONST,GET*10\r\n"
#define TELIT_RATE_GET "$PTWSMODE,NAVRATE,GET*0E\r\n"
#define TELIT_RATE_10 "$PTWSMODE,NAVRATE,SET,10*37\r\n"
typedef struct {
    char version[56], bands[92];
    unsigned hz, rejected, seen, identified;
    uint32_t last_l1,last_l5;
    bool l1,l5;
} telit_status_t;

static inline void telit_copy(char *dest,size_t n,const char *s)
{
    size_t len=strlen(s);
    if(len && len<n && strspn(s,"0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ_.,/-+ ")==len)
        memcpy(dest,s,len+1);
}

// Only GPGSV records with a separate signal ID and nonzero C/N0 for a
// GPS satellite qualify. A configured band or an empty GSV is not a lock.
static inline void telit_gsv(telit_status_t *t,const char *s,uint32_t ms)
{
    ++t->seen;
    const char *field[21];
    unsigned n=0;
    for(const char *p=s; *p; ++p) {
        if(*p!=',') continue;
        if(n==21) return;
        field[n++]=p+1;
    }
    if(n<8 || n%4) return;
    const char *id=field[n-1];
    if(!id[0] || id[1]) return;
    ++t->identified;
    for(unsigned i=3;i+4<n;i+=4) {
        char *end;
        long prn=strtol(field[i],&end,10);
        if(*end!=',' || prn<1 || prn>32) continue;
        long snr=strtol(field[i+3],&end,10);
        if(*end!=',' || snr<=0 || snr>99) continue;
        if(*id=='1') {t->last_l1=ms;t->l1=true;}
        if(*id=='7'||*id=='8') {t->last_l5=ms;t->l5=true;}
    }
}
static inline void telit_status_line(telit_status_t *t,const char *s,uint32_t ms)
{
    if(!strncmp(s,"$PTWSVER,TELIT,",15)) telit_copy(t->version,sizeof t->version,s+15);
    else if(!strncmp(s,"$PTWSMODE,CONST,",16)) telit_copy(t->bands,sizeof t->bands,s+16);
    else if(!strncmp(s,"$PTWSMODE,NAVRATE,",18)) {
        char *end;
        long hz=strtol(s+18,&end,10);
        if(!*end && (hz==1 || hz==2 || hz==5 || hz==10 || hz==25)) t->hz=(unsigned)hz;
    } else if(!strncmp(s,"$PTWSMODE,ERROR",15) || !strncmp(s,"$PTWSVER,ERROR",14) ||
              !strncmp(s,"$PTWSNOSUPPORT",14) || !strncmp(s,"$PTWSCHECKSUM",13)) ++t->rejected;
    else if(!strncmp(s,"$GPGSV,",7)) telit_gsv(t,s,ms);
}


// Only configure a confirmed V50 with a valid readback. Never replace the
// constellation mask, change the baud rate or request a nonvolatile save.
static inline const char *telit_probe(telit_status_t *t,unsigned step,bool change_rate)
{
    if(!change_rate) {
        if(step>=6) return NULL;
        switch(step%3) {
        case 0: return t->version[0]?NULL:TELIT_VERSION_GET;
        case 1: return t->bands[0]?NULL:TELIT_BANDS_GET;
        default: return t->hz?NULL:TELIT_RATE_GET;
        }
    }
    switch(step) {
    case 0: return TELIT_VERSION_GET;
    case 1: return TELIT_BANDS_GET;
    case 2: return TELIT_RATE_GET;
    case 3: if(!t->version[0]) return TELIT_VERSION_GET;
            if(!t->bands[0]) return TELIT_BANDS_GET;
            if(!t->hz) return TELIT_RATE_GET;
            break;
    case 4:
    case 7:
        // A cold receiver may miss the first queries. Retry the requested
        // rate once on a confirmed mismatch. OK is not a rate readback.
        if(!t->version[0]) return TELIT_VERSION_GET;
        if(!t->bands[0]) return TELIT_BANDS_GET;
        if(!t->hz) return TELIT_RATE_GET;
        if(!strncmp(t->version,"V50-",4) && t->hz!=10) {
            t->hz=0;
            t->bands[0]=0;
            return TELIT_RATE_10;
        }
        break;
    case 5: case 8: return TELIT_RATE_GET;
    case 6: case 9: return TELIT_BANDS_GET;
    case 10: if(!t->hz) return TELIT_RATE_GET;
             if(!t->bands[0]) return TELIT_BANDS_GET;
             break;
    }
    return NULL;
}
