#pragma once
#include <stdint.h>
#include <stdbool.h>

// A boot-held button must be released first. One event per continuous hold.
typedef struct {
    bool armed, pressing;
    uint32_t since;
} record_key_t;

static inline bool record_toggle(record_key_t *key, bool down, uint32_t now)
{
    if (!down) {
        key->armed=true;
        key->pressing=false;
    } else if (key->armed) {
        if (!key->pressing) { key->pressing=true; key->since=now; }
        if (now-key->since>=2000) {
            key->armed=false;
            return true;
        }
    }
    return false;
}
