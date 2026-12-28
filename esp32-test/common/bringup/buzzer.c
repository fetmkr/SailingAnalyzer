#include "selftest.h"
#include "driver/ledc.h"
#include "esp_rom_sys.h"

char tone_result[120] = "PWM init failed";

enum { START_HZ = 500, END_HZ = 3000, INTERVALS = 300, SWEEP_MS = 3000 };

static bool pwm_ready;

static bool setup_pwm(void)
{
    if (pwm_ready) return true;
    // U3 DIN stays low until the three-second sweep, then returns low.
    const ledc_timer_config_t timer = {
        .speed_mode = LEDC_LOW_SPEED_MODE, .timer_num = LEDC_TIMER_0,
        .duty_resolution = LEDC_TIMER_10_BIT, .freq_hz = START_HZ,
        .clk_cfg = LEDC_AUTO_CLK,
    };
    const ledc_channel_config_t tone = {
        .gpio_num = C42_BUZZ_PWM, .speed_mode = LEDC_LOW_SPEED_MODE,
        .channel = LEDC_CHANNEL_0, .timer_sel = LEDC_TIMER_0,
        .intr_type = LEDC_INTR_DISABLE, .duty = 0, .hpoint = 0,
    };
    if (ledc_timer_config(&timer) != ESP_OK || ledc_channel_config(&tone) != ESP_OK)
        return false;
    if (gpio_input_enable(C42_BUZZ_PWM) != ESP_OK) return false;
    pwm_ready=true;
    return true;
}

void test_buzzer(void)
{
    if (!setup_pwm()) return;
    unsigned changes = 0, steps = 0, first = 0, mid = 0, last = 0;
    TickType_t start = xTaskGetTickCount(), next = start;
    esp_err_t result = ledc_set_duty(LEDC_LOW_SPEED_MODE, LEDC_CHANNEL_0, 512);
    if (result == ESP_OK) result = ledc_update_duty(LEDC_LOW_SPEED_MODE, LEDC_CHANNEL_0);
    // Linear sweep, rounding each step independently to reach both endpoints.
    for (unsigned i = 0; i <= INTERVALS && result == ESP_OK; ++i) {
        unsigned target = START_HZ + ((END_HZ - START_HZ) * i + INTERVALS / 2) / INTERVALS;
        result = ledc_set_freq(LEDC_LOW_SPEED_MODE, LEDC_TIMER_0, target);
        if (result != ESP_OK) break;
        unsigned hz = ledc_get_freq(LEDC_LOW_SPEED_MODE, LEDC_TIMER_0);
        if (i == 0) first = hz;
        if (i == INTERVALS / 2) mid = hz;
        last = hz;
        ++steps;
        int prev = gpio_get_level(C42_BUZZ_PWM);
        for (int j = 0; j < 32; ++j) {
            esp_rom_delay_us(25);
            int level = gpio_get_level(C42_BUZZ_PWM);
            changes += (level != prev);
            prev = level;
        }
        TickType_t until = start + pdMS_TO_TICKS(((i + 1) * SWEEP_MS) / (INTERVALS + 1));
        xTaskDelayUntil(&next, until - next);
    }
    esp_err_t stop = ledc_stop(LEDC_LOW_SPEED_MODE, LEDC_CHANNEL_0, 0);
    unsigned duration = (unsigned)(xTaskGetTickCount()-start) * portTICK_PERIOD_MS;
    int idle = gpio_get_level(C42_BUZZ_PWM);
    bool ok = result == ESP_OK && stop == ESP_OK && steps == INTERVALS + 1 && changes && !idle;
    snprintf(tone_result, sizeof tone_result, "PWM=%s steps=%u ms=%u Hz=%u/%u/%u edges=%u idle=%d",
             ok ? "OK" : "FAIL", steps, duration, first, mid, last, changes, idle);
}

// Re-use the tested PWM output. Zero silences the channel and holds DIN low.
void guide_tone(unsigned hz)
{
    if (!pwm_ready) return;
    if (!hz || ledc_set_freq(LEDC_LOW_SPEED_MODE,LEDC_TIMER_0,hz)!=ESP_OK ||
        ledc_set_duty(LEDC_LOW_SPEED_MODE,LEDC_CHANNEL_0,512)!=ESP_OK ||
        ledc_update_duty(LEDC_LOW_SPEED_MODE,LEDC_CHANNEL_0)!=ESP_OK)
        ledc_stop(LEDC_LOW_SPEED_MODE,LEDC_CHANNEL_0,0);
}

// One bounded note. No frequency sweep, and no LED or I2C access while sounding.
void compass_beep(bool end)
{
    if (!setup_pwm()) return;
    unsigned hz=end?3000:2000, duration=end?90:280;
    guide_tone(hz);
    TickType_t start=xTaskGetTickCount();
    // A frequency update can wait for the initial 500 Hz timer rollover.
    // Observe the running waveform instead of only the first 1.6 ms.
    vTaskDelay(pdMS_TO_TICKS(5));
    int previous=gpio_get_level(C42_BUZZ_PWM);
    unsigned changes=0;
    for (unsigned i=0;i<64;i++) {
        esp_rom_delay_us(25);
        int next=gpio_get_level(C42_BUZZ_PWM);
        changes+=next!=previous;
        previous=next;
    }
    xTaskDelayUntil(&start,pdMS_TO_TICKS(duration));
    guide_tone(0);
    snprintf(tone_result, sizeof tone_result, "%s %uHz %ums edges=%u idle=%d",
             end?"DONE":"START", hz, duration, changes, gpio_get_level(C42_BUZZ_PWM));
    printf("COMPASS %s\n",tone_result);
}
