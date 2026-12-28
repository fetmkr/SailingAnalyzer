// C42 adapter for the existing on-card HHLG 1.2 format. No new record types.
#include "race_file.h"
#include "hlog.h"
#include "race_capture.h"
#include <cmath>
#include <cstdio>
#include <cstring>

using namespace hlog;
static_assert(kHeaderSize==HEADER_SIZE && kNavSize==NAV_SIZE && kImuSize==IMU_SIZE);
static_assert(kVerMajor==1 && kVerMinor==2);
static void w16(uint8_t *b,uint16_t v) { b[0]=v; b[1]=v>>8; }
static void w32(uint8_t *b,uint32_t v) { w16(b,v);w16(b+2,v>>16); }
static uint16_t u16(const uint8_t *b) { return b[0]|(b[1]<<8); }
static uint32_t u32(const uint8_t *b) { return u16(b)|(uint32_t(u16(b+2))<<16); }

static void seal(uint8_t *p,size_t size)
{
    uint16_t sum=0xffff;
    for (size_t i=0;i<size-2;i++) {
        sum^=uint16_t(p[i])<<8;
        for(int j=0;j<8;j++) sum=uint16_t((sum<<1)^((sum&0x8000)?0x1021:0));
    }
    w16(p+size-2,sum);
}

void race_header(uint8_t *p,const race_meta_t *m,uint32_t now,bool closed)
{
    memset(p,0,HEADER_SIZE);
    memcpy(p,"HHLG",4);
    p[4]=kVerMajor; p[5]=kVerMinor; w16(p+6,HEADER_SIZE);
    memcpy(p+8,m->mac,6);
    w16(p+14,0x0102); p[16]=42; p[17]=1;
    w32(p+18,m->session); w32(p+kOffPrevSession,m->previous);
    w32(p+24,m->utc); w16(p+28,m->fraction);
    p[39]=kRateNav; p[40]=IMU_HZ;
    p[kOffImuType]=kImuBNO085; // BNO08x family. Exact device identified in TXT.
    p[kOffGnssDyn]=255; // No CASIC model on Telit.
    p[kOffGnssHz]=m->gnss_hz;
    p[kOffTimeRef]=1; p[kOffMagScale]=1; p[kOffQuatSrc]=1;
    // Upright C42: X starboard, Y mast, -Z bow. Leave legacy MPU
    // heading formula unset. Use the BNO086 heading stored in every NAV.
    p[kOffHeelAxis]=0; p[kOffHeelSign]=1; p[kOffPitchAxis]=2; p[kOffPitchSign]=1;
    if(closed) {
        w32(p+kOffDurationS,(now-m->start_ms)/1000);
        w32(p+kOffNavRows,m->nav); w32(p+kOffImuRows,m->imu);
        w32(p+kOffDropped,m->dropped); p[kOffClosed]=1;
    }
    seal(p,HEADER_SIZE);
}
static int16_t scaled(float f,float scale)
{
    return int16_t(lroundf(fminf(32767,fmaxf(-32768,f*scale))));
}
static uint16_t angle(float v)
{
    return std::isfinite(v) && v>=0 && v<=360 ? lroundf(v*100)%36000 : kHdgInvalid;
}
void race_nav(race_row_t *r,uint32_t ms,const display_data_t *d,const gnss_diag_t *g,
              const float *mag,bool first,bool mark)
{
    NavSample a;
    bool fix=d->fix && g->rmc_age_ms<=2500 && g->utc_ms>=0 && g->utc_ms<86400000 &&
             std::isfinite(g->lat_deg) && std::isfinite(g->lon_deg) &&
             fabs(g->lat_deg)<=90 && fabs(g->lon_deg)<=180;
    if (fix) {
        a.fix=1; a.lat=lround(g->lat_deg*1e7); a.lon=lround(g->lon_deg*1e7);
        if (g->utc_midnight>=315964800u) {
            uint32_t sec=g->utc_midnight-315964800u;
            a.week=sec/604800u;
            a.itow=(sec%604800u)*1000u+g->utc_ms;
        }
        float mmps=d->sog*(1000.0f/1.943844f);
        if (std::isfinite(mmps) && mmps>=0 && mmps<=65534) a.sog=lroundf(mmps);
        a.cog=angle(d->cog);
        if (std::isfinite(d->ehpe_m) && d->ehpe_m>0 && d->ehpe_m<=655.34f)
            a.hAcc=lroundf(d->ehpe_m*100);
    }
    a.numSv=g->gga_age_ms<=2500 ? d->satellites:0;
    if(std::isfinite(d->vb) && d->vb>0 && d->vb<65) a.battMv=lroundf(d->vb*1000);
    a.hdg=angle(d->hdg);
    a.event=(first?kEvFirst:0)|(mark?kEvMark:0);
    uint8_t *p=r->bytes;
    p[0]=kTypeNav; w32(p+1,ms); w32(p+5,a.itow); w16(p+9,a.week);
    w32(p+11,a.lat); w32(p+15,a.lon); w16(p+19,a.sog); w16(p+21,a.cog);
    p[23]=a.numSv; p[24]=a.fix; w16(p+25,a.hAcc); w16(p+27,a.battMv); p[29]=a.event;
    for(int i=0;i<3;i++) w16(p+30+2*i,mag && std::isfinite(mag[i]) ? scaled(mag[i],10):0);
    w16(p+36,a.hdg); seal(p,NAV_SIZE);
    r->heel=d->heel; r->pitch=d->pitch;
    r->env={};
}
void race_imu(race_row_t *r,uint32_t ms,const float *acc,const float *gyro)
{
    uint8_t *p=r->bytes;
    p[0]=kTypeImu; w32(p+1,ms);
    for(int i=0;i<3;i++) {
        w16(p+5+2*i,scaled(acc[i],1000));
        w16(p+11+2*i,scaled(gyro[i],32));
    }
    seal(p,IMU_SIZE);
}
void race_count(race_meta_t *m,const race_row_t *r)
{
    auto p=r->bytes;
    if(p[0]==kTypeImu) { ++m->imu; return; }
    ++m->nav;
    uint32_t tow=u32(p+5);
    uint16_t week=u16(p+9);
    if(!m->utc && p[24] && week!=kWeekInvalid && tow!=kItowInvalid) {
        m->utc=315964800u+uint32_t(week)*604800u+tow/1000u;
        m->fraction=tow%1000u;
    }
}
// slot_ms matches the paired HLG row, even across a delayed write or remount.
int race_env_text(char *out,size_t cap,const race_meta_t *m,const race_row_t *r)
{
    const auto &e=r->env;
    char temp[16]="NA",pressure[16]="NA",current[16]="NA",volts[16]="NA",age[8]="NA";
    if(e.age_ms!=UINT16_MAX) {
        snprintf(age,sizeof age,"%u",unsigned(e.age_ms));
        if(std::isfinite(e.temp)) snprintf(temp,sizeof temp,"%.2f",e.temp);
        if(std::isfinite(e.hpa)) snprintf(pressure,sizeof pressure,"%.2f",e.hpa);
        if(std::isfinite(e.ma)) snprintf(current,sizeof current,"%.2f",e.ma);
        if(auto mv=u16(r->bytes+27)) snprintf(volts,sizeof volts,"%.3f",mv*0.001);
    }
    return snprintf(out,cap,"ENV,%u,%u,%s,%s,%s,%s,%s\n",
        unsigned(m->nav),unsigned(u32(r->bytes+1)),temp,pressure,volts,current,age);
}

