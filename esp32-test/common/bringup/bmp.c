#include "selftest.h"

char bmp_result[160] = "UI bus unavailable";
static i2c_master_dev_handle_t bmp;
static bool confirmed;
enum { CHIP_ID = 0x01, BMP581_ID = 0x50, INT_SOURCE = 0x15,
       DATA = 0x1D, INT_STATUS = 0x27,
       OSR_CONFIG = 0x36, ODR_CONFIG = 0x37 };

static esp_err_t bmp_read(uint8_t reg, uint8_t *bytes, size_t count)
{
    return i2c_master_transmit_receive(bmp, &reg, 1, bytes, count, TIMEOUT_MS);
}

static esp_err_t bmp_write(uint8_t reg, uint8_t val)
{
    const uint8_t msg[] = {reg, val};
    return i2c_master_transmit(bmp, msg, sizeof msg, TIMEOUT_MS);
}

// C42 ties INT to ground. Poll the status register, never enable the INT pin.
static esp_err_t sample(uint8_t *data)
{
    esp_err_t err = bmp_write(ODR_CONFIG, 0x80); // standby
    if (err != ESP_OK) return err;
    vTaskDelay(pdMS_TO_TICKS(5));
    err = bmp_write(OSR_CONFIG, 0x40); // enable pressure, both channels 1x
    if (err != ESP_OK) return err;
    // BST-BMP581-DS004-13 sections 4.7.1 and 7.6. Enable DRDY status only.
    // Leave INT_CONFIG.int_en at reset (0) because the pad is grounded.
    err = bmp_write(INT_SOURCE, 0x01);
    if (err != ESP_OK) return err;
    uint8_t status;
    err = bmp_read(INT_STATUS, &status, 1); // clear old data-ready
    if (err != ESP_OK) return err;
    err = bmp_write(ODR_CONFIG, 0x82); // one forced measurement
    if (err != ESP_OK) return err;
    for (int i = 0; i < 20; ++i) {
        vTaskDelay(pdMS_TO_TICKS(5));
        err = bmp_read(INT_STATUS, &status, 1);
        if (err != ESP_OK) return err;
        if (status & 1) return bmp_read(DATA, data, 6);
    }
    return ESP_ERR_TIMEOUT;
}

static uint32_t le24(const uint8_t *p)
{
    return p[0] | (p[1] << 8) | (p[2] << 16);
}

// A missing device never blocks the other boot tests.
void test_bmp(i2c_master_bus_handle_t bus)
{
    if (!bus) return;
    esp_err_t a = i2c_master_probe(bus, C42_BMP581_ADDR, TIMEOUT_MS);
    esp_err_t b = i2c_master_probe(bus, 0x47, TIMEOUT_MS);
    snprintf(bmp_result, sizeof bmp_result, "a46=%s a47=%s", esp_err_to_name(a), esp_err_to_name(b));
    if (a != ESP_OK && b != ESP_OK) return;
    const i2c_device_config_t dev = {
        .dev_addr_length = I2C_ADDR_BIT_LEN_7,
        .device_address = a == ESP_OK ? C42_BMP581_ADDR : 0x47,
        .scl_speed_hz = 100000
    };
    if (i2c_master_bus_add_device(bus, &dev, &bmp) != ESP_OK) return;
    uint8_t id = 0, state[2] = {0}, data[6];
    esp_err_t err = bmp_read(CHIP_ID, &id, 1);
    if (err == ESP_OK) err = bmp_read(INT_STATUS, state, sizeof state);
    if (err == ESP_OK && id == BMP581_ID && (state[1] & 6) == 2) {
        confirmed = true;
        err = sample(data);
        if (err == ESP_OK) {
            int32_t t = (int32_t)le24(data);
            if (t & 0x800000) t -= 0x1000000;
            snprintf(bmp_result, sizeof bmp_result, "addr=%02x id=%02x temp=%.2fC pressure=%.2fhPa",
                     dev.device_address, id, t / 65536.0, le24(data+3) / 6400.0);
            return;
        }
    }
    snprintf(bmp_result, sizeof bmp_result, "CHECK addr=%02x id=%02x state=%02x err=%s",
             dev.device_address, id, state[1], esp_err_to_name(err));
}

void monitor_bmp(void)
{
    uint8_t raw[6];
    data_now.temp=data_now.hpa=NAN;
    if(!confirmed || sample(raw)!=ESP_OK) return;
    int32_t t=(int32_t)le24(raw);
    if(t & 0x800000) t-=0x1000000;
    float p=le24(raw+3)/6400.0f;
    if(p<300 || p>1250) return;
    data_now.temp=t/65536.0f;
    data_now.hpa=p;
}
