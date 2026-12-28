#pragma once
#include "driver/gpio.h"

// C42 main board, I2C assembly. See kicad/support/docs/module-pinmap.md.
// Constants alone do not initialize the pins. Each test owns only its own IO.
#define C42_REC_LED       GPIO_NUM_42
#define C42_PANEL_BUTTON  GPIO_NUM_2
#define C42_BUTTON2       GPIO_NUM_21
#define C42_BUZZ_PWM      GPIO_NUM_45
#define C42_UI_SDA        GPIO_NUM_39
#define C42_UI_SCL        GPIO_NUM_40
#define C42_TCA9535_ADDR  0x20
#define C42_BMP581_ADDR   0x46
#define C42_BNO_SDA       GPIO_NUM_17
#define C42_BNO_SCL       GPIO_NUM_18
#define C42_BNO_INT_N     GPIO_NUM_14
#define C42_BNO086_ADDR   0x4A
#define C42_GNSS_RX       GPIO_NUM_44
#define C42_GNSS_TX       GPIO_NUM_43
#define C42_GNSS_PPS      GPIO_NUM_41
#define C42_SD_MISO       GPIO_NUM_13
#define C42_SD_MOSI       GPIO_NUM_11
#define C42_SD_SCK        GPIO_NUM_46
#define C42_SD_CS         GPIO_NUM_12
#define C42_CURRENT_ADC   GPIO_NUM_10
#define C42_WDT_DONE      GPIO_NUM_9   // R114 open during bring-up. Never use as SDA.

// R21 (race) and R72 (coach) select mutually exclusive uses of this pad.
#define C42_BAT_OR_CAN_RX GPIO_NUM_1
#define C42_CAN_TX        GPIO_NUM_38
