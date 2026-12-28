#pragma once
#include <stdbool.h>
#include <stdio.h>
#include <stdint.h>
#include "driver/i2c_master.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "c42_pins.h"

enum { TIMEOUT_MS = 50 };
extern i2c_master_dev_handle_t tca;
bool read_reg(uint8_t reg, uint8_t *out);
void test_bno(void);
void test_gnss(void);
void test_buzzer(void);
void compass_beep(bool end);
void test_bmp(i2c_master_bus_handle_t bus);
extern char tone_result[120], imu_result[160], gps_result[100], bmp_result[160];

#include "screen.h"
#include "plan.h"
#include <math.h>
// data_now belongs to app_main. After task handoff only the sensor owner
// accesses sensor_data and the GNSS / BNO diagnostic state.
extern display_data_t data_now;
extern display_data_t *sensor_data;
void oled_start(i2c_master_bus_handle_t bus);
bool draw_oled(void);
extern unsigned panel_addr;
void monitor_gnss(void);
void monitor_bmp(void);
void monitor_bno(void);
void start_heading(void);
#include "compass_cue.h"
cue_event_t compass_complete(bool log_status);

#include "guide.h"
bool draw_guide(const guide_t *g, uint32_t now);
void guide_tone(unsigned hz);
void run_guide(void);
