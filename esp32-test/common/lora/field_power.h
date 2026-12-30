#pragma once
#include <stdbool.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

// Version, role, revision, applied LoRa/Wi-Fi cap/BLE, pending radio,
// last result, Wi-Fi ceiling, last radio. All powers in whole dBm.
enum { POWER_LEN=10, POWER_CMD=4, POWER_NONE=255, TX_LORA=1, TX_WIFI=2, TX_BLE=3 };
enum { POWER_OK=0, POWER_HW=1, POWER_SAVE=2 };
typedef struct {
    uint8_t role, revision, dbm[3], busy, result, wifi_max, last, requested;
} field_power_t;

static inline bool power_allowed(uint8_t role,uint8_t radio,uint8_t value,uint8_t wifi_max)
{
    if(role!=1 && role!=2) return false;
    if(radio==TX_BLE) return (value<=18 && value%3==0) || value==20;
    if(role!=1) return false;
    if(radio==TX_LORA) return (value<=8 && value%2==0) || value==12 || value==16 || value==20 || value==22;
    return radio==TX_WIFI && value<=wifi_max &&
           (value==2 || value==5 || value==11 || value==15 || value==18 || value==20);
}

static inline bool power_request(field_power_t *s,const uint8_t cmd[POWER_CMD])
{
    if(cmd[0]!=1 || cmd[1]!=s->revision || s->busy ||
       !power_allowed(s->role,cmd[2],cmd[3],s->wifi_max) ||
       s->dbm[cmd[2]-1]==POWER_NONE) return false;
    s->busy=cmd[2];
    s->requested=cmd[3];
    return true;
}

static inline void power_encode(uint8_t out[POWER_LEN],const field_power_t *s)
{
    out[0]=1; out[1]=s->role; out[2]=s->revision;
    for(int i=0;i<3;i++) out[3+i]=s->dbm[i];
    out[6]=s->busy; out[7]=s->result; out[8]=s->wifi_max; out[9]=s->last;
}

void field_power_init(bool sender);
void field_power_status(uint8_t out[POWER_LEN]);
bool field_power_write(const uint8_t cmd[POWER_CMD]);
void field_power_poll(bool ap,const uint16_t *handles,unsigned count,bool refresh);
uint8_t field_lora_start(void);
void field_lora_ready(void);
bool field_lora_pending(uint8_t *requested,uint8_t *previous);
void field_lora_done(bool ok,bool restored);
#ifdef __cplusplus
}
#endif
