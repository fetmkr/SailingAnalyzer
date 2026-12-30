#pragma once
#include "monitor.h"
#include "nav_diag.h"
#include "geo_heading.h"

typedef struct {
    local_point_t point;
    int utc_ms;
    uint16_t speed,heading;
    uint32_t rotation_ms, geo_ms;
    bool from_geo;
} field_nav_t;

static inline field_nav_t field_sample(uint32_t now,const gnss_diag_t *g,
                                       const bno_diag_t *b,const display_data_t *d)
{
    bool good=d->fix && g->utc_ms>=0 && g->rmc_age_ms<=1500 && race_coords(g->lat_deg,g->lon_deg);
    bool heading_ok=b->rotation_age_ms<=750 && (d->hdg_from_geo ?
        geo_fresh(d,now) && b->rotation_age_ms<=GEO_MAX_AGE_MS : d->accuracy>=2);
    race_fix_t f=race_make(FIELD_ID,0,good?g->lat_deg:NAN,good?g->lon_deg:NAN,
                           d->sog,heading_ok?d->hdg:NAN);
    return (field_nav_t){ {f.lat,f.lon,now-g->rmc_age_ms,f.lat!=GEO_NA},
        good?g->utc_ms:-1,f.speed,f.heading,now-b->rotation_age_ms,d->geo_ms,d->hdg_from_geo };
}

static inline race_fix_t field_frame(const field_nav_t *nav,uint32_t now,int previous_utc,uint32_t sequence)
{
    bool gps=nav->point.valid && now-nav->point.measured_ms<=1500 &&
             nav->utc_ms>=0 && nav->utc_ms!=previous_utc;
    bool heading_fresh=nav->from_geo ?
        now-nav->geo_ms<=GEO_MAX_AGE_MS && now-nav->rotation_ms<=GEO_MAX_AGE_MS :
        now-nav->rotation_ms<=750;
    return (race_fix_t){gps?nav->point.lat:GEO_NA,gps?nav->point.lon:GEO_NA,
        gps?nav->speed:RACE_NA,heading_fresh?nav->heading:RACE_NA,
        FIELD_ID,(uint8_t)(sequence&7),false};
}
