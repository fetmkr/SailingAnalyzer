#include "control.h"
#include "radio.h"
#include "c42_pins.h"
#include "driver/usb_serial_jtag.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include <cstdarg>
#include <cstdio>

#if CONFIG_BT_ENABLED || CONFIG_ESP_WIFI_ENABLED || !CONFIG_ESP_CONSOLE_USB_SERIAL_JTAG || CONFIG_FREERTOS_HZ != 1000
#error "C42 bench test needs 1 ms ticks, USB Serial/JTAG, and no Wi-Fi or Bluetooth"
#endif

namespace {
using namespace bench;
Program run;
Console console;
bool watch_usb = false;
int64_t inhibited_until = 0;

int64_t now() { return esp_timer_get_time()/1000; }

// A missing host or a full USB buffer must never extend a transmission.
void logline(const char *format, ...) {
    if (!usb_serial_jtag_is_connected()) return;
    char line[160];
    va_list ap;
    va_start(ap, format);
    int n = vsnprintf(line, sizeof(line)-2, format, ap);
    va_end(ap);
    if (n < 0 || n >= int(sizeof(line))-2) return;
    line[n++] = '\r'; line[n++] = '\n';
    usb_serial_jtag_write_bytes(line, n, 0);
}
void status() {
    logline("CW17 %s 922500000 Hz %s", radio::failed() ? "FAULT RESET LOW" :
        run.on ? "TX" : run.running() ? "GAP" : "IDLE OFF",
#ifdef CW_BUTTONS
        "USB+BUTTONS"
#else
        "USB ONLY"
#endif
    );
}
void abort_run(const char *reason) {
    if (run.on) radio::stop();
    run.cancel();
    console.clear();
    inhibited_until = now()+250;
    logline("%lld STOP %s %s", now(), reason, radio::failed() ? "FAULT" : "OFF");
}
void command(Request r, bool usb) {
    switch (r.action) {
        case Action::None: return;
        case Action::Stop: abort_run("USER"); return;
        case Action::Status: status(); return;
        case Action::Help:
            logline("50 ohm load + attenuation required. test [dBm] | sweep | cw dBm ms | stop | status");
            return;
        case Action::Invalid: logline("ERR syntax or range"); return;
        default: break;
    }
    if (radio::failed() || run.running() || now()<inhibited_until ||
        (usb && !usb_serial_jtag_is_connected())) {
        logline("ERR busy, inhibited or fault");
        return;
    }
    watch_usb = usb || usb_serial_jtag_is_connected();
    if (run.start(r, now())) logline("%lld START %s", now(),
        r.action==Action::Test ? "test" : r.action==Action::Sweep ? "sweep" : "cw");
}

void service() {
    if (!run.running()) return;
    if (radio::failed()) { abort_run("GUARD"); return; }
    if (watch_usb && !usb_serial_jtag_is_connected()) { abort_run("USB"); return; }
    if (now() < run.deadline) return;
    if (run.on) {
        if (!radio::stop()) { abort_run("STANDBY"); return; }
        const auto t = now();
        run.ended(t);
        logline("%lld OFF%s", t, run.running() ? "" : " DONE");
    } else {
        auto p = run.next();
        if (!radio::start(p.dbm, p.on_ms)) { abort_run("TX"); return; }
        const auto t = now();
        run.began(t);
        logline("%lld ON round=%d step=%d sample=%d set_dBm=%d ms=%d",
                t,p.round,p.step,p.sample,p.dbm,p.on_ms);
    }
}
}

extern "C" void app_main() {
    // No peripheral from test 15 starts here. Assert reset before USB setup.
    if (!radio::init()) radio::trip();
    usb_serial_jtag_driver_config_t usb{};
    usb.tx_buffer_size = 4096;
    usb.rx_buffer_size = 512;
    if (!usb_serial_jtag_is_driver_installed() &&
        usb_serial_jtag_driver_install(&usb) != ESP_OK) {
        radio::trip();
        return;
    }
#ifdef CW_BUTTONS
    Buttons keys;
    gpio_config_t cfg{};
    cfg.pin_bit_mask = (1ULL<<C42_PANEL_BUTTON) | (1ULL<<C42_BUTTON2);
    cfg.mode = GPIO_MODE_INPUT;
    cfg.pull_up_en = GPIO_PULLUP_ENABLE;
    if (gpio_config(&cfg) != ESP_OK) radio::trip();
#endif
    bool previous = false;
    for (;;) {
        const bool online = usb_serial_jtag_is_connected();
        if (online != previous) {
            console.clear();
            if (online) status();
            else if (run.running() && watch_usb) abort_run("USB");
            previous = online;
        }
        uint8_t bytes[64];
        int n = usb_serial_jtag_read_bytes(bytes, sizeof(bytes), 0);
        if (online) for (int i=0; i<n; ++i) command(console.feed(bytes[i]), true);
#ifdef CW_BUTTONS
        command(keys.poll(now(), !gpio_get_level(C42_PANEL_BUTTON),
                          !gpio_get_level(C42_BUTTON2), run.running()), false);
#endif
        service();
        vTaskDelay(1);
    }
}
