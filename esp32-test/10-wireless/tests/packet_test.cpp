// Build with ../common/ble/packet.cpp and the same include paths as the wireless target.
#include "wireless.h"
#include <assert.h>
#include <math.h>
#include <stdio.h>
#include <string.h>
static void dump(const uint8_t *p, unsigned n) {
    for(unsigned i=0;i<n;i++) printf("%02x",p[i]);
    puts("");
}
int main()
{
    const uint8_t mac[6]={0,1,2,3,0x83,0xc4};
    char adv[BLE_NAME_SIZE];
    assert(radio_name(adv,"COACH",mac) && !strcmp(adv,"SAIL-COACH-83C4"));
    assert(strlen(adv)+2+MFG_BYTES+2==31);
    assert(radio_name(adv,"C42",mac) && !strcmp(adv,"SAIL-C42-83C4"));
    assert(!radio_name(adv,"TOOLONG",mac) && !adv[0]);
    sensor_extras_t s={};
    wireless_frame_t f={};
    display_data_t d={};
    d.hdg=273.5f; d.pitch=-11.3f; d.heel=7.1f; d.sog=5.53f; d.cog=315.0f; d.vb=3.82f;
    s.hdop=0.8f; s.fix=true; s.satellites=14;
    const char *name="SAIL-hojun";
    const uint8_t a[10]={1,0,3,0,0,0,207,9,0,0}, g[10]={2,0,3,0,0,254,0,0,0,0}, m[10]={3,0,3,0,0,0,0,0,0x70,0xfe};
    radio_vector(&s,500,a); radio_vector(&s,500,g); radio_vector(&s,500,m);
    encode_frame(&f,&d,&s,name,600);
    assert(f.length==39 && f.gatt[1]==125 && f.gatt[11]==50 && f.gatt[12]==7);
    assert(f.gatt[13]==14 && f.gatt[14]==8 && f.gatt[15]==0xaf && f.gatt[16]==10);
    dump(f.gatt,f.length); dump(f.mfg,sizeof f.mfg);
    s.fix=false; d.heel=NAN; d.hdg=NAN; d.vb=NAN;
    encode_frame(&f,&d,&s,name,800);
    assert(f.gatt[12]==2 && f.gatt[14]==255 && f.gatt[10]==128);
    dump(f.gatt,f.length);
    encode_frame(&f,&d,&s,name,1501);
    assert(f.length==12);
    dump(f.gatt,f.length);
    s.axis_ms[0]=s.axis_ms[1]=s.axis_ms[2]=UINT32_MAX-10;
    encode_frame(&f,&d,&s,name,40);
    assert(f.length==39);
    s.fix=true; d.sog=0; d.cog=0; d.heel=0; d.hdg=0;
    encode_frame(&f,&d,&s,name,200);
    assert(f.gatt[6]==0 && f.gatt[8]==0 && f.gatt[10]==0 && f.gatt[15]==0);
}
