#include "selftest.h"
#include "driver/uart.h"
#include "telit_epe.h"
#include "telit_status.h"
#include "nav_diag.h"
#include "rmc_position.h"
#include "rmc_date.h"
static telit_status_t status;
static uint32_t midnight;
static double lat_deg=NAN, lon_deg=NAN;
#include <string.h>
#include <stdlib.h>
static bool connected;
static TickType_t last_rmc;
static TickType_t last_gga;
static float dilution=NAN;
static telit_epe_t epe={.time_s=-1};
static int fix_utc=-1, rmc_time_ms=-1;
static int logged_ack;
static bool logged_report;
static uint32_t gnss_ms(void)
{
    return (uint32_t)xTaskGetTickCount()*portTICK_PERIOD_MS;
}
static float decimal_field(const char *s, float limit)
{
    if(!s || !*s || *s==',') return NAN;
    char *end;
    float n=strtof(s,&end);
    return end!=s && (!*end || *end==',') && n>=0 && n<=limit ? n:NAN;
}

uint8_t gnss_rate;
char gnss_bands[92];
char gps_result[100] = "UART init failed";
// EPE on all boards. The race and coach field plans opt into V50 NAVRATE at boot.
// Do not print raw sentences, time, or coordinates over the diagnostic port.
enum { GNSS_PORT = UART_NUM_1, WINDOW_MS = 2400 };

static char line[256];
static size_t pos;
static unsigned good, bad, gga, rmc, rx_bytes, rmc_utc, rmc_step100, rmc_fix;
static int quality, sats;
static char valid;
static int hexval(char ch)
{
    if (ch >= '0' && ch <= '9') return ch - '0';
    if (ch >= 'A' && ch <= 'F') return ch - 'A' + 10;
    if (ch >= 'a' && ch <= 'f') return ch - 'a' + 10;
    return -1;
}

static bool query_telit(void) { return plan.telit_10hz || plan.fast_sample; }

static void parse(void)
{
    if (pos < 10 || line[pos-3] != '*') return;
    unsigned sum = 0;
    for (size_t i=1; i<pos-3; ++i) sum ^= (uint8_t)line[i];
    int hi = hexval(line[pos-2]), lo = hexval(line[pos-1]);
    if (hi < 0 || lo < 0 || sum != (unsigned)(hi*16+lo)) {
        ++bad;
        return;
    }
    ++good;
    line[pos-3] = 0;
    if(query_telit() && (!strncmp(line,"$PTWS",5) || !strncmp(line,"$GPGSV,",7)))
        telit_status_line(&status,line,gnss_ms());
    if (!strncmp(line,"$PTWSEPE,",9)) {
        telit_epe_parse(&epe,line,gnss_ms());
        if (!plan.fast_sample && (epe.ack!=logged_ack || (!logged_report && epe.reports))) {
            printf("GNSS EPE ack=%d reports=%u\n",epe.ack,epe.reports);
            fflush(stdout);
            logged_ack=epe.ack;
            logged_report=epe.reports!=0;
        }
        return;
    }
    if (line[6]!=',') return;
    bool is_gga = !memcmp(line+3, "GGA", 3);
    bool is_rmc = !memcmp(line+3, "RMC", 3);
    if (is_gga) {
        ++gga;
        quality=sats=-1;
        dilution=NAN;
        last_gga=xTaskGetTickCount();
    }
    if (is_rmc) ++rmc;
    if(is_rmc) {
        valid='-';
        lat_deg=lon_deg=NAN;
        midnight=0;
        int previous=rmc_time_ms;
        rmc_time_ms=utc_millis(line+7);
        if(rmc_time_ms>=0) {
            ++rmc_utc;
            if(previous>=0 && (rmc_time_ms-previous+86400000)%86400000==100) ++rmc_step100;
        }
        fix_utc=rmc_time_ms<0 ? -1 : rmc_time_ms/1000;
        sensor_data->sog=sensor_data->cog=NAN;
        last_rmc=xTaskGetTickCount();
    }
    int field = 0;
    for (char *p = line; *p; ++p) {
        if (*p != ',') continue;
        ++field;
        if (is_rmc && field == 2 && (p[1] == 'A' || p[1] == 'V') && p[2]==',') valid = p[1];
        if (is_rmc && valid=='A' && field==3) lat_deg=rmc_degrees(p+1,true);
        if (is_rmc && valid=='A' && field==5) lon_deg=rmc_degrees(p+1,false);
        if (is_rmc && valid=='A' && field==7) sensor_data->sog=decimal_field(p+1,999);
        if (is_rmc && valid=='A' && field==8) sensor_data->cog=decimal_field(p+1,360);
        if (is_rmc && valid=='A' && field==9) midnight=rmc_midnight(p+1);
        if (is_rmc && field==12 && p[1]=='N') {valid='V';sensor_data->sog=sensor_data->cog=NAN;}
        if (is_gga && field==8) dilution=decimal_field(p+1,999);
        if (is_gga && field == 6 && p[1] >= '0' && p[1] <= '9') quality = p[1]-'0';
        if (is_gga && field == 7 && p[1] >= '0' && p[1] <= '9') {
            sats = p[1]-'0';
            if (p[2] >= '0' && p[2] <= '9') sats = sats*10 + p[2]-'0';
        }
    }
    if(is_rmc && valid=='A' && isfinite(lat_deg) && isfinite(lon_deg)) ++rmc_fix;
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
        uart_set_pin(GNSS_PORT, C42_GNSS_TX, C42_GNSS_RX,
                     UART_PIN_NO_CHANGE, UART_PIN_NO_CHANGE) != ESP_OK ||
        uart_driver_install(GNSS_PORT, 8192, 0, 0, NULL, 0) != ESP_OK) return;
    const char enable[]=TELIT_EPE_ON;
    int tx=uart_write_bytes(GNSS_PORT,enable,sizeof enable-1);
    quality = sats = -1;
    valid = '-';
    unsigned bytes = 0;
    uint8_t buf[256];
    TickType_t start = xTaskGetTickCount();
    unsigned probe=0;
    while (xTaskGetTickCount()-start < pdMS_TO_TICKS(WINDOW_MS)) {
        if(query_telit() && probe<(plan.telit_10hz?11:6) &&
           xTaskGetTickCount()-start>=pdMS_TO_TICKS((plan.telit_10hz?120+probe*185:180+probe*300))) {
            const char *query=telit_probe(&status,probe++,plan.telit_10hz);
            if(query) uart_write_bytes(GNSS_PORT,query,strlen(query));
        }
        int count = uart_read_bytes(GNSS_PORT, buf, sizeof buf, pdMS_TO_TICKS(30));
        if (count > 0) bytes += count;
        for (int j=0; j<count; ++j) feed(buf[j]);
    }
    connected=true;
    rx_bytes=bytes;
    gnss_rate=(uint8_t)status.hz;
    if(query_telit()) snprintf(gnss_bands,sizeof gnss_bands,"%s",status.bands[0]?status.bands:"?");
    if(query_telit()) {
        snprintf(gps_result,sizeof gps_result,"FW=%s hz=%u ERR=%u EPE=%d",status.version[0]?status.version:"?",
            status.hz,status.rejected,epe.ack);
        return;
    }
    snprintf(gps_result, sizeof gps_result, "RX=%s bytes=%u ok=%u bad=%u fix=%d sats=%d valid=%c EPEtx=%d ack=%d",
             good >= 2 ? "OK" : "CHECK", bytes, good, bad, quality, sats, valid, tx, epe.ack);
}

