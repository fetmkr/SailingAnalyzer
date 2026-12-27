#include <stdbool.h>
#include <stdio.h>
#include "esp_rom_sys.h"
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
static i2c_master_dev_handle_t tca, bno[2];
static i2c_master_bus_handle_t imu_bus;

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

// CEVA BNO08X v1.17, pp. 13-15, 22-24, 43: I2C SHTP, product ID only.
// Leave the independent UI bus, GNSS reset and current enable settings alone.
static bool setup_imu(void)
{
    const gpio_config_t intr = {
        .pin_bit_mask = 1ULL << C42_BNO_INT_N,
        .mode = GPIO_MODE_INPUT, .pull_up_en = GPIO_PULLUP_ENABLE,
        .intr_type = GPIO_INTR_DISABLE,
    };
    const i2c_master_bus_config_t cfg = {
        .i2c_port = I2C_NUM_1,
        .sda_io_num = C42_BNO_SDA, .scl_io_num = C42_BNO_SCL,
        .clk_source = I2C_CLK_SRC_DEFAULT, .glitch_ignore_cnt = 7,
        .flags.enable_internal_pullup = false,
    };
    if (gpio_config(&intr) != ESP_OK || i2c_new_master_bus(&cfg, &imu_bus) != ESP_OK)
        return false;
    for (int i = 0; i < 2; ++i) {
        const i2c_device_config_t dev = {
            .dev_addr_length = I2C_ADDR_BIT_LEN_7,
            .device_address = C42_BNO086_ADDR + i,
            .scl_speed_hz = 100000, .scl_wait_us = 15000,
        };
        if (i2c_master_bus_add_device(imu_bus, &dev, &bno[i]) != ESP_OK) return false;
    }
    return true;
}

static uint8_t packet[1024];
static unsigned frames, products, part, major, minor, failures;
static int last_channel = -1, last_report = -1;

static esp_err_t last_rx;
static unsigned last_length;

static bool receive_frame(i2c_master_dev_handle_t dev)
{
    uint8_t header[4];
    last_rx = i2c_master_receive(dev, header, 4, 100);
    if (last_rx != ESP_OK) return false;
    unsigned len = header[0] | ((header[1] & 0x7F) << 8);
    last_length = len;
    if (len == 0) return true; // BNO086 returns zero length when polled with no pending data.
    if (len <= 4 || len > sizeof packet || header[2] > 5) return false;
    // A header-only read may advance the sequence. Validate the complete
    // transfer independently, including its announced size and report channel.
    last_rx = i2c_master_receive(dev, packet, len, 200);
    if (last_rx != ESP_OK) return false;
    unsigned actual = packet[0] | ((packet[1] & 0x7F) << 8);
    if (frames < 6 || (actual != len && failures < 10)) {
        printf("BNO086 header=%02x%02x/%u/%u full=%02x%02x/%u/%u report=%02x\n",
               header[0], header[1], header[2], header[3],
               packet[0], packet[1], packet[2], packet[3], packet[4]);
    }
    if (actual != len || packet[2] != header[2] || packet[2] > 5) return false;
    ++frames;
    last_channel = packet[2];
    last_report = packet[4];
    if (len >= 18 && packet[2] == 2 && packet[4] == 0xF8) {
        major = packet[6];
        minor = packet[7];
        part = packet[8] | (packet[9] << 8) | (packet[10] << 16) | ((unsigned)packet[11] << 24);
        ++products;
    }
    return true;
}

static void drain(i2c_master_dev_handle_t dev, unsigned ms)
{
    const TickType_t start = xTaskGetTickCount();
    unsigned poll = 0;
    do {
        if ((!gpio_get_level(C42_BNO_INT_N) || (++poll % 10 == 0)) && !receive_frame(dev)) {
            ++failures;
            vTaskDelay(pdMS_TO_TICKS(10));
        }
        vTaskDelay(pdMS_TO_TICKS(2));
    } while (xTaskGetTickCount() - start < pdMS_TO_TICKS(ms));
}

// TCA9535 P11 controls only the IMU. Pulse low, then release to the board pull-up.
static bool reset_imu(void)
{
    uint8_t latch, cfg;
    if (!read_reg(3, &latch) || !read_reg(7, &cfg) || !(cfg & 2)) return false;
    const uint8_t low[] = {3, latch & ~2};
    const uint8_t drive[] = {7, cfg & ~2};
    const uint8_t release[] = {7, cfg};
    const uint8_t restore[] = {3, latch};
    if (i2c_master_transmit(tca, low, 2, TIMEOUT_MS) != ESP_OK) return false;
    bool pulsed = i2c_master_transmit(tca, drive, 2, TIMEOUT_MS) == ESP_OK;
    vTaskDelay(pdMS_TO_TICKS(10));
    esp_err_t result = i2c_master_transmit(tca, release, 2, TIMEOUT_MS);
    esp_err_t restored = i2c_master_transmit(tca, restore, 2, TIMEOUT_MS);
    return pulsed && result == ESP_OK && restored == ESP_OK;
}

// Independent electrical check before attaching I2C1. Only pull low or release.
// Two bits in each sample are SDA then SCL, with SCL in the low bit.
static unsigned levels(void)
{
    return (gpio_get_level(C42_BNO_SDA) << 1) | gpio_get_level(C42_BNO_SCL);
}

static unsigned drive(int sda, int scl)
{
    if (!scl) gpio_set_level(C42_BNO_SCL, 0);
    gpio_set_level(C42_BNO_SDA, sda);
    if (scl) gpio_set_level(C42_BNO_SCL, 1);
    esp_rom_delay_us(25);
    return levels();
}

