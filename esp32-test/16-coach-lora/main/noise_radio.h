#pragma once
#include "noise_stream.h"
#include <atomic>

// Included only in the coach radio translation unit. The BLE task exchanges
// small snapshots. The regular receiver owns the histogram and every SPI call.
namespace {
std::atomic<uint16_t> noise_request{0};
std::atomic<bool> noise_ready{false};
portMUX_TYPE noise_lock=portMUX_INITIALIZER_UNLOCKED;
uint8_t noise_status[NOISE_BYTES]={1};
noise_window_t noise_window;
std::atomic<bool> live_enabled{false};
NoiseStream live_window;
uint8_t live_frame[NF_LIVE_BYTES]={};
uint16_t measuring=0;
uint32_t last_progress=0;

void noise_tick(Module &radio,bool packet,bool failed=false) {
    const uint16_t id=noise_request.load();
    const bool stream=live_enabled.load();
    if(!id && !stream) { live_window.stop(); return; }
    uint32_t now=(uint32_t)(esp_timer_get_time()/1000);
    if(id && !measuring) {
        measuring=id;
        noise_begin(&noise_window,now);
        last_progress=now-250;
    }
    uint8_t state=NF_SAMPLING;
    const uint32_t elapsed=now-noise_window.start;
    uint8_t raw=0;
    if(!failed && !packet && (stream || elapsed<NOISE_MS)) {
        if(radio.SPIreadStream(RADIOLIB_SX126X_CMD_GET_RSSI_INST,&raw,1)!=RADIOLIB_ERR_NONE || !raw) {
            raw=0;
            failed=true;
        }
    }
    uint8_t frame[NF_LIVE_BYTES];
    if(live_window.tick(now,packet,raw,id?&noise_window:nullptr,frame) && stream) {
        portENTER_CRITICAL(&noise_lock);
        memcpy(live_frame,frame,sizeof frame);
        portEXIT_CRITICAL(&noise_lock);
    }
    if(!id) return;
    if(failed) state=NF_ERROR;
    // Leave a guard at the end for RxDone / CRC error on a 25.728 ms packet.
    else if(elapsed>=uint32_t(NOISE_MS)+NF_GUARD_MS) state=NF_DONE;
    if(state==NF_SAMPLING && now-last_progress<250) return;
    last_progress=now;
    uint8_t next[NOISE_BYTES];
    noise_encode(&noise_window,id,state,now,next);
    portENTER_CRITICAL(&noise_lock);
    next[0]=noise_status[0];
    memcpy(noise_status,next,sizeof next);
    if(state!=NF_SAMPLING) {
        measuring=0;
        noise_request.store(0);
    }
    portEXIT_CRITICAL(&noise_lock);
}
}
extern "C" bool coach_noise_request(uint16_t token,uint8_t version) {
    if((version!=1 && version!=3) || !token || !noise_ready.load()) return false;
    portENTER_CRITICAL(&noise_lock);
    const bool accepted=!noise_request.load() && token!=(noise_status[1]|(noise_status[2]<<8));
    if(accepted) {
        memset(noise_status,0,sizeof noise_status);
        noise_status[0]=version; noise_status[1]=(uint8_t)token; noise_status[2]=token>>8;
        noise_status[3]=NF_SAMPLING;
        noise_request.store(token);
    }
    portEXIT_CRITICAL(&noise_lock);
    return accepted;
}
extern "C" void coach_noise_read(uint8_t out[NOISE_BYTES]) {
    portENTER_CRITICAL(&noise_lock);
    memcpy(out,noise_status,NOISE_BYTES);
    portEXIT_CRITICAL(&noise_lock);
}

// Called by the publisher. Only sample while a coach app subscribes.
// The final frame is held until the next one so BLE can retry a busy queue.
extern "C" bool coach_noise_live(bool enabled, uint8_t out[NF_LIVE_BYTES]) {
    live_enabled.store(enabled);
    portENTER_CRITICAL(&noise_lock);
    if(!enabled) live_frame[0]=0;
    memcpy(out,live_frame,NF_LIVE_BYTES);
    portEXIT_CRITICAL(&noise_lock);
    if(!enabled || out[0]!=2) return false;
    const uint32_t end=out[2]|(uint32_t(out[3])<<8)|(uint32_t(out[4])<<16)|(uint32_t(out[5])<<24);
    const uint32_t age=(uint32_t)(esp_timer_get_time()/1000)-end;
    if(age>=NF_PERIOD_MS) return false;
    out[16]=(uint8_t)age;
    out[17]=(uint8_t)(age>>8);
    return true;
}
