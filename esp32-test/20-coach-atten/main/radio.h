#pragma once
#include <stdint.h>

namespace rf {
constexpr uint16_t Done=0x02, Pre=0x04, Header=0x20, Crc=0x40, Timeout=0x200;
struct Frame {
    uint16_t irq;
    uint8_t len, rssi, signal;
    int8_t snr;
    uint8_t data[9];
};
struct Counters { uint16_t received, crc, header; };
struct Report { unsigned errors, op, st; const char *where; };
extern Report diag;
bool init();
bool begin();
bool poll(Frame &frame, uint8_t &rssi);
bool health(Counters &c);
bool stop();
void trip();
}
