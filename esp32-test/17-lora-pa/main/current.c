#include <stdbool.h>
#include <stdio.h>
#include "esp_rom_sys.h"
#include "esp_adc/adc_oneshot.h"
#include "esp_adc/adc_cali.h"
#include "esp_adc/adc_cali_scheme.h"
#include <stdint.h>
#include "driver/i2c_master.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "c42_pins.h"

#if !CONFIG_ESP_CONSOLE_USB_SERIAL_JTAG || !CONFIG_USJ_ENABLE_USB_SERIAL_JTAG || \
    CONFIG_BOOTLOADER_LOG_LEVEL || CONFIG_LOG_DEFAULT_LEVEL || \
    CONFIG_ESP_WIFI_ENABLED || CONFIG_BT_ENABLED
#error "Keep USB diagnostics and native download available, and radios off"
#endif

enum { OUT0 = 0x02, CFG0 = 0x06, LED_MASK = 0x07, TIMEOUT_MS = 50 };
static i2c_master_dev_handle_t tca;

static bool current_bus(void)
{
    const i2c_master_bus_config_t cfg = {
        .i2c_port = I2C_NUM_0,
        .sda_io_num = C42_UI_SDA,
        .scl_io_num = C42_UI_SCL,
        .clk_source = I2C_CLK_SRC_DEFAULT,
        .glitch_ignore_cnt = 7,
        .flags.enable_internal_pullup = false, // test the external R48 and R49
    };
    const i2c_device_config_t chip = {
        .dev_addr_length = I2C_ADDR_BIT_LEN_7,
        .device_address = C42_TCA9535_ADDR,
        .scl_speed_hz = 100000,
    };
    i2c_master_bus_handle_t bus;
    return i2c_new_master_bus(&cfg, &bus) == ESP_OK &&
           i2c_master_bus_add_device(bus, &chip, &tca) == ESP_OK;
}

static bool read_reg(uint8_t reg, uint8_t *out)
{
    return i2c_master_transmit_receive(tca, &reg, 1, out, 1, TIMEOUT_MS) == ESP_OK;
}

enum { P16 = 0x40, OUT1 = 3, CFG1 = 7, IN1 = 1 };
static bool modify_en(uint8_t reg, uint8_t bits)
{
    uint8_t v, check;
    if (!read_reg(reg,&v)) return false;
    const uint8_t w[] = {reg,(v & ~P16) | (bits & P16)};
    if (v!=w[1] && i2c_master_transmit(tca,w,2,TIMEOUT_MS)!=ESP_OK) return false;
    return read_reg(reg,&check) && w[1]==check;
}

static adc_oneshot_unit_handle_t unit;
typedef struct {
    adc_channel_t ch;
    adc_cali_handle_t cal;
    int sum, raw, count, min, max;
} reading_t;

static bool init_channel(reading_t *r, int gpio, adc_atten_t atten)
{
    adc_unit_t id;
    if (adc_oneshot_io_to_channel(gpio,&id,&r->ch)!=ESP_OK || id!=ADC_UNIT_1) return false;
    const adc_oneshot_chan_cfg_t cfg={.atten=atten,.bitwidth=ADC_BITWIDTH_DEFAULT};
    const adc_cali_curve_fitting_config_t c={
        .unit_id=id,.chan=r->ch,.atten=atten,.bitwidth=ADC_BITWIDTH_DEFAULT
    };
    r->min=10000;
    return adc_oneshot_config_channel(unit,r->ch,&cfg)==ESP_OK &&
           adc_cali_create_scheme_curve_fitting(&c,&r->cal)==ESP_OK;
}
static reading_t ma;
bool current_init(void) {
    const adc_oneshot_unit_init_cfg_t cfg={.unit_id=ADC_UNIT_1};
    uint8_t en=0;
    if(!current_bus() || adc_oneshot_new_unit(&cfg,&unit)!=ESP_OK ||
       !init_channel(&ma,C42_CURRENT_ADC,ADC_ATTEN_DB_0) ||
       !modify_en(OUT1,P16) || !modify_en(CFG1,0)) return false;
    vTaskDelay(pdMS_TO_TICKS(100));
    int raw;
    return read_reg(IN1,&en) && (en & P16) && adc_oneshot_read(unit,ma.ch,&raw)==ESP_OK;
}
int sample_mv(void){
    int raw,mv;
    if(adc_oneshot_read(unit,ma.ch,&raw)!=ESP_OK ||
       adc_cali_raw_to_voltage(ma.cal,raw,&mv)!=ESP_OK) return -1;
    return mv;
}
