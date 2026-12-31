#include "radio.h"
#include "driver/usb_serial_jtag.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include <cstdarg>
#include <cstdio>
#include <cstring>

#if CONFIG_BT_ENABLED || CONFIG_ESP_WIFI_ENABLED || !CONFIG_ESP_CONSOLE_USB_SERIAL_JTAG || CONFIG_FREERTOS_HZ != 1000
#error "USB-only bench, no Wi-Fi or Bluetooth, 1 ms tick required"
#endif

namespace {
using namespace bench;
Plan plan=Plan::Eight;
bool active=false,on=false;
int seq=0;
int64_t deadline=0;
char line[32]{};
unsigned used=0;
bool reject=false;
const char *last="BOOT";
int64_t now(){return esp_timer_get_time()/1000;}
bool usb(){return usb_serial_jtag_is_connected();}
void logline(const char *fmt,...) {
    if(!usb()) return;
    char buf[196];
    va_list ap;
    va_start(ap,fmt);
    int n=vsnprintf(buf,sizeof(buf)-2,fmt,ap);
    va_end(ap);
    if(n<0 || n>=int(sizeof(buf))-2) return;
    buf[n++]='\r'; buf[n++]='\n';
    usb_serial_jtag_write_bytes(buf,n,0);
}
void status() {
    if(!active && !rf::failed() && !rf::idle()) rf::trip();
    auto &d=rf::diag;
    logline("DIRECT17 %s 922500000 Hz USB ONLY last=%s n=%d ocp=%02X clamp=%02X st=%02X err=%04X phase=%s op=%02X",
            rf::failed()?"FAULT RESET LOW":on?"TX":active?"GAP":"IDLE OFF",
            last,seq,d.raw,d.clamp,d.st,d.errors,d.where,d.op);
}
void cancel(const char *reason,bool fatal=false){
    if(fatal || (on && !rf::stop(false))) rf::trip();
    active=on=false; last=reason; deadline=now()+250;
    status();
}
void command(){
    if(!strcmp(line,"stop")) { cancel("STOP"); return; }
    if(!strcmp(line,"status")) { status(); return; }
    if(!strcmp(line,"help")) { logline("50 ohm attenuator ONLY. status | check8 | compare | stop | !"); return; }
    if(strcmp(line,"check8") && strcmp(line,"compare")) {logline("ERR syntax");return;}
    if(active || rf::failed() || now()<deadline || !usb()) { logline("ERR inhibited");return;}
    plan=strcmp(line,"compare")==0?Plan::Compare:Plan::Eight;
    active=true; seq=0; deadline=now(); last="START";
    logline("%lld START %s count=%d",now(),line,count(plan));
}
void step(){
    if(!active) return;
    if(rf::failed()) { cancel("GUARD",true);return; }
    if(!usb()) {cancel("USB"); return;}
    auto p=pulse(plan,seq);
    if(on) {
        if(p.packet){
            bool sent=false;
            if(!rf::done(sent) || (!sent && now()>=deadline)){cancel("IRQ",true);return;}
            if(!sent) return;
        } else if(now()<deadline) return;
        if(!rf::stop(p.packet)){cancel("OFF_FAIL",true);return;}
        on=false;
        const auto at=now();
        ++seq;
        logline("%lld OFF n=%d irq=%04X err=%04X",at,seq,rf::diag.irq,rf::diag.errors);
        deadline=at+quietMs;
        if(seq==count(plan)){ active=false;last="DONE";status(); }
        return;
    }
    if(now()<deadline) return;
    if(!rf::start(p)){cancel("START_FAIL",true); return;}
    on=true;
    const auto at=now();
    deadline=at+(p.packet?packetDeadlineMs:cwMs);
    logline("%lld ON n=%d round=%d kind=%s profile=%c set=%u pa=%u,%u,%u ocp=%02X st=%02X",
        at,seq+1,p.round,p.packet?"LoRa":"CW",p.profile,p.requested,
        p.pa.duty,p.pa.hp,p.pa.tx,rf::diag.raw,rf::diag.st);
}
}
extern "C" void app_main(){
    if(!rf::init()) rf::trip();
    usb_serial_jtag_driver_config_t cfg{};
    cfg.tx_buffer_size=8192; cfg.rx_buffer_size=512;
    if(!usb_serial_jtag_is_driver_installed() &&
       usb_serial_jtag_driver_install(&cfg)!=ESP_OK) {rf::trip();return;}
    bool prev=false;
    for(;;){
        const bool online=usb();
        if(online!=prev){
            prev=online; used=0; reject=false;
            if(!online && active) cancel("USB");
            if(online) status();
        }
        uint8_t buf[64];
        int n=usb_serial_jtag_read_bytes(buf,sizeof(buf),0);
        if(online) for(int i=0;i<n;i++){
            uint8_t c=buf[i];
            if(c==3 || c=='!'){used=0;reject=false;cancel("STOP");break;}
            if(c=='\n'||c=='\r'){
                line[used]=0;
                if(reject) logline("ERR syntax");
                else if(used) command();
                used=0;reject=false;
            } else if(c<32 || c>126 || used>=sizeof(line)-1) reject=true;
            else if(!reject) line[used++]=char(c);
        }
        step();
        vTaskDelay(1);
    }
}
