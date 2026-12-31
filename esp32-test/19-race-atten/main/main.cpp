#include "radio.h"
#include "attend.h"
#include "driver/usb_serial_jtag.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include <cstdio>
#include <cstdarg>
#include <cstring>
#include <algorithm>
#if !CONFIG_BT_NIMBLE_ENABLED || !CONFIG_ESP_CONSOLE_USB_SERIAL_JTAG || CONFIG_FREERTOS_HZ != 1000
#error "USB with BLE"
#endif
extern "C" bool current_init();
extern "C" int sample_mv();
namespace {

bool usb(){return usb_serial_jtag_is_connected();}
int64_t now(){return esp_timer_get_time();}
void say(const char *fmt,...){
    char buf[450]; va_list ap; va_start(ap,fmt);
    int n=vsnprintf(buf,sizeof(buf)-2,fmt,ap); va_end(ap);
    if(n<0 || n>=int(sizeof(buf))-2 || !usb())return;
    buf[n++]='\n';
    usb_serial_jtag_write_bytes(buf,n,pdMS_TO_TICKS(10));
}
struct Measure { int n=0,sum=0,sq=0,lo=10000,hi=0; };
const char *reason="BOOT";
unsigned usbStops=0;
bool aborting(){
    uint8_t b;
    if(rf::failed()){reason="timer";return true;}
    if(!usb()){reason="usb";++usbStops;return true;}
    if(usb_serial_jtag_read_bytes(&b,1,0)>0){reason="input";return true;}
    return false;
}
// Same CPU load and sampling for both windows. LED stays off. 12 groups of 16.
bool measure(Measure& m){
    for(int i=0;i<12;i++){
        if(aborting())return false;
        for(int j=0;j<16;j++){
            int v=sample_mv();
            if(v<5||v>380){reason="adc";return false;}
            m.n++;m.sum+=v;m.sq+=v*v;m.lo=std::min(m.lo,v);m.hi=std::max(m.hi,v);
        }
        vTaskDelay(1);
    }
    return m.n==192;
}
bool ok=false;
int64_t next=0;
unsigned total=0,skips=0,lastRun=0,lastSeq=0;
void status(){
    if(!rf::failed() && !rf::idle())rf::trip();
    say("TX19 %s id=839C phy=922500000,SF7,BW250,CR47,PRE10,IMP9,CRC dbm=8 adc=%d st=%02X err=%04X sent=%u busy=%u last=%s phase=%s %s",
        ok&&!rf::failed()?"OFF":"FAULT",ok?sample_mv():-1,rf::diag.st,rf::diag.errors,total,skips,reason,rf::diag.where,link_info());
}
bool shot(unsigned r,unsigned db,unsigned s){
    Measure bg,tx;
    unsigned peak,n;
    reason="pre";
    if(!rf::idle() || !measure(bg) || bg.sum<15*bg.n || bg.sum>320*bg.n || aborting())return false;
    reason="lbt";
    if(!rf::prepare(r,db,s,peak,n) || aborting())return false;
    if(peak<=130){
        ++skips;reason="occupied";
        say("SKIP run=%u db=%u seq=%u peak2=%u n=%u %s",r,db,s,peak,n,link_info());
        return rf::idle();
    }
    reason="tx";
    if(!rf::start())return false;
    int64_t start=now();
    vTaskDelay(2);
    if(!measure(tx))return false;
    int dt=int(now()-start);
    for(;;){
        bool done=false;
        if(aborting() || !rf::done(done) || now()-start>45000)return false;
        if(done)break;
        vTaskDelay(1);
    }
    int elapsed=int(now()-start);
    if(!rf::stop(true) || !rf::idle() || rf::diag.raw!=0x38)return false;
    reason="OK";++total;
    say("TX run=%u db=%u seq=%u us=%lld dur=%d irq=%u err=%u st=%02X peak2=%u n=%u idle_mv=%.2f tx_mv=%.2f max_mv=%d sample_us=%d %s",
        r,db,s,(long long)start,elapsed,rf::diag.irq,rf::diag.errors,rf::diag.st,peak,n,
        double(bg.sum)/bg.n,double(tx.sum)/tx.n,tx.hi,dt,link_info());
    return true;
}
void command(const char* line){
    if(!strcmp(line,"status")||!strcmp(line,"stop")){status();return;}
    unsigned r,d,s;char extra;
    if(!ok || rf::failed() || !usb() || !link_ready() || now()<next ||
       sscanf(line,"fire %5u %2u %3u%c",&r,&d,&s,&extra)!=3 || !r || r>65535 ||
       d<30 || d>80 || !s || s>200 || (lastRun==r && s<=lastSeq)){
        say("REJECT");return;
    }
    lastRun=r;lastSeq=s;next=now()+900000;
    if(!shot(r,d,s)){
        rf::trip();say("FAULT %s %s op=%u err=%u",reason,rf::diag.where,rf::diag.op,rf::diag.errors);
    }
}
}
extern "C" void app_main(){
    ok=rf::init() && current_init() && link_start();
    if(!ok)rf::trip();
    usb_serial_jtag_driver_config_t cfg{};
    cfg.tx_buffer_size=4096; cfg.rx_buffer_size=512;
    if(usb_serial_jtag_driver_install(&cfg)!=ESP_OK){rf::trip();return;}
    char line[56];unsigned n=0;bool invalid=false;
    int64_t tick=0;
    for(;;){
        if(ok && now()>=tick){link_tick(now()/1000,nullptr);tick=now()+250000;}
        uint8_t b;
        if(!usb()){n=0;invalid=false;vTaskDelay(2);continue;}
        if(usb_serial_jtag_read_bytes(&b,1,pdMS_TO_TICKS(3))!=1)continue;
        if(b=='!'||b==3){invalid=false;n=0;status();continue;}
        if(b=='\n'){line[n]=0;if(!invalid && n)command(line);n=0;invalid=false;}
        else if(b=='\r')continue;
        else if(b>=32 && b<127 && n+1<sizeof line)line[n++]=char(b);
        else invalid=true;
    }
}
