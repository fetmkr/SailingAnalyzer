#include "wireless.h"
#ifdef C42_RACE
#include "field_link.h"
#endif
#include <stdio.h>
#include "protocol.h"
#include "board_rak.h"  // Only the original discharge curve, never the old pin map.

static_assert(BASIC_BYTES==sail::kTelemetryLen && LIVE_BYTES==sail::kTelemetryExtVoltsLen &&
              MFG_BYTES==sail::kMfgLen+2);

static float percent(float v)
{
    const auto &curve=rak::kBattCurve;
    if (!isfinite(v) || v<curve[rak::kBattCurveLen-1].volts) return 0;
    if (v>=curve[0].volts) return 100;
    for (int i=1; i<rak::kBattCurveLen; ++i) {
        auto hi=curve[i-1], lo=curve[i];
        if (v>=lo.volts)
            return lo.percent+(v-lo.volts)*(hi.percent-lo.percent)/(hi.volts-lo.volts);
    }
    return 0;
}

void radio_vector(sensor_extras_t *s, uint32_t ms, const uint8_t *p)
{
    // CEVA SH-2 reports 1, 2 and 3. Match sh2_SensorValue.c Q8, Q9 and Q4.
    static const float scale[]={1.0f/(256*9.80665f),57.2957795f/512,1.0f/16};
    if (p[0]<1 || p[0]>3) return;
    unsigned i=p[0]-1;
    for (int k=0;k<3;k++)
        s->xyz[i][k]=static_cast<int16_t>(p[4+2*k] | (p[5+2*k]<<8))*scale[i];
    s->axis_ms[i]=ms;
    s->seen |= 1u<<i;
}

void encode_gps_quality(uint8_t out[GPS_QUALITY_BYTES], const display_data_t *d)
{
    // B0A70004 v6, local receiver only. Keep HDOP out of the metre field.
    out[0]=6;
    out[1]=0;
    out[2]=d->fix ? 1 : 0;
    out[3]=d->satellites;
    uint32_t cm=UINT32_MAX;
    if (d->fix && isfinite(d->ehpe_m) && d->ehpe_m>0 && d->ehpe_m<=999) {
        long n=lroundf(d->ehpe_m*100.0f);
        if (n>0) cm=(uint32_t)n;
    }
    for (unsigned i=0;i<4;++i) out[4+i]=(uint8_t)(cm>>(8*i));
}

void encode_frame(wireless_frame_t *f, const display_data_t *d, const sensor_extras_t *s,
                  const char *name, uint32_t ms)
{
    f->display=*d;
    f->ms=ms;
    sail::Telemetry t;
    t.moduleID=sail::moduleIDFromName(name);
    t.uptimeMs=ms;
    t.battPct=percent(d->vb);
    t.sogValid=s->fix && isfinite(d->sog) && d->sog>=0 && d->sog<655.345f;
    t.cogValid=s->fix && isfinite(d->cog) && d->cog>=0 && d->cog<=360;
    t.heelValid=isfinite(d->heel) && fabsf(d->heel)<=127;
    t.sogKn=d->sog; t.cogDeg=d->cog; t.heelDeg=d->heel;
#ifdef C42_RACE
    constexpr uint8_t advertisedBoat=FIELD_ID;
#else
    constexpr uint8_t advertisedBoat=255;
#endif
    sail::encodeManufacturerData(t,(uint8_t)(ms/1000),f->mfg,
        sail::manufacturerStatus(s->recording,s->rec_failed,advertisedBoat));
    // The Swift decoder has no missing-value sentinel for pitch or XYZ.
    // Until all axes are fresh use the standard 12-byte packet.
    if (s->seen!=7 || ms-s->axis_ms[0]>1000 || ms-s->axis_ms[1]>1000 ||
        ms-s->axis_ms[2]>1000 || !isfinite(d->pitch)) {
        sail::encodeTelemetryPacket(t,f->gatt);
        f->length=BASIC_BYTES;
        return;
    }
    sail::TelemetryExtra e;
    e.recording=s->recording;
    e.recFailed=s->rec_failed;
    e.gpsFix=s->fix;
    e.satellites=s->satellites;
    e.hdop=s->fix && isfinite(s->hdop) ? s->hdop : -1;
    e.imuOk=true;
    e.magOk=isfinite(d->hdg);
    e.headingDeg=e.magOk ? d->hdg : -1;
    e.pitchDeg=d->pitch;
    e.accX=s->xyz[0][0]; e.accY=s->xyz[0][1]; e.accZ=s->xyz[0][2];
    e.gyrX=s->xyz[1][0]; e.gyrY=s->xyz[1][1]; e.gyrZ=s->xyz[1][2];
    e.magX=s->xyz[2][0]; e.magY=s->xyz[2][1]; e.magZ=s->xyz[2][2];
    e.battVolts=isfinite(d->vb) ? d->vb : 0;
    uint8_t wire[sail::kTelemetryExtLen];
    sail::encodeTelemetryExt(t,e,wire);
    // Stop at voltage: no invented declination, boat number or LoRa state.
    memcpy(f->gatt,wire,LIVE_BYTES);
    f->length=LIVE_BYTES;
}

bool radio_name(char out[BLE_NAME_SIZE], const char *role, const uint8_t mac[6])
{
    static_assert(BLE_NAME_SIZE-1 + 2 + MFG_BYTES + 2 <= 31);
    int n=snprintf(out,BLE_NAME_SIZE,"SAIL-%s-%02X%02X",role,mac[4],mac[5]);
    if (n>0 && n<BLE_NAME_SIZE) return true;
    out[0]=0;
    return false;
}
