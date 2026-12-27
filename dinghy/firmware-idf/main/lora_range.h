#pragma once
#include "lora.h"
namespace lora {
// Uses the original SPI HAL, RX worker/ring, RadioLock and SX1262 instance.
struct RangeResult { uint32_t generation, sequence, atMs; int16_t status; bool ack; };
constexpr int16_t kRangeBusy = 1;
bool rangeConfigure(uint8_t profile, int8_t power, uint32_t* airTimeUs);
void rangeStop();
bool rangeSend(const uint8_t packet[kPayloadLen]);
bool rangeResult(RangeResult& out);
bool rangeActive();
} // namespace lora
