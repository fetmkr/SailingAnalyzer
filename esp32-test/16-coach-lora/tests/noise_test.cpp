// Host-only RX task. Exercise the same command, time window and BLE
// notifications as the board without requiring either radio.
#include <cassert>
#include <cstdint>
#include <cstdio>
static int64_t now_us;
static int64_t esp_timer_get_time() { return now_us; }
using portMUX_TYPE=int;
#define portMUX_INITIALIZER_UNLOCKED 0
#define portENTER_CRITICAL(p) (++*(p))
#define portEXIT_CRITICAL(p) (--*(p))
enum { RADIOLIB_SX126X_CMD_GET_RSSI_INST=0x15, RADIOLIB_ERR_NONE=0 };
struct Module {
    unsigned reads=0;
    uint8_t sample=226;
    int result=0;
    int SPIreadStream(int cmd,uint8_t *raw,int len) {
        assert(cmd==0x15 && len==1);
        *raw=sample;
        ++reads;
        return result;
    }
};
#include "../main/noise_radio.h"

static Module chip;
static uint8_t frame[NOISE_BYTES];
static void check(uint8_t state,uint8_t version=1) {
    coach_noise_read(frame);
    assert(noise_lock==0 && frame[0]==version && frame[3]==state);
    if(state!=NF_DONE) for(int i=7;i<NF_LEGACY_BYTES;++i) assert(frame[i]==0);
}
static void collect(int samples,uint8_t code,int interval=2) {
    chip.sample=code;
    for(int i=0;i<samples;++i){
        noise_tick(chip,false);
        now_us+=interval*1000;
    }
}
static void finish(){
    noise_tick(chip,false);
    now_us+=40000;
    noise_tick(chip,false);
}
static unsigned u16(const uint8_t *p) { return p[0]|(p[1]<<8); }
static void check_stream() {
    uint8_t b[NF_LIVE_BYTES];
    assert(!coach_noise_live(true,b));
    now_us=(int64_t(UINT32_MAX)-499)*1000;
    unsigned base=chip.reads;
    collect(400,219);
    collect(1,200); // a real spike that should count
    collect(96,219);
    collect(3,76);  // packet beginning in second 1
    collect(9,76);  // and ending in second 2
    assert(!coach_noise_live(true,b));
    noise_tick(chip,true);
    collect(3,76);  // post-packet settling
    collect(9,213);
    assert(coach_noise_live(true,b));
    assert(b[0]==2 && b[1]==NF_DONE && u16(b+2)==500 && !u16(b+4));
    assert(b[8]==219 && b[9]==200 && u16(b+6)+u16(b+10)==500 && u16(b+10)>0);
    assert(!u16(b+14) && u16(b+16)==42);
    collect(500,213);
    assert(coach_noise_live(true,b));
    assert(b[8]==213 && b[9]==213 && u16(b+14)==1 && u16(b+2)==1500);
    assert(u16(b+6)+u16(b+10)==500 && u16(b+10)>=12);
    // A manual request shares each SPI read and continues after the IRQ.
    assert(chip.reads==base+1021);
    assert(coach_noise_request(25,3));
    collect(20,215);
    assert(chip.reads==base+1041);
    noise_tick(chip,true);
    check(NF_SAMPLING,3);
    collect(480,221);
    assert(coach_noise_live(true,b) && b[1]==NF_DONE && b[8]==221 && u16(b+14)==1);
    for(int second=0;second<9;++second){
        collect(232,221);
        collect(13,70);
        noise_tick(chip,true);
        collect(3,74);
        collect(252,221);
    }
    finish();
    check(NF_DONE,3);
    assert(frame[7]==221 && frame[9]==221 && u16(frame+14)==10);
    assert(u16(frame+12)>190 && u16(frame+12)+u16(frame+5)==5000);
    chip.result=-1;
    collect(520,218);
    assert(coach_noise_live(true,b) && b[1]==NF_ERROR && !b[8] && !b[9] && u16(b+18)>=450);
    chip.result=0;
    collect(500,255);
    assert(coach_noise_live(true,b) && b[1]==NF_CLIPPED && !b[8] && !b[9]);
    assert(!coach_noise_live(false,b));
    base=chip.reads;
    collect(100,179);
    assert(chip.reads==base);
    assert(!coach_noise_live(true,b));
    collect(521,209);
    assert(coach_noise_live(true,b) && b[8]==209 && b[9]==209);
    assert(!coach_noise_live(false,b));
}
int main() {
    check(NF_IDLE);
    assert(!coach_noise_request(1,1));
    noise_ready=true;
    noise_tick(chip,false);
    assert(!chip.reads && !coach_noise_request(0,1));
    assert(coach_noise_request(0x1234,1));
    assert(!coach_noise_request(4,1));
    now_us=(int64_t(UINT32_MAX)-5000)*1000; // wrap millisecond clock
    collect(4700,226);
    check(NF_SAMPLING);
    assert(frame[1]==0x34 && frame[2]==0x12 && frame[4]>=90);
    collect(300,200);
    finish();
    check(NF_DONE);
    assert(frame[4]==100 && (frame[5]+256*frame[6])==5000);
    assert(frame[7]==226 && frame[8]==200 && frame[9]==200 && frame[10]==219 && frame[11]==0);
    assert(!coach_noise_request(0x1234,1));
    noise_tick(chip,false);
    assert(chip.reads==5000);
    assert(coach_noise_request(2,1));
    collect(5000,214);
    noise_tick(chip,false);
    now_us+=25000;
    noise_tick(chip,true);
    now_us+=15000;
    noise_tick(chip,false);
    check(NF_DONE); // late RxDone in the end guard removed only affected readings
    assert(u16(frame+5)<5000 && frame[9]==214);
    assert(coach_noise_request(3,1));
    collect(400,218,25);
    finish();
    check(NF_ERROR);
    assert(coach_noise_request(4,1));
    collect(5000,255);
    finish();
    check(NF_CLIPPED);
    assert(coach_noise_request(5,1));
    collect(1,0);
    check(NF_ERROR);
    assert(coach_noise_request(6,1));
    chip.result=-1;
    collect(1,230);
    check(NF_ERROR);
    chip.result=0;
    assert(coach_noise_request(7,1));
    collect(1000,255);
    collect(4000,219);
    finish();
    check(NF_DONE);
    assert(frame[7]==219 && frame[11]==20);
    assert(coach_noise_request(8,1));
    noise_tick(chip,false,true);
    check(NF_ERROR);
    assert(!coach_noise_request(9,2));
    assert(coach_noise_request(9,3));
    for(int i=0;i<250;++i) {
        collect(20,72);
        noise_tick(chip,true);
    }
    finish();
    check(NF_ERROR,3); // no quiet interval left
    assert(!u16(frame+5) && u16(frame+12)==5000);
    noise_tick(chip,false); // idle before the BLE subscription
    check_stream();
    puts("PASS coach RX noise sampling, BLE frames, guard, clock wrap and failures");
}
