#pragma once
#include "race_file.h"
typedef struct {
    race_meta_t meta;
    int fd, text;
    uint32_t next_text, retries;
    bool text_dirty;
    size_t used;
    uint8_t buffer[4096];
} race_store_t;
bool race_open(race_store_t *s,const char *dir,const uint8_t mac[6],uint32_t now);
bool race_continue(race_store_t *s,const char *dir,const uint8_t mac[6],uint32_t now,uint32_t previous);
bool race_flush(race_store_t *s);
bool race_append(race_store_t *s,const race_row_t *r);
bool race_sync(race_store_t *s);
bool race_close(race_store_t *s,uint32_t now,bool complete);
