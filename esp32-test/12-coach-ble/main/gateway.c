#include "selftest.h"
#include "wireless.h"
#include "gateway.h"

#if !CONFIG_BT_NIMBLE_ENABLED
#error "Coach gateway requires NimBLE"
#endif
_Static_assert((int)EXTRA_BYTES == (int)WATER_BYTES, "GATT water frame size");

static portMUX_TYPE water_lock = portMUX_INITIALIZER_UNLOCKED;
static water_t incoming;

void coach_receive(uint32_t tick, uint32_t id, const uint8_t bytes[8])
{
    portENTER_CRITICAL_ISR(&water_lock);
    water_ingest(&incoming, tick * portTICK_PERIOD_MS, id, bytes);
    portEXIT_CRITICAL_ISR(&water_lock);
}

uint32_t coach_snapshot(water_t *s)
{
    portENTER_CRITICAL(&water_lock);
    *s = incoming;
    portEXIT_CRITICAL(&water_lock);
    return xTaskGetTickCount() * portTICK_PERIOD_MS;
}

static void packet(uint8_t out[WATER_BYTES])
{
    water_t s;
    uint32_t ms = coach_snapshot(&s);
    water_encode(&s, ms, out);
}

void coach_report(void)
{
    wireless_status();
    water_t s;
    uint32_t ms = coach_snapshot(&s);
    uint8_t flags = water_flags(&s, ms);
    printf("WATER valid=%02x", (unsigned)flags);
    if (flags & WATER_STW)
        printf(" stw=%.2fkn@%u", s.speed.value*36.0/1852.0, s.speed.src);
    if (flags & WATER_DEPTH)
        printf(" transducer=%.2fm@%u", s.depth.value/100.0, s.depth.src);
    if (flags & WATER_OFFSET)
        printf(" offset=%+.3fm", s.offset_mm/1000.0);
    if (flags & WATER_TEMP)
        printf(" sea=%.2fC@%u pgn=%u", s.temperature.value/100.0-273.15,
               s.temperature.src, (unsigned)s.temperature.pgn);
    putchar('\n');
}

void coach_vector(uint32_t ms, const uint8_t *report)
{
    radio_vector(&radio_input, ms, report);
}

const link_config_t link_config = { .role = "COACH", .water_packet = packet };
