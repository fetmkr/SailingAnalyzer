#include "record_key.h"
#include "log_file.h"
#include <assert.h>
#include <math.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>

int main(void)
{
    record_key_t k={0};
    assert(!record_toggle(&k,true,0));
    assert(!record_toggle(&k,true,3000));     // held since power-up
    assert(!record_toggle(&k,false,3200));
    assert(!record_toggle(&k,true,4100));
    assert(!record_toggle(&k,true,6099));
    assert(record_toggle(&k,true,6100));      // finish
    assert(!record_toggle(&k,true,10100));    // holding cannot restart
    assert(!record_toggle(&k,false,10400));
    assert(!record_toggle(&k,true,10600));
    assert(!record_toggle(&k,false,11000));   // short press
    assert(!record_toggle(&k,true,UINT32_MAX-799));
    assert(!record_toggle(&k,true,1199));
    assert(record_toggle(&k,true,1200));      // second press after tick wrap
    char path[LOG_PATH_BYTES];
    field_sample_t s={
        .water={NAN,NAN,NAN,NAN},.field={10,20,-15},
        .data={.vb=3.81f,.ma=179.5f,.temp=22.61f,.hpa=1024.0f,.hdg=359,.sog=2.9,
               .fix=true,.cog=1,.accuracy=3,.heading_error_deg=4,.heel=0,.pitch=0},
        .imu={.field_quality=3,.cal_ack=true,.cal_done=true},
        .gps={.utc_ms=86399000,.rmc_seq=10},
        .buttons=2,.b1=1,.b2=3,.seq=1,.ms=5000
    };
    for (int run=1;run<=2;run++) {
        int fd=log_create(".","RC",path);
        assert(fd>=0 && !strcmp(path,run==1 ? "./RC000001.CSV" : "./RC000002.CSV"));
        assert(log_append(fd,&s));
        assert(fsync(fd)==0 && close(fd)==0);
    }
    puts("PASS stuck input, short press, long press, one event per hold, tick wrap and new file");
}
