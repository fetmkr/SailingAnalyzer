#include "stats.h"
#include "loads.h"
#include "driver/usb_serial_jtag.h"
#include "esp_timer.h"
#include "esp_mac.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include <cstdio>
#include <cstdarg>
#include <cstring>
#include <algorithm>

#if !CONFIG_IDF_TARGET_ESP32S3 || !CONFIG_BT_NIMBLE_ENABLED || !CONFIG_ESP_CONSOLE_USB_SERIAL_JTAG || !CONFIG_USJ_ENABLE_USB_SERIAL_JTAG || CONFIG_FREERTOS_HZ != 1000
#error "Build only for C42 ESP32-S3 with RX18 defaults"
#endif

namespace {
using namespace rx18;
constexpr unsigned capacity=1536;
Event events[capacity];
Stats runs[4];
Plan current{};
unsigned idx=0, eventCount=0;
uint32_t elapsed[4];
bool bad[4];
bool running=false,fault=false,usbLast=false,prepared=false;
int64_t t0=0,previous=0,checkAt=0;
uint8_t mac[6];
const char *state="IDLE";
bool usb(){return usb_serial_jtag_is_connected();}
int64_t now(){return esp_timer_get_time();}
void say(const char *fmt,...) __attribute__((format(printf,1,2)));
void say(const char *fmt,...){
    if(!usb()) return;
    char buf[512];
    va_list ap; va_start(ap,fmt);
    int n=vsnprintf(buf,sizeof(buf)-1,fmt,ap);
    va_end(ap);
    if(n<0 || n>=int(sizeof(buf))-1) return;
    buf[n++]='\n';
    usb_serial_jtag_write_bytes(buf,n,pdMS_TO_TICKS(30));
}
void status(){
    say("RX18 %s id=%02X%02X phy=922500000,SF7,BW250,CR47,PRE10,IMP13,CRC,BOOST step=%u ms=%lu target_s=%u ble_init=%d adv=%d err=%04X op=%02X st=%02X where=%s",
        state,mac[4],mac[5],idx+1,(unsigned long)elapsed[idx],current.seconds,prepared,
        ble_running(),rf::diag.errors,rf::diag.op,rf::diag.st,rf::diag.where);
}
void result(unsigned i){
    const Stats &s=runs[i];
    char k=current.kinds[i];
    const bool noTraffic=(k=='G'||k=='C') && !s.loadCount;
    say("RESULT step=%u load=%s ms=%lu status=%s n=%lu p50=%.1f p95=%.1f peak=%.1f floor_clip=%lu max_gap_us=%u usb=%d usb_changes=%u activity=%d load_count=%u load_empty=%d",
        i+1,loadName(k),(unsigned long)elapsed[i],bad[i]?"ERROR":(running && i==idx)?"ACTIVE":elapsed[i]<current.seconds*1000?"PARTIAL":"DONE",
        (unsigned long)s.instant.count,s.instant.dbm(50),s.instant.dbm(95),s.instant.dbm(100),
        (unsigned long)s.instant.bins[255],s.maxGapUs,s.usbStart,s.usbChanges,s.activity(),s.loadCount,noTraffic);
    say("PACKETS step=%u pre=%u rx_done=%u crc=%u header=%u timeout=%u len=%u format=%u other=%u field15=%u no_fix=%u simulated=%u bench17=%u seq_gaps=%u uncertain=%u pkt_p50=%.1f hw_rx=%u hw_crc=%u hw_header=%u",
        i+1,s.pre,s.done,s.crc,s.header,s.timeouts,s.wrongSize,s.bad,s.other,s.field,s.noFix,s.sim,s.bench,s.gapMin,s.uncertain,
        s.packet.dbm(50),s.hw.received,s.hw.crc,s.hw.header);
}
void deltas(){
    if(!current.kinds || running || fault || idx<2 || strcmp(state,"DONE")) return;
    const auto &a=runs[0], &b=runs[idx];
    for(unsigned i=1;i<idx;i++){
        const auto &m=runs[i];
        const char *reason="ok";
        if(!m.instant.count || !a.instant.count || !b.instant.count) reason="missing_samples";
        else if(a.usbChanges || m.usbChanges || b.usbChanges ||
                a.usbStart!=m.usbStart || a.usbStart!=b.usbStart) reason="usb_changed";
        else if((current.kinds[i]=='G'||current.kinds[i]=='C') && !m.loadCount) reason="no_input";
        else if(a.activity() || m.activity() || b.activity()) reason="radio_activity";
        else if(a.instant.quantile(50)==255 || b.instant.quantile(50)==255 ||
                m.instant.quantile(50)==255) reason="floor_clipped";
        if(strcmp(reason,"ok")){
            say("DELTA step=%u load=%s unavailable=%s",i+1,loadName(current.kinds[i]),reason);
            continue;
        }
        say("DELTA step=%u load=%s p50_before_dB=%+.1f p50_after_dB=%+.1f p95_before_dB=%+.1f p95_after_dB=%+.1f base_drift_dB=%+.1f",
            i+1,loadName(current.kinds[i]),
            m.instant.dbm(50)-a.instant.dbm(50),m.instant.dbm(50)-b.instant.dbm(50),
            m.instant.dbm(95)-a.instant.dbm(95),m.instant.dbm(95)-b.instant.dbm(95),
            b.instant.dbm(50)-a.instant.dbm(50));
    }
}
void results(){
    if(current.kinds) for(unsigned i=0;i<=idx;i++) result(i);
    deltas();
    say("END %s events=%u overwritten=%u",state,eventCount,eventCount>capacity?eventCount-capacity:0u);
}
void dump(){
    say("event,step,ms,type,irq,rssi_dBm,snr_dB,boat,seq,simulated");
    for(unsigned i=eventCount>capacity?eventCount-capacity:0;i<eventCount && usb();i++){
        auto &e=events[i%capacity];
        if(e.irq&(rf::Crc|rf::Timeout|rf::Header))
            say("%u,%u,%lu,%s,%04X,,,,,",i+1,e.step,(unsigned long)e.ms,label(e.kind),e.irq);
        else
            say("%u,%u,%lu,%s,%04X,%.1f,%.2f,%u,%d,%d",i+1,e.step,(unsigned long)e.ms,
                label(e.kind),e.irq,-0.5*e.rssi,0.25*e.snr,e.boat,e.seq,e.simulated);
        if((i&31)==31) vTaskDelay(1);
    }
    say("END events");
}
void hist(){
    say("step,dBm,instant,packet");
    for(unsigned i=0;i<=idx;i++) for(int b=255;b>=0 && usb();b--){
        auto &s=runs[i];
        if(s.instant.bins[b]||s.packet.bins[b])
            say("%u,%.1f,%lu,%lu",i+1,-0.5*b,(unsigned long)s.instant.bins[b],(unsigned long)s.packet.bins[b]);
    }
    say("END hist");
}
void failure(const char *why){
    running=false; fault=true; bad[idx]=true; state="FAULT";
    rf::trip();
    loads_stop();
    say("ERROR %s",why); status();
}
void beginStep(){
    const char kind=current.kinds[idx];
    if(kind=='B' && !usb()){state="CANCELLED"; bad[idx]=true; return;}
    if(!loads_start(kind,1000*current.seconds+800)){failure("load_start");return;}
    // Equal settling time for every load and start the hardware counters last.
    vTaskDelay(200);
    if(!rf::begin()){failure("begin");return;}
    vTaskDelay(4);
    rf::Frame f{}; uint8_t raw;
    if(!rf::poll(f,raw) || !rf::health(runs[idx].hw)){failure("rx_check");return;}
    if(f.irq){
        auto ev=runs[idx].accept(f,0,idx+1);
        if(ev.kind!=None) events[eventCount++%capacity]=ev;
    }
    usbLast=runs[idx].usbStart=usb();
    state="RUNNING"; running=true;
    previous=t0=now(); checkAt=t0+1000000;
    say("READY step=%u load=%s seconds=%u",idx+1,loadName(kind),current.seconds);
}
void start(Plan p){
    if(running || fault){say("ERROR %s",state);return;}
    if(strchr(p.kinds,'B')){
        if(!usb() || !ble_prepare()){say("ERROR ble_prepare");return;}
        prepared=true;
    }
    current=p; idx=0; eventCount=0;
    memset(runs,0,sizeof runs);
    memset(elapsed,0,sizeof elapsed);
    memset(bad,0,sizeof bad);
    beginStep();
}
void finish(bool cancelled){
    if(!running) return;
    auto &s=runs[idx];
    elapsed[idx]=(now()-t0)/1000;
    running=false;
    if(!rf::health(s.hw) || !rf::stop()){failure("end_rx");return;}
    if(!loads_stop()){failure("load_stop");return;}
    state=cancelled?"STOPPED":"DONE";
    result(idx);
    if(!cancelled && current.kinds[idx+1]){++idx; beginStep();return;}
    deltas();
    say("END %s events=%u overwritten=%u",state,eventCount,eventCount>capacity?eventCount-capacity:0u);
}
void tick(){
    if(!running) return;
    int64_t t=now();
    auto &s=runs[idx];
    bool attached=usb();
    if(attached!=usbLast){usbLast=attached;++s.usbChanges;}
    // Passive measurements work with NMEA power only. BLE tests require USB.
    if(!attached && strchr(current.kinds,'B')){finish(true);return;}
    if(t>=t0+1000000LL*current.seconds){
        s.maxGapUs=std::max(s.maxGapUs,unsigned(t-previous));
        finish(false);return;
    }
    if(current.kinds[idx]=='B' && !ble_running()){failure("adv_stopped");return;}
    if(t-previous<1850) return;
    s.maxGapUs=std::max(s.maxGapUs,unsigned(t-previous));
    previous=t; elapsed[idx]=(t-t0)/1000;
    uint8_t raw;
    rf::Frame f{};
    if(!rf::poll(f,raw)){failure("poll");return;}
    s.observe(raw);
    if(f.irq){
        auto ev=s.accept(f,elapsed[idx],idx+1);
        if(ev.kind!=None) events[(eventCount++)%capacity]=ev;
    }
    s.loadCount=loads_counts();
    if(t>=checkAt){
        checkAt=t+1000000;
        if(!rf::health(s.hw)){failure("health");return;}
    }
}
void rate(unsigned source,unsigned count){
    unsigned rx=0;
    if(running || fault || !current.kinds || current.kinds[1] || !runs[0].rate(source,count,rx)){
        say("ERROR need_single_stopped_run_and_matching_positive_TxDone");return;
    }
    say("RATE source=%u supplied_tx_done=%u rx=%u missed=%u observed_pct=%.4f per_pct=%.4f",
        source,count,rx,count-rx,100.0*rx/count,100.0*(count-rx)/count);
}
bool number(const char *s,unsigned &v){
    v=0;
    if(!*s) return false;
    for(;*s;s++){
        if(*s<'0'||*s>'9'||v>99999) return false;
        v=10*v+(*s-'0');
    }
    return v>0;
}
void command(const char *line){
    if(!strcmp(line,"status")){status();if(running)result(idx);return;}
    if(!strcmp(line,"stop")){if(running)finish(true);else status();return;}
    if(!strcmp(line,"results")){results();return;}
    if(!strcmp(line,"help")){
        say("status | stop | results | events | hist | start 1..3600 | compare 1..300 | bletest 1..60 (BLE ADV 0 dBm) | rate 15|17 TxDone");
        return;
    }
    if(running){say("ERROR busy_use_stop");return;}
    if(!strcmp(line,"events")){dump();return;}
    if(!strcmp(line,"hist")){hist();return;}
    char a[16],b[16],c[16],extra; unsigned n=0,x=0;
    int parts=sscanf(line,"%15s %15s %15s %c",a,b,c,&extra);
    if(parts==3 && !strcmp(a,"rate") && number(b,x) && number(c,n)){rate(x,n);return;}
    Plan p{};
    if(parts==2 && number(b,n) && plan(a,n,p)){start(p);return;}
    say("ERROR command_try_help");
}
void serial(){
    static char line[64];
    static unsigned used;
    static bool invalid;
    if(!usb()){used=0;invalid=false;return;}
    uint8_t data[32];
    int n=usb_serial_jtag_read_bytes(data,sizeof data,0);
    for(int i=0;i<n;i++){
        uint8_t b=data[i];
        if(b=='!' || b==3){used=0;invalid=false;command("stop");continue;}
        if(b=='\r'||b=='\n'){
            line[used]=0;
            if(invalid) say("ERROR invalid_line");
            else if(used) command(line);
            used=0; invalid=false;
        }else if(b>=32 && b<127 && used+1<sizeof line) line[used++]=char(b);
        else invalid=true;
    }
}
}
extern "C" void app_main(){
    usb_serial_jtag_driver_config_t cfg{};
    cfg.tx_buffer_size=8192; cfg.rx_buffer_size=512;
    if(usb_serial_jtag_driver_install(&cfg)!=ESP_OK) return;
    esp_read_mac(mac,ESP_MAC_BASE);
    if(!rf::init() || !loads_init()) failure("init");
    else start({"Q",60});
    for(;;){tick();serial();vTaskDelay(1);}
}
