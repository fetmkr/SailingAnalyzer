#include "race_capture.h"
#include <assert.h>
#include <stdio.h>
int main(void)
{
    uint32_t start=UINT32_MAX-1750;
    capture_t c={.epoch=start};
    axis_t a[2]={0};
    unsigned n=0,imu=0;
    float v[3]={1,2,3};
    for(unsigned i=0;i<60000;i++) {
        uint32_t now=start+i;
        if(i%9==0) capture_axis(a,(uint8_t)(i/9),now,v);
        if(i%40==0) capture_axis(a+1,(uint8_t)(i/40),now,v);
        if(now==next_slot(&c)) {
            bool nav;
            assert(take_slot(&c,now,&nav)==start+(imu*1000+30)/60);
            assert(sample_axes(&c,a,now));
            if(nav) {assert(i%100==0);++n;}
            ++imu;
        }
    }
    assert(imu==3600 && n==600 && !capture_drops(&c.stats));
    assert(c.stats.held[0]==0 && c.stats.held[1]==2100);
    assert(!a[0].gaps && !a[1].gaps);
    bool nav;
    assert(take_slot(&c,start+60205,&nav)==start+60200 && nav);
    assert(c.stats.late_nav==2 && c.stats.late_imu==12 && c.stats.max_lag==5);
    assert(!sample_axes(&c,a,start+60205));
    assert(capture_drops(&c.stats)==15);
    assert(next_slot(&c)==start+60217);
    // Regular sample slots survive arbitrary sub-period callback delays.
    c=(capture_t){.epoch=start};
    for(unsigned i=0;i<60*3600*12;++i) {
        uint32_t due=start+sample_offset(i);
        assert(next_slot(&c)==due);
        assert(take_slot(&c,due+i%9,&nav)==due);
        assert(nav==(i%6==0));
    }
    assert(!capture_drops(&c.stats));
    fprintf(stderr,"PASS 60 Hz over 12 simulated hours, wrap, latest available values, expiry, late callbacks\n");
}
