#pragma once
#include "can_rx.h"
#include "p39.h"

_Static_assert((int)P39_BYTES==(int)EXTRA_BYTES,"BLE P39 frame size");
static portMUX_TYPE p39_lock=portMUX_INITIALIZER_UNLOCKED;
static p39_t paddle;
typedef struct { uint32_t frames, logs, temps, beats; } p39_stats_t;
static p39_stats_t pg_stats;

static void pgn_tap(uint32_t tick,uint32_t id,const uint8_t *b,uint8_t n)
{
    uint32_t pgn=can_pgn(id);
    portENTER_CRITICAL_ISR(&p39_lock);
    ++pg_stats.frames;
    if (p39_ingest(&paddle,tick*portTICK_PERIOD_MS,pgn,(uint8_t)id,b,n)) {
        if (pgn==128275) ++pg_stats.logs;
        if (pgn==130316) ++pg_stats.temps;
        if (pgn==126993) ++pg_stats.beats;
    }
    portEXIT_CRITICAL_ISR(&p39_lock);
}

static void p39_packet(uint8_t *out)
{
    portENTER_CRITICAL(&p39_lock);
    p39_t snapshot=paddle;
    portEXIT_CRITICAL(&p39_lock);
    p39_encode(&snapshot,xTaskGetTickCount()*portTICK_PERIOD_MS,out);
}

// The final image reports counters, never prints every CAN payload on a busy bus.
static void pgn_status(void)
{
    portENTER_CRITICAL(&p39_lock);
    p39_stats_t stats=pg_stats;
    portEXIT_CRITICAL(&p39_lock);
    uint8_t b[P39_BYTES];
    p39_packet(b);
    printf("N2K rx=%u 128275=%u 130316=%u 126993=%u sa=%u dir=%u beatAge=%u\n",
        (unsigned)stats.frames,(unsigned)stats.logs,(unsigned)stats.temps,
        (unsigned)stats.beats,b[1],b[3],b[19]);
}
