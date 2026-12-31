#include "radio.h"
#include "c42_pins.h"
#include "driver/spi_master.h"
#include "esp_rom_sys.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

#include <cstring>
#include <initializer_list>

// SX1261/2 DS rev 2.2, sections 5, 10-13 and 15.2. No radio driver dependency.
// Only the C42 RAK3112-9-SM-NI. GPIO4 powers the switch, DIO2 controls the switch. RX only. Adapted from 17-lora-pa.
namespace rf {
Report diag={0,0,0,"init"};
namespace {
constexpr auto rst=GPIO_NUM_8, ant=GPIO_NUM_4, cs=GPIO_NUM_7, busy=GPIO_NUM_48;
bool fault=false;
spi_device_handle_t dev=nullptr;

bool ready() {
    int64_t end=esp_timer_get_time()+30000;
    while(gpio_get_level(busy)) {
        if(esp_timer_get_time()>=end || fault) return false;
        esp_rom_delay_us(3);
    }
    return !fault;
}
bool xfer(std::initializer_list<uint8_t> in, uint8_t *out=nullptr) {
    if (!in.size() || in.size()>32 || !ready()) return false;
    diag.op=*in.begin();
    // Allow only initialization, readback, IRQ handling, standby and receive.
    switch (diag.op) {
        case 0x80: case 0xc0: case 0x07: case 0x97: case 0x89: case 0x17:
        case 0x96: case 0x9d: case 0x8a: case 0x93: case 0x98: case 0x86:
        case 0x8f: case 0x8b: case 0x8c: case 0x1d: case 0x0d: case 0x08:
        case 0x02: case 0x82: case 0x12: case 0x13: case 0x14: case 0x15:
        case 0x10: case 0x1e: case 0x00: break;
        default: return false;
    }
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
uint16_t word(const uint8_t *p){return uint16_t(p[0])<<8 | p[1];}
}
void trip(){
    fault=true;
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
    diag.where="phy";
    // 922.5 MHz, SF7 BW250 CR4/7, LDRO off, 10-symbol preamble,
    // implicit 9 bytes with CRC, standard IQ, private sync, boosted RX.
    unsigned v=0;
    return xfer({0x8f,0,0}) && xfer({0x8b,7,5,3,0}) &&
           xfer({0x8c,0,10,1,9,1,0}) &&
           verify(0x0740,0x14,v) && verify(0x0741,0x24,v) &&
           readReg(0x0736,v) && verify(0x0736,uint8_t(v|4),v) &&
           verify(0x08ac,0x96,v) &&
           xfer({0x08,2,0x66,0,0,0,0,0,0}) && mode(0x20) && healthy();
}
bool stop(){
    diag.where="standby";
    return xfer({0x80,0}) && mode(0x20) && healthy();
}
bool begin(){
    diag.where="rx";
    // Continuous RX, no RTC timeout. Start a fresh set of silicon counters.
    return xfer({0,0,0,0,0,0,0}) && xfer({0x02,0xff,0xff}) &&
           xfer({0x82,0xff,0xff,0xff}) && mode(0x50) && healthy();
}
bool health(Counters &c){
    diag.where="stats";
    uint8_t b[8];
    if(!mode(0x50) || !healthy() || !xfer({0x10,0,0,0,0,0,0,0},b)) return false;
    c={word(b+2),word(b+4),word(b+6)};
    return true;
}
bool poll(Frame &f,uint8_t &inst){
    diag.where="sample";
    uint8_t b[16];
    if(!xfer({0x15,0,0},b) || (b[1]&0x70)!=0x50) return false;
    inst=b[2];
    if(!xfer({0x12,0,0,0},b)) return false;
    f.irq=word(b+2);
    if(!f.irq) return true;
    // Tolerate informational SyncWordValid / HeaderValid if present.
    if(f.irq & ~(Pre|Done|Header|Crc|Timeout|0x18)) return false;
    // Clear only observed IRQs. An RxDone arriving while we handle Pre survives.
    if(!xfer({0x02,b[2],b[3]})) return false;
    f.irq&=Pre|Done|Header|Crc|Timeout;
    if(!(f.irq & Done) || (f.irq & (Crc|Header|Timeout))) return true;
    diag.where="packet";
    if(!xfer({0x14,0,0,0,0},b)) return false;
    f.rssi=b[2]; f.snr=int8_t(b[3]); f.signal=b[4];
    if(!xfer({0x13,0,0,0},b)) return false;
    f.len=b[2];
    if(f.len!=sizeof(f.data)) return true;
    const uint8_t offset=b[3];
    if(!xfer({0x1e,offset,0, 0,0,0,0,0,0,0,0,0},b)) return false;
    memcpy(f.data,b+3,sizeof(f.data));
    return true;
}
}
