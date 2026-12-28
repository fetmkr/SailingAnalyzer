// cc -std=c11 -I../common/bringup tests/epe_test.c -lm -o /tmp/epe_test && /tmp/epe_test
#include "telit_epe.h"
#include <assert.h>
#include <stdio.h>

int main(void)
{
    const char *p=TELIT_EPE_ON;
    unsigned c=0;
    for(++p;*p!='*';++p)c^=(unsigned)*p;
    assert(c==0x13 && !strcmp(p,"*13\r\n"));
    telit_epe_t e={.time_s=-1};
    telit_epe_parse(&e,"$PTWSEPE,OK",250);
    assert(e.ack==1 && !e.reports && isnan(telit_epe_read(&e,250,0)));
    telit_epe_parse(&e,"$PTWSEPE,132517.000,5.35,16.74",500);
    int t=utc_seconds("132517.00,A,");
    assert(e.reports==1 && t==48317 && fabsf(telit_epe_read(&e,500,t)-5.35f)<.001f);
    assert(isnan(telit_epe_read(&e,500,-1)));
    assert(isnan(telit_epe_read(&e,500,t+2)));
    assert(isnan(telit_epe_read(&e,3001,t)));
    telit_epe_parse(&e,"$PTWSEPE,235959.000,0.82,27.31",UINT32_MAX-20);
    assert(fabsf(telit_epe_read(&e,20,0)-0.82f)<.001f);
    telit_epe_parse(&e,"$PTWSEPE,000000.000,,9.30",50);
    assert(isnan(telit_epe_read(&e,50,0)));
    telit_epe_parse(&e,"$PTWSEPE,000000.000,0.00,",60);
    telit_epe_parse(&e,"$PTWSEPE,240060.000,0.28,0.39",70);
    telit_epe_parse(&e,"$PTWSEPE,000000.000,-1.01,0.39",80);
    telit_epe_parse(&e,"$PTWSEPE,ERROR,SET",90);
    assert(e.reports==2 && e.ack==-1 && isnan(telit_epe_read(&e,90,0)));
    puts("PASS Telit EPE checksum, acknowledgement, EHPE, timestamps, stale, invalid and no fix");
}
