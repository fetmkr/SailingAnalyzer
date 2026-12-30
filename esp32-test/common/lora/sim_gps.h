#pragma once
#include "race_geo.h"

// Indoor test only. 8Q98HV6M+HR to a point on Gayang Bridge.
// Geodetic scale near 37.566 N. Tangent plane, not a route for navigation.
enum { SIM_LEG_MS=810000, SIM_LIMIT_MS=2700000 };
typedef struct {
    uint32_t start;
    uint8_t revision;
    bool enabled;
} sim_clock_t;

static inline bool sim_active(sim_clock_t *s,uint32_t now)
{
    if(s->enabled && now-s->start>=SIM_LIMIT_MS){
        s->enabled=false;
        ++s->revision;
    }
    return s->enabled;
}

static inline bool sim_change(sim_clock_t *s,uint32_t now,uint8_t revision,uint8_t on)
{
    sim_active(s,now);
    if(revision!=s->revision || on>1 || on==s->enabled) return false;
    s->enabled=on;
    s->start=now;
    ++s->revision;
    return true;
}

typedef struct {
    int32_t lat,lon;
    uint16_t speed,course; // 0.01 kn and 0.1 degrees true, not magnetic heading
} sim_fix_t;

static inline sim_fix_t sim_track(bool race,uint32_t elapsed)
{
    const double lat0=37.5614375,lon0=126.8845625,lat_m=110989.,lon_m=88340.;
    const double tau=6.283185307179586;
    double x,y,east,north;
    if(race){
        if(elapsed>2*SIM_LEG_MS) elapsed=2*SIM_LEG_MS; // Stay home after returning.
        const double dx=(126.86166-lon0)*lon_m, dy=(37.57023-lat0)*lat_m;
        const double length=hypot(dx,dy);
        // Integrate a trapezoidal speed profile with a small periodic variation.
        // Slow to zero for each turn, then retrace the leg in the other direction.
        const double duration=SIM_LEG_MS/1000., ramp=24., cruise=duration-2*ramp;
        const double t=(elapsed%SIM_LEG_MS)*.001;
        const double v=length/(duration-ramp), w=tau*6/cruise;
        double along,velocity;
        if(t<ramp){
            velocity=v*t/ramp;
            along=.5*velocity*t;
        }else if(t>duration-ramp){
            velocity=v*(duration-t)/ramp;
            along=length-.5*velocity*(duration-t);
        }else{
            double a=w*(t-ramp);
            velocity=v*(1+.07*sin(a));
            along=v*(t-ramp*.5+.07*(1-cos(a))/w);
        }
        if((elapsed/SIM_LEG_MS)&1u){ along=length-along; velocity=-velocity; }
        x=dx*along/length; y=dy*along/length;
        east=dx*velocity/length; north=dy*velocity/length;
    }else{
        // Slow ellipse beside the departure point. Keep the two markers distinct.
        double w=tau/180., a=w*(elapsed%180000)*.001;
        x=48.+17.*cos(a); y=12.*sin(a);
        east=-17.*w*sin(a); north=12.*w*cos(a);
    }
    uint16_t speed=(uint16_t)lround(hypot(east,north)*360000./1852.);
    return (sim_fix_t){(int32_t)lround((lat0+y/lat_m)*1e7),
        (int32_t)lround((lon0+x/lon_m)*1e7),speed,
        speed?(uint16_t)((lround(atan2(east,north)*3600./tau)+3600)%3600):UINT16_MAX};
}
