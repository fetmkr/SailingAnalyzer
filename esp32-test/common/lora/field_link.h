#pragma once
#include "screen.h"
#ifdef __cplusplus
extern "C" {
#endif
enum { FIELD_LEN=9, FIELD_REPORT=20 };
void field_start(bool sender);
void field_publish(const display_data_t *d);
bool field_light(void);
void field_report(uint8_t out[FIELD_REPORT]);

// Only the radio worker accesses the modem and mutates link statistics.
bool field_worker_start(bool sender);
void field_online(bool ready);
void field_next(uint8_t out[FIELD_LEN], uint32_t sequence);
bool field_received(const uint8_t in[FIELD_LEN], float rssi, float snr);
void field_sent(void);
#ifdef __cplusplus
}
#endif
