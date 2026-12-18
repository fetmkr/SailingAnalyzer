#pragma once
// Main C39, both assembly variants. TCA9535 at 7-bit address 0x20.
// Callbacks perform a single register read/write, return 0 on success.
// Take the same lock as every other U15 user around each whole call. If your
// driver caches register values, update its cache through these callbacks.
#include <stdbool.h>
#include <stdint.h>
typedef struct {
    void *user;
    int (*read)(void *user, uint8_t reg, uint8_t *value);
    int (*write)(void *user, uint8_t reg, uint8_t value);
} c39_tca_bus;

static inline bool c39_led_power(const c39_tca_bus *bus, bool on)
{
    // GPIO42 must already be LOW. Preload latch before taking P17 out of
    // its reset input state. Read OUTPUT, never INPUT, for the other bits.
    const uint8_t latch = 0x03, config = 0x07, mask = 0x80;
    uint8_t val, cfg;
    if (!bus || !bus->read || !bus->write) return false;
    if (bus->read(bus->user, latch, &val)) return false;
    val = (uint8_t)((val & ~mask) | (on ? mask : 0));
    if (bus->write(bus->user, latch, val)) return false;
    if (bus->read(bus->user, config, &cfg)) return false;
    if ((cfg & mask) && bus->write(bus->user, config, (uint8_t)(cfg & ~mask))) return false;
    if (bus->read(bus->user, latch, &val) || bus->read(bus->user, config, &cfg)) return false;
    return !(cfg & mask) && ((val & mask) != 0) == on;
}

#ifdef ESP_PLATFORM
#include "../C38/routing-17/c38_sleep_gpio.h"
#include "esp_rom_sys.h"
// Finish SD and UART transfers and send 4 black pixels. Wait for RMT TX done,
// then leave RMT idle low, detach RMT/UART and block new sends. Keep I2C up.
// Normal R121 / R108 / R109 assembly only. No JTAG on GPIO42.
// On any error, abort sleep and recover the bus or restore peripheral drivers.
static inline esp_err_t c39_prepare_sleep(const c39_tca_bus *bus)
{
    esp_err_t e = c38_set_sleep_idle();
    if (e != ESP_OK) return e;
    esp_rom_delay_us(300);
    if (!c39_led_power(bus, false)) return ESP_FAIL;
    return c38_hold_for_sleep();
}
// After deep sleep, restore the idle levels and release holds before RMT
// restarts. Use the global hold policy described in c38_sleep_gpio.h.
// On cold boot, set GPIO42 low and use c39_led_power(bus, false) first.
// To light the LEDs, call c39_led_power(bus, true) with GPIO42 low, wait
// for stable LED_5V and a reset interval, then enable RMT and send new GRB.
#endif
