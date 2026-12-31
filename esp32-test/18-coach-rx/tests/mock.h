#pragma once
#define CONFIG_USJ_ENABLE_USB_SERIAL_JTAG 1
// Minimal host harness. No device is accessed. Only model the wire transactions
// used by RX18, including a nonzero buffer offset and sticky IRQ bits.
#include <cassert>
#include <cstdint>
#include <cstring>
#include <string>
#include <vector>
#define CONFIG_IDF_TARGET_ESP32S3 1
#define CONFIG_BT_NIMBLE_ENABLED 1
#define CONFIG_ESP_CONSOLE_USB_SERIAL_JTAG 1
#define CONFIG_FREERTOS_HZ 1000
#define pdMS_TO_TICKS(x) (x)
enum { ESP_OK=0, GPIO_NUM_3=3, GPIO_NUM_4=4, GPIO_NUM_7=7, GPIO_NUM_8=8,
       GPIO_NUM_42=42, GPIO_NUM_48=48, GPIO_MODE_INPUT, GPIO_MODE_OUTPUT,
       ESP_MAC_BASE, SPI3_HOST, SPI_DMA_DISABLED };
using spi_device_handle_t=void*;
struct spi_transaction_t {size_t length; const void *tx_buffer; void *rx_buffer;};
struct spi_bus_config_t { int sclk_io_num,miso_io_num,mosi_io_num,quadwp_io_num,quadhd_io_num,max_transfer_sz; };
struct spi_device_interface_config_t {int mode,clock_speed_hz,queue_size,spics_io_num,cs_ena_pretrans,cs_ena_posttrans;};
struct gpio_config_t {int mode; uint64_t pin_bit_mask;};
struct usb_serial_jtag_driver_config_t {unsigned tx_buffer_size,rx_buffer_size;};
static bool plugged=true,adv=false,ioFail=false,resetHigh=false,hwBusy=false;
static uint8_t modeNow=0x20, regs[65536], fifo[13];
static uint16_t flags=0;
static std::string transcript;
static int64_t us=0;
static unsigned reads=0;
static std::vector<int> ops;
inline int gpio_get_level(int){return hwBusy;}
inline int gpio_set_level(int pin,int value){if(pin==8)resetHigh=value; return 0;}
inline int gpio_config(gpio_config_t*){return 0;}
inline int64_t esp_timer_get_time(){return us;}
inline void esp_rom_delay_us(unsigned t){us+=t;}
inline void vTaskDelay(unsigned n){us+=n*1000;}
inline int spi_bus_initialize(int,spi_bus_config_t*,int){return 0;}
inline int spi_bus_add_device(int,spi_device_interface_config_t*,spi_device_handle_t*){return 0;}
inline int spi_device_polling_transmit(spi_device_handle_t,spi_transaction_t *t){
    const auto *b=(const uint8_t*)t->tx_buffer;
    auto *r=(uint8_t*)t->rx_buffer;
    auto len=t->length/8;
    assert(len>=2 && len<=32 && resetHigh);
    ops.push_back(b[0]);
    if(ioFail) return -1;
    r[1]=modeNow|2;
    switch(b[0]){
        case 0x80: modeNow=0x20; break;
        case 0x82: assert(len==4 && b[1]==255 && b[2]==255 && b[3]==255);modeNow=0x50; break;
        case 0x0d: assert(len==4);regs[256*b[1]+b[2]]=b[3];break;
        case 0x1d: assert(len==5);r[4]=regs[256*b[1]+b[2]];break;
        case 0x86: assert(len==5 && b[1]==0x39 && b[2]==0xa8 && !b[3] && !b[4]);break;
        case 0x8b: assert(len==5 && b[1]==7 && b[2]==5 && b[3]==3 && !b[4]);break;
        case 0x8c: assert(len==7 && b[2]==10 && b[3]==1 && b[4]==13 && b[5]==1 && !b[6]);break;
        case 0x15: assert(len==3 && modeNow==0x50); r[2]=adv?208:228;break;
        case 0x12: assert(len==4); r[2]=flags>>8;r[3]=flags&255;break;
        case 0x02: assert(len==3); flags&=~((b[1]<<8)|b[2]);break;
        case 0x14: assert(len==5);r[2]=201;r[3]=uint8_t(-9);break;
        case 0x13: assert(len==4);r[2]=13;r[3]=29;break;
        case 0x1e: assert(len==16 && b[1]==29); memcpy(r+3,fifo,13);++reads;break;
        case 0x10: assert(len==8);break;
        case 0x00: assert(len==7);break;
        case 0x83: case 0xd1: case 0xd2: case 0x8e: case 0x95: assert(false);
    }
    return 0;
}
inline int esp_read_mac(uint8_t *m,int){m[4]=0xaa;m[5]=0xbb;return 0;}
inline bool usb_serial_jtag_is_connected(){return plugged;}
inline int usb_serial_jtag_driver_install(usb_serial_jtag_driver_config_t*){return 0;}
inline int usb_serial_jtag_read_bytes(uint8_t*,size_t,int){return 0;}
inline int usb_serial_jtag_write_bytes(const void *buf,size_t n,int){transcript.append((const char*)buf,n);return n;}
