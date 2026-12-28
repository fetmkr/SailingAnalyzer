#include <assert.h>
#include <stdio.h>
#include "../main/p39.h"

int main(void)
{
    uint8_t output[P39_BYTES];
    p39_t s={0};
    const uint8_t beat[]={0x60,0xea,10,255,255,255,255,255};
    uint8_t speed[]={255,6,1,255,255,0,255,255};
    uint8_t ext[]={255,0,0,0x79,0x7f,4,255,255};
    uint8_t f0[]={0xe0,14,255,255,255,255,255,255};
    uint8_t f1[]={0xe1,0x52,1,0,0,0x7e,0,0};
    uint8_t f2[]={0xe2,0,255,255,255,255,255,255};
    const uint8_t expected[]={1,35,0,15,0x52,1,0,0,0x7e,0,0,0,0x79,0x7f,4,0x60,0xea,10,255,0};
    assert(p39_ingest(&s,10,126993,35,beat,8));
    assert(p39_ingest(&s,12,130316,35,ext,8));
    p39_encode(&s,13,output);
    assert(output[1]==255);  // no paddle identified yet
    assert(p39_ingest(&s,14,128259,35,speed,8));
    assert(!p39_ingest(&s,15,128259,36,speed,8));
    assert(!p39_ingest(&s,16,126993,37,beat,8));
    assert(!p39_ingest(&s,20,128275,35,f0,8));
    assert(!p39_ingest(&s,21,128275,36,f1,8));
    assert(!p39_ingest(&s,22,128275,35,f2,8));
    p39_ingest(&s,23,128275,35,f0,8);
    p39_ingest(&s,24,128275,35,f1,8);
    assert(p39_ingest(&s,25,128275,35,f2,2));
    p39_encode(&s,26,output);
    assert(!memcmp(output,expected,P39_BYTES));
    p39_ingest(&s,27,128275,35,f0,8);
    p39_ingest(&s,28,128275,35,f1,8);
    assert(!p39_ingest(&s,280,128275,35,f2,8));
    p39_ingest(&s,281,128275,35,f0,8);
    p39_ingest(&s,282,128275,35,f1,8);
    f2[0]=2;
    assert(!p39_ingest(&s,283,128275,35,f2,8));
    f2[0]=0xe2;
    p39_ingest(&s,284,128275,35,f0,8);
    p39_ingest(&s,285,128275,35,f1,7);
    assert(!p39_ingest(&s,286,128275,35,f2,8));
    assert(s.log_at==25);
    p39_encode(&s,3026,output);
    assert(output[3]==255 && output[4]==255 && output[12]==0x79 && output[19]==3);
    p39_encode(&s,4513,output);
    assert(output[1]==255);
    speed[6]=0xa1;
    assert(p39_ingest(&s,6000,128259,36,speed,8));
    p39_encode(&s,6001,output);
    assert(output[1]==36 && output[3]==1 && output[19]==255 && !s.log);
    ext[2]=1;
    assert(!p39_ingest(&s,6002,130316,36,ext,8));
    ext[2]=0;
    memset(ext+3,255,3);
    assert(p39_ingest(&s,6003,130316,36,ext,8) && !s.temperature);
    p39_ingest(&s,6010,126993,36,beat,8);
    p39_ingest(&s,131011,128259,36,speed,8);
    p39_encode(&s,131011,output);
    assert(output[19]==255);
    p39_ingest(&s,UINT32_MAX-8,128259,36,speed,8);
    p39_ingest(&s,UINT32_MAX-5,128275,36,f0,8);
    memset(f1+1,255,4);
    p39_ingest(&s,UINT32_MAX-2,128275,36,f1,8);
    f2[1]=2;
    assert(p39_ingest(&s,3,128275,36,f2,8));
    p39_encode(&s,4,output);
    assert(output[4]==255 && output[11]==2 && output[8]==126 && output[3]==1);
    puts("PASS P39 fast packet, short DLC, mixed sources, NA, TTL, direction, rollover");
}
