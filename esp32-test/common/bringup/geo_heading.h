#pragma once
#include "heading.h"

// SH-2 6.5.20 geomagnetic rotation vector (0x09). Same magnetic reference
// and Q formats as 0x05. Never substitute it for tilt or calibration success.
// Local field policy, not accuracy guarantees. Accept only fresh reports that
// agree across magnetic north. Three adjacent reports reject startup spikes.
enum { GEO_MAX_AGE_MS=350, GEO_CONFIRM=3, GEO_ERROR_LIMIT=25, GEO_AGREE_DEG=10 };
typedef struct {
    float rv_bearing, bearing, error;
    uint32_t at;
    uint8_t quality, streak;
    float confirmed;
    uint32_t confirmed_at;
    bool locked;
} geo_assist_t;

static inline float geo_difference(float a,float b)
{
    float delta=fabsf(a-b);
    return delta>180.0f ? 360.0f-delta : delta;
}

static inline void geo_update(geo_assist_t *s,const uint8_t *p,uint32_t now)
{
    display_data_t g={0};
    heading_report(&g,p);
    bool valid=isfinite(g.hdg) && g.heading_error_deg<=GEO_ERROR_LIMIT;
    bool continuous=s->streak && now-s->at<=GEO_MAX_AGE_MS &&
                    geo_difference(s->bearing,g.hdg)<=GEO_AGREE_DEG;
    // A bad sample is never emitted. After a brief quality dip only
    // re-acquire immediately if a NEW good bearing confirms the last lock.
    if (s->locked && (now-s->confirmed_at>100 ||
        (valid && geo_difference(g.hdg,s->confirmed)>3.0f))) s->locked=false;
    if (!valid) s->streak=0;
    else if (s->locked) s->streak=GEO_CONFIRM;
    else if (!continuous) s->streak=1;
    else if (s->streak<GEO_CONFIRM) ++s->streak;
    if (s->streak>=GEO_CONFIRM) {
        s->locked=true;
        s->confirmed=g.hdg;
        s->confirmed_at=now;
    }
    s->at=now;
    s->quality=g.accuracy;
    s->error=g.heading_error_deg;
    s->bearing=g.hdg;
}

static inline bool geo_fresh(const display_data_t *d,uint32_t now)
{
    return d->geo_accuracy>=2 && d->geo_error_deg<=GEO_ERROR_LIMIT &&
           now-d->geo_ms<=GEO_MAX_AGE_MS;
}

static inline void geo_select(const geo_assist_t *s,display_data_t *d,uint32_t now,
                              uint32_t rv_ms,uint32_t mag_ms,uint8_t mag_quality)
{
    d->rv_projection=s->rv_bearing;
    d->geo_projection=s->bearing;
    d->geo_streak=s->streak;
    d->geo_ms=s->at;
    d->geo_accuracy=s->quality;
    d->geo_error_deg=s->error;
    if (d->hdg_from_geo) {
        d->hdg=NAN;
        d->hdg_from_geo=false;
    }
    // Only the low (1) case. An unreliable/expired or invalid 0x05 is a veto.
    if (d->accuracy!=1 || !(d->heading_error_deg<180.0f) ||
        !isfinite(s->rv_bearing) || !isfinite(d->heel) || !isfinite(d->pitch) ||
        now-rv_ms>GEO_MAX_AGE_MS || now-mag_ms>GEO_MAX_AGE_MS || mag_quality<2 ||
        s->streak<GEO_CONFIRM || !geo_fresh(d,now) || !isfinite(s->bearing) ||
        geo_difference(s->rv_bearing,s->bearing)>GEO_AGREE_DEG) return;
    d->hdg=s->bearing;
    d->hdg_from_geo=true;
}