int race_text(char *out,size_t cap,const race_meta_t *m,const race_row_t *r)
{
    auto p=r->bytes;
    unsigned sec=(u32(p+1)-m->start_ms)/1000;
    char pos[56]="위치없음",sog[16]="---",cog[16]="---",hdg[16]="---",tilt[56]="힐--- 피치---";
    if(p[24]) snprintf(pos,sizeof pos,"%+.7f %+.7f",int32_t(u32(p+11))/1e7,int32_t(u32(p+15))/1e7);
    if(u16(p+19)!=kSogInvalid) snprintf(sog,sizeof sog,"%.2f",u16(p+19)*0.001*1.943844);
    if(u16(p+21)!=kCogInvalid) snprintf(cog,sizeof cog,"%.1f",u16(p+21)*0.01);
    if(u16(p+36)!=kHdgInvalid) snprintf(hdg,sizeof hdg,"%3.0f",u16(p+36)*0.01);
    if(std::isfinite(r->heel) && std::isfinite(r->pitch))
        snprintf(tilt,sizeof tilt,"힐%+6.1f 피치%+6.1f",r->heel,r->pitch);
    return snprintf(out,cap,"%02u:%02u:%02u  fix%u sat%2u  %s  %skn %s  %s 방위%s  %umV  | NAV%u IMU%u 버림%u\n",
        sec/3600,sec/60%60,sec%60,p[24],p[23],pos,sog,cog,tilt,hdg,u16(p+27),
        unsigned(m->nav),unsigned(m->imu),unsigned(m->dropped));
}
