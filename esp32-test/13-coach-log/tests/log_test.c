#include "log_file.h"
#include "water_log.h"
#include "telit_epe.h"
#include <assert.h>
#include <fcntl.h>
#include <unistd.h>
#include <stdio.h>

int main(void)
{
    assert(utc_millis("000000.004,A,")==4);
    assert(utc_millis("235959.9,A,")==86399900);
    assert(utc_millis("114700.13599,A,")==42420135);
    assert(utc_millis("000000,A,")==0);
    assert(utc_millis("003100.,A,")==-1);
    assert(utc_millis("246101,A,")==-1);
    char path[LOG_PATH_BYTES], small[8];
    int fd=log_create(".","CB",path);
    assert(fd>=0 && !strcmp(path,"./CB000002.CSV"));
    field_sample_t s={
        .gps={.utc_ms=-1,.rmc_age_ms=UINT32_MAX,.gga_age_ms=UINT32_MAX},
        .imu={.field_age_ms=UINT32_MAX,.rotation_age_ms=UINT32_MAX},
        .data={.sog=3,.cog=15,.hdg=NAN,.heel=2,.pitch=3,.accuracy=3,
               .hdop=0.8f,.ehpe_m=1.25f,.satellites=16,.heading_error_deg=5.8f},
        .field={3,4,0}, .water={NAN,NAN,NAN,NAN}
    };
    assert(log_format(small,sizeof small,&s)==-1);
    assert(log_append(fd,&s));
    s.imu=(bno_diag_t){.field_age_ms=10,.rotation_age_ms=30,.field_quality=3,
                       .cal_ack=true,.cal_done=true,.mismatches=7};
    s.data.fix=true;
    s.gps=(gnss_diag_t){.utc_ms=0,.rmc_seq=1};
    water_t water={0};
    water.depth=(water_field_t){.value=1234,.valid=true};
    water.offset_valid=true;
    water.offset_mm=-1;
    water.speed=(water_field_t){.value=250,.valid=true};
    water.temperature=(water_field_t){.value=29315,.valid=true};
    for (int i=0;i<10;i++) {
        for (int j=0;j<4;j++) {
            s.seq++;
            s.ms=(unsigned)i*1000+j*250;
            s.gps.utc_ms=(86398000+i*1000)%86400000;
            s.gps.rmc_seq=i+1;
            s.gps.rmc_age_ms=j*250;
            s.data.cog=i<5 ? (i%2==0 ? 359 : 0) : 179;
            s.data.hdg=fmodf(s.data.cog+7,360);
            s.water=water_for_log(&water,s.ms);
            assert(log_append(fd,&s));
        }
    }
    ++s.seq;
    s.ms+=250;
    s.imu.field_age_ms=500;
    s.imu.rotation_age_ms=1001;
    s.gps.rmc_age_ms=2501;
    s.gps.gga_age_ms=2501;
    s.water=water_for_log(&water,s.ms);
    assert(log_append(fd,&s));
    assert(fsync(fd)==0 && close(fd)==0);
    assert(!log_append(-1,&s));
    assert(log_create("missing","CB",path)<0);
    puts("PASS exclusive files, UTC fractions, no-fix and stale rows, short buffer and IO failure");
}
