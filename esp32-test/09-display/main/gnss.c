#include "selftest.h"
#include "driver/uart.h"
#include <string.h>
#include <stdlib.h>
static bool connected;
static TickType_t last_rmc;
static float decimal_field(const char *s, float limit)
{
    if(!s || !*s || *s==',') return NAN;
    char *end;
    float n=strtof(s,&end);
    return end!=s && (!*end || *end==',') && n>=0 && n<=limit ? n:NAN;
}

char gps_result[100] = "UART init failed";
// Passive only, no command or configuration is sent to the receiver.
// Do not print raw sentences, time, or coordinates over the diagnostic port.
enum { GNSS_PORT = UART_NUM_1, WINDOW_MS = 2400 };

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
    if(is_rmc) {
        valid='-';
        data_now.sog=data_now.cog=NAN;
        last_rmc=xTaskGetTickCount();
    }
    int field = 0;
    for (char *p = line; *p; ++p) {
        if (*p != ',') continue;
        ++field;
        if (is_rmc && field == 2 && (p[1] == 'A' || p[1] == 'V')) valid = p[1];
        if (is_rmc && valid=='A' && field==7) data_now.sog=decimal_field(p+1,999);
        if (is_rmc && valid=='A' && field==8) data_now.cog=decimal_field(p+1,360);
        if (is_rmc && field==12 && p[1]=='N') data_now.sog=data_now.cog=NAN;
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

void test_gnss(void)
{
    const uart_config_t serial = {
        .baud_rate = 115200, .data_bits = UART_DATA_8_BITS,
        .parity = UART_PARITY_DISABLE, .stop_bits = UART_STOP_BITS_1,
        .flow_ctrl = UART_HW_FLOWCTRL_DISABLE, .source_clk = UART_SCLK_DEFAULT,
    };
    if (uart_param_config(GNSS_PORT, &serial) != ESP_OK ||
        uart_set_pin(GNSS_PORT, UART_PIN_NO_CHANGE, C42_GNSS_RX,
                     UART_PIN_NO_CHANGE, UART_PIN_NO_CHANGE) != ESP_OK ||
        uart_driver_install(GNSS_PORT, 8192, 0, 0, NULL, 0) != ESP_OK) return;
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
    connected=true;
    snprintf(gps_result, sizeof gps_result, "RX=%s bytes=%u ok=%u bad=%u fix=%d sats=%d valid=%c",
             good >= 2 ? "OK" : "CHECK", bytes, good, bad, quality, sats, valid);
}

void monitor_gnss(void)
{
    if(!connected) return;
    uint8_t buf[256];
    for(int i=0;i<32;i++){
        int n=uart_read_bytes(GNSS_PORT,buf,sizeof buf,0);
        if(n<=0) break;
        for(int j=0;j<n;++j) feed(buf[j]);
    }
    if(xTaskGetTickCount()-last_rmc>pdMS_TO_TICKS(2500))
        data_now.sog=data_now.cog=NAN;
}
