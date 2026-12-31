#pragma once
#include <stdint.h>
namespace bench {
struct PA {uint8_t duty,hp; int8_t tx;};
struct Pulse {PA pa; bool packet; uint8_t ocp=0x38;};
constexpr int cwMs=20,packetDeadlineMs=45;
constexpr bool valid(int d,int h,int p){return d>=0 && d<=4 && h>=0 && h<=7 && p>=-9 && p<=22;}
}
