#include "radio.h"
#include "attend.h"
#include "c42_pins.h"
#include "driver/usb_serial_jtag.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include <cstdio>
#include <cstdarg>
#include <cstring>
#include <algorithm>
#if !CONFIG_BT_NIMBLE_ENABLED || !CONFIG_ESP_CONSOLE_USB_SERIAL_JTAG || CONFIG_FREERTOS_HZ != 1000
#error "Requires NimBLE and native USB, 1 ms ticks"
#endif
namespace {
uint32_t ms(){return esp_timer_get_time()/1000;}
bool usb(){return usb_serial_jtag_is_connected();}
bool ok,logging;
unsigned missedUSB,usbDips,usbGap;
void say(const char *fmt,...) __attribute__((format(printf,1,2)));
void say(const char *fmt,...){
    if(usbGap>=250)return;
    char buf[520];
    va_list ap;va_start(ap,fmt);
    int n=vsnprintf(buf,sizeof buf-1,fmt,ap);va_end(ap);
    if(n<=0 || n>=int(sizeof buf)-1){++missedUSB;return;}
    buf[n++]='\n';
    if(usb_serial_jtag_write_bytes(buf,n,2)!=n)++missedUSB;
}
struct Trial {
    unsigned run,db,received,sent,pre,crc,head,other,dupes,done,lastSeq,miss,longest;
    bool seen[201];
    uint32_t last;
    uint8_t sig;
    int8_t snr;
} a;
rf::Counters hw{};
uint32_t start,prev,reportAt,sampleAt;
unsigned maxGap;
uint8_t inst[150];
unsigned count;
void fault(){
    ok=false;logging=false;rf::trip();
    say("FAULT where=%s op=%u err=%u st=%02X",rf::diag.where,rf::diag.op,rf::diag.errors,rf::diag.st);
}
void status(){
    say("RX20 %s id=83C4 phy=922500000,SF7,BW250,CR47,PRE10,IMP9,CRC,BOOST run=%u db=%u ms=%lu rx=%u tx=%u pre=%u done=%u crc=%u hdr=%u other=%u dup=%u hw=%u hwcrc=%u hwhdr=%u err=%u usb_drop=%u gap_ms=%u dips=%u %s",
        ok?(logging?"LOG":"LISTEN"):"FAULT",a.run,a.db,(unsigned long)ms(),a.received,a.sent,a.pre,a.done,a.crc,a.head,a.other,a.dupes,
        hw.received,hw.crc,hw.header,rf::diag.errors,missedUSB,maxGap,usbDips,link_info());
}
unsigned get16(const uint8_t *b){return b[0]+256u*b[1];}
void put(uint8_t *b,unsigned v){b[0]=v;b[1]=v>>8;}
void ble(){
    uint8_t b[20]={1,uint8_t((ok?1:0)|(a.received?2:0)),1,uint8_t((a.sig+1)/2),uint8_t(a.snr)};
    put(b+5,a.received?std::min(65534u,unsigned(ms()-a.last)/100):65535);
    put(b+7,a.received);put(b+9,std::max(a.sent,a.received));
    b[11]=std::min(255u,a.longest);
    memset(b+12,255,8);
    link_tick(ms(),b);
}
void event(const rf::Frame &f,uint8_t level,uint32_t t){
    const auto *b=f.data;
    unsigned seq=get16(b+6);
    const char *kind="IRQ";
    if(f.irq&rf::Pre){++a.pre;kind="PRE";}
    if(f.irq&rf::Done)++a.done;
    if(f.irq&rf::Crc){++a.crc;kind="CRC";}
    if(f.irq&rf::Header){++a.head;kind="HDR";}
    if(f.irq&rf::Timeout)kind="TIMEOUT";
    if((f.irq&rf::Done) && !(f.irq&(rf::Crc|rf::Header|rf::Timeout))){
        if(f.len!=9 || b[0]!=0 || b[1]!=0x41 || b[2]!=0x54 || get16(b+3)!=a.run ||
           b[5]!=a.db || !seq || seq>200 || b[8]!=0xa5){++a.other;kind="OTHER";}
        else if(a.seen[seq]){++a.dupes;kind="DUP";}
        else{
            a.seen[seq]=true;++a.received;a.last=t;a.sig=f.signal;a.snr=f.snr;
            a.lastSeq=seq;kind="RX";
        }
    }
    say("%s run=%u db=%u seq=%u ms=%lu irq=%u pkt2=%u sig2=%u snr4=%d inst2=%u len=%u",
        kind,a.run,a.db,seq,(unsigned long)t,f.irq,f.rssi,f.signal,f.snr,level,f.len);
}
void flush(){
    if(!count)return;
    // Whole 0.5 dB codes in chronological order, including packet energy.
    const char *hex="0123456789ABCDEF";char out[301];
    for(unsigned i=0;i<count;i++){out[2*i]=hex[inst[i]>>4];out[2*i+1]=hex[inst[i]&15];}
    out[count*2]=0;
    say("I run=%u ms=%lu n=%u raw=%s",a.run,(unsigned long)ms(),count,out);
    count=0;
}
void command(const char *line){
    if(!strcmp(line,"status")){status();return;}
    if(!strcmp(line,"stop")){
        if(logging){flush();if(!rf::health(hw)){fault();return;}}
        logging=false;status();return;
    }
    unsigned r,d,s,slot;char extra;
    if(ok && !logging && sscanf(line,"begin %5u %2u%c",&r,&d,&extra)==2 && r && r<=65535 && d>=30 && d<=80){
        if(!rf::stop() || !rf::begin()){fault();return;}
        a={};a.run=r;a.db=d;hw={};usbDips=missedUSB=maxGap=count=0;
        start=prev=reportAt=sampleAt=ms();logging=true;status();return;
    }
    if(logging && sscanf(line,"sent %5u %3u %3u%c",&r,&s,&slot,&extra)==3 && r==a.run && s && s<=200 && slot>0 && slot<=200 && s==a.sent+1){
        // Host acknowledges only SX1262 TxDone slots, in chronological order.
        a.sent=s;
        if(a.seen[slot])a.miss=0;
        else ++a.miss;
        a.longest=std::max(a.longest,a.miss);
        return;
    }
    say("REJECT");
}
}
extern "C" void app_main(){
    gpio_set_direction(C42_CAN_TX,GPIO_MODE_INPUT);
    gpio_set_pull_mode(C42_CAN_TX,GPIO_PULLUP_ONLY);
    ok=rf::init() && link_start() && rf::begin();
    if(!ok)rf::trip();
    usb_serial_jtag_driver_config_t cfg{};
    cfg.tx_buffer_size=8192;cfg.rx_buffer_size=512;
    if(usb_serial_jtag_driver_install(&cfg)!=ESP_OK){rf::trip();return;}
    char line[64];unsigned n=0;bool bad=false;
    uint32_t lastBle=ms()-250,online=ms();
    for(;;){
        uint32_t t=ms();
        // A transient missing USB SOF must not silently end RX acquisition.
        if(usb()){online=t;usbGap=0;}
        else {if(!usbGap)++usbDips;usbGap=t-online;}
        if(logging && (usbGap>=250 || t-start>230000)){logging=false;count=n=0;}
        if(ok){
            rf::Frame f{};uint8_t v=0;
            if(!rf::poll(f,v)){fault();continue;}
            if(logging){
                maxGap=std::max(maxGap,unsigned(t-prev));prev=t;
                if(f.irq)event(f,v,t);
                inst[count++]=v;
                if(t-sampleAt>=100 || count>=sizeof inst){flush();sampleAt=t;}
            }
            if(t-reportAt>=1000){
                if(!rf::health(hw)){fault();continue;}
                if(logging)status();
                reportAt=t;
            }
            if(t-lastBle>=250){ble();lastBle=t;}
        }
        uint8_t b;
        for(int k=0;k<64 && usb_serial_jtag_read_bytes(&b,1,0)==1;k++){
            if(b=='\n'){line[n]=0;if(!bad && n)command(line);n=0;bad=false;}
            else if(b=='\r')continue;
            else if(b>=32 && b<127 && n+1<sizeof line)line[n++]=b;
            else bad=true;
        }
        vTaskDelay(1);
    }
}
