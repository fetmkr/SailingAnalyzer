#include <stdlib.h>
#include "../main/wind.h"
#include <assert.h>
#include <stdio.h>

static void emit(const uint8_t *b) {
    for (int i=0;i<WIND_SIZE;i++) printf("%02x",b[i]);
    puts("");
}

int main(void) {
    wind_state_t s={0};
    uint8_t out[WIND_SIZE];
    uint32_t t=UINT32_MAX-800;
    wind_frame(s,t,NAN,out);
    assert(out[1]==WIND_IDLE);
    emit(out);
    assert(wind_set(&s,t,true));
    wind_frame(s,t,0,out);
    assert(out[1]==WIND_DEMO && (out[7]&7)==WIND_APPARENT && wind_u16(out+10)==3400);
    emit(out);
    wind_frame(s,t,320,out);
    assert(abs((int)wind_u16(out+5)-3491)<=1);
    emit(out);
    wind_frame(s,t,NAN,out);
    assert((out[7]&7)==WIND_MAGNETIC && wind_u16(out+12)==65535);
    emit(out);
    unsigned low=1000, high=0, last=3400;
    for (uint32_t i=0; i<3600000; i+=500) {
        wind_frame(s,t+i,20,out);
        unsigned v=wind_u16(out+3), dir=wind_u16(out+10);
        assert(dir>=3300 && dir<=3500 && abs((int)dir-(int)last)<=3);
        assert(v>=206 && v<=772 && wind_u16(out+5)<=62831 && out[1]==WIND_DEMO);
        if (v<low) low=v;
        if (v>high) high=v;
        last=dir;
    }
    assert(low<=208 && high>=765);
    uint8_t p[8]={10,0xff,0xff,0,0,0xfa,255,255};
    wind_receive(&s,t,p);
    assert(s.demo);
    wind_put(p+1,300);
    wind_receive(&s,t,p);
    assert(!s.demo && !wind_set(&s,t+100,true));
    wind_frame(s,t+2999,350,out);
    assert(out[1]==WIND_REAL && !memcmp(out+2,p,8));
    emit(out);
    wind_frame(s,t+3000,350,out);
    assert(out[1]==WIND_IDLE && !s.demo);
    assert(wind_set(&s,t+3010,true) && wind_set(&s,t+3011,false) && !s.demo);
    fprintf(stderr,"PASS wind demo, 7200 samples, %u..%u cm/s, heading, CAN priority, timeout, rollover\n",low,high);
}
