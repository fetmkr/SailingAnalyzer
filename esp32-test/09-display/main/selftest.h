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
void test_adc(void);
void test_bmp(i2c_master_bus_handle_t bus);
extern char tone_result[120], imu_result[160], gps_result[100], adc_result[160], bmp_result[160];

#include "screen.h"
#ifdef C42_WIRELESS_TEST
#include "wireless.h"
#endif
#include <math.h>
extern display_data_t data_now;
void oled_start(i2c_master_bus_handle_t bus);
bool draw_oled(void);
extern unsigned panel_addr;
void monitor_gnss(void);
void monitor_bmp(void);
void monitor_bno(void);
void start_heading(void);
void monitor_adc(void);

#include "guide.h"
bool draw_guide(const guide_t *g, uint32_t now);
void guide_tone(unsigned hz);
void run_guide(void);
