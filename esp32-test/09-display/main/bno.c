#include "selftest.h"

char imu_result[160] = "IMU init failed";
static i2c_master_dev_handle_t bno[2];
static i2c_master_bus_handle_t imu_bus;

// CEVA BNO08X v1.17, pp. 13-15, 22-24, 43: I2C SHTP, product ID then magnetic rotation vector.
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

static i2c_master_dev_handle_t live_imu;
static TickType_t last_attitude;
static float q14(const uint8_t *p)
{
    return (int16_t)(p[0]|(p[1]<<8))/16384.0f;
}
// SH-2 0x05, sensor to magnetic ENU. C42 upright: antenna up, USB down,
// parts face the sailor. The bow points out of the back of the PCB (-Z).
// Project -column 3 of the quaternion matrix; no persistent sensor remap.
static void rotation(const uint8_t *p, unsigned n)
{
    while(n){
        if((*p==0xfb || *p==0xfa) && n>=5){p+=5;n-=5;continue;}
        if(*p!=5 || n<14) break;
        float x=q14(p+4),y=q14(p+6),z=q14(p+8),w=q14(p+10);
        float norm=x*x+y*y+z*z+w*w;
        float east = -2.0f * (x*z + w*y);
        float north = 2.0f * (w*x - y*z);
        const float deg = 57.2957795f;
        data_now.hdg = data_now.heel = data_now.pitch = NAN;
        if (norm > 0.85f && norm < 1.15f) {
            // +X starboard, +Y mast up, -Z bow. Use the same attitude for
            // all three angles. Positive = bow up / starboard down.
            float bow_up = 2.0f * (x*x + y*y) - norm;
            float horizontal = sqrtf(east*east + north*north);
            data_now.pitch = atan2f(bow_up, horizontal) * deg;
            // Near vertical bow, heading and heel cannot be separated.
            if (horizontal > 0.1f * norm) {
                float starboard_up = 2.0f * (x*z - w*y);
                float mast_up = 2.0f * (y*z + w*x);
                data_now.heel = atan2f(-starboard_up, mast_up) * deg;
                float h = atan2f(east, north) * deg;
                if (h < 0) h += 360.0f;
                data_now.hdg = h >= 360.0f ? 0.0f : h;
            }
            data_now.accuracy = p[2] & 3;
            last_attitude = xTaskGetTickCount();
        }
        p+=14;n-=14;
    }
}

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
    if(packet[2]==3 && live_imu) rotation(packet+4,len-4);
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

void test_bno(void)
{
    if (!setup_imu()) return;
    bool reset = tca && reset_imu();
    vTaskDelay(pdMS_TO_TICKS(400));
    esp_err_t ctrl = i2c_master_probe(imu_bus, 0x55, 100);
    esp_err_t a = i2c_master_probe(imu_bus, C42_BNO086_ADDR, 100);
    esp_err_t b = i2c_master_probe(imu_bus, C42_BNO086_ADDR + 1, 100);
    i2c_master_dev_handle_t dev = a == ESP_OK ? bno[0] : b == ESP_OK ? bno[1] : NULL;
    esp_err_t tx = ESP_ERR_NOT_FOUND;
    if (dev && ctrl == ESP_ERR_NOT_FOUND) {
        drain(dev, 110);
        unsigned before = products;
        const uint8_t request[] = {6, 0, 2, 0, 0xF9, 0};
        tx = i2c_master_transmit(dev, request, sizeof request, 100);
        if (tx == ESP_OK) drain(dev, 500);
        bool ok = products > before && tx == ESP_OK;
        if(ok) live_imu=dev;
        snprintf(imu_result, sizeof imu_result, "ID=%s reset=%d tx=%s ids=%u part=%u sw=%u.%u errors=%u",
                 ok ? "OK" : "FAIL", reset, esp_err_to_name(tx), products-before, part, major, minor, failures);
    } else {
        snprintf(imu_result, sizeof imu_result, "no valid device ctrl=%s a4A=%s a4B=%s",
                 esp_err_to_name(ctrl), esp_err_to_name(a), esp_err_to_name(b));
    }
}

// Control sequence 0 was used by the boot product-ID request.
void start_heading(void)
{
    if(!live_imu) return;
    const uint8_t set_rv[21]={21,0,2,1,0xfd,5,0,0,0,0xa0,0x86,1,0}; // 100000 us
    if(i2c_master_transmit(live_imu,set_rv,sizeof set_rv,100)!=ESP_OK) live_imu=NULL;
}
void monitor_bno(void)
{
    if(!live_imu) return;
    for(int i=0;i<8;i++){
        if(i && gpio_get_level(C42_BNO_INT_N)) break;
        if(!receive_frame(live_imu)){++failures;break;}
        if(!last_length) break;
        vTaskDelay(pdMS_TO_TICKS(1));
    }
    if (xTaskGetTickCount()-last_attitude > pdMS_TO_TICKS(1000))
        data_now.hdg = data_now.heel = data_now.pitch = NAN;
}
