#pragma once
#include "lora_packet.h"
#include <algorithm>
#include <cmath>

// A separate test payload in the EXISTING 24-byte SX1262 transport.
// Never decoded as a fleet packet (0xAE has invalid fleet boat number 46).
namespace rangetest {
constexpr uint8_t kMagic = 0xAE;
constexpr float kFrequency = 922.5f;
struct Profile { const char* name; uint8_t sf; float bw; uint8_t preamble=8; };
// Preserve existing profile IDs/NVS settings; append the previously discussed SF6 candidate.
// SX1261/2 datasheet rev 2.2 section 6.1.1.1 recommends 12 preamble symbols for SF6.
constexpr Profile kProfiles[] = {{"fast",7,500}, {"normal",7,125}, {"long",10,125}, {"max",12,125}, {"fleet",6,125,12}};
constexpr size_t kProfileCount = sizeof(kProfiles)/sizeof(kProfiles[0]);
struct TestCase { const char* name; uint8_t profile; int8_t requestedPower; };
// 22 requests the existing antenna-aware cap; it never bypasses limitedPower().
constexpr TestCase kTestCases[] = {{"baseline",0,8}, {"power",0,22}, {"bandwidth",1,22}, {"fleet",4,22}};
constexpr size_t kTestCaseCount = sizeof(kTestCases)/sizeof(kTestCases[0]);
inline unsigned testCaseNumber(uint8_t profile, int requestedPower) {
    for (size_t i=0;i<kTestCaseCount;++i)
        if (kTestCases[i].profile==profile && kTestCases[i].requestedPower==requestedPower) return unsigned(i+1);
    return 0; // Custom settings, not one of the four selected cases.
}
struct Packet {
    bool ack = false, fix = false;
    uint8_t profile = 0;
    uint16_t node = 0;
    uint32_t session = 0, sequence = 0;
    int32_t lat = lora::kLatLonInvalid, lon = lora::kLatLonInvalid;
    int16_t rssi = 0;
    int8_t snr = 0, power = 8;
};
inline void encode(const Packet& p, uint8_t out[lora::kPayloadLen]) {
    memset(out, 0, lora::kPayloadLen);
    out[0] = kMagic;
    // Bit 4 extends the profile ID; legacy profiles 0..3 keep their exact bytes.
    out[1] = (p.ack ? 1 : 0) | ((p.profile & 3) << 1) | (p.fix ? 8 : 0) | ((p.profile & 4) << 2);
    lora::put16(out+2,p.node); lora::put32(out+4,p.session); lora::put32(out+8,p.sequence);
    lora::put32(out+12,uint32_t(p.fix ? p.lat : lora::kLatLonInvalid));
    lora::put32(out+16,uint32_t(p.fix ? p.lon : lora::kLatLonInvalid));
    lora::put16(out+20,uint16_t(p.rssi)); out[22]=uint8_t(p.snr); out[23]=uint8_t(p.power);
}
inline bool decode(const uint8_t* b, size_t length, Packet& p) {
    if (length != lora::kPayloadLen || b[0] != kMagic || (b[1]&0xE0)) return false;
    p.ack=b[1]&1; p.profile=((b[1]>>1)&3)|((b[1]>>2)&4); p.fix=b[1]&8;
    if (p.profile>=kProfileCount) return false;
    p.node=lora::get16(b+2); p.session=lora::get32(b+4); p.sequence=lora::get32(b+8);
    p.lat=int32_t(lora::get32(b+12)); p.lon=int32_t(lora::get32(b+16));
    p.rssi=int16_t(lora::get16(b+20)); p.snr=int8_t(b[22]); p.power=int8_t(b[23]);
    return p.session && p.sequence && lora::validLatLon(p.lat,p.lon) &&
        (p.fix ? p.lat!=lora::kLatLonInvalid : p.lat==lora::kLatLonInvalid && p.lon==lora::kLatLonInvalid);
}
// Do not credit unmeasured antenna/feed losses. 0.5 dB design headroom.
inline int8_t limitedPower(int requested, float peakGainDbi) {
    return int8_t(std::min(requested, int(std::floor(10*std::log10(25.0)-peakGainDbi-0.5))));
}
struct Reception {
    uint32_t first=0, last=0, received=0, duplicates=0;
    bool accept(uint32_t seq) {
        if (!seq) return false;
        if (last && seq<=last) { ++duplicates; return false; }
        if (!first) first=seq;
        last=seq; ++received; return true;
    }
    uint32_t missing() const { return first ? last-first+1-received : 0; }
};
} // namespace rangetest
