#include "field_power.h"
#include <string.h>
#include "esp_bt.h"
#include "nvs_flash.h"
#include "freertos/FreeRTOS.h"
#ifdef C42_RACE
#include "esp_wifi.h"
#endif

// The BLE callback only reserves a command. Each radio's owner applies it
// between operations. Never enter the controller or flash with the lock held.
static portMUX_TYPE gate=portMUX_INITIALIZER_UNLOCKED;
static field_power_t state;
static uint8_t boot[3]={8,POWER_NONE,9};
static const char *const keys[]={"lora","wifi","ble"};
static const char *ns;

void field_power_init(bool sender)
{
    ns=sender?"tx_race":"tx_coach";
    state.role=sender?1:2;
    memset(state.dbm,POWER_NONE,sizeof state.dbm);
    nvs_handle_t h;
    if(nvs_flash_init()!=ESP_OK || nvs_open(ns,NVS_READONLY,&h)!=ESP_OK) return;
    for(int i=0;i<3;i++){
        uint8_t v;
        if(nvs_get_u8(h,keys[i],&v)==ESP_OK && power_allowed(state.role,i+1,v,20)) boot[i]=v;
    }
    nvs_close(h);
}

static bool persist(unsigned radio,uint8_t value)
{
    nvs_handle_t h;
    if(nvs_open(ns,NVS_READWRITE,&h)!=ESP_OK) return false;
    bool ok=nvs_set_u8(h,keys[radio-1],value)==ESP_OK && nvs_commit(h)==ESP_OK;
    nvs_close(h);
    return ok;
}

void field_power_status(uint8_t out[POWER_LEN])
{
    portENTER_CRITICAL(&gate);
    power_encode(out,&state);
    portEXIT_CRITICAL(&gate);
}

bool field_power_write(const uint8_t cmd[POWER_CMD])
{
    portENTER_CRITICAL(&gate);
    bool ok=power_request(&state,cmd);
    portEXIT_CRITICAL(&gate);
    return ok;
}

static void complete(uint8_t radio,uint8_t actual,bool ok)
{
    uint8_t result=!ok?POWER_HW:persist(radio,actual)?POWER_OK:POWER_SAVE;
    portENTER_CRITICAL(&gate);
    state.dbm[radio-1]=actual;
    state.result=result;
    state.last=radio;
    ++state.revision;
    state.busy=0;
    portEXIT_CRITICAL(&gate);
}

uint8_t field_lora_start(void) { return boot[0]; }
void field_lora_ready(void)
{
    portENTER_CRITICAL(&gate);
    state.dbm[0]=boot[0];
    portEXIT_CRITICAL(&gate);
}
bool field_lora_pending(uint8_t *requested,uint8_t *previous)
{
    portENTER_CRITICAL(&gate);
    bool pending=state.busy==TX_LORA;
    *requested=state.requested;
    *previous=state.dbm[0];
    portEXIT_CRITICAL(&gate);
    return pending;
}
void field_lora_done(bool ok,bool restored)
{
    uint8_t requested,previous;
    if(field_lora_pending(&requested,&previous))
        complete(TX_LORA,ok?requested:restored?previous:POWER_NONE,ok);
}

static bool set_ble(uint8_t dbm,const uint16_t *handles,unsigned count)
{
    // +20 is a separate controller level, not the +18 index.
    esp_power_level_t level=dbm==20?ESP_PWR_LVL_P20:(esp_power_level_t)(ESP_PWR_LVL_N0+dbm/3);
    if(esp_ble_tx_power_set(ESP_BLE_PWR_TYPE_DEFAULT,level)!=ESP_OK ||
       esp_ble_tx_power_get(ESP_BLE_PWR_TYPE_DEFAULT)!=level ||
       esp_ble_tx_power_set(ESP_BLE_PWR_TYPE_ADV,level)!=ESP_OK ||
       esp_ble_tx_power_get(ESP_BLE_PWR_TYPE_ADV)!=level) return false;
    for(unsigned i=0;i<count;i++) {
        if(esp_ble_tx_power_set_enhanced(ESP_BLE_ENHANCED_PWR_TYPE_CONN,handles[i],level)!=ESP_OK ||
           esp_ble_tx_power_get_enhanced(ESP_BLE_ENHANCED_PWR_TYPE_CONN,handles[i])!=level) return false;
    }
    return true;
}

#ifdef C42_RACE
static uint8_t wifi_max(void)
{
    int8_t q;
    if(esp_wifi_get_max_tx_power(&q)!=ESP_OK || q<8 || q>84) return POWER_NONE;
    return q>=80?20:q/4;
}
static bool set_wifi(uint8_t dbm)
{
    return esp_wifi_set_max_tx_power(dbm*4)==ESP_OK && wifi_max()==dbm;
}
#endif

void field_power_poll(bool ap,const uint16_t *handles,unsigned count,bool refresh)
{
#ifndef C42_RACE
    (void)ap; // No Wi-Fi AP on the coach receiver.
#endif
    static bool initialized;
    // Keep the last successfully applied level across reconnects, even if
    // NVS failed or a temporary stale handle prevents this round of readback.
    static uint8_t ble_target;
    static unsigned retry;
    if(!initialized){
        uint8_t ceiling=0,wifi=POWER_NONE;
#ifdef C42_RACE
        if(ap && (wifi=wifi_max())!=POWER_NONE){
            ceiling=wifi;
            if(power_allowed(1,TX_WIFI,boot[1],ceiling)){
                set_wifi(boot[1]);
                wifi=wifi_max();
            }
        }
#endif
        ble_target=boot[2];
        refresh=true;
        portENTER_CRITICAL(&gate);
        state.wifi_max=ceiling;
        state.dbm[1]=wifi;
        portEXIT_CRITICAL(&gate);
        initialized=true;
    }
    portENTER_CRITICAL(&gate);
    field_power_t s=state;
    portEXIT_CRITICAL(&gate);
    if(refresh || (s.dbm[2]==POWER_NONE && !retry)){
        bool ok=set_ble(ble_target,handles,count);
        portENTER_CRITICAL(&gate);
        state.dbm[2]=ok?ble_target:POWER_NONE;
        portEXIT_CRITICAL(&gate);
        retry=ok?0:10;
    } else if(retry) --retry;
    if(s.busy==TX_BLE){
        bool ok=set_ble(s.requested,handles,count);
        uint8_t actual=ok?s.requested:set_ble(s.dbm[2],handles,count)?s.dbm[2]:POWER_NONE;
        if(ok) ble_target=actual;
        complete(TX_BLE,actual,ok);
    }
#ifdef C42_RACE
    if(s.busy==TX_WIFI){
        bool ok=set_wifi(s.requested);
        complete(TX_WIFI,ok?s.requested:wifi_max(),ok);
    }
#endif
}
