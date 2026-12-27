#include "range_test.h"
#include "range_packet.h"
#include "lora_range.h"
#include "gps.h"
#include "hlog.h"
#include "display.h"
#include "ble.h"
#include "esp_mac.h"
#include "esp_random.h"
#include "esp_timer.h"
#include "nvs.h"
#include <cstdio>
#include <cstring>
#include <cstdarg>
#include <cstdlib>
#include <sys/time.h>

namespace rangetest {
namespace {
Hooks hooks{};
uint8_t mode=0, profile=0; // normal / range TX / range RX
int requestedPower=8, peakGain=2;
uint16_t node=0, peer=0;
uint32_t bootId=0, session=0, peerSession=0, sequence=0;
uint32_t sent=0, acked=0, timeout=0, txErrors=0, busy=0, logDrops=0;
uint32_t lastRx=0, nextTx=0, ackDeadline=0, ackDue=0, trackAt=0, sessionId=0;
uint32_t airUs=0, periodMs=2000;
bool active=false, waiting=false, inFlight=false, ackPending=false;
int16_t lastRssi=0, forwardRssi=0;
int8_t lastSnr=0, forwardSnr=0;
bool haveForward=false;
int64_t utcAnchor=0;
uint32_t utcAnchorAt=0;
Packet pendingAck{}, lastPeer{};
Reception reception{};
uint32_t nowMs() { return uint32_t(esp_timer_get_time()/1000); }
int8_t appliedPower() { return limitedPower(requestedPower,float(peakGain)); }
unsigned caseNumber() { return testCaseNumber(profile,requestedPower); }
const char* role() { return mode==1 ? "TX" : mode==2 ? "RX" : "NORMAL"; }
void say(const char* format, ...) {
    char line[192]; va_list args; va_start(args,format); vsnprintf(line,sizeof line,format,args); va_end(args);
    printf("[RANGE] %s\n",line); ble::controlSay(line);
}
void save() {
    nvs_handle_t h;
    esp_err_t st=nvs_open("range_test",NVS_READWRITE,&h);
    if (st==ESP_OK) {
        st=nvs_set_u8(h,"mode",mode);
        if (!st) st=nvs_set_u8(h,"profile",profile);
        if (!st) st=nvs_set_i32(h,"power",requestedPower);
        if (!st) st=nvs_set_i32(h,"gain",peakGain);
        if (!st) st=nvs_commit(h);
        nvs_close(h);
    }
    if (st) say("설정 저장 실패 %d — 현재 부팅에만 적용",st);
}
void position(Packet& p) {
    p.fix=gps::state().fix;
    if (p.fix) {
        p.lat=int32_t(llround(gps::parser().location.lat()*1e7));
        p.lon=int32_t(llround(gps::parser().location.lng()*1e7));
    } else p.lat=p.lon=lora::kLatLonInvalid;
}
// Fixed CSV columns inside the existing asynchronous session TXT file.
void event(const char* kind, uint32_t seq=0, uint32_t at=0, const Packet* remote=nullptr) {
    if (!hlog::recording()) return;
    const uint32_t now=nowMs(); if (!at) at=now;
    Packet local; position(local);
    auto& gpsParser=gps::parser();
    uint16_t week=0; uint32_t tow=0;
    const bool fresh=gpsParser.time.isValid() && gpsParser.time.age()<3000 &&
        gpsParser.date.isValid() && gpsParser.date.age()<3000 && gps::weekTow(&week,&tow);
    if (fresh) {
        // Existing weekTow is UTC counted from the GPS epoch (not GPS time scale).
        utcAnchor=315964800000LL+int64_t(week)*604800000LL+tow;
        utcAnchorAt=now-uint32_t(gpsParser.time.age());
    }
    const bool synced=utcAnchor!=0;
    const int64_t utc=synced ? utcAnchor+uint32_t(now-utcAnchorAt)-uint32_t(now-at) : 0;
    const auto& p=kProfiles[profile];
    char row[448];
    const int n=snprintf(row,sizeof row,
        "RANGE,%08lx,%08lx,%s,%lu,%lld,%u,%u,%ld,%ld,%lu,%s,%u,%.0f,%d,%d,%lu,%u,%d,%d,%d,%d,%ld,%ld,%lu,%lu,%lu,%lu",
        (unsigned long)bootId,(unsigned long)session,kind,(unsigned long)at,(long long)utc,
        fresh?2u:synced?1u:0u,local.fix,(long)local.lat,(long)local.lon,
        (unsigned long)gpsParser.location.age(),role(),p.sf,p.bw,appliedPower(),peakGain,
        (unsigned long)seq,remote?remote->node:peer,lastRx?lastRssi:32767,lastRx?lastSnr:127,
        haveForward?forwardRssi:32767,haveForward?forwardSnr:127,
        (long)(remote?remote->lat:lora::kLatLonInvalid),(long)(remote?remote->lon:lora::kLatLonInvalid),
        (unsigned long)sent,(unsigned long)acked,(unsigned long)timeout,(unsigned long)logDrops);
    if (n<=0 || size_t(n)>=sizeof row) { ++logDrops; return; }
    printf("%s\n",row);
    if (!hlog::tryNoteEvent(row)) ++logDrops;
}
void resetStats() {
    session=esp_random(); if (!session) session=1;
    sequence=sent=acked=timeout=txErrors=busy=logDrops=lastRx=peerSession=0;
    peer=0; reception={}; haveForward=false;
    waiting=inFlight=ackPending=false; lastPeer={};
}
void results() {
    lora::RangeResult result{};
    while (lora::rangeResult(result)) {
        inFlight=false;
        if (result.status==lora::kRangeBusy) {
            ++busy; event("LBT_BUSY",result.sequence,result.atMs);
            if (!result.ack) { --sequence; nextTx=result.atMs+periodMs; }
        } else if (result.status) { ++txErrors; event("TX_ERROR",result.sequence,result.atMs); }
        else if (result.ack) event("ACK_TX",result.sequence,result.atMs);
        else { ++sent; waiting=true; ackDeadline=result.atMs+(airUs+999)/1000+800; event("TX",result.sequence,result.atMs); }
    }
}
void status() {
    const unsigned c=caseNumber();
    say("Case %u %s",c,c?kTestCases[c-1].name:"custom");
    say("%s %s %.2fMHz SF%u BW%.0f CR4/5 PRE%u P%d dBm (requested %d, gain %d) ACK %lu/%lu RX %lu gap %lu SDdrop %lu",
        role(),active?"RUN":"STOP",kFrequency,kProfiles[profile].sf,kProfiles[profile].bw,kProfiles[profile].preamble,
        appliedPower(),requestedPower,peakGain,(unsigned long)acked,(unsigned long)(acked+timeout),
        (unsigned long)reception.received,(unsigned long)reception.missing(),(unsigned long)logDrops);
    say("TX errors %lu LBT busy %lu; radio boot totals CRC %lu RX-ring drops %lu",
        (unsigned long)txErrors,(unsigned long)busy,(unsigned long)lora::crcErrors(),(unsigned long)lora::dropped());
}
bool idleForChange() {
    if (hlog::busy() || active) { say("먼저 range stop; 파일이 닫힌 뒤 설정을 바꾸세요"); return false; }
    return true;
}
} // namespace

bool selected() { return mode!=0; }
bool running() { return active; }
void begin(Hooks h) {
    hooks=h; bootId=esp_random();
    uint8_t mac[6]{}; esp_read_mac(mac,ESP_MAC_WIFI_STA); node=uint16_t(mac[4])<<8|mac[5];
    nvs_handle_t n;
    if (nvs_open("range_test",NVS_READONLY,&n)==ESP_OK) {
        nvs_get_u8(n,"mode",&mode); nvs_get_u8(n,"profile",&profile);
        int32_t value=8; if (!nvs_get_i32(n,"power",&value)) requestedPower=value;
        value=2; if (!nvs_get_i32(n,"gain",&value)) peakGain=value;
        nvs_close(n);
    }
    if (mode>2) mode=0;
    if (profile>=kProfileCount) profile=0;
    if (requestedPower < -9 || requestedPower>22) requestedPower=8;
    if (peakGain<0 || peakGain>12) peakGain=2;
    status();
}
void sessionNote(char* out,size_t cap) {
    snprintf(out,cap,"# RANGE case=%u mode=%s freq=%.2fMHz SF=%u BW=%.0fkHz CR=4/5 preamble=%u implicit=24 CRC=2 power=%ddBm requested=%ddBm gain=%ddBi NAV=1Hz IMU=off\n",
             caseNumber(),role(),kFrequency,kProfiles[profile].sf,kProfiles[profile].bw,kProfiles[profile].preamble,appliedPower(),requestedPower,peakGain);
}
void stopRadio() {
    if (!active) return;
    event("STOP",sequence);
    active=false; waiting=inFlight=ackPending=false;
    lora::rangeStop();
}
bool command(const char* line) {
    if (!strcmp(line,"mode") || !strcmp(line,"range status")) { status(); return true; }
    if (!strcmp(line,"range cases")) {
        for (size_t i=0;i<kTestCaseCount;++i) {
            const auto& c=kTestCases[i]; const auto& p=kProfiles[c.profile];
            say("Case %u %s: SF%u BW%.0f PRE%u P%d dBm",unsigned(i+1),c.name,p.sf,p.bw,p.preamble,
                limitedPower(c.requestedPower,float(peakGain)));
        }
        if (limitedPower(8,float(peakGain))==limitedPower(22,float(peakGain)))
            say("Case 1/2 have the same capped power; test that setting once.");
        return true;
    }
    if (!strncmp(line,"range case ",11)) {
        if (!idleForChange()) return true;
        const char* arg=line+11; char* end=nullptr; const long value=strtol(arg,&end,10);
        if (!*arg || *end || value<1 || value>long(kTestCaseCount)) { say("range case 1..4; range cases"); return true; }
        const auto& c=kTestCases[value-1];
        profile=c.profile; requestedPower=c.requestedPower;
        save(); status(); return true;
    }
    if (!strcmp(line,"mode normal") || !strcmp(line,"mode range tx") || !strcmp(line,"mode range rx")) {
        if (!idleForChange()) return true;
        mode=!strcmp(line,"mode normal")?0:!strcmp(line,"mode range tx")?1:2;
        lora::setLiveEnabled(false); save(); status(); return true;
    }
    if (!strncmp(line,"range profile ",14)) {
        if (!idleForChange()) return true;
        for (uint8_t i=0;i<kProfileCount;++i) if (!strcmp(line+14,kProfiles[i].name)) { profile=i; save(); status(); return true; }
        say("range profile fast|normal|fleet|long|max"); return true;
    }
    const bool power=!strncmp(line,"range power ",12), gain=!strncmp(line,"range gain ",11);
    if (power || gain) {
        if (!idleForChange()) return true;
        const char* arg=line+(power?12:11); char* end=nullptr; long value=strtol(arg,&end,10);
        if (!*arg || *end || value<(power?-9:0) || value>(power?22:12)) {
            say("power -9..22 dBm; gain 0..12 dBi (실제 최대 안테나 이득)"); return true;
        }
        (power?requestedPower:peakGain)=int(value); save(); status(); return true;
    }
    if (!strcmp(line,"range start")) {
        if (!selected()) say("mode range tx 또는 mode range rx를 먼저 선택하세요");
        else if (!hooks.startRecording("range start")) say("SD 기록 시작 실패 — 무선 시험도 시작하지 않습니다");
        return true;
    }
    if (!strcmp(line,"range stop")) {
        stopRadio(); hooks.stopRecording("range stop"); return true;
    }
    if (!strncmp(line,"range mark ",11)) {
        char note[180]; snprintf(note,sizeof note,"RANGE_MARK,%lu,%s",(unsigned long)nowMs(),line+11);
        if (!hlog::tryNoteEvent(note)) say("마크 저장 실패: 기록 상태를 확인하세요");
        return true;
    }
    if (!strcmp(line,"range") || !strcmp(line,"range help")) {
        say("mode normal|range tx|range rx; range cases; range case 1..4; range start|stop|status|mark TEXT");
        say("Custom: range profile fast|normal|fleet|long|max; range power N; range gain N"); return true;
    }
    if (selected() && !strncmp(line,"lora",4)) {
        say("거리 시험 모드: range 명령을 사용하세요. 기존 lora 명령은 mode normal에서 사용합니다"); return true;
    }
    if (!strncmp(line,"range ",6) || !strncmp(line,"mode ",5)) { say("range help"); return true; }
    return false;
}
void receive(const lora::Rx& r) {
    results(); // TX-done can be queued before this ACK even if the main loop was busy.
    Packet packet;
    if (!active || !decode(r.data,lora::kPayloadLen,packet) || packet.profile!=profile || packet.node==node) return;
    if (peer && peer!=packet.node) return;
    if (mode==1) {
        // A response belongs to one actual completed transmit, not just a sequence gap.
        if (!packet.ack || !waiting || packet.session!=session || packet.sequence!=sequence) return;
        if (int32_t(r.atMs-ackDeadline)>0) { event("LATE_ACK",packet.sequence,r.atMs,&packet); return; }
        peer=packet.node; lastRx=r.atMs; lastRssi=r.rssi; lastSnr=r.snr; lastPeer=packet;
        forwardRssi=packet.rssi; forwardSnr=packet.snr; haveForward=true;
        ++acked; waiting=false; event("ACK_RX",sequence,r.atMs,&packet);
    } else {
        if (packet.ack) return;
        peer=packet.node;
        if (peerSession!=packet.session) {
            peerSession=packet.session; session=packet.session; reception={}; event("PEER_SESSION",packet.sequence,r.atMs,&packet);
        }
        lastRx=r.atMs; lastRssi=r.rssi; lastSnr=r.snr; lastPeer=packet;
        bool unique=reception.accept(packet.sequence);
        event(unique?"RX":"DUP_RX",packet.sequence,r.atMs,&packet);
        if (!unique || ackPending || inFlight) return;
        pendingAck=packet; pendingAck.ack=true; pendingAck.node=node;
        pendingAck.rssi=r.rssi; pendingAck.snr=r.snr; pendingAck.power=appliedPower();
        position(pendingAck); ackDue=nowMs()+80; ackPending=true;
    }
}
void tick(uint32_t now) {
    if (!selected()) return;
    if (!hlog::recording()) { stopRadio(); return; }
    hlog::Status st{}; hlog::getStatus(&st);
    if (!active) {
        resetStats();
        if (!lora::rangeConfigure(profile,appliedPower(),&airUs)) {
            say("SX1262 설정 실패 — 기록을 닫습니다"); hooks.stopRecording("range radio failure"); return;
        }
        active=true; sessionId=st.session;
        periodMs=std::max<uint32_t>(2000u,2*((airUs+999)/1000)+1200u);
        nextTx=now+1000; trackAt=now-1000; event("START"); status();
    }
    // Existing recorder can recover by opening a new session after an SD failure.
    if (sessionId!=st.session) { sessionId=st.session; event("LOG_RECOVERED"); }
    results();
    if (waiting && int32_t(now-ackDeadline)>=0) { waiting=false; ++timeout; event("ACK_TIMEOUT",sequence); }
    if (mode==1 && !waiting && !inFlight && int32_t(now-nextTx)>=0) {
        Packet packet; packet.node=node; packet.session=session; packet.sequence=sequence+1;
        packet.profile=profile; packet.power=appliedPower(); position(packet);
        uint8_t bytes[lora::kPayloadLen]; encode(packet,bytes);
        if (lora::rangeSend(bytes)) { ++sequence; inFlight=true; nextTx=now+periodMs; }
    }
    if (mode==2 && ackPending && !inFlight && int32_t(now-ackDue)>=0) {
        uint8_t bytes[lora::kPayloadLen]; encode(pendingAck,bytes);
        if (lora::rangeSend(bytes)) { ackPending=false; inFlight=true; }
    }
    if (now-trackAt>=1000) { trackAt=now; event("TRACK",sequence); }
}
void draw(bool recordingFailed) {
    char lines[8][26]{};
    const auto& p=kProfiles[profile]; const uint32_t now=nowMs();
    const uint32_t elapsed=lastRx?uint32_t(now-lastRx)/1000:0;
    snprintf(lines[0],26,"C%u %s %s GPS:%s",caseNumber(),role(),hlog::recording()?"REC":"STOP",gps::state().fix?"OK":"--");
    snprintf(lines[1],26,"%.2f SF%u BW%.0f",kFrequency,p.sf,p.bw);
    snprintf(lines[2],26,"4/5 P%ddBm PR%u %lums",appliedPower(),p.preamble,(unsigned long)periodMs);
    if (lastRx) snprintf(lines[3],26,"R%d S%d AGE%lus",lastRssi,lastSnr,(unsigned long)elapsed);
    else snprintf(lines[3],26,"RSSI -- SNR -- AGE --");
    if (mode==1) {
        const uint32_t total=acked+timeout;
        if (total) snprintf(lines[4],26,"ACK %lu/%lu %.0f%%",(unsigned long)acked,(unsigned long)total,100.0*acked/total);
        else snprintf(lines[4],26,"ACK --");
        if (haveForward) snprintf(lines[5],26,"PEER R%d S%d",forwardRssi,forwardSnr);
        else snprintf(lines[5],26,"PEER R-- S--");
    } else {
        snprintf(lines[4],26,"RX %lu GAP %lu",(unsigned long)reception.received,(unsigned long)reception.missing());
        snprintf(lines[5],26,"SEQ %lu",(unsigned long)reception.last);
    }
    if (lastRx && now-lastRx<3*periodMs && lastPeer.fix && gps::state().fix) {
        double distance=TinyGPSPlus::distanceBetween(gps::parser().location.lat(),gps::parser().location.lng(),lastPeer.lat/1e7,lastPeer.lon/1e7);
        snprintf(lines[6],26,"GPS DIST %.0fm",distance);
    } else snprintf(lines[6],26,"GPS DIST --");
    snprintf(lines[7],26,"SD:%s LOST:%lu",recordingFailed?"FAIL":hlog::recording()?"REC":"OFF",(unsigned long)logDrops);
    sail::displayRangeLines(lines);
}
} // namespace rangetest
