#include "radio.h"
#include "driver/usb_serial_jtag.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include <cstdio>
#include <cstdarg>
#include <cstring>
#include <algorithm>
#if CONFIG_BT_ENABLED || CONFIG_ESP_WIFI_ENABLED || !CONFIG_ESP_CONSOLE_USB_SERIAL_JTAG || CONFIG_FREERTOS_HZ != 1000
#error "USB only"
#endif
extern "C" bool current_init();
extern "C" int sample_mv();
namespace {
using namespace bench;
bool usb(){return usb_serial_jtag_is_connected();}
int64_t now(){return esp_timer_get_time();}
void say(const char *fmt,...){
    char buf[220]; va_list ap; va_start(ap,fmt);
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
void status(){
    if(!rf::failed() && !rf::idle())rf::trip();
    say("PA17 %s 922500000 adc=%d st=%02X err=%04X clamp=%02X last=%s usbStops=%u phase=%s",ok&&!rf::failed()?"IDLE OFF":"FAULT RESET",ok?sample_mv():-1,rf::diag.st,rf::diag.errors,rf::diag.clamp,reason,usbStops,rf::diag.where);
}
bool shot(int id,const Pulse &p){
    reason="pre";
    Measure bg,tx;
    if(!rf::idle() || !measure(bg) || bg.sum<20*bg.n || bg.sum>200*bg.n || aborting()) return false;
    reason="start";
    if(!rf::start(p))return false;
    reason="sampling";
    int64_t start=now();
    const auto st=rf::diag.st;
    vTaskDelay(3);
    const int t0=int(now()-start);
    if(!measure(tx))return false;
    const int t1=int(now()-start);
    if(t1>=cwMs*1000)return false;
    for(;;){
        if(aborting())return false;
        if(p.packet){
            bool done;
            if(!rf::done(done))return false;
            if(done)break;
            if(now()-start>packetDeadlineMs*1000)return false;
        }else if(now()-start>=cwMs*1000)break;
        vTaskDelay(1);
    }
    reason="stop";
    if(!rf::stop(p.packet))return false;
    int64_t end=now();
    next=end+10000;
    if(!rf::idle()||rf::diag.raw!=0x38)return false;
    reason="OK";
    say("S %d %c %u %u %d %lld %lld %d %d %d %d %d %d %d %d %d %d %d %u %u %u %u %u",
        id,p.packet?'L':'C',p.pa.duty,p.pa.hp,p.pa.tx,(long long)start,(long long)end,
        t0,t1,bg.n,bg.sum,bg.sq,bg.lo,bg.hi,tx.sum,tx.sq,tx.lo,tx.hi,
        st,rf::diag.raw,rf::diag.irq,rf::diag.errors,rf::diag.st);
    return true;
}
void command(const char* line){
    if(!strcmp(line,"status")||!strcmp(line,"stop")){status();return;}
    int id,d,h,t; char k,extra;
    if(!ok||rf::failed()||!usb()||sscanf(line,"once %6d %c %3d %3d %3d%c",&id,&k,&d,&h,&t,&extra)!=5 ||
       (k!='C'&&k!='L') || id<1 || !valid(d,h,t)){say("REJECT");return;}
    while(now()<next){if(aborting()){say("STOP");return;}vTaskDelay(1);}
    if(!shot(id,{{uint8_t(d),uint8_t(h),int8_t(t)},k=='L'})){
        // Any loss of host connection stops this shot. Never resume a shot.
        // After confirmed standby a new explicit host command is required.
        if(!rf::failed() && (!strcmp(reason,"usb") || !strcmp(reason,"input"))){
            if((rf::diag.st&0x70)==0x60 && !rf::stop(false))rf::trip();
            if(!rf::failed() && rf::idle()){
                next=now()+100000;
                say("STOP %s",reason);
                return;
            }
        }
        rf::trip(); say("FAULT %s %s %u %u",reason,rf::diag.where,rf::diag.op,rf::diag.errors);
    }
}
}
extern "C" void app_main(){
    ok=rf::init() && current_init();
    if(!ok)rf::trip();
    usb_serial_jtag_driver_config_t cfg{};
    cfg.tx_buffer_size=4096; cfg.rx_buffer_size=512;
    if(usb_serial_jtag_driver_install(&cfg)!=ESP_OK){rf::trip();return;}
    char line[56];unsigned n=0;bool invalid=false;
    for(;;){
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
