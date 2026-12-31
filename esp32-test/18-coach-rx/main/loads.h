#pragma once
#include <stdbool.h>
#ifdef __cplusplus
extern "C" {
#endif
bool loads_init(void);
bool ble_prepare(void);
bool ble_running(void);
bool loads_start(char kind, unsigned ms);
bool loads_stop(void);
unsigned loads_counts(void);
#ifdef __cplusplus
}
#endif
