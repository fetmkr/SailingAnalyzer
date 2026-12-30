#pragma once
#include "screen.h"
#include <math.h>

static inline float q14(const uint8_t *p)
{
    return (int16_t)(p[0]|(p[1]<<8))/16384.0f;
}
// SH-2 0x05 and 0x09, sensor to magnetic ENU. C42 upright: antenna up, USB down,
// parts face the sailor. The bow points out of the back of the PCB (-Z).
// Project -column 3 of the quaternion matrix; the sensor has already applied its system orientation.
// The return value is the raw projection for consistency checks only.
// The validated output remains d->hdg. A low-quality projection is never sent.
static inline float heading_report(display_data_t *d, const uint8_t *p)
{
    float x=q14(p+4),y=q14(p+6),z=q14(p+8),w=q14(p+10);
    float norm=x*x+y*y+z*z+w*w;
    float east = -2.0f * (x*z + w*y);
    float north = 2.0f * (w*x - y*z);
    const float deg = 57.2957795f;
    d->hdg_from_geo = false;
    d->hdg = d->heel = d->pitch = NAN;
    d->accuracy = 0;
    d->heading_error_deg = NAN;
    if (norm > 0.85f && norm < 1.15f) {
        // SH-2 6.5.18: the same rotation report carries its status
        // and estimated heading accuracy in radians (Q12).
        d->accuracy = p[2] & 3;
        d->heading_error_deg = (p[12] | (p[13]<<8)) * (deg / 4096.0f);
        // +X starboard, +Y mast up, -Z bow. Use the same attitude for
        // all three angles. Positive = bow up / starboard down.
        float bow_up = 2.0f * (x*x + y*y) - norm;
        float horizontal = sqrtf(east*east + north*north);
        d->pitch = atan2f(bow_up, horizontal) * deg;
        // Near vertical bow, heading and heel cannot be separated.
        if (horizontal > 0.1f * norm) {
            float starboard_up = 2.0f * (x*z - w*y);
            float mast_up = 2.0f * (y*z + w*x);
            d->heel = atan2f(-starboard_up, mast_up) * deg;
            float h = atan2f(east, north) * deg;
            if (h < 0) h += 360.0f;
            // Keep a bad compass solution off the screen even if the
            // quaternion is well formed. Tilt is still useful without north.
            if (h >= 360.0f) h=0.0f;
            if (d->accuracy >= 2 && d->heading_error_deg < 180.0f) d->hdg = h;
            return h;
        }
    }
    return NAN;
}

static inline void heading_expire(display_data_t *d)
{
    d->hdg_from_geo = false;
    d->geo_accuracy = 0;
    d->geo_error_deg = NAN;
    d->hdg = d->heel = d->pitch = d->heading_error_deg = NAN;
    d->accuracy = 0;
}
