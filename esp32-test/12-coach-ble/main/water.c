#include "water.h"
#include "can_rx.h"
#include <string.h>

static uint16_t u16(const uint8_t *b)
{
    return (uint16_t)b[0] | ((uint16_t)b[1] << 8);
}

static bool fresh(const water_field_t *f, uint32_t ms)
{
    return f->valid && ms - f->ms <= WATER_TTL_MS;
}

// Hold the first fresh source per measurement. Alternate temperature messages
// with an unavailable field must not erase a valid reading from another PGN.
static bool update(water_field_t *f, uint32_t ms, uint32_t pgn, uint8_t src,
                   uint32_t value, bool valid)
{
    if (fresh(f, ms) && (f->src != src || (!valid && pgn != f->pgn)))
        return false;
    *f = (water_field_t){ .value=value, .ms=ms, .pgn=pgn, .src=src, .valid=valid };
    return true;
}

void water_ingest(water_t *s, uint32_t ms, uint32_t id, const uint8_t b[8])
{
    const uint8_t src = (uint8_t)id;
    const uint32_t pgn = can_pgn(id);
    if (src >= 254) return;
    uint16_t v;
    switch (pgn) {
    case 128259: // Speed, water referenced only. Ground speed belongs to GNSS.
        v = u16(b+1);
        update(&s->speed, ms, pgn, src, v, v < 0xfffd);
        return;
    case 128267: {
        uint32_t depth = u16(b+1) | ((uint32_t)u16(b+3) << 16);
        if (update(&s->depth, ms, pgn, src, depth, depth < 0xfffffffdUL)) {
            int16_t offset = (int16_t)u16(b+5);
            s->offset_mm = offset;
            s->offset_valid = offset < 0x7ffd;
        }
        return;
    }
    case 130310: v = u16(b+1); break; // Water is the first temperature.
    case 130311:
        if ((b[1] & 0x3f) != 0) return; // upper two bits select humidity source
        v = u16(b+2);
        break;
    case 130312:
        if (b[2] != 0) return; // sea temperature, actual not set point
        v = u16(b+3);
        break;
    default: return;
    }
    update(&s->temperature, ms, pgn, src, v, v < 0xfffd);
}

uint8_t water_flags(const water_t *s, uint32_t ms)
{
    uint8_t mask = 0;
    if (fresh(&s->speed, ms)) mask |= WATER_STW;
    if (fresh(&s->depth, ms)) {
        mask |= WATER_DEPTH;
        if (s->offset_valid) mask |= WATER_OFFSET;
    }
    if (fresh(&s->temperature, ms)) mask |= WATER_TEMP;
    return mask;
}

static void put16(uint8_t *out, uint16_t v)
{
    out[0] = (uint8_t)v;
    out[1] = (uint8_t)(v >> 8);
}

static void put32(uint8_t *out, uint32_t v)
{
    put16(out, (uint16_t)v);
    put16(out+2, (uint16_t)(v >> 16));
}

// V1 snapshot, little endian. Flags are authoritative (offset -1 mm is valid).
void water_encode(const water_t *s, uint32_t ms, uint8_t out[WATER_BYTES])
{
    memset(out, 0xff, WATER_BYTES);
    out[0] = 1;
    out[1] = water_flags(s, ms);
    if (out[1] & WATER_STW) {
        put16(out+2, s->speed.value);
        out[12] = s->speed.src;
    }
    if (out[1] & WATER_DEPTH) {
        put32(out+4, s->depth.value);
        out[13] = s->depth.src;
    }
    if (out[1] & WATER_OFFSET) put16(out+8, (uint16_t)s->offset_mm);
    if (out[1] & WATER_TEMP) {
        put16(out+10, s->temperature.value);
        out[14] = s->temperature.src;
        out[15] = (uint8_t)(s->temperature.pgn - 130300);
    }
    put32(out+16, ms);
}
