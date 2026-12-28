#include "race_store.h"
#include "race_capture.h"
#include "record_control.h"
#include "rmc_date.h"
#include <assert.h>
#include <math.h>
#include <stdio.h>
#include <unistd.h>
uint8_t gnss_rate=10;
char gnss_bands[92]="GPS,GPSL5,GAL,GALE5";

int main(void)
{
    uint8_t out[SD_BYTES],mac[6]={2,3,4,5,6,7};
    assert(!sd_allowed(SD_CHECKING,SD_START) && !sd_allowed(SD_NO_CARD,SD_START));
    assert(sd_allowed(SD_NO_CARD,SD_RECHECK) && sd_allowed(SD_CLOSED,SD_START));
    assert(!sd_allowed(SD_ACTIVE,SD_START) && sd_allowed(SD_ACTIVE,SD_STOP));
    assert(sd_allowed(SD_STALLED,SD_STOP) && !sd_allowed(SD_STOPPING,SD_STOP));
    assert(sd_valid_command(SD_READY,7,(uint8_t[]){1,1,7}));
    assert(!sd_valid_command(SD_READY,7,(uint8_t[]){1,1,6}));
    assert(!sd_valid_command(SD_READY,7,(uint8_t[]){2,1,7}));
    assert(!rmc_midnight("290223,") && !rmc_midnight("") && !rmc_midnight("310426,"));
    assert(rmc_midnight("290224,")==1709164800u);
    race_store_t f;
    assert(!race_open(&f,"missing/invalid",mac,100));
    assert(race_open(&f,"LOGS",mac,100));
    assert(f.meta.session==1 && f.text>=0);
    const float mag[]={-42.6f,2.3f,12.4f}, acc[]={0.123f,0.998f,-0.025f}, gyro[]={-7.0f,0,1.5f};
    display_data_t data={.fix=true,.satellites=12,.cog=1,.hdg=359.25f,.sog=1.943844f,
                         .vb=3.92f,.hdop=7.8f,.ehpe_m=0.72f};
    gnss_diag_t g={.utc_midnight=rmc_midnight("290224,"),.utc_ms=43200123,
                  .lat_deg=37.1234567,.lon_deg=-126.9876543};
    for(unsigned i=0;i<3600;i++) {
        race_row_t r={0};
        uint32_t ms=100+sample_offset(i);
        if(i%6==0) {
            data.ehpe_m=i==6?NAN:0.72f;
            data.hdg=i==12?NAN:359.25f;
            g.rmc_age_ms=i==12?2501:0;
            data.cog=i==18?0:1;
            data.sog=i==18?0:1.943844f;
            race_nav(&r,ms,&data,&g,mag,i==0,i==30);
            if(i%60==0) r.env=(race_env_t){.temp=-1.25f,.hpa=1017.5f,.ma=41.5f,.due=true};
            assert(race_append(&f,&r));
            g.utc_ms+=100;
        }
        race_imu(&r,ms,acc,gyro);
        assert(race_append(&f,&r));
        if(i%60==59) assert(race_sync(&f));
    }
    assert(race_close(&f,60100,true));
    assert(f.meta.nav==600 && f.meta.imu==3600);
    sd_status(out,SD_CLOSED,2,f.meta.nav,f.meta.imu,f.meta.dropped);
    assert(fwrite(out,1,sizeof out,stdout)==sizeof out);
    assert(race_open(&f,"LOGS",mac,60500) && f.meta.session==2);
    assert(close(f.fd)==0 && !race_sync(&f));
    assert(!race_close(&f,60600,true));
    assert(race_open(&f,"LOGS",mac,70000) && f.meta.session==3);
    race_row_t r={0};
    data.fix=false;
    race_nav(&r,70000,&data,&g,NULL,true,false);
    assert(race_append(&f,&r) && race_close(&f,70100,true));
    // Simulate a loss of power on a host filesystem. Leave the header
    // open, lose RAM-only samples and tear the final row after a sync.
    assert(race_open(&f,"LOGS",mac,72000) && f.meta.session==4);
    data.fix=true;
    g.utc_ms=43200123;
    for(unsigned i=0;i<189;i++) {
        const uint32_t ms=72000+sample_offset(i);
        if(i%6==0) {
            race_nav(&r,ms,&data,&g,mag,i==0,false);
            assert(race_append(&f,&r));
            g.utc_ms+=100;
        }
        race_imu(&r,ms,acc,gyro);
        assert(race_append(&f,&r));
        if(i%60==59) assert(race_sync(&f));
    }
    assert(write(f.fd,f.buffer,7)==7);
    assert(close(f.fd)==0 && close(f.text)==0);
    assert(race_open(&f,"LOGS",mac,82000) && f.meta.session==5);
    assert(race_close(&f,82000,true));
}
