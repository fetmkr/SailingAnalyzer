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

static bool setup_leds(void)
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

// Touch only P00..P02. Preserve the upper five latch bits and all of port 1.
static bool update_led_bits(uint8_t reg, uint8_t bits)
{
    uint8_t previous, check;
    if (!read_reg(reg, &previous)) return false;
    const uint8_t message[] = { reg, (previous & ~LED_MASK) | (bits & LED_MASK) };
    if (previous != message[1] &&
        i2c_master_transmit(tca, message, sizeof message, TIMEOUT_MS) != ESP_OK)
        return false;
    return read_reg(reg, &check) && check == message[1];
}

static bool show(uint8_t leds)
{
    // Set the latch before switching the three pins to outputs at startup.
    return update_led_bits(OUT0, leds) && update_led_bits(CFG0, 0);
}

static volatile unsigned rec_transitions;
static void heartbeat(void *arg)
{
    TickType_t next = xTaskGetTickCount();
    for (;;) {
        gpio_set_level(C42_REC_LED, (rec_transitions & 1u) == 0);
        ++rec_transitions;
        xTaskDelayUntil(&next, pdMS_TO_TICKS(500));
    }
}

static void measure(bool ready);

void app_main(void)
{
    const gpio_config_t rec = {
        .pin_bit_mask = 1ULL << C42_REC_LED,
        .mode = GPIO_MODE_OUTPUT,
        .intr_type = GPIO_INTR_DISABLE,
    };
    ESP_ERROR_CHECK(gpio_config(&rec));
    if (xTaskCreate(heartbeat, "rec", 2048, NULL, 2, NULL) != pdPASS) return;
    vTaskDelay(pdMS_TO_TICKS(100));
    bool ready = setup_leds();
    if (ready) show(LED_MASK);
    measure(ready);
}


// C42 Race only: divider 330k/100k, U5 bypass 2-3. INA190A2: 50 V/V * 20 mOhm = 1 V/A.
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
static void sample(reading_t *r)
{
    int raw,mv;
    if (adc_oneshot_read(unit,r->ch,&raw)!=ESP_OK ||
        adc_cali_raw_to_voltage(r->cal,raw,&mv)!=ESP_OK) return;
    if (mv<r->min) r->min=mv;
    if (mv>r->max) r->max=mv;
    r->sum+=mv; r->raw+=raw; ++r->count;
}
static void measure(bool ready)
{
    reading_t vb={0}, ma={0};
    const adc_oneshot_unit_init_cfg_t cfg={.unit_id=ADC_UNIT_1};
    bool init=adc_oneshot_new_unit(&cfg,&unit)==ESP_OK &&
        init_channel(&vb,GPIO_NUM_1,ADC_ATTEN_DB_2_5) &&
        init_channel(&ma,C42_CURRENT_ADC,ADC_ATTEN_DB_0);
    uint8_t orig_out=0,orig_cfg=0,en=0;
    bool saved=ready && read_reg(OUT1,&orig_out) && read_reg(CFG1,&orig_cfg);
    bool active=init && saved && modify_en(OUT1,P16) && modify_en(CFG1,0);
    vTaskDelay(pdMS_TO_TICKS(100));
    active=active && read_reg(IN1,&en) && (en & P16);
    if (init) {
        int discard;
        adc_oneshot_read(unit,vb.ch,&discard);
        vTaskDelay(pdMS_TO_TICKS(65));
        for(int k=0;k<32;k++) {
            sample(&vb);
            vTaskDelay(pdMS_TO_TICKS(10));
        }
        if (active) {
            adc_oneshot_read(unit,ma.ch,&discard);
            vTaskDelay(pdMS_TO_TICKS(5));
            TickType_t t=xTaskGetTickCount();
            for(int k=0;k<500;k++) {
                sample(&ma);
                xTaskDelayUntil(&t,pdMS_TO_TICKS(2));
            }
        }
    }
    bool restored=false;
    if (saved) {
        bool ok=modify_en(CFG1,orig_cfg);
        restored=modify_en(OUT1,orig_out) && ok;
    }
    // Repeat only the snapshot so the Mac can read it after USB re-enumeration.
    for(;;) {
        printf("ADC snapshot init=%d enabled=%d restored=%d rec=%u\n",init,active,restored,rec_transitions);
        if(vb.count) printf("ADC VBAT n=%d raw=%d pin_mV=%.2f lo=%d hi=%d battery_mV=%.1f\n",
            vb.count,vb.raw/vb.count,(double)vb.sum/vb.count,vb.min,vb.max,4.3*vb.sum/vb.count);
        if(ma.count) printf("ADC CURRENT n=%d raw=%d rail_mA=%.2f lo=%d hi=%d\n",
            ma.count,ma.raw/ma.count,(double)ma.sum/ma.count,ma.min,ma.max);
        fflush(stdout);
        vTaskDelay(pdMS_TO_TICKS(1000));
    }
}
