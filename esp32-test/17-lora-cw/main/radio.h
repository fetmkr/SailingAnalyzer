#pragma once
namespace radio {
bool init();
bool start(int dbm, int ms);
bool stop();
bool failed();
void trip();
}
