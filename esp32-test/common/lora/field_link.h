#pragma once
#include "screen.h"
#ifdef __cplusplus
extern "C" {
#endif
enum { FIELD_ID=1, FIELD_LEN=13, FIELD_POSITION=17, FIELD_REPORT=20 };
void field_start(bool sender);
void field_publish(const display_data_t *d);
bool field_light(void);
enum { FIELD_SIM_POSITION=20 };
unsigned field_own_position(uint8_t out[FIELD_SIM_POSITION]);
bool field_sim_status(uint8_t *revision);
bool field_sim_set(uint8_t revision,uint8_t on);
bool field_position(uint8_t out[FIELD_POSITION]);
void field_report(uint8_t out[FIELD_REPORT]);

// Only the radio worker accesses the modem and mutates link statistics.
bool field_worker_start(bool sender);
void field_online(bool ready);
void field_next(uint8_t out[FIELD_LEN], uint32_t sequence);
bool field_received(const uint8_t in[FIELD_LEN], float rssi, float snr);
void field_sent(void);
// Elapsed slots are not replayed. Keep the original phase across tick wrap.
static inline unsigned field_skip(uint32_t now,uint32_t due,unsigned period)
{
    int32_t delta=(int32_t)(now-due);
    return delta<=0?0:1u+((unsigned)delta-1u)/period;
}
void field_tx_result(unsigned count,bool busy,int rc,unsigned late_ms,unsigned missed);
void field_tx_diagnostics(void);
#ifdef __cplusplus
}
#endif
