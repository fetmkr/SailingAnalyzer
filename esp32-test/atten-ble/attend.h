#pragma once
#include <stdint.h>
#include <stdbool.h>
#ifdef __cplusplus
extern "C" {
#endif
bool link_start(void);
void link_tick(uint32_t ms,const uint8_t *report);
const char *link_info(void);
bool link_ready(void);
#ifdef __cplusplus
}
#endif
