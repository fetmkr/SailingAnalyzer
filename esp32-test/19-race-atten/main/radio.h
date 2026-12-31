#pragma once
#include <stdint.h>
namespace rf {
bool init();
bool prepare(unsigned run,unsigned db,unsigned seq,unsigned &peak,unsigned &n); bool start();
bool stop(bool expectDone);
bool done(bool &finished);
bool idle();
bool failed();
void trip();
struct Report { unsigned raw, errors, irq, clamp, op, st; const char *where; };
extern Report diag;
}
