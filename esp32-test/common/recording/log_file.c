#include "log_file.h"
#include <errno.h>
#include <fcntl.h>
#include <math.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>

// One row per app frame, including no-fix and calibration frames. Missing
// numbers stay empty. Zero degrees and true stationary readings are data.
const char log_header[] =
    "seq,boot_ms,drops,rmc_seq,utc_ms,rmc_age_ms,gga_age_ms,fix,sats,hdop,ehpe_m,"
    "sog_kn,cog_true_deg,hdg_mag_deg,heel_deg,pitch_deg,rv_age_ms,rv_quality,hdg_error_deg,"
    "mag_age_ms,mag_quality,mag_x_ut,mag_y_ut,mag_z_ut,mag_norm_ut,cal_ack,cal_done,"
    "imu_bus_err,imu_hdr_err,imu_mismatch,nmea_ok,nmea_bad,stw_kn,depth_m,offset_m,sea_c,battery_v,rail_ma,bmp_c,hpa,buttons,b1_presses,b2_presses\r\n";

int log_format(char *line, size_t cap, const field_sample_t *s)
{
    const display_data_t *d=&s->data;
    const gnss_diag_t *g=&s->gps;
    const bno_diag_t *b=&s->imu;
    bool fix=d->fix && g->rmc_age_ms<=2500 && g->utc_ms>=0;
    bool attitude=b->rotation_age_ms<=1000;
    bool field=b->field_age_ms<500 && b->field_quality>=0;
    const float *m=s->field;
    size_t used=0;
    // All columns other than the first start with a comma, even when absent.
#define PRINT(...) do { \
    int n=snprintf(line+used,cap-used,__VA_ARGS__); \
    if(n<0 || (size_t)n>=cap-used) return -1; \
    used+=(size_t)n; \
} while(0)
#define AGE(v) do { if((v)==UINT32_MAX) PRINT(","); else PRINT(",%u",(unsigned)(v)); } while(0)
#define VALUE(ok,v) do { if((ok) && isfinite(v)) PRINT(",%.3f",(double)(v)); else PRINT(","); } while(0)
    PRINT("%u,%u,%u,%u", (unsigned)s->seq, (unsigned)s->ms, (unsigned)s->drops,
          (unsigned)g->rmc_seq);
    if (g->utc_ms>=0 && g->rmc_age_ms<=2500) PRINT(",%d", g->utc_ms);
    else PRINT(",");
    AGE(g->rmc_age_ms);
    AGE(g->gga_age_ms);
    PRINT(",%d", fix);
    if (g->gga_age_ms<=2500) PRINT(",%u",(unsigned)d->satellites);
    else PRINT(",");
    VALUE(g->gga_age_ms<=2500,d->hdop);
    VALUE(fix,d->ehpe_m);
    VALUE(fix,d->sog);
    VALUE(fix,d->cog);
    VALUE(attitude,d->hdg);
    VALUE(attitude,d->heel);
    VALUE(attitude,d->pitch);
    AGE(b->rotation_age_ms);
    if (attitude) PRINT(",%d",d->accuracy);
    else PRINT(",");
    VALUE(attitude,d->heading_error_deg);
    AGE(b->field_age_ms);
    if (field) PRINT(",%d",b->field_quality);
    else PRINT(",");
    for (int i=0;i<3;i++) VALUE(field,m[i]);
    VALUE(field,sqrtf(m[0]*m[0]+m[1]*m[1]+m[2]*m[2]));
    PRINT(",%d,%d,%u,%u,%u,%u,%u", b->cal_ack, b->cal_done,
          b->bus_errors,b->header_errors,b->mismatches,d->gnss_good,d->gnss_bad);
    VALUE(true,s->water.stw_kn);
    VALUE(true,s->water.depth_m);
    VALUE(true,s->water.offset_m);
    VALUE(true,s->water.sea_c);
    VALUE(true,d->vb);
    VALUE(true,d->ma);
    VALUE(true,d->temp);
    VALUE(true,d->hpa);
    PRINT(",%u,%u,%u",s->buttons,s->b1,s->b2);
    PRINT("\r\n");
#undef PRINT
#undef AGE
#undef VALUE
    return (int)used;
}

// The exclusive create flag maps to FatFs FA_CREATE_NEW. Never unlink,
// truncate or append to a previous outing, even if the RTC is not set.
int log_create(const char *dir, const char *prefix, char path[LOG_PATH_BYTES])
{
    for (unsigned i=1;i<=999999;i++) {
        int n=snprintf(path, LOG_PATH_BYTES,"%s/%s%06u.CSV",dir,prefix,i);
        if (n<0 || n>=LOG_PATH_BYTES) { errno=ENAMETOOLONG; return -1; }
        int fd=open(path,O_WRONLY|O_CREAT|O_EXCL,0600);
        if (fd<0) {
            if (errno==EEXIST) continue;
            return -1;
        }
        size_t size=sizeof log_header-1;
        if (write(fd,log_header,size)==(ssize_t)size && fsync(fd)==0) return fd;
        int err=errno;
        close(fd);
        errno=err;
        return -1;
    }
    errno=ENOSPC;
    return -1;
}

bool log_append(int fd, const field_sample_t *s)
{
    char line[LOG_LINE_BYTES];
    int n=log_format(line,sizeof line,s);
    return n>0 && write(fd,line,n)==n;
}
