#pragma once
#include "plan.h"
#include "record_control.h"
extern const c42_module_t race_log;
extern const sd_link_t race_control;
void race_poll(void);
void race_exchange_frame(const display_data_t *data);
void race_vector(uint32_t ms,const uint8_t *p);
bool race_blink(void);
bool race_busy(void);
// Mount the selected card for one synchronous, read-only operation.
// The callback must yield between chunks if race_busy() becomes true.
bool race_read_files(bool (*reader)(void *),void *arg);