void monitor_gnss(void)
{
    if(!connected) return;
    uint8_t buf[256];
    for(int i=0;i<32;i++){
        int n=uart_read_bytes(GNSS_PORT,buf,sizeof buf,0);
        if(n<=0) break;
        rx_bytes+=n;
        for(int j=0;j<n;++j) feed(buf[j]);
    }
    bool stale=xTaskGetTickCount()-last_rmc>pdMS_TO_TICKS(2500);
    sensor_data->ehpe_m=telit_epe_read(&epe,gnss_ms(), !stale && valid=='A' ? fix_utc : -1);
    sensor_data->gnss_good=good;
    sensor_data->gnss_bad=bad;
    bool fresh_gga=gga && xTaskGetTickCount()-last_gga<=pdMS_TO_TICKS(2500);
    sensor_data->fix=!stale && valid=='A' && fix_utc>=0;
    sensor_data->satellites=fresh_gga && sats>0 ? sats : 0;
    sensor_data->hdop=fresh_gga && quality>0 ? dilution : NAN;
    if(stale)
        sensor_data->sog=sensor_data->cog=NAN;
}

gnss_diag_t gnss_diag(uint32_t now)
{
    return (gnss_diag_t) {
        .rx_bytes=rx_bytes,.rmc_utc=rmc_utc,.rmc_step100=rmc_step100,.rmc_fix=rmc_fix,
        .gps_l1=status.l1 && now-status.last_l1<3000,
        .gps_l5=status.l5 && now-status.last_l5<3000,
        .gps_gsv=status.seen,.gps_sig=status.identified,
        .rmc_seq=rmc, .utc_ms=rmc_time_ms, .utc_midnight=sensor_data->fix ? midnight:0,
        .lat_deg=sensor_data->fix ? lat_deg:NAN, .lon_deg=sensor_data->fix ? lon_deg:NAN,
        .rmc_age_ms=rmc ? now-last_rmc*portTICK_PERIOD_MS : UINT32_MAX,
        .gga_age_ms=gga ? now-last_gga*portTICK_PERIOD_MS : UINT32_MAX,
    };
}
