#pragma once
#include "screen.h"
#include "nav_diag.h"
#include <stddef.h>
#ifdef __cplusplus
extern "C" {
#endif
enum { HEADER_SIZE=128, NAV_SIZE=40, IMU_SIZE=19 };
typedef struct {
    uint32_t session, previous, start_ms, utc, nav, imu, dropped;
    uint16_t fraction;
    uint8_t mac[6], gnss_hz;
} race_meta_t;
// Attached only to the first NAV in each recording second. The voltage
// is already in NAV. Nothing following bytes[] goes into the binary HLG.
typedef struct {
    float temp, hpa, ma;
    uint16_t age_ms; // age of the published sensor frame, UINT16_MAX if stale
    bool due;
} race_env_t;
typedef struct {
    uint8_t bytes[NAV_SIZE];
    float heel, pitch;
    race_env_t env;
} race_row_t;
void race_header(uint8_t *out,const race_meta_t *m,uint32_t now,bool closed);
void race_nav(race_row_t *row,uint32_t ms,const display_data_t *d,const gnss_diag_t *g,
              const float *mag,bool first,bool mark);
void race_imu(race_row_t *row,uint32_t ms,const float *acc,const float *gyro);
void race_count(race_meta_t *m,const race_row_t *row);
int race_env_text(char *out,size_t cap,const race_meta_t *m,const race_row_t *row);
int race_text(char *out,size_t cap,const race_meta_t *m,const race_row_t *row);
#ifdef __cplusplus
}
#endif
