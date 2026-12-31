// ATT 19/20. Read-only subset of SAIL live and LoRa report. No TX controls.
#include "attend.h"
#include "esp_mac.h"
#include "esp_bt.h"
#include <stdio.h>
#include <string.h>
#include <stdatomic.h>
#include "nvs_flash.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "host/ble_hs.h"
#include "host/util/util.h"
#include "nimble/nimble_port.h"
#include "nimble/nimble_port_freertos.h"
#include "services/gap/ble_svc_gap.h"
#include "services/gatt/ble_svc_gatt.h"
#ifdef ATT_RACE
#define TITLE "SAIL-C42-839C"
#define MAC_END 0x9c
#define NS "tx_race"
#define BOAT 8
#else
#define TITLE "SAIL-COACH-83C4"
#define MAC_END 0xc4
#define NS "tx_coach"
#define BOAT 0
#endif
#define U(x) BLE_UUID128_INIT(1,0,0,0,0,0,0,0x80,0,0x40,0,0,x,0,0xa7,0xb0)
static const ble_uuid128_t service=U(1),live=U(2);
static uint16_t lh,rh;
static uint8_t addr,module,dbm=9,tele[12],rep[20];
static portMUX_TYPE mux=portMUX_INITIALIZER_UNLOCKED;
static atomic_bool sync_ok;
static atomic_int peer=-1;
static atomic_uint subs,changes;
static unsigned drops,posts,reports;
static int powered=-1;
static bool pwr_ok;
static esp_power_level_t level;
static int access_cb(uint16_t c,uint16_t a,struct ble_gatt_access_ctxt *ctx,void *arg){
    uint8_t v[20];
    unsigned n=a==lh?12:20;
    portENTER_CRITICAL(&mux);
    memcpy(v,a==lh?tele:rep,n);
    portEXIT_CRITICAL(&mux);
    return os_mbuf_append(ctx->om,v,n)?BLE_ATT_ERR_INSUFFICIENT_RES:0;
}
#ifndef ATT_RACE
static const ble_uuid128_t range=U(6);
#endif
static const struct ble_gatt_chr_def attrs[]={
    {.uuid=&live.u,.access_cb=access_cb,.val_handle=&lh,.flags=BLE_GATT_CHR_F_READ|BLE_GATT_CHR_F_NOTIFY},
#ifndef ATT_RACE
    {.uuid=&range.u,.access_cb=access_cb,.val_handle=&rh,.flags=BLE_GATT_CHR_F_READ|BLE_GATT_CHR_F_NOTIFY},
#endif
    {0}
};
static const struct ble_gatt_svc_def services[]={
    {.type=BLE_GATT_SVC_TYPE_PRIMARY,.uuid=&service.u,.characteristics=attrs},{0}
};
static int event_cb(struct ble_gap_event *e,void *ctx){
    if(e->type==BLE_GAP_EVENT_CONNECT && !e->connect.status){
        int free=-1;
        if(!atomic_compare_exchange_strong(&peer,&free,e->connect.conn_handle))
            ble_gap_terminate(e->connect.conn_handle,BLE_ERR_REM_USER_CONN_TERM);
        ++changes;
    }else if(e->type==BLE_GAP_EVENT_DISCONNECT && e->disconnect.conn.conn_handle==peer){
        subs=0;peer=-1;++changes;
    }else if(e->type==BLE_GAP_EVENT_SUBSCRIBE && e->subscribe.conn_handle==peer){
        unsigned bit=e->subscribe.attr_handle==lh?1:e->subscribe.attr_handle==rh?2:0;
        if(e->subscribe.cur_notify) atomic_fetch_or(&subs,bit);
        else atomic_fetch_and(&subs,~bit);
    }
    return 0;
}
static void synced(void){
    if(!ble_hs_util_ensure_addr(0) && !ble_hs_id_infer_auto(0,&addr))sync_ok=true;
}
static void reset_cb(int rc){sync_ok=false;peer=-1;subs=0;++changes;}
static void host(void *arg){nimble_port_run();nimble_port_freertos_deinit();}
static void advertise(uint32_t ms){
    // Same scan response, interval and continued advertising as the field boards.
    static uint32_t last=0;
    bool active=ble_gap_adv_active();
    if(active && ms-last<1000)return;
    last=ms;
    uint8_t mfg[]={255,255,1,module,255,255,255,255,128,255,(uint8_t)(ms/1000),BOAT};
    struct ble_hs_adv_fields rsp={.name=(const uint8_t*)TITLE,.name_len=sizeof(TITLE)-1,
        .name_is_complete=1,.mfg_data=mfg,.mfg_data_len=sizeof mfg};
    if(ble_gap_adv_rsp_set_fields(&rsp)||active)return;
    struct ble_hs_adv_fields ad={.flags=BLE_HS_ADV_F_DISC_GEN|BLE_HS_ADV_F_BREDR_UNSUP,
        .uuids128=&service,.num_uuids128=1,.uuids128_is_complete=1};
    struct ble_gap_adv_params par={.conn_mode=BLE_GAP_CONN_MODE_UND,
        .disc_mode=BLE_GAP_DISC_MODE_GEN,.itvl_min=160,.itvl_max=240};
    if(!ble_gap_adv_set_fields(&ad))ble_gap_adv_start(addr,NULL,BLE_HS_FOREVER,&par,event_cb,NULL);
}
bool link_start(void){
    uint8_t mac[6],wanted[]={0xd0,0xcf,0x13,0x29,0x83,MAC_END};
    if(esp_read_mac(mac,ESP_MAC_WIFI_STA)!=ESP_OK || memcmp(mac,wanted,6) || nvs_flash_init()!=ESP_OK)return false;
    uint32_t h=2166136261u;
    for(const char *p=TITLE;*p;p++) h=(h^(uint8_t)*p)*16777619u;
    module=h^(h>>8)^(h>>16)^(h>>24);
    if(!module)module=1;
    nvs_handle_t nv;
    if(nvs_open(NS,NVS_READONLY,&nv)==ESP_OK){
        uint8_t v;
        if(nvs_get_u8(nv,"ble",&v)==ESP_OK && ((v<=18 && !(v%3))||v==20))dbm=v;
        nvs_close(nv);
    }
    if(nimble_port_init()!=ESP_OK)return false;
    ble_hs_cfg.sync_cb=synced;ble_hs_cfg.reset_cb=reset_cb;
    ble_svc_gap_init();ble_svc_gatt_init();
    if(ble_svc_gap_device_name_set(TITLE)||ble_gatts_count_cfg(services)||ble_gatts_add_svcs(services))return false;
    nimble_port_freertos_init(host);
    for(int i=0;i<300 && !sync_ok;i++)vTaskDelay(10);
    level=dbm==20?ESP_PWR_LVL_P20:(esp_power_level_t)(ESP_PWR_LVL_N0+dbm/3);
    pwr_ok=sync_ok && esp_ble_tx_power_set(ESP_BLE_PWR_TYPE_DEFAULT,level)==ESP_OK &&
       esp_ble_tx_power_get(ESP_BLE_PWR_TYPE_DEFAULT)==level &&
       esp_ble_tx_power_set(ESP_BLE_PWR_TYPE_ADV,level)==ESP_OK &&
       esp_ble_tx_power_get(ESP_BLE_PWR_TYPE_ADV)==level;
    return pwr_ok;
}
static bool notify(int c,uint16_t attr,const uint8_t *data,unsigned len){
    struct os_mbuf *om=ble_hs_mbuf_from_flat(data,len);
    if(om && !ble_gatts_notify_custom(c,attr,om))return true;
    ++drops;return false;
}
void link_tick(uint32_t ms,const uint8_t *report){
    if(!sync_ok || !pwr_ok)return;
    uint8_t v[]={1,module,ms,ms>>8,ms>>16,ms>>24,255,255,255,255,128,255};
    portENTER_CRITICAL(&mux);
    memcpy(tele,v,12);
    if(report)memcpy(rep,report,20);
    portEXIT_CRITICAL(&mux);
    int c=peer;
    unsigned flags=subs;
    if(c<0)powered=-1;
    if(c>=0 && c!=powered && esp_ble_tx_power_set_enhanced(ESP_BLE_ENHANCED_PWR_TYPE_CONN,c,level)==ESP_OK &&
       esp_ble_tx_power_get_enhanced(ESP_BLE_ENHANCED_PWR_TYPE_CONN,c)==level)powered=c;
    if(c>=0 && (flags&1) && notify(c,lh,v,12))++posts;
    if(c>=0 && (flags&2) && report && notify(c,rh,report,20))++reports;
    advertise(ms);
}
bool link_ready(void){return sync_ok && pwr_ok && (ble_gap_adv_active() || peer>=0);}
const char *link_info(void){
    static char text[180];
    snprintf(text,sizeof text,"ble=%d adv=%d conn=%d sub=%u live=%u range=%u drops=%u edges=%u ble_dbm=%u pwr_ok=%d",
        link_ready(),sync_ok && ble_gap_adv_active(),peer>=0,(unsigned)subs,posts,reports,drops,(unsigned)changes,dbm,pwr_ok && powered==peer);
    return text;
}
