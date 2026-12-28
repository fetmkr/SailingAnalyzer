#pragma once
#include <stdbool.h>
#include <stdint.h>

enum {
    WATER_BYTES = 20, WATER_TTL_MS = 3000,
    WATER_STW = 1, WATER_DEPTH = 2, WATER_OFFSET = 4, WATER_TEMP = 8
};

typedef struct {
    uint32_t value, ms, pgn;
    uint8_t src;
    bool valid;
} water_field_t;

typedef struct {
    water_field_t speed, depth, temperature;
    int16_t offset_mm;
    bool offset_valid;
} water_t;

// Caller has already selected extended, classic, eight-byte data frames.
void water_ingest(water_t *s, uint32_t ms, uint32_t id, const uint8_t b[8]);
uint8_t water_flags(const water_t *s, uint32_t ms);
void water_encode(const water_t *s, uint32_t ms, uint8_t out[WATER_BYTES]);
