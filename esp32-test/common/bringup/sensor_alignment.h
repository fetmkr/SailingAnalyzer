#pragma once
#include "heading_session.h"

// CEVA 1000-3927 v1.17 §4, SH-2 v1.9 §§4.3.4 and 6.3.3-7.
// Only system orientation may be written. Neither DCD nor per-sensor records.
enum { HC_ORIENTATION=0x2d3e, HC_Q30=1073741824, HC_NO_ANGLE=32767 };
typedef struct { int32_t x,y,z,w; } hc_orientation_t;
_Static_assert(sizeof(hc_orientation_t)==16,"four Q30 words");
static inline hc_orientation_t hc_mapping(int angle10)
{
    // A positive heading correction turns the reported bow toward starboard.
    // A sensor->body mapping of +d around local +Y means the body bow -Z
    // projects into sensor axes as (+sin d,0,-cos d).
    double half=angle10*(3.141592653589793/3600.0);
    return (hc_orientation_t){0,(int32_t)llround(sin(half)*HC_Q30),0,
                               (int32_t)llround(cos(half)*HC_Q30)};
}

static inline int16_t hc_angle(hc_orientation_t q)
{
    // SH-2 section 4.3.4: an all-zero default record is also identity.
    if (!q.x && !q.y && !q.z && !q.w) return 0;
    // Never replace an unknown tilt/multi-axis factory or legacy transform.
    if (q.x || q.z || fabs(hypot(q.y,q.w)/HC_Q30-1)>0.000001) return HC_NO_ANGLE;
    double degrees=atan2((double)q.y,(double)q.w)*(360.0/3.141592653589793);
    return hc_difference(hc_tenths((float)degrees),0);
}

// FRS words are little endian (ESP32-S3). No values are cached in board NVS.
typedef struct {
    bool reading,writing,empty,final_words;
    int result;
    unsigned count;
    hc_orientation_t record;
} hc_frs_t;
static inline void hc_frs_response(hc_frs_t *f,const uint8_t *p,unsigned n)
{
    if (!n || f->result!=-1) return;
    if (f->writing && n>=4 && p[0]==0xf5) {
        // 8 = validation only. Still wait for completion (3).
        if (p[1]==8 || (f->final_words && p[1]==0)) return;
        f->result=p[1];
    } else if (f->reading && n>=16 && p[0]==0xf3 && hc_read(p+12)==HC_ORIENTATION) {
        unsigned words=p[1]>>4, status=p[1]&15;
        if (status==5 && !words && !f->count && !hc_read(p+2)) {
            f->empty=true; f->record=hc_mapping(0); f->result=3;
        } else if ((status!=0 && status!=3) || words>2 ||
                   hc_read(p+2)!=f->count || words+f->count>4) f->result=-2;
        else {
            memcpy((uint8_t*)&f->record+4*f->count,p+4,4*words);
            f->count+=words;
            if (status==3) f->result=f->count==4?3:-2;
        }
    }
}
