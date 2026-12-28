#include "wireless.h"
#include <stdio.h>
#include <string.h>
#include <stdatomic.h>
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "esp_mac.h"
#include "esp_system.h"
#include "nvs_flash.h"
#include "host/ble_hs.h"
#include "host/util/util.h"
#include "nimble/nimble_port.h"
#include "nimble/nimble_port_freertos.h"
#include "services/gap/ble_svc_gap.h"
#include "services/gatt/ble_svc_gatt.h"

#define PEERS CONFIG_BT_NIMBLE_MAX_CONNECTIONS
// B0A7000x-0000-4000-8000-000000000001, little-endian BLE wire order.
#define SAIL_UUID(x) BLE_UUID128_INIT(1,0,0,0,0,0,0,0x80,0,0x40,0,0,x,0,0xa7,0xb0)
static const ble_uuid128_t service=SAIL_UUID(1), live=SAIL_UUID(2), water=SAIL_UUID(5);
static uint16_t live_handle, water_handle;
static char name[BLE_NAME_SIZE];
static uint8_t addr_type;
static atomic_bool synced;
static bool wifi_ok;
static portMUX_TYPE lock=portMUX_INITIALIZER_UNLOCKED;
static wireless_frame_t current;
sensor_extras_t radio_input;
typedef struct { uint16_t handle; bool connected, subscribed, water_sub; } peer_t;
static peer_t peers[PEERS];
static unsigned sent, missed, water_sent, water_dropped;

static uint32_t ms(void) { return xTaskGetTickCount()*portTICK_PERIOD_MS; }

bool radio_snapshot(wireless_frame_t *out)
{
    portENTER_CRITICAL(&lock);
    *out=current;
    portEXIT_CRITICAL(&lock);
    return out->length && ms()-out->ms<=1500;
}

static int read_live(uint16_t conn, uint16_t handle, struct ble_gatt_access_ctxt *ctx, void *arg)
{
    wireless_frame_t f;
    if (!radio_snapshot(&f)) return BLE_ATT_ERR_UNLIKELY;
    return os_mbuf_append(ctx->om,f.gatt,f.length)==0 ? 0 : BLE_ATT_ERR_INSUFFICIENT_RES;
}

static int read_water(uint16_t conn, uint16_t handle, struct ble_gatt_access_ctxt *ctx, void *arg)
{
    uint8_t packet[EXTRA_BYTES];
    link_config.water_packet(packet);
    return os_mbuf_append(ctx->om, packet, sizeof packet) == 0 ? 0 : BLE_ATT_ERR_INSUFFICIENT_RES;
}

// No writable commands. In particular the watch cannot turn on LoRa or recording.
static struct ble_gatt_chr_def chars[3]={
    {.uuid=&live.u, .access_cb=read_live, .flags=BLE_GATT_CHR_F_READ|BLE_GATT_CHR_F_NOTIFY,
     .val_handle=&live_handle},
    {0}
};
static const struct ble_gatt_svc_def services[]={
    {.type=BLE_GATT_SVC_TYPE_PRIMARY,.uuid=&service.u,.characteristics=chars},
    {0}
};

static int gap_event(struct ble_gap_event *event, void *arg)
{
    int type=event->type;
    if (type==BLE_GAP_EVENT_CONNECT && event->connect.status) return 0;
    if (type!=BLE_GAP_EVENT_CONNECT && type!=BLE_GAP_EVENT_DISCONNECT &&
        type!=BLE_GAP_EVENT_SUBSCRIBE) return 0;
    portENTER_CRITICAL(&lock);
    for (int i=0;i<PEERS;i++) {
        peer_t *p=&peers[i];
        if (type==BLE_GAP_EVENT_CONNECT && !p->connected) {
            *p=(peer_t){.handle=event->connect.conn_handle,.connected=true};
            break;
        }
        if (!p->connected) continue;
        if (type==BLE_GAP_EVENT_DISCONNECT && p->handle==event->disconnect.conn.conn_handle)
            *p=(peer_t){0};
        if (type==BLE_GAP_EVENT_SUBSCRIBE && p->connected &&
            p->handle==event->subscribe.conn_handle) {
            if (event->subscribe.attr_handle==live_handle)
                p->subscribed=event->subscribe.cur_notify;
            if (water_handle && event->subscribe.attr_handle==water_handle)
                p->water_sub=event->subscribe.cur_notify;
        }
    }
    portEXIT_CRITICAL(&lock);
    return 0;
}

static void copy_peers(peer_t *out)
{
    portENTER_CRITICAL(&lock);
    memcpy(out,peers,sizeof peers);
    portEXIT_CRITICAL(&lock);
}

