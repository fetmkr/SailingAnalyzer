#pragma once
#include "plan.h"
#include "record_control.h"
extern const c42_module_t race_log;
extern const sd_link_t race_control;
void race_poll(void);
void race_copy_vectors(void);
void race_vector(uint32_t ms,const uint8_t *p);
bool race_blink(void);
bool race_busy(void);
