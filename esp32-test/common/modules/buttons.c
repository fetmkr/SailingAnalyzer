#include "selftest.h"
#include <stdatomic.h>
#include "buttons.h"

// Sample independently of the display loop so a short push isn't missed.
// The board has external pull-ups. Count only stable released -> pressed edges.
static atomic_uint presses[2];
static atomic_uint held;
static bool ready;
static void scan(void *arg)
{
    unsigned stable = 0;
    unsigned previous = 0;
    for (;;) {
        unsigned pins = (unsigned)!gpio_get_level(C42_PANEL_BUTTON) |
                        ((unsigned)!gpio_get_level(C42_BUTTON2) << 1);
        unsigned changed = (pins ^ stable) & ~(pins ^ previous);
        if (changed) {
            stable ^= changed;
            atomic_store(&held, stable);
            for (unsigned i=0; i<2; ++i)
                if (changed & stable & (1u<<i)) atomic_fetch_add(&presses[i], 1u);
        }
        previous = pins;
        vTaskDelay(pdMS_TO_TICKS(10));
    }
}

static void start(void)
{
    const gpio_config_t cfg = {
        .pin_bit_mask = (1ULL << C42_PANEL_BUTTON) | (1ULL << C42_BUTTON2),
        .mode = GPIO_MODE_INPUT, .intr_type = GPIO_INTR_DISABLE
    };
    ready = gpio_config(&cfg)==ESP_OK &&
            xTaskCreate(scan, "switches", 2048, NULL, 2, NULL)==pdPASS;
}

unsigned buttons_held(void)
{
    return atomic_load(&held);
}

unsigned button_presses(unsigned index)
{
    return index<2 ? atomic_load(&presses[index]) : 0;
}

static void report(void)
{
    if (!ready) { puts("BUTTON INIT_FAIL"); return; }
    unsigned state = atomic_load(&held);
    printf("BUTTON B1=%u B2=%u presses=%u/%u\n", state&1u, (state>>1)&1u,
           atomic_load(&presses[0]), atomic_load(&presses[1]));
}

const c42_module_t button_probe = { .start = start, .report = report };
