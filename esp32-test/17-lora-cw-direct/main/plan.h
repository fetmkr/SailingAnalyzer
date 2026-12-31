#pragma once
#include <stdint.h>

// SX1262 conducted bench, 922.50 MHz. Values are requests, NOT calibrated outputs.
// A,B reproduce the PA tuples in the two saved C42 images, no library calls.
// C: fixed Semtech LoRaMac-node PA. D: Semtech SWL2001 8 dBm example only.
namespace bench {
struct PA { uint8_t duty, hp, tx; };
constexpr PA lut[]={{2,1,11},{1,1,22},{4,2,13},{3,2,21},{2,5,19},{3,6,22},{4,7,22}};
constexpr uint8_t powers[]={0,4,8,12,16,20,22};
constexpr int nPower=sizeof powers;
constexpr int rounds=5;
enum class Plan { Compare, Eight };
struct Pulse {
    char profile;
    uint8_t requested, ocp;
    PA pa;
    bool packet;
    int round;
};
constexpr int perRound(Plan plan) { return plan==Plan::Compare ? 26 : 8; }
constexpr int count(Plan plan) { return rounds*perRound(plan); }
constexpr int cwMs=90, quietMs=62, packetDeadlineMs=60;
constexpr Pulse pulse(Plan plan,int seq) {
    const int round=seq/perRound(plan);
    const int slot=seq%perRound(plan);
    // Start with +8 dBm and rotate profile order to distinguish heating/time effects.
    constexpr int order[]={2,0,1,3,4,5,6};
    const bool packet=slot>=perRound(plan)-4;
    const int group=slot<4 || packet ? 0 : 1+(slot-4)/3;
    const int size=group==0 ? 4 : 3;
    const int idx=packet ? (slot-(perRound(plan)-4)) : group==0 ? slot : (slot-4)%3;
    const int k=(idx+round)%size;
    const int i=order[group];
    const PA pa=k==3 ? PA{2,1,22} : k==2 ? PA{4,7,powers[i]} : lut[i];
    return {char('A'+k),powers[i],uint8_t(k==0?0x18:0x38),pa,packet,round+1};
}
static_assert(nPower==7 && sizeof lut/sizeof lut[0]==nPower);
}
