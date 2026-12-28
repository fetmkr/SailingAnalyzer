#include "selftest.h"
#include <string.h>

static i2c_master_dev_handle_t panel;
unsigned panel_addr;
static uint8_t fb[1024];
static bool send(const uint8_t *data, size_t n)
{
    return i2c_master_transmit(panel,data,n,TIMEOUT_MS)==ESP_OK;
}
static bool flush_frame(void)
{
    if(!panel_addr) return false;
    const uint8_t range[]={0,0x21,0,127,0x22,0,7};
    if(!send(range,sizeof range)) return false;
    uint8_t row[129]={0x40};
    for(int i=0;i<8;i++){
        memcpy(row+1,fb+128*i,128);
        if(!send(row,sizeof row)) return false;
    }
    return true;
}
bool draw_oled(void)
{
    render_screen(fb,&data_now);
    return flush_frame();
}
bool draw_guide(const guide_t *g, uint32_t now)
{
    render_guide(fb,g,now);
    return flush_frame();
}
void oled_start(i2c_master_bus_handle_t bus)
{
    if(!bus) return;
    unsigned a=0x3d;
    if(i2c_master_probe(bus,a,TIMEOUT_MS)!=ESP_OK){
        a=0x3c;
        if(i2c_master_probe(bus,a,TIMEOUT_MS)!=ESP_OK) return;
    }
    const i2c_device_config_t cfg={.dev_addr_length=I2C_ADDR_BIT_LEN_7,
        .device_address=a,.scl_speed_hz=400000};
    if(i2c_master_bus_add_device(bus,&cfg,&panel)!=ESP_OK) return;
    // LCD-23453, 128 x 64. Horizontal addressing, internal charge pump.
    const uint8_t init[]={0,0xae,0xd5,0x80,0xa8,0x3f,0xd3,0,0x40,0x8d,0x14,
        0x20,0,0xa1,0xc8,0xda,0x12,0x81,0x32,0xd9,0xf1,0xdb,0x40,0xa4,0xa6,0x2e};
    const uint8_t on[]={0,0xaf};
    if(!send(init,sizeof init)) return;
    panel_addr=a;
    const guide_t intro={.step=GUIDE_WAIT,.mag=-1};
    bool ready = plan.guide ? draw_guide(&intro,0) : draw_oled();
    if(!ready || !send(on,sizeof on)) panel_addr=0;
}