static void advertise(const wireless_frame_t *f, unsigned clients)
{
    static uint32_t last_adv;
    if (clients>=PEERS) return;
    bool active=ble_gap_adv_active();
    if (active && f->ms-last_adv<1000) return;
    last_adv=f->ms;
    struct ble_hs_adv_fields rsp={
        .name=(const uint8_t*)name,.name_len=strlen(name),.name_is_complete=1,
        .mfg_data=f->mfg,.mfg_data_len=MFG_BYTES
    };
    int rc=ble_gap_adv_rsp_set_fields(&rsp);
    if (!rc && !active) {
        struct ble_hs_adv_fields adv={
            .flags=BLE_HS_ADV_F_DISC_GEN|BLE_HS_ADV_F_BREDR_UNSUP,
            .uuids128=&service,.num_uuids128=1,.uuids128_is_complete=1
        };
        struct ble_gap_adv_params params={.conn_mode=BLE_GAP_CONN_MODE_UND,
            .disc_mode=BLE_GAP_DISC_MODE_GEN,.itvl_min=160,.itvl_max=240};
        rc=ble_gap_adv_set_fields(&adv);
        if (!rc) rc=ble_gap_adv_start(addr_type,NULL,BLE_HS_FOREVER,&params,gap_event,NULL);
    }
    if (rc) printf("LINK advertising error=%d\n",rc);
}

static void on_reset(int reason)
{
    atomic_store(&synced,false);
    portENTER_CRITICAL(&lock);
    memset(peers,0,sizeof peers);
    portEXIT_CRITICAL(&lock);
}
static void on_sync(void)
{
    int rc=ble_hs_util_ensure_addr(0);
    if (!rc) rc=ble_hs_id_infer_auto(0,&addr_type);
    if (!rc) atomic_store(&synced,true);
    else printf("LINK address error=%d\n",rc);
}
static void host(void *arg)
{
    nimble_port_run();
    nimble_port_freertos_deinit();
}

void wireless_start(const display_data_t *d)
{
    // Never erase settings on an NVS error.
    uint8_t mac[6];
    if (nvs_flash_init()!=ESP_OK || esp_read_mac(mac,ESP_MAC_WIFI_STA)!=ESP_OK) {
        puts("LINK NVS or address unavailable");
        return;
    }
    if (!radio_name(name, link_config.role, mac)) {
        puts("LINK invalid advertising name");
        return;
    }
    if (link_config.water_packet) {
        chars[1]=(struct ble_gatt_chr_def){
            .uuid=&water.u, .access_cb=read_water, .val_handle=&water_handle,
            .flags=BLE_GATT_CHR_F_READ|BLE_GATT_CHR_F_NOTIFY
        };
    }
    wireless_publish(d);
    int rc=nimble_port_init();
    if (!rc) {
        ble_hs_cfg.sync_cb=on_sync;
        ble_hs_cfg.reset_cb=on_reset;
        ble_svc_gap_init();
        ble_svc_gatt_init();
        rc=ble_svc_gap_device_name_set(name);
        if (!rc) rc=ble_gatts_count_cfg(services);
        if (!rc) rc=ble_gatts_add_svcs(services);
        if (!rc) nimble_port_freertos_init(host);
    }
    wifi_ok=link_config.start_dashboard && link_config.start_dashboard(name);
    printf("LINK init name=%s ble=%d ap=%d\n",name,rc,wifi_ok);
}

static bool notify_packet(uint16_t peer, uint16_t attr, const uint8_t *data, size_t len)
{
    struct os_mbuf *om=ble_hs_mbuf_from_flat(data,len);
    return om && ble_gatts_notify_custom(peer,attr,om)==0;
}

void wireless_publish(const display_data_t *d)
{
    if (!name[0]) return;
    wireless_frame_t f={0};
    radio_input.fix=d->fix;
    radio_input.satellites=d->satellites;
    radio_input.hdop=d->hdop;
    encode_frame(&f,d,&radio_input,name,ms());
    portENTER_CRITICAL(&lock);
    current=f;
    portEXIT_CRITICAL(&lock);
    if (!atomic_load(&synced)) return;
    peer_t snapshot[PEERS];
    copy_peers(snapshot);
    unsigned clients=0;
    uint8_t payload[EXTRA_BYTES];
    bool water_ready=false;
    for (int i=0;i<PEERS;++i) {
        if (!snapshot[i].connected) continue;
        ++clients;
        uint16_t c=snapshot[i].handle;
        if (snapshot[i].subscribed) {
            int len=ble_att_mtu(c)>=f.length+3 ? f.length : BASIC_BYTES;
            if (notify_packet(c,live_handle,f.gatt,len)) ++sent;
            else ++missed;
        }
        if (snapshot[i].water_sub && link_config.water_packet) {
            if (!water_ready) {
                link_config.water_packet(payload);
                water_ready=true;
            }
            if (notify_packet(c,water_handle,payload,sizeof payload)) ++water_sent;
            else ++water_dropped;
        }
    }
    // Restart after each connection so the second device can also join.
    advertise(&f,clients);
}

void wireless_status(void)
{
    peer_t snapshot[PEERS];
    copy_peers(snapshot);
    unsigned links=0, subs=0, water_subs=0;
    for (int i=0;i<PEERS;++i) {
        links+=snapshot[i].connected;
        subs+=snapshot[i].subscribed;
        water_subs+=snapshot[i].water_sub;
    }
    printf("LINK name=%s adv=%d peers=%u subs=%u sent=%u drops=%u bytes=%u ap=%d heap=%u\n",
           name,atomic_load(&synced) && ble_gap_adv_active(),links,subs,sent,missed,
           current.length,wifi_ok,(unsigned)esp_get_free_heap_size());
    if (link_config.water_packet)
        printf("WATER BLE subs=%u sent=%u drops=%u\n",water_subs,water_sent,water_dropped);
}
