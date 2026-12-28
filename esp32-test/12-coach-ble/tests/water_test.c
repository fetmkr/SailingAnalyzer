#include "water.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>

static uint32_t frame(unsigned pgn, unsigned sa)
{
    return (3u << 26) | (pgn << 8) | sa;
}

int main(void)
{
    water_t s = {0};
    uint8_t packet[WATER_BYTES];
    water_encode(&s,0,packet);
    assert(packet[0]==1 && packet[1]==0);
    for (unsigned i=2;i<=15;i++) assert(packet[i]==0xff);
    // 2.50 m/s (different SOG), 12.34 m below transducer, -0.4 m, 20.00 C.
    uint8_t v[]={1,250,0,0x10,0x27,0,0xff,0xff};
    uint8_t d[]={1,0xd2,4,0,0,0x70,0xfe,0xff};
    uint8_t t[]={1,0xc0,0x83,0x72,0,0,0,0};
    water_ingest(&s,1,frame(128259,254),v);
    water_ingest(&s,1,frame(129026,20),v);
    water_ingest(&s,1,frame(130312,20),t);
    assert(!water_flags(&s,1));
    water_ingest(&s,2,0x0df50314,v);
    water_ingest(&s,3,0x0df50b14,d);
    water_ingest(&s,4,0x15fd0714,t);
    const uint8_t expected[]={1,15,250,0,0xd2,4,0,0,0x70,0xfe,0x83,0x72,20,20,20,11,5,0,0,0};
    water_encode(&s,5,packet);
    assert(sizeof expected==WATER_BYTES && !memcmp(expected,packet,WATER_BYTES));
    assert(s.offset_mm==-400 && s.temperature.value==29315);
    assert(water_flags(&s,3002)==15 && water_flags(&s,3003)==14);
    assert(water_flags(&s,3004)==8 && water_flags(&s,3005)==0);
    water_encode(&s,3005,packet);
    for (unsigned i=2;i<=15;i++) assert(packet[i]==0xff);
    uint8_t t1[]={0,0x84,0x72,0xff,0xff,0,0,0};
    uint8_t t2[]={0,1,0,0x85,0x72,1,0,0};
    water_ingest(&s,3006,frame(130310,20),t1);
    assert(s.temperature.value==29316);
    water_ingest(&s,3007,frame(130312,20),t2);
    t[1]=0xc1;
    water_ingest(&s,3008,frame(130311,20),t);
    t2[2]=1;
    water_ingest(&s,3009,frame(130312,20),t2);
    assert(s.temperature.pgn==130312 && s.temperature.value==29317 && s.temperature.ms==3007);
    memset(t1,0xff,sizeof t1);
    water_ingest(&s,3010,frame(130310,20),t1);
    assert(water_flags(&s,3010)==WATER_TEMP); // alternate PGN reports NA
    t2[2]=0; t2[3]=0xfe; t2[4]=0xff;
    water_ingest(&s,3011,frame(130312,20),t2);
    assert(!water_flags(&s,3011));
    d[3]=1; d[5]=0xff; d[6]=0x7f;
    water_ingest(&s,3100,frame(128267,21),d);
    assert(water_flags(&s,3100)==WATER_DEPTH && s.depth.value==66770);
    memset(d,0xff,sizeof d);
    water_ingest(&s,3101,frame(128267,21),d);
    assert(!water_flags(&s,3101));
    v[1]=0;
    water_ingest(&s,3200,frame(128259,2),v);
    assert(water_flags(&s,3200)==WATER_STW && s.speed.value==0);
    v[1]=10;
    water_ingest(&s,3201,frame(128259,3),v);
    assert(s.speed.src==2 && !s.speed.value);
    water_ingest(&s,6201,frame(128259,3),v);
    assert(s.speed.src==3 && s.speed.value==10);
    v[1]=0xfd; v[2]=0xff;
    water_ingest(&s,6202,frame(128259,3),v);
    assert(!water_flags(&s,6202));
    v[1]=10; v[2]=0;
    water_ingest(&s,UINT32_MAX-5,frame(128259,0),v);
    assert(water_flags(&s,10)==WATER_STW && !water_flags(&s,3000));
    puts("PASS NMEA water PGNs, BLE bytes, offsets, sources, NA, expiry and rollover");
}
