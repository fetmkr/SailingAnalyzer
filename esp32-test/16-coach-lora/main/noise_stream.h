#pragma once
#include "noise_floor.h"

// The RX task holds the newest samples back until RxDone/CRC can identify
// the preceding 25.728 ms transmission, even across a one-second boundary.
class NoiseStream {
    enum Kind : uint8_t { sample, excluded, packet, error };
    struct Reading { uint32_t t; Kind kind; uint8_t raw; };
    static constexpr unsigned capacity=NF_GUARD_MS+4;
    Reading pending[capacity]{};
    unsigned head=0, used=0;
    noise_window_t w{};
    uint16_t errors=0;
    bool running=false, settling=false;
    uint32_t lastPacket=0;
    static void put16(uint8_t *p, uint16_t x) { p[0]=(uint8_t)x; p[1]=(uint8_t)(x>>8); }

    static void count(noise_window_t &window,const Reading &r) {
        switch(r.kind) {
            case sample: noise_add(&window,r.raw); break;
            case excluded: ++window.removed; break;
            case packet: ++window.packets; break;
            case error: break;
        }
    }

    void advance(uint32_t t, uint8_t *out) {
        uint32_t periods=(t-w.start)/NF_PERIOD_MS;
        if(!periods) return;
        uint32_t end=w.start+periods*NF_PERIOD_MS;
        // Do not pass a partial window off as the next second after a stall.
        if(periods>1) {
            noise_begin(&w,end-NF_PERIOD_MS);
            errors=0;
        }
        out[0]=2;
        out[1]=w.count<NF_MIN_LIVE ? NF_ERROR : 2u*w.bins[255]>=w.count ? NF_CLIPPED : NF_DONE;
        put16(out+2,(uint16_t)end);
        put16(out+4,(uint16_t)(end>>16));
        put16(out+6,w.count);
        out[8]=out[1]==NF_DONE ? noise_percentile(&w,50) : 0;
        out[9]=out[1]==NF_DONE ? noise_percentile(&w,100) : 0;
        put16(out+10,w.removed);
        put16(out+12,w.bins[255]);
        put16(out+14,w.packets);
        put16(out+16,0); // age added when sending
        put16(out+18,errors);
        noise_begin(&w,end);
        errors=0;
    }
public:
    void stop() { running=false; }
    bool tick(uint32_t now,bool irq,uint8_t raw,noise_window_t *manual,uint8_t out[NF_LIVE_BYTES]) {
        if(!running) {
            noise_begin(&w,now);
            head=used=errors=0;
            settling=false;
            running=true;
        }
        out[0]=0;
        if(irq) {
            // If the task was delayed, conservatively discard all queued
            // samples. A signal may have ended before we observed DIO1.
            for(unsigned i=0;i<used;++i) {
                Reading &r=pending[(head+i)%capacity];
                if(r.kind==sample) r.kind=excluded;
            }
            lastPacket=now;
            settling=true;
        }
        while(used && now-pending[head].t>=NF_GUARD_MS) {
            const Reading &r=pending[head];
            advance(r.t,out);
            if(r.kind==error) ++errors;
            count(w,r);
            // Attribute the clean reading by sample time, not by release time.
            if(manual && r.t-manual->start<NOISE_MS) count(*manual,r);
            head=(head+1)%capacity;
            --used;
        }
        if(now-w.start>=NF_GUARD_MS) advance(now-NF_GUARD_MS,out);
        if(settling && now-lastPacket>=6) settling=false;
        if(used<capacity) {
            pending[(head+used)%capacity]={now,irq?packet:!raw?error:settling?excluded:sample,raw};
            ++used;
        } else ++errors;
        return out[0]==2;
    }
};
