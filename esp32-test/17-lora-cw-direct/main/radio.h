#pragma once
#include "plan.h"
namespace rf {
bool init();
bool start(const bench::Pulse &p);
bool stop(bool expectDone);
bool done(bool &finished);
bool idle();
bool failed();
void trip();
struct Report { unsigned raw, errors, irq, clamp, op, st; const char *where; };
extern Report diag;
}
