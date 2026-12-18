#pragma once
// C41 example, not a firmware build. Hold the common U15 lock across each call.
// Bus callbacks return zero on success, operate on TCA9535 address 0x20 and
// must share any register cache with the rest of the application.
#include <stdbool.h>
#include <stdint.h>
typedef struct {
    void *ctx;
    int (*read)(void *, uint8_t, uint8_t *);
    int (*write)(void *, uint8_t, uint8_t);
} c41_tca_bus;

enum { C41_GPS = 1, C41_LORA = 2, C41_BLE = 4, C41_MASK = 7 };

// Call with zero on startup, before sleep and after wake. Write the latch
// before enabling outputs. Read back the latch, never sample inputs for RMW.
// Preserve P03..P07 including J12 P03 and spare P06, P07. No P1 register is accessed.
static inline bool c41_links(const c41_tca_bus *b, uint8_t lights) {
    const uint8_t out0 = 2, cfg0 = 6;
    uint8_t prev, cfg, got;
    if (!b || !b->read || !b->write || (lights & ~C41_MASK)) return false;
    if (b->read(b->ctx, out0, &prev)) return false;
    const uint8_t next = (uint8_t)((prev & ~C41_MASK) | lights);
    if (prev != next && b->write(b->ctx, out0, next)) return false;
    if (b->read(b->ctx, out0, &got) || got != next) return false;
    if (b->read(b->ctx, cfg0, &cfg)) return false;
    if ((cfg & C41_MASK) && b->write(b->ctx, cfg0, (uint8_t)(cfg & ~C41_MASK))) return false;
    return !b->read(b->ctx, cfg0, &got) && got == (cfg & ~C41_MASK);
}

#ifdef ESP_PLATFORM
#include "driver/gpio.h"
// Standard assembly R121 fitted. No external JTAG on GPIO42.
// Run after releasing any previous GPIO hold. Call at startup, REC off.
static inline esp_err_t c41_rec_init(void) {
    esp_err_t e = gpio_set_level(GPIO_NUM_42, 0);
    if (e != ESP_OK) return e;
    return gpio_set_direction(GPIO_NUM_42, GPIO_MODE_OUTPUT);
}
static inline esp_err_t c41_rec(bool recording) {
    return gpio_set_level(GPIO_NUM_42, recording ? 1 : 0);
}
#endif
