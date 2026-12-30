#pragma once
#include <stddef.h>
#include "screen.h"
#include "record_control.h"
#ifndef __cplusplus
#include "coach_heading.h"
extern const coach_heading_link_t wireless_heading;
#endif

#ifdef __cplusplus
extern "C" {
#endif

enum { BASIC_BYTES=12, LIVE_BYTES=39, MFG_BYTES=12 };
typedef struct {
    bool fix;
    uint8_t satellites;
    float hdop;
    float xyz[3][3]; // SH-2 calibrated acceleration (g), gyro (deg/s), field (uT)
    uint32_t axis_ms[3];
    unsigned seen;
    bool recording, rec_failed;
} sensor_extras_t;

typedef struct {
    display_data_t display;
    uint32_t ms;
    uint8_t gatt[LIVE_BYTES], mfg[MFG_BYTES], length;
} wireless_frame_t;

// Owned by the BLE publisher. Separate acquisition tasks supply copies.
extern sensor_extras_t radio_input;
void radio_vector(sensor_extras_t *s, uint32_t ms, const uint8_t *report);
// Local C42 GNSS status is independent of IMU validity and the negotiated MTU.
enum { GPS_QUALITY_BYTES=8 };
void encode_gps_quality(uint8_t out[GPS_QUALITY_BYTES], const display_data_t *d);
void encode_frame(wireless_frame_t *frame, const display_data_t *d,
                  const sensor_extras_t *s, const char *name, uint32_t ms);
bool radio_snapshot(wireless_frame_t *out);
// Board-selected profile. The extra stream fits the minimum ATT MTU.
enum { EXTRA_BYTES = 20, BLE_NAME_SIZE = 16 };
typedef struct {
    const char *role;
    bool (*start_dashboard)(const char *name);
    void (*water_packet)(uint8_t out[EXTRA_BYTES]);
    const sd_link_t *sd;
    int (*desktop_command)(const char *command,char *reply,size_t capacity);
} link_config_t;
extern const link_config_t link_config;
bool radio_name(char out[BLE_NAME_SIZE], const char *role, const uint8_t mac[6]);
typedef void (*range_provider_t)(uint8_t out[EXTRA_BYTES]);
bool wireless_connected(void);
typedef struct {
    bool (*set)(bool on);
    void (*read)(uint8_t *out);
    uint8_t length;
} wind_link_t;
void wireless_enable_p39(range_provider_t provider);
void wireless_enable_wind(const wind_link_t *link);
void wireless_start_range(const display_data_t *d, range_provider_t provider);
void wireless_start(const display_data_t *d);
void wireless_publish(const display_data_t *d);
void wireless_status(void);
bool wifi_dashboard_start(const char *name);
bool wifi_dashboard_with_files(const char *name,const char *password,bool (*routes)(void *));

#ifdef __cplusplus
}
#endif
