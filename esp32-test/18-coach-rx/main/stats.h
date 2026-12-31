#pragma once
#include "race_geo.h"
#include "radio.h"
#include <stdint.h>
#include <string.h>

namespace rx18 {
struct Histogram {
    uint32_t count,bins[256];
    void add(uint8_t raw){++count; ++bins[raw];}
    // Chip values are encoded in *negative* half-dBm. Nearest rank, weak first.
    int quantile(unsigned pct) const {
        if(!count || !pct || pct>100) return -1;
        uint32_t left=(uint64_t(count)*pct+99)/100;
        for(int i=255;i>=0;--i){
            if(left<=bins[i]) return i;
            left-=bins[i];
        }
        return -1;
    }
    double dbm(unsigned pct) const {
        const int raw=quantile(pct);
        return raw<0 ? NAN : -0.5*raw;
    }
};

enum Kind : uint8_t {None, Good, NoFix, Bench, CRC, BadHeader, TimedOut, WrongLen, BadFormat, Other};
inline const char *label(Kind k){
    static const char *const names[]={"none","field","no_fix","bench17","crc","header","timeout","length","format","other_boat"};
    return names[k];
}
struct Event {
    uint32_t ms;
    uint16_t irq;
    uint8_t step;
    Kind kind;
    uint8_t rssi;
    int8_t snr,seq;
    uint8_t boat,simulated;
};
constexpr uint8_t payload17[]={0,0x55,0xaa,0x55,0xaa,0xff,0x42,0x20,0x13,0x08,0x14,0x16,0x17};
static_assert(RACE_BYTES==13 && sizeof(payload17)==RACE_BYTES);
struct Stats {
    Histogram instant,packet;
    unsigned pre,done,crc,header,timeouts,wrongSize,bad,other;
    unsigned field,noFix,sim,bench,uncertain,gapMin,prevSeq,prevMs;
    unsigned maxGapUs,usbChanges,loadCount;
    bool usbStart;
    rf::Counters hw;
    void observe(uint8_t raw){instant.add(raw);}
    Event accept(const rf::Frame &f,uint32_t ms,uint8_t step){
        Event e{ms,f.irq,step,None,f.rssi,f.snr,-1,0,0};
        if(f.irq&rf::Pre) ++pre;
        if(f.irq&rf::Done) ++done;
        if(f.irq&rf::Header) ++header;
        if(f.irq&rf::Crc) ++crc;
        if(f.irq&rf::Timeout) ++timeouts;
        if(f.irq&rf::Crc) e.kind=CRC;
        else if(f.irq&rf::Header) e.kind=BadHeader;
        else if(f.irq&rf::Timeout) e.kind=TimedOut;
        else if(!(f.irq&rf::Done)) return e;
        else if(f.len!=RACE_BYTES){++wrongSize; e.kind=WrongLen;}
        else if(!memcmp(f.data,payload17,sizeof payload17)){
            ++bench; e.kind=Bench; packet.add(f.rssi);
        } else {
            race_fix_t p{};
            if(!race_unpack(f.data,f.len,&p)){++bad; e.kind=BadFormat; return e;}
            e.seq=p.sequence; e.boat=p.boat; e.simulated=p.simulated;
            if(p.boat!=1){++other; e.kind=Other; return e;}
            if(field){
                const unsigned step8=(p.sequence+8u-prevSeq)&7u;
                if(!step8 || ms-prevMs>=8000) ++uncertain;
                else gapMin+=step8-1;
            }
            ++field;
            sim+=p.simulated;
            packet.add(f.rssi);
            prevSeq=p.sequence; prevMs=ms;
            e.kind=p.lat==GEO_NA ? NoFix : Good;
            if(e.kind==NoFix) ++noFix;
        }
        return e;
    }
    // Only for a matched, isolated TX window with no retransmissions.
    // Never turn unobserved 1 Hz slots or modulo-8 gaps into a PER denominator.
    bool rate(unsigned source,unsigned txDone,unsigned &received) const {
        if(!txDone || (source!=15 && source!=17) || !instant.count) return false;
        received=source==15?field:bench;
        return received<=txDone;
    }
    bool activity() const {
        return pre || done || crc || header || timeouts || hw.received || hw.crc || hw.header;
    }
};
struct Plan {const char *kinds; unsigned seconds;};
inline bool plan(const char *mode,unsigned secs,Plan &p){
    if(!secs || secs>3600) return false;
    if(!strcmp(mode,"start")) p={"Q",secs};
    else if(!strcmp(mode,"compare") && secs<=300) p={"QGCQ",secs};
    else if(!strcmp(mode,"bletest") && secs<=60) p={"QBQ",secs};
    else return false;
    return true;
}
inline const char *loadName(char c){
    switch(c){
        case 'G': return "GNSS_UART";
        case 'C': return "CAN_LISTEN";
        case 'B': return "BLE_ADV";
        default: return "BASE";
    }
}
}
