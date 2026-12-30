#pragma once
#include "compass_cue.h"

// Only the sensor task can change a calibration. BLE receives snapshots.
typedef enum {
    HC_IDLE, HC_MOVE, HC_HOLD, HC_SAVED, HC_START_FAILED, HC_UNCONFIRMED, HC_TIMEOUT,
    HC_CANCELLED, HC_SIGNAL, HC_BUSY, HC_MOVED, HC_RESTART
} hc_phase_t;
enum { HC_PRE=1, HC_MOUNTED, HC_FINISH, HC_CANCEL, HC_ALIGN, HC_CLEAR };
enum { HC_VERSION=3, HC_BYTES=20, HC_CMD=7, HC_UNKNOWN=255,
       HC_READY=1, HC_ALIGNABLE=2, HC_RECORDING=4, HC_BIAS_CHANGED=8, HC_OTHER=16, HC_REBOOT=32, HC_RESTORE_FAILED=64 };
static inline bool hc_active(uint8_t phase) { return phase==HC_MOVE || phase==HC_HOLD; }
static inline uint16_t hc_read(const uint8_t *p) { return (uint16_t)(p[0]|(p[1]<<8)); }
static inline void hc_put(uint8_t *p,uint16_t val) { p[0]=val&255; p[1]=val>>8; }
static inline bool hc_accept(const uint8_t s[HC_BYTES],const uint8_t c[HC_CMD])
{
    if (s[0]!=HC_VERSION || c[0]!=HC_VERSION || c[1]!=(uint8_t)(s[2]+1)) return false;
    bool active=hc_active(s[1]);
    if (c[2]!=HC_ALIGN && (hc_read(c+3)||hc_read(c+5))) return false;
    if (c[2]==HC_CANCEL) return active;
    if (s[9]&(HC_RECORDING|HC_REBOOT|HC_OTHER)) return false;
    if (c[2]==HC_FINISH) return s[1]==HC_HOLD && (s[9]&HC_READY);
    if (active) return false;
    if (c[2]==HC_ALIGN) return (s[9]&HC_ALIGNABLE) && hc_read(c+3)<3600 && hc_read(c+5)<3600;
    return c[2]==HC_PRE || c[2]==HC_MOUNTED || (c[2]==HC_CLEAR && hc_read(s+12)!=32767);
}
typedef struct {
    bool (*take)(uint8_t cmd[HC_CMD]);
    bool (*connected)(void);
    void (*publish)(const uint8_t status[HC_BYTES]);
} coach_heading_link_t;
