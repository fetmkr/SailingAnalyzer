#pragma once
#include <stdbool.h>
#include <stdint.h>
#ifdef ESP_PLATFORM
#include "nvs_flash.h"
#include "nvs.h"
#endif

// One atomic NVS item, separate from BLE bonding and other firmware.
// No session data goes to flash. The only steady-state owner is race_ctl.
typedef struct {
    bool wanted;
    uint8_t revision;
    uint32_t cid;
} race_intent_t;

static inline uint64_t intent_word(race_intent_t v)
{
    return UINT64_C(0x5243020000000000) | ((uint64_t)v.wanted<<40)
           | ((uint64_t)v.revision<<32) | v.cid;
}

static inline bool intent_load(race_intent_t *out)
{
    nvs_handle_t h;
    esp_err_t rc=nvs_open("c42_race",NVS_READONLY,&h);
    uint64_t word=0;
    if(rc==ESP_OK) {
        rc=nvs_get_u64(h,"record", &word);
        nvs_close(h);
    }
    if(rc==ESP_ERR_NVS_NOT_FOUND) { *out=(race_intent_t){0}; return true; }
    if(rc!=ESP_OK) return false;
    race_intent_t v={.wanted=((word>>40)&1)!=0,.revision=(uint8_t)(word>>32),.cid=(uint32_t)word};
    if(intent_word(v)!=word || (!v.wanted && v.cid)) return false;
    *out=v;
    return true;
}

static inline bool intent_save(race_intent_t v)
{
    nvs_handle_t h;
    if(nvs_open("c42_race",NVS_READWRITE,&h)!=ESP_OK) return false;
    esp_err_t rc=nvs_set_u64(h,"record",intent_word(v));
    if(rc==ESP_OK) rc=nvs_commit(h);
    nvs_close(h);
    race_intent_t check;
    return rc==ESP_OK && intent_load(&check) && intent_word(check)==intent_word(v);
}
