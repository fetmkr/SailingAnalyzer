#include "mock.h"
#include "main.cpp"
#include "radio.cpp"
bool loads_init(){return true;}
bool ble_prepare(){return true;}
bool ble_running(){return adv;}
bool loads_start(char k,unsigned n){adv=k=='B';if(adv)assert(n<=61000);return true;}
unsigned loads_counts(){return 0;}
bool loads_stop(){adv=false;return true;}
static void advance(unsigned ms){
    for(unsigned i=0;i<ms;i++){vTaskDelay(1);tick();}
}
static void expect(const char *q){
    if(transcript.find(q)==std::string::npos){
        fprintf(stderr,"Expected %s\n%s",q,transcript.c_str());assert(false);
    }
}
int main(){
    assert(rf::init() && regs[0x08ac]==0x96 && regs[0x740]==0x14 && regs[0x741]==0x24);
    plugged=false;
    start({"Q",60});advance(60100);
    assert(!running && !fault && transcript.empty() && !runs[0].usbStart);
    plugged=true;
    command("results");
    expect("END DONE");expect("p50=-114.0");expect("usb_changes=0");
    command("start 1000");
    advance(50);
    command("rate 15 100");expect("ERROR busy");
    flags=rf::Pre;advance(5);
    flags=rf::Done|rf::Crc;advance(5);
    assert(!reads && !flags);
    auto p=race_make(1,0,NAN,NAN,NAN,0);
    assert(race_pack(fifo,&p));
    flags=rf::Done;advance(3);
    memcpy(fifo,payload17,sizeof fifo);flags=rf::Done;advance(4);
    advance(10);
    command("stop");
    command("rate 15 4");command("rate 17 1");command("events");
    expect("crc=1");expect("no_fix=1");expect("bench17=1");expect("observed_pct=25.0000");
    expect("observed_pct=100.0000");expect(",no_fix,0002,-100.5,-2.25,1,0,0");
    assert(reads==2 && eventCount==3 && !running && !adv);
    transcript.clear();
    command("compare 1");advance(4200);expect("load=GNSS_UART");expect("load=CAN_LISTEN");
    expect("load_empty=1");expect("unavailable=no_input");expect("step=4 load=BASE");expect("END DONE");
    assert(!running && !fault);
    command("bletest 1");advance(3200);
    expect("load=BLE_ADV");expect("p50_before_dB=+10.0 p50_after_dB=+10.0");expect("p50=-104.0");assert(!adv && !running);
    command("bletest 2");advance(2120);assert(adv);
    plugged=false;advance(5);assert(!adv && !running);
    plugged=true;transcript.clear();
    command("start 60");
    for(unsigned i=0;i<capacity+5;i++){flags=rf::Done;advance(3);}
    command("stop");expect("overwritten=5");command("rate 17 1");expect("ERROR need_single");
    command("start 20");advance(3);ioFail=true;advance(3);
    assert(fault && !resetHigh && !running);expect("ERROR poll");
    command("start 20");assert(!running);
    puts("ok: mock SPI startup, offline 60 s, CRC, offset/negative SNR, counts, 4 passive stages, BLE timeout/unplug, ring rollover, SPI fault");
}
