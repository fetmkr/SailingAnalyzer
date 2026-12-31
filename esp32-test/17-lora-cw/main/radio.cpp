#include "radio.h"
#include "control.h"
#include "board_rak.h"
#include "c42_pins.h"
#include <atomic>
#include <RadioLib.h>
#include "driver/spi_master.h"
#include "esp_rom_sys.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

namespace radio {
namespace {
constexpr auto rst = gpio_num_t(rak::kLoraReset);
constexpr auto ant = GPIO_NUM_4; // RAK3112 switch supply, not a TX enable
constexpr auto cs = gpio_num_t(rak::kLoraCs);
std::atomic<bool> tripped{false};
esp_timer_handle_t guard = nullptr;

// Small, polling-only adapter. Like the distance test, SPI3 is exclusively
// owned by this task. CW has no TxDone interrupt and must be explicitly stopped.
class Bus final : public RadioLibHal {
    spi_device_handle_t dev = nullptr;
public:
    bool ok = true;
    Bus() : RadioLibHal(GPIO_MODE_INPUT, GPIO_MODE_OUTPUT, 0, 1,
                        GPIO_INTR_POSEDGE, GPIO_INTR_NEGEDGE) {}
    void init() override { spiBegin(); }
    void term() override { spiEnd(); }
    void pinMode(uint32_t pin, uint32_t mode) override {
        if (pin == RADIOLIB_NC) return;
        gpio_config_t cfg{};
        cfg.pin_bit_mask = 1ULL << pin;
        cfg.mode = gpio_mode_t(mode);
        if (gpio_config(&cfg) != ESP_OK) ok = false;
    }
    void digitalWrite(uint32_t pin, uint32_t value) override {
        if (pin != RADIOLIB_NC && gpio_set_level(gpio_num_t(pin), value) != ESP_OK) ok = false;
    }
    uint32_t digitalRead(uint32_t pin) override {
        return pin == RADIOLIB_NC ? 0 : gpio_get_level(gpio_num_t(pin));
    }
    void attachInterrupt(uint32_t, void (*)(), uint32_t) override { ok = false; }
    void detachInterrupt(uint32_t) override {}
    void delay(RadioLibTime_t ms) override { vTaskDelay(pdMS_TO_TICKS(ms)); }
    void delayMicroseconds(RadioLibTime_t us) override { esp_rom_delay_us(us); }
    RadioLibTime_t millis() override { return esp_timer_get_time()/1000; }
    RadioLibTime_t micros() override { return esp_timer_get_time(); }
    void yield() override { taskYIELD(); }
    long pulseIn(uint32_t, uint32_t, RadioLibTime_t) override { return 0; }
    void spiBegin() override {
        if (dev) return;
        spi_bus_config_t spi{};
        spi.miso_io_num = rak::kLoraMiso;
        spi.mosi_io_num = rak::kLoraMosi;
        spi.sclk_io_num = rak::kLoraSck;
        spi.quadwp_io_num = spi.quadhd_io_num = -1;
        spi.max_transfer_sz = 512;
        spi_device_interface_config_t device{};
        device.clock_speed_hz = 2000000;
        device.spics_io_num = -1;
        device.queue_size = 1;
        if (spi_bus_initialize(SPI3_HOST, &spi, SPI_DMA_CH_AUTO) != ESP_OK ||
            spi_bus_add_device(SPI3_HOST, &device, &dev) != ESP_OK) ok = false;
    }
    void spiBeginTransaction() override {}
    void spiEndTransaction() override {}
    void spiTransfer(uint8_t *out, size_t len, uint8_t *in) override {
        spi_transaction_t t{};
        t.length = len*8; t.tx_buffer = out; t.rx_buffer = in;
        if (!dev || spi_device_polling_transmit(dev, &t) != ESP_OK) {
            if (in) memset(in, 0, len);
            ok = false;
        }
    }
    void spiEnd() override {
        if (dev) { spi_bus_remove_device(dev); dev = nullptr; spi_bus_free(SPI3_HOST); }
    }
    // SX1262 GetStatus: status byte is clocked out during the second byte.
    bool mode(uint8_t expected) {
        const int64_t end = esp_timer_get_time()+5000;
        while (ok && !tripped.load() && esp_timer_get_time() < end) {
            if (!digitalRead(rak::kLoraBusy)) {
                uint8_t tx[2] = {RADIOLIB_SX126X_CMD_GET_STATUS, 0}, rx[2]{};
                digitalWrite(cs, 0);
                spiTransfer(tx, sizeof(tx), rx);
                digitalWrite(cs, 1);
                if (ok && (rx[1]&0x70) == expected) return true;
            }
            esp_rom_delay_us(50);
        }
        return false;
    }
};
Bus bus;
Module mod(&bus, rak::kLoraCs, rak::kLoraDio1, rak::kLoraReset, rak::kLoraBusy);
SX1262 rf(&mod);
}

bool failed() { return tripped.load(); }
void trip() {
    // Never rely on a working SPI bus to end a stuck unmodulated carrier.
    tripped.store(true);
    gpio_set_level(rst, 0);
    gpio_set_level(ant, 0);
    gpio_set_level(C42_REC_LED, 0);
}

bool init() {
    gpio_config_t pins{};
    pins.pin_bit_mask = (1ULL << rst) | (1ULL << ant) | (1ULL << C42_REC_LED);
    pins.mode = GPIO_MODE_OUTPUT;
    if (gpio_config(&pins) != ESP_OK || gpio_set_level(rst, 0) != ESP_OK ||
        gpio_set_level(C42_REC_LED, 0) != ESP_OK || gpio_set_level(ant, 1) != ESP_OK)
        return false;
    esp_timer_create_args_t args{};
    args.callback = [](void *) { trip(); };
    args.name = "cw_cutoff";
    if (esp_timer_create(&args, &guard) != ESP_OK) return false;
    // Same RAK3112 oscillator, antenna switch and power table as test 15.
    // CW itself uses no header, LoRa coding, chirps or packet payload.
    return rf.begin(922.5f, 250.0f, 7, 7, 0x12, 8, 10, rak::kLoraTcxoVolts) == 0 &&
           rf.setDio2AsRfSwitch(rak::kLoraDio2AsRfSwitch) == 0 &&
           rf.standby(RADIOLIB_SX126X_STANDBY_RC) == 0 &&
           bus.mode(RADIOLIB_SX126X_STATUS_MODE_STDBY_RC);
}

bool start(int dbm, int ms) {
    if (failed() || !bench::valid_power(dbm) || ms < 10 || ms > bench::max_ms ||
        rf.setOutputPower(dbm) != 0 || !bus.ok ||
        esp_timer_start_once(guard, (ms+25)*1000ULL) != ESP_OK ||
        rf.transmitDirect() != 0 || !bus.mode(RADIOLIB_SX126X_STATUS_MODE_TX) ||
        gpio_set_level(C42_REC_LED, 1) != ESP_OK || failed()) {
        trip();
        return false;
    }
    return true;
}

bool stop() {
    // Keep the independent cutoff armed until standby is confirmed.
    if (failed() || rf.standby(RADIOLIB_SX126X_STANDBY_RC) != 0 ||
        !bus.mode(RADIOLIB_SX126X_STATUS_MODE_STDBY_RC) ||
        esp_timer_stop_blocking(guard, pdMS_TO_TICKS(10)) != ESP_OK ||
        gpio_set_level(C42_REC_LED, 0) != ESP_OK || failed()) {
        trip();
        return false;
    }
    return true;
}
}
