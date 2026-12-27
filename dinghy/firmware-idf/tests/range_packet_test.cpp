#include "range_packet.h"
#include "hlog_write.h"
#include <cassert>
#include <vector>
#include <cstdio>

int main() {
    using namespace rangetest;
    Packet p;
    p.node=0x1234; p.session=0xABCDEF01; p.sequence=450; p.profile=3;
    p.fix=true; p.lat=375665123; p.lon=1269780123; p.rssi=-119; p.snr=-17; p.power=8;
    uint8_t bytes[lora::kPayloadLen]; encode(p,bytes);
    Packet q; assert(decode(bytes,sizeof bytes,q));
    assert(q.session==p.session && q.sequence==450 && q.lat==p.lat && q.lon==p.lon);
    assert(q.rssi==-119 && q.snr==-17 && q.profile==3 && !q.ack);
    lora::Decoded fleet; assert(!lora::decode(bytes,&fleet));
    p.ack=true; p.fix=false; encode(p,bytes); assert(decode(bytes,sizeof bytes,q));
    assert(q.ack && q.lat==lora::kLatLonInvalid && q.lon==lora::kLatLonInvalid);
    assert(!decode(bytes,23,q));
    bytes[1]|=0x80; assert(!decode(bytes,24,q)); bytes[1]&=0x7F;
    bytes[1]|=8; assert(!decode(bytes,24,q)); // Can't label an invalid position as a fix.
    p.sequence=0; encode(p,bytes); assert(!decode(bytes,24,q));
    for (int gain=0;gain<=12;++gain) for (int request=-9;request<=22;++request) {
        const int actual=limitedPower(request,float(gain));
        assert(actual<=request && actual>=-9);
        assert(actual+gain<=10*std::log10(25.0)-0.5);
    }
    assert(limitedPower(22,2)==11);
    // The shortlist isolates power/BW, then tests SF6 with its recommended preamble.
    const int sfExpected[]={7,7,7,6}, bwExpected[]={500,500,125,125}, powerExpected[]={8,11,11,11};
    for (size_t i=0;i<kTestCaseCount;++i) {
        const auto& c=kTestCases[i]; const auto& phy=kProfiles[c.profile];
        assert(phy.sf==sfExpected[i] && phy.bw==bwExpected[i]);
        assert(phy.preamble==(i==3?12:8));
        assert(limitedPower(c.requestedPower,2)==powerExpected[i]);
        assert(testCaseNumber(c.profile,c.requestedPower)==i+1);
    }
    assert(testCaseNumber(2,8)==0); // Optional long-range settings are not a core case.
    p.sequence=450; p.fix=true; p.ack=false; p.profile=4; p.power=11;
    encode(p,bytes); assert(decode(bytes,24,q));
    assert(q.profile==4 && q.fix && !q.ack && q.power==11 && q.lat==p.lat);
    p.ack=true; p.fix=false; encode(p,bytes); assert(decode(bytes,24,q));
    assert(q.profile==4 && q.ack && !q.fix && q.lat==lora::kLatLonInvalid);
    bytes[1]|=2; assert(!decode(bytes,24,q)); // Unassigned profile 5.
    p.profile=3; p.fix=true; encode(p,bytes); assert(bytes[1]==15); // Legacy flag layout.
    Reception r;
    assert(r.accept(20) && r.missing()==0); // Joining late is not 19 lost packets.
    assert(r.accept(23) && r.missing()==2);
    assert(!r.accept(23) && !r.accept(22) && r.received==2 && r.duplicates==2);
    // The shared SD helper must not duplicate bytes after short writes/retries.
    const uint8_t input[]={1,2,3,4,5,6}; std::vector<uint8_t> written;
    unsigned calls=0;
    const auto count=hlog::writeAll(input,sizeof input,
        [&](const uint8_t* b,size_t n) -> size_t {
            ++calls; if (calls==2) return 0;
            size_t k=calls==1?2:n; written.insert(written.end(),b,b+k); return k;
        }, [](size_t){}, [](uint8_t){}, 3);
    assert(count==sizeof input && written==std::vector<uint8_t>(input,input+sizeof input));
    assert(hlog::writeAll(input,sizeof input,[](const uint8_t*,size_t)->size_t{return 0;},
        [](size_t){},[](uint8_t){},3)==0);
    puts("range protocol, invalid data, power cap, reception gaps, SD partial-write checks passed");
}
