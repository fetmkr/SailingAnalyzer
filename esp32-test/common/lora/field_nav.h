#pragma once
#include "monitor.h"
#include "nav_diag.h"
#include "screen.h"

typedef struct {
    local_point_t point;
    int utc_ms;
    uint16_t speed,heading;
    uint32_t rotation_ms;
} field_nav_t;

static inline field_nav_t field_sample(race_origin_t *origin,uint32_t now,const gnss_diag_t *g,
                                       const bno_diag_t *b,const display_data_t *d)
{
    bool good=d->fix && g->utc_ms>=0 && g->rmc_age_ms<=1500 && race_coords(g->lat_deg,g->lon_deg);
    if(good && !origin->ready) {
#if defined(FIELD_LAT) && defined(FIELD_LON)
        race_origin_set(origin,FIELD_LAT,FIELD_LON);
#elif defined(FIELD_LAT) || defined(FIELD_LON)
#error "Define both FIELD_LAT and FIELD_LON"
#else
        race_origin_set(origin,round(g->lat_deg*30)/30,round(g->lon_deg*30)/30);
#endif
    }
    race_fix_t f=race_make(FIELD_ID,0,origin,good?g->lat_deg:NAN,good?g->lon_deg:NAN,
                           d->sog,d->accuracy>=2 && b->rotation_age_ms<=750?d->hdg:NAN);
    return (field_nav_t){ {f.east,f.north,now-g->rmc_age_ms,f.east!=CM_NA},
        good?g->utc_ms:-1,f.speed,f.heading,now-b->rotation_age_ms };
}

static inline race_fix_t field_frame(const field_nav_t *nav,uint32_t now,int previous_utc,uint32_t sequence)
{
    bool gps=nav->point.valid && now-nav->point.measured_ms<=1500 &&
             nav->utc_ms>=0 && nav->utc_ms!=previous_utc;
    return (race_fix_t){gps?nav->point.east:CM_NA,gps?nav->point.north:CM_NA,
        gps?nav->speed:RACE_NA,now-nav->rotation_ms<=750?nav->heading:RACE_NA,
        FIELD_ID,(uint8_t)(sequence&7)};
}