static unsigned check_lines(void)
{
    unsigned idle = drive(1,1);
    unsigned clk_low = drive(1,0);
    unsigned both = drive(0,0);
    unsigned data_low = drive(0,1);
    unsigned stop = drive(1,1);
    return (idle << 16) | (clk_low << 12) | (both << 8) | (data_low << 4) | stop;
}

static int check_address(unsigned address)
{
    if (drive(1,1) != 3) return -1;
    drive(0,1);
    for (int i=7; i>=0; --i) {
        unsigned bit = (address << 1 >> i) & 1;
        drive(bit,0);
        if (drive(bit,1) != (bit * 2 + 1)) {
            drive(0,0); drive(0,1); drive(1,1);
            return -2;
        }
    }
    drive(1,0);
    unsigned raw = drive(1,1);
    drive(0,0); drive(0,1); drive(1,1);
    return (raw & 1) ? (raw == 1) : -3;
}

static void heartbeat(void *arg)
{
    TickType_t next = xTaskGetTickCount();
    bool on = true;
    for (;;) {
        gpio_set_level(C42_REC_LED, on);
        on = !on;
        xTaskDelayUntil(&next, pdMS_TO_TICKS(500));
    }
}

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
    bool leds = setup_leds() && show(LED_MASK);
    const gpio_config_t pins = {
        .pin_bit_mask = (1ULL << C42_BNO_SDA) | (1ULL << C42_BNO_SCL),
        .mode = GPIO_MODE_INPUT_OUTPUT_OD, .intr_type = GPIO_INTR_DISABLE,
    };
    gpio_set_level(C42_BNO_SDA, 1);
    gpio_set_level(C42_BNO_SCL, 1);
    ESP_ERROR_CHECK(gpio_config(&pins));
    vTaskDelay(pdMS_TO_TICKS(50));
    // Use the weakest drive for this check. Never keep clocking a line held high.
    gpio_set_drive_capability(C42_BNO_SDA, GPIO_DRIVE_CAP_0);
    gpio_set_drive_capability(C42_BNO_SCL, GPIO_DRIVE_CAP_0);
    unsigned ext = check_lines();
    if (ext != 0x32013) {
        gpio_set_direction(C42_BNO_SDA, GPIO_MODE_INPUT);
        gpio_set_direction(C42_BNO_SCL, GPIO_MODE_INPUT);
        for (;;) {
            printf("BNO086 stopped lines=%05x expected=32013 released_sda=%d released_scl=%d leds=%d\n",
                   ext, gpio_get_level(C42_BNO_SDA), gpio_get_level(C42_BNO_SCL), leds);
            fflush(stdout);
            vTaskDelay(pdMS_TO_TICKS(1000));
        }
    }
    gpio_pullup_en(C42_BNO_SDA);
    gpio_pullup_en(C42_BNO_SCL);
    vTaskDelay(pdMS_TO_TICKS(10));
    unsigned pu = check_lines();
    int ackctrl = check_address(0x55);
    int ackmain = check_address(0x4A);
    int ackalt = check_address(0x4B);
    bool imu = setup_imu();
    vTaskDelay(pdMS_TO_TICKS(300));
    uint8_t seq = 0;
    int init_sda = gpio_get_level(C42_BNO_SDA);
    int init_scl = gpio_get_level(C42_BNO_SCL);
    int reset = leds && imu && reset_imu();
    vTaskDelay(pdMS_TO_TICKS(400));
    for (unsigned n = 1;; ++n) {
        uint8_t p1 = 0;
        int rst = leds && read_reg(1, &p1) ? ((p1 >> 1) & 1) : -1;
        int sda = gpio_get_level(C42_BNO_SDA), scl = gpio_get_level(C42_BNO_SCL);
        int irq = gpio_get_level(C42_BNO_INT_N);
        esp_err_t ctrl = imu ? i2c_master_probe(imu_bus, 0x55, 100) : ESP_ERR_INVALID_STATE;
        esp_err_t a = imu ? i2c_master_probe(imu_bus, C42_BNO086_ADDR, 100) : ESP_ERR_INVALID_STATE;
        esp_err_t b = imu ? i2c_master_probe(imu_bus, C42_BNO086_ADDR + 1, 100) : ESP_ERR_INVALID_STATE;
        i2c_master_dev_handle_t dev = a == ESP_OK ? bno[0] : b == ESP_OK ? bno[1] : NULL;
        esp_err_t tx = ESP_ERR_NOT_FOUND;
        unsigned old = products;
        if (dev && ctrl == ESP_ERR_NOT_FOUND && scl && sda && products < 4 && n <= 16) {
            drain(dev, 110);
            const uint8_t request[] = {6, 0, 2, seq++, 0xF9, 0};
            tx = i2c_master_transmit(dev, request, sizeof request, 100);
            if (tx == ESP_OK) drain(dev, 400);
        }
        printf("BNO086 lines=%05x weak=%05x soft55=%d soft4A=%d soft4B=%d\n", ext, pu, ackctrl, ackmain, ackalt);
        printf("BNO086 n=%u leds=%d startup=%d%d pulse=%d rst=%d sda=%d scl=%d int=%d ctrl=%s a4A=%s a4B=%s tx=%s rx=%s len=%u frames=%u last=%d/%d errors=%u ids=%u new=%u part=%u sw=%u.%u\n",
               n, leds, init_sda, init_scl, reset, rst, sda, scl, irq, esp_err_to_name(ctrl),
               esp_err_to_name(a), esp_err_to_name(b), esp_err_to_name(tx), dev && ctrl == ESP_ERR_NOT_FOUND && scl && sda ? esp_err_to_name(last_rx) : "skip",
               last_length, frames, last_channel, last_report, failures, products, products-old, part, major, minor);
        fflush(stdout);
        vTaskDelay(pdMS_TO_TICKS(tx == ESP_OK ? 500 : 1000));
    }
}
