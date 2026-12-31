#include "radio.h"
#include "c42_pins.h"
#include "driver/spi_master.h"
#include "esp_rom_sys.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include <atomic>
#include <cstring>
#include <initializer_list>

// SX1261/2 DS rev 2.2, sections 5, 10-13 and 15.2. No radio driver dependency.
// Only the C42 RAK3112-9-SM-NI. GPIO4 powers the switch, DIO2 selects TX/RX.
namespace rf {
Report diag={0,0,0,0,0,0,"init"};
namespace {
constexpr auto rst=GPIO_NUM_8, ant=GPIO_NUM_4, cs=GPIO_NUM_7, busy=GPIO_NUM_48;
std::atomic<bool> fault{false};
esp_timer_handle_t cutoff=nullptr;
spi_device_handle_t dev=nullptr;

bool ready() {
    int64_t end=esp_timer_get_time()+30000;
    while(gpio_get_level(busy)) {
        if(esp_timer_get_time()>=end || fault.load()) return false;
        esp_rom_delay_us(3);
    }
    return !fault.load();
}
bool xfer(std::initializer_list<uint8_t> in, uint8_t *out=nullptr) {
    if (!in.size() || in.size()>32 || !ready()) return false;
    diag.op=*in.begin();
    uint8_t rx[32]={};
    spi_transaction_t t{};
    t.length=in.size()*8;
    t.tx_buffer=in.begin();
    t.rx_buffer=rx;
    if(spi_device_polling_transmit(dev,&t)!=ESP_OK) return false;
    esp_rom_delay_us(2);
    if(!ready()) return false;
    if(out) memcpy(out,rx,in.size());
    return true;
}
bool mode(unsigned expected) {
    int64_t until=esp_timer_get_time()+12000;
    do {
        uint8_t b[2];
        if(!xfer({0xc0,0},b)) return false;
        diag.st=b[1];
        const unsigned cmd=(diag.st>>1)&7;
        if(!diag.st || diag.st==255 || (cmd>=3 && cmd<=5)) return false;
        if((diag.st&0x70)==expected) return true;
        esp_rom_delay_us(40);
    } while(esp_timer_get_time()<until);
    return false;
}
bool readReg(unsigned addr, unsigned &v) {
    uint8_t rx[5];
    if(!xfer({0x1d,uint8_t(addr>>8),uint8_t(addr),0,0},rx)) return false;
    v=rx[4]; return true;
}
bool verify(unsigned addr, uint8_t v, unsigned &actual) {
    return xfer({0x0d,uint8_t(addr>>8),uint8_t(addr),v}) &&
           readReg(addr,actual) && v==actual;
}
bool healthy() {
    uint8_t b[4];
    if(!xfer({0x17,0,0,0},b)) return false;
    diag.errors=(unsigned(b[2])<<8)|b[3];
    return !diag.errors;
}
bool irq() {
    uint8_t b[4];
    if(!xfer({0x12,0,0,0},b)) return false;
    diag.irq=(unsigned(b[2])<<8)|b[3];
    return !(diag.irq&0x200);
}
}
bool failed(){return fault.load();}
void trip(){
    fault.store(true);
    gpio_set_level(rst,0);
    gpio_set_level(ant,0);
    gpio_set_level(C42_REC_LED,0);
}

bool init(){
    diag.where="pins";
    gpio_config_t cfg{};
    cfg.mode=GPIO_MODE_OUTPUT;
    cfg.pin_bit_mask=(1ULL<<ant)|(1ULL<<rst)|(1ULL<<C42_REC_LED);
    if(gpio_config(&cfg)!=ESP_OK || gpio_set_level(rst,0)!=ESP_OK ||
       gpio_set_level(C42_REC_LED,0)!=ESP_OK || gpio_set_level(ant,1)!=ESP_OK) return false;
    cfg.mode=GPIO_MODE_INPUT; cfg.pin_bit_mask=1ULL<<busy;
    if(gpio_config(&cfg)!=ESP_OK) return false;
    esp_timer_create_args_t alarm{};
    alarm.callback=[](void*){trip();};
    alarm.name="rf_hard_off";
    if(esp_timer_create(&alarm,&cutoff)!=ESP_OK) return false;

    diag.where="spi";
    spi_bus_config_t bus{};
    bus.sclk_io_num=5; bus.miso_io_num=3; bus.mosi_io_num=6;
    bus.quadwp_io_num=-1; bus.quadhd_io_num=-1; bus.max_transfer_sz=32;
    spi_device_interface_config_t device{};
    device.mode=0; device.clock_speed_hz=2000000; device.queue_size=1;
    device.spics_io_num=cs; device.cs_ena_pretrans=0; device.cs_ena_posttrans=2;
    if(spi_bus_initialize(SPI3_HOST,&bus,SPI_DMA_DISABLED)!=ESP_OK ||
       spi_bus_add_device(SPI3_HOST,&device,&dev)!=ESP_OK) return false;
    diag.where="reset";
    vTaskDelay(pdMS_TO_TICKS(3));
    if(gpio_set_level(rst,1)!=ESP_OK) return false;
    vTaskDelay(pdMS_TO_TICKS(10));
    if(!xfer({0x80,0}) || !mode(0x20)) return false;
    diag.where="tcxo";
    // Clear the POR oscillator flag, then require clean calibration with DIO3.
    if(!xfer({0x07,0,0}) || !xfer({0x97,0x02,0,1,0x40}) ||
       !xfer({0x89,0x7f}) || !healthy() || !mode(0x20)) return false;
    diag.where="freq";
    if(!xfer({0x96,1}) || !xfer({0x9d,1}) || !xfer({0x8a,1}) ||
       !xfer({0x93,0x20}) || !xfer({0x98,0xe1,0xe9}) ||
       !xfer({0x86,0x39,0xa8,0,0}) || !mode(0x20)) return false;
    diag.where="clamp";
    if(!readReg(0x08d8,diag.clamp) ||
       !verify(0x08d8,uint8_t(diag.clamp|0x1e),diag.clamp)) return false;
    diag.where="lora";
    // Same PHY as race test 15, invalid application version (0x00) so a
    // diagnostic packet can never be interpreted as a genuine position.
    unsigned tmp=0;
    if(!xfer({0x8f,0,0}) || !xfer({0x8b,7,5,3,0}) ||
       !xfer({0x8c,0,10,1,13,1,0}) ||
       !verify(0x0740,0x14,tmp) || !verify(0x0741,0x24,tmp) ||
       !readReg(0x0736,tmp) || !verify(0x0736,uint8_t(tmp|4),tmp) ||
       !xfer({0x0e,0,0,0x55,0xaa,0x55,0xaa,0xff,0x42,0x20,0x13,0x08,0x14,0x16,0x17}) ||
       !xfer({0x08,2,1,0,0,0,0,0,0}) || !xfer({0x02,0xff,0xff})) return false;
    return idle();
}
bool idle() {
    diag.where="idle";
    return !failed() && mode(0x20) && readReg(0x08e7,diag.raw) && healthy();
}
bool start(const bench::Pulse &p) {
    diag.where="pa";
    diag.irq=0;
    if(failed() || p.pa.tx>22 || p.pa.duty>4 || p.pa.hp>7 ||
       (p.ocp!=0x18 && p.ocp!=0x38) || !mode(0x20) ||
       !xfer({0x02,0xff,0xff}) || !xfer({0x95,p.pa.duty,p.pa.hp,0,1}) ||
       !mode(0x20) || !xfer({0x8e,p.pa.tx,4}) || !mode(0x20)) return false;
    diag.where="ocp";
    if(!verify(0x08e7,p.ocp,diag.raw) || !healthy() || !mode(0x20)) return false;
    diag.where="tx";
    // Arm reset before issuing SetTxContinuousWave or SetTx. A wedged transfer
    // or stalled USB session must not leave a carrier on.
    const int limit=p.packet ? bench::packetDeadlineMs : bench::cwMs;
    if(esp_timer_start_once(cutoff,(limit+25)*1000ULL)!=ESP_OK) return false;
    const bool ok=p.packet ? xfer({0x83,0,0x0c,0x80}) : xfer({0xd1});
    return ok && mode(0x60) && !failed() && gpio_set_level(C42_REC_LED,1)==ESP_OK;
}
bool done(bool &finished) {
    diag.where="irq";
    if(!irq()) return false;
    finished=(diag.irq&1)!=0;
    return true;
}
bool stop(bool expectDone) {
    diag.where="off";
    if(failed() || !xfer({0x80,0}) || !mode(0x20) ||
       esp_timer_stop_blocking(cutoff,pdMS_TO_TICKS(10))!=ESP_OK ||
       gpio_set_level(C42_REC_LED,0)!=ESP_OK || failed() ||
       (expectDone && (!irq() || !(diag.irq&1)))) return false;
    return healthy();
}
}
