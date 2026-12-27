#include <stdbool.h>
#include <stdio.h>
#include <string.h>
#include "driver/uart.h"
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

// Passive only, no command or configuration is sent to the receiver.
// Do not print raw sentences, time, or coordinates over the diagnostic port.
enum { GNSS_PORT = UART_NUM_1, WINDOW_MS = 2400 };
static const int rates[] = {115200, 9600, 38400, 57600, 19200, 230400, 4800, 460800, 921600};
static char line[256];
static size_t pos;
static unsigned good, bad, gga, rmc;
static int quality, sats;
static char valid;
static int hexval(char ch)
{
    if (ch >= '0' && ch <= '9') return ch - '0';
    if (ch >= 'A' && ch <= 'F') return ch - 'A' + 10;
    if (ch >= 'a' && ch <= 'f') return ch - 'a' + 10;
    return -1;
}

static void parse(void)
{
    if (pos < 10 || line[6] != ',' || line[pos-3] != '*') return;
    unsigned sum = 0;
    for (size_t i=1; i<pos-3; ++i) sum ^= (uint8_t)line[i];
    int hi = hexval(line[pos-2]), lo = hexval(line[pos-1]);
    if (hi < 0 || lo < 0 || sum != (unsigned)(hi*16+lo)) {
        ++bad;
        return;
    }
    ++good;
    line[pos-3] = 0;
    bool is_gga = !memcmp(line+3, "GGA", 3);
    bool is_rmc = !memcmp(line+3, "RMC", 3);
    if (is_gga) ++gga;
    if (is_rmc) ++rmc;
    int field = 0;
    for (char *p = line; *p; ++p) {
        if (*p != ',') continue;
        ++field;
        if (is_rmc && field == 2 && (p[1] == 'A' || p[1] == 'V')) valid = p[1];
        if (is_gga && field == 6 && p[1] >= '0' && p[1] <= '9') quality = p[1]-'0';
        if (is_gga && field == 7 && p[1] >= '0' && p[1] <= '9') {
            sats = p[1]-'0';
            if (p[2] >= '0' && p[2] <= '9') sats = sats*10 + p[2]-'0';
        }
    }
}

static void feed(uint8_t ch)
{
    if (ch == '$') { pos = 0; line[pos++] = '$'; }
    else if (ch == '\r' || ch == '\n') {
        if (pos) parse();
        pos = 0;
    } else if (ch < 32 || ch > 126 || pos == sizeof line) pos = 0;
    else if (pos) line[pos++] = ch;
}

void app_main(void)
{
    const gpio_config_t rec = {
        .pin_bit_mask = 1ULL << C42_REC_LED,
        .mode = GPIO_MODE_OUTPUT,
        .intr_type = GPIO_INTR_DISABLE,
    };
    ESP_ERROR_CHECK(gpio_config(&rec));
    ESP_ERROR_CHECK(gpio_set_level(C42_REC_LED, 1));
    vTaskDelay(pdMS_TO_TICKS(100));
    bool leds = setup_leds() && show(LED_MASK);
    const uart_config_t serial = {
        .baud_rate = rates[0], .data_bits = UART_DATA_8_BITS,
        .parity = UART_PARITY_DISABLE, .stop_bits = UART_STOP_BITS_1,
        .flow_ctrl = UART_HW_FLOWCTRL_DISABLE, .source_clk = UART_SCLK_DEFAULT,
    };
    ESP_ERROR_CHECK(uart_param_config(GNSS_PORT, &serial));
    ESP_ERROR_CHECK(uart_set_pin(GNSS_PORT, UART_PIN_NO_CHANGE, C42_GNSS_RX,
                                 UART_PIN_NO_CHANGE, UART_PIN_NO_CHANGE));
    ESP_ERROR_CHECK(uart_driver_install(GNSS_PORT, 8192, 0, 0, NULL, 0));
    uint8_t p1 = 0;
    int reset_high = leds && read_reg(1, &p1) ? (p1 & 1) : -1;
    unsigned idx = 0;
    bool change = true;
    for (unsigned n=1;; ++n) {
        if (change) {
            ESP_ERROR_CHECK(uart_set_baudrate(GNSS_PORT, rates[idx]));
            ESP_ERROR_CHECK(uart_flush_input(GNSS_PORT));
            pos = 0;
            change = false;
        }
        good = bad = gga = rmc = 0;
        quality = sats = -1;
        valid = '-';
        unsigned bytes = 0;
        uint8_t buf[256];
        TickType_t start = xTaskGetTickCount();
        while (xTaskGetTickCount()-start < pdMS_TO_TICKS(WINDOW_MS)) {
            int count = uart_read_bytes(GNSS_PORT, buf, sizeof buf, pdMS_TO_TICKS(30));
            if (count > 0) bytes += count;
            for (int j=0; j<count; ++j) feed(buf[j]);
        }
        printf("GNSS n=%u baud=%d bytes=%u ok=%u bad=%u gga=%u rmc=%u fix=%d sats=%d valid=%c reset=%d leds=%d rx=%d\n",
               n, rates[idx], bytes, good, bad, gga, rmc, quality, sats, valid,
               reset_high, leds, gpio_get_level(C42_GNSS_RX));
        fflush(stdout);
        if (good < 2) {
            idx = (idx+1) % (sizeof rates/sizeof rates[0]);
            change = true;
        }
    }
}
