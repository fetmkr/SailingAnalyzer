#include "selftest.h"
#include "esp_adc/adc_oneshot.h"
#include "esp_adc/adc_cali.h"
#include "esp_adc/adc_cali_scheme.h"

static char adc_result[160] = "unavailable";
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
static reading_t vb, ma;
static bool ready_adc, ready_current;
static void test_adc(void)
{
    bool ready = tca != NULL;

    const adc_oneshot_unit_init_cfg_t cfg={.unit_id=ADC_UNIT_1};
    bool init=adc_oneshot_new_unit(&cfg,&unit)==ESP_OK &&
        init_channel(&vb,C42_BAT_OR_CAN_RX,ADC_ATTEN_DB_2_5) &&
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
    snprintf(adc_result, sizeof adc_result,
             "bat_mV=%.1f n=%d rail_mA=%.2f n=%d enabled=%d restored=%d",
             vb.count ? 4.3*vb.sum/vb.count : -1.0, vb.count,
             ma.count ? (double)ma.sum/ma.count : -1.0, ma.count, active, restored);
    ready_adc=init;
    ready_current=active && restored && modify_en(OUT1,P16) && modify_en(CFG1,0);
}

// Same calibration and gain as boot. Settle after each channel switch.
static void monitor_adc(void)
{
    data_now.vb=data_now.ma=NAN;
    if(!ready_adc) return;
    int discard;
    vb.count=vb.sum=vb.raw=ma.count=ma.sum=ma.raw=0;
    adc_oneshot_read(unit,vb.ch,&discard);
    vTaskDelay(pdMS_TO_TICKS(10));
    for(int i=0;i<16;++i){
        sample(&vb);
        vTaskDelay(pdMS_TO_TICKS(2));
    }
    if(vb.count) data_now.vb=0.0043f*vb.sum/vb.count;
    uint8_t enabled;
    if(!ready_current || !read_reg(IN1,&enabled) || !(enabled&P16)) return;
    adc_oneshot_read(unit,ma.ch,&discard);
    vTaskDelay(pdMS_TO_TICKS(5));
    for(int k=0;k<40;++k){
        sample(&ma);
        vTaskDelay(pdMS_TO_TICKS(2));
    }
    if(ma.count) data_now.ma=(float)ma.sum/ma.count;
}

static void report_adc(void)
{
    printf("BOOT ADC %s\n", adc_result);
}

const c42_module_t race_adc = {
    .start = test_adc, .sample = monitor_adc, .report = report_adc,
};
