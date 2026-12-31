#include "wireless.h"
#ifdef C42_FIELD
#include "field_power.h"
#include "field_link.h"
#endif
#include "plan.h"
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
static const ble_uuid128_t service=SAIL_UUID(1), live=SAIL_UUID(2), water=SAIL_UUID(5), range=SAIL_UUID(6), heading=SAIL_UUID(7), wind=SAIL_UUID(8), sd_control=SAIL_UUID(9), desktop=SAIL_UUID(3);
static uint16_t live_handle, water_handle, range_handle, heading_handle, wind_handle, sd_handle, desktop_handle;
static const wind_link_t *wind_link;
static range_provider_t range_packet, p39_packet_provider;
static const ble_uuid128_t p39=SAIL_UUID(10);
static uint16_t p39_handle;
static unsigned p39_sent, p39_dropped;
static char name[BLE_NAME_SIZE];
static uint8_t addr_type;
static atomic_bool synced;
static atomic_bool wifi_ok;
#ifdef C42_FIELD
// Reapply the saved level to new connection handles from the worker.
static atomic_bool refresh_ble;
#endif
static portMUX_TYPE lock=portMUX_INITIALIZER_UNLOCKED;
static wireless_frame_t current;
sensor_extras_t radio_input;
typedef struct { uint16_t handle; bool connected, subscribed, noise_sub, power_sub, sim_sub, position_sub, water_sub, p39_sub, range_sub, heading_sub, wind_sub, sd_sub, desktop_sub; } peer_t;
static peer_t peers[PEERS];
static unsigned sd_sent, sd_missed;
static unsigned sent, missed, water_sent, water_dropped, range_sent, range_dropped;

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

void wireless_enable_p39(range_provider_t provider)
{
    p39_packet_provider=provider;
}

static int read_p39(uint16_t conn, uint16_t handle, struct ble_gatt_access_ctxt *ctx, void *arg)
{
    uint8_t packet[EXTRA_BYTES];
    p39_packet_provider(packet);
    return os_mbuf_append(ctx->om,packet,sizeof packet)==0 ? 0 : BLE_ATT_ERR_INSUFFICIENT_RES;
}

static int read_range(uint16_t conn, uint16_t handle, struct ble_gatt_access_ctxt *ctx, void *arg)
{
    uint8_t packet[EXTRA_BYTES];
    range_packet(packet);
    return os_mbuf_append(ctx->om,packet,sizeof packet)==0 ? 0 : BLE_ATT_ERR_INSUFFICIENT_RES;
}

// GATT enqueues at most one request. Only the sensor owner touches the IMU. Hold the
// reservation until the first status of this run, even during the sensor ACK.
static uint8_t heading_status[HC_BYTES];
static bool queued, starting, disconnected;
static uint16_t requester;
static uint8_t pending_heading[HC_CMD];

// Keep the requesting connection through the entire operation, even while
// the sensor task waits for a command response. Never hand off on reconnect.
static void drop_heading(uint16_t handle)
{
    if (handle==requester) {
        queued=false;
        if (starting || hc_active(heading_status[1])) disconnected=true;
    }
}

static bool heading_connected(void)
{
    portENTER_CRITICAL(&lock);
    bool present=!disconnected;
    portEXIT_CRITICAL(&lock);
    return present;
}

static bool take_heading(uint8_t cmd[HC_CMD])
{
    portENTER_CRITICAL(&lock);
    bool take=queued;
    if (take) memcpy(cmd,pending_heading,HC_CMD);
    queued=false;
    starting=take;
    portEXIT_CRITICAL(&lock);
    return take;
}

static void publish_heading(const uint8_t status[HC_BYTES])
{
    portENTER_CRITICAL(&lock);
    memcpy(heading_status,status,HC_BYTES);
    starting=false;
    if (!hc_active(status[1])) disconnected=false;
    portEXIT_CRITICAL(&lock);
}

const coach_heading_link_t wireless_heading={
    .take=take_heading,.publish=publish_heading,.connected=heading_connected
};

static int access_heading(uint16_t conn, uint16_t attr, struct ble_gatt_access_ctxt *ctx, void *arg)
{
    if (ctx->op==BLE_GATT_ACCESS_OP_READ_CHR) {
        uint8_t status[HC_BYTES];
        portENTER_CRITICAL(&lock);
        memcpy(status,heading_status,sizeof status);
        portEXIT_CRITICAL(&lock);
        return os_mbuf_append(ctx->om,status,sizeof status)==0 ? 0 : BLE_ATT_ERR_INSUFFICIENT_RES;
    }
    if (ctx->op!=BLE_GATT_ACCESS_OP_WRITE_CHR) return BLE_ATT_ERR_WRITE_NOT_PERMITTED;
    uint8_t cmd[HC_CMD];
    if (OS_MBUF_PKTLEN(ctx->om)!=sizeof cmd ||
        ble_hs_mbuf_to_flat(ctx->om,cmd,sizeof cmd,NULL)!=0)
        return BLE_ATT_ERR_INVALID_ATTR_VALUE_LEN;
    int rc=BLE_ATT_ERR_WRITE_NOT_PERMITTED;
    portENTER_CRITICAL(&lock);
    for (unsigned i=0;i<PEERS;i++) {
        peer_t *p=&peers[i];
        if (p->connected && p->handle==conn && p->heading_sub && p->subscribed &&
            !queued && !starting && !disconnected &&
            (!hc_active(heading_status[1]) || requester==conn) && hc_accept(heading_status,cmd)) {
            memcpy(pending_heading,cmd,HC_CMD);
            queued=true;
            requester=conn;
            rc=0;
            break;
        }
    }
    portEXIT_CRITICAL(&lock);
    printf("COMPASS request run=%u accepted=%d\n",cmd[1],rc==0);
    return rc;
}

bool wireless_connected(void)
{
    bool connected=false;
    portENTER_CRITICAL(&lock);
    for (int i=0;i<PEERS;i++) connected|=peers[i].connected;
    portEXIT_CRITICAL(&lock);
    return connected;
}

void wireless_enable_wind(const wind_link_t *link)
{
    if (link && link->length && link->length<=EXTRA_BYTES) wind_link=link;
}

static int access_wind(uint16_t conn, uint16_t attr, struct ble_gatt_access_ctxt *ctx, void *arg)
{
    if (ctx->op==BLE_GATT_ACCESS_OP_READ_CHR) {
        uint8_t out[EXTRA_BYTES];
        wind_link->read(out);
        return os_mbuf_append(ctx->om,out,wind_link->length)==0 ? 0 : BLE_ATT_ERR_INSUFFICIENT_RES;
    }
    if (ctx->op!=BLE_GATT_ACCESS_OP_WRITE_CHR) return BLE_ATT_ERR_WRITE_NOT_PERMITTED;
    uint8_t cmd[2];
    if (OS_MBUF_PKTLEN(ctx->om)!=sizeof cmd || ble_hs_mbuf_to_flat(ctx->om,cmd,sizeof cmd,NULL))
        return BLE_ATT_ERR_INVALID_ATTR_VALUE_LEN;
    if (cmd[0]!=1 || cmd[1]>1) return BLE_ATT_ERR_VALUE_NOT_ALLOWED;
    bool allowed=false;
    portENTER_CRITICAL(&lock);
    for (int i=0;i<PEERS;i++) {
        const peer_t *p=&peers[i];
        if (p->connected && p->handle==conn && p->subscribed && p->wind_sub) allowed=true;
    }
    portEXIT_CRITICAL(&lock);
    if (!allowed) return BLE_ATT_ERR_WRITE_NOT_PERMITTED;
    return wind_link->set(cmd[1]!=0) ? 0 : BLE_ATT_ERR_VALUE_NOT_ALLOWED;
}

// An SD command is tied to a subscribed peer. Recording survives disconnect.
static int access_sd(uint16_t conn, uint16_t attr, struct ble_gatt_access_ctxt *ctx, void *arg)
{
    if (ctx->op==BLE_GATT_ACCESS_OP_READ_CHR) {
        uint8_t out[SD_BYTES];
        link_config.sd->snapshot(out);
        return os_mbuf_append(ctx->om,out,sizeof out)==0 ? 0 : BLE_ATT_ERR_INSUFFICIENT_RES;
    }
    if (ctx->op!=BLE_GATT_ACCESS_OP_WRITE_CHR) return BLE_ATT_ERR_WRITE_NOT_PERMITTED;
    uint8_t cmd[SD_CMD_BYTES];
    if (OS_MBUF_PKTLEN(ctx->om)!=sizeof cmd || ble_hs_mbuf_to_flat(ctx->om,cmd,sizeof cmd,NULL))
        return BLE_ATT_ERR_INVALID_ATTR_VALUE_LEN;
    bool allowed=false;
    portENTER_CRITICAL(&lock);
    for (int i=0;i<PEERS;i++) {
        const peer_t *p=&peers[i];
        if (p->connected && p->handle==conn && p->subscribed && p->sd_sub) allowed=true;
    }
    portEXIT_CRITICAL(&lock);
    if (!allowed) return BLE_ATT_ERR_WRITE_NOT_PERMITTED;
#ifdef C42_RACE
    if(cmd[1]==SD_START && field_sim_status(NULL)) return BLE_ATT_ERR_WRITE_NOT_PERMITTED;
#endif
    return link_config.sd->request(cmd) ? 0 : BLE_ATT_ERR_VALUE_NOT_ALLOWED;
}

static bool notify_packet(uint16_t peer, uint16_t attr, const uint8_t *data, size_t len);

// Sail Analyzer subscribes only to control. Replies go to that peer alone.
// No card I/O or Wi-Fi restarts on the NimBLE host task.
static int access_desktop(uint16_t conn,uint16_t attr,struct ble_gatt_access_ctxt *ctx,void *arg)
{
    if(ctx->op!=BLE_GATT_ACCESS_OP_WRITE_CHR) return BLE_ATT_ERR_WRITE_NOT_PERMITTED;
    bool allowed=false;
    portENTER_CRITICAL(&lock);
    for(int i=0;i<PEERS;i++)
        if(peers[i].connected && peers[i].handle==conn && peers[i].desktop_sub) allowed=true;
    portEXIT_CRITICAL(&lock);
    if(!allowed) return BLE_ATT_ERR_WRITE_NOT_PERMITTED;
    char cmd[64],reply[144];
    int size=OS_MBUF_PKTLEN(ctx->om);
    if(size<=0 || size>=(int)sizeof cmd || ble_hs_mbuf_to_flat(ctx->om,cmd,size,NULL))
        return BLE_ATT_ERR_INVALID_ATTR_VALUE_LEN;
    while(size && (cmd[size-1]=='\r' || cmd[size-1]=='\n')) --size;
    for(int i=0;i<size;i++) if(cmd[i]<' ' || cmd[i]>'~') return BLE_ATT_ERR_VALUE_NOT_ALLOWED;
    cmd[size]=0;
    if(!atomic_load(&wifi_ok) || ble_att_mtu(conn)<128) return BLE_ATT_ERR_INSUFFICIENT_RES;
    int n=link_config.desktop_command(cmd,reply,sizeof reply);
    return n>0 && n<(int)sizeof reply && n<=ble_att_mtu(conn)-3 &&
           notify_packet(conn,desktop_handle,(const uint8_t *)reply,n)
           ? 0:BLE_ATT_ERR_INSUFFICIENT_RES;
}

#ifdef C42_FIELD
static const ble_uuid128_t tx_power=SAIL_UUID(11);
static uint16_t power_handle;
static int access_power(uint16_t conn,uint16_t attr,struct ble_gatt_access_ctxt *ctx,void *arg)
{
    if(ctx->op==BLE_GATT_ACCESS_OP_READ_CHR){
        uint8_t packet[POWER_LEN];
        field_power_status(packet);
        return os_mbuf_append(ctx->om,packet,sizeof packet)==0?0:BLE_ATT_ERR_INSUFFICIENT_RES;
    }
    if(ctx->op!=BLE_GATT_ACCESS_OP_WRITE_CHR) return BLE_ATT_ERR_WRITE_NOT_PERMITTED;
    uint8_t cmd[POWER_CMD];
    if(OS_MBUF_PKTLEN(ctx->om)!=sizeof cmd || ble_hs_mbuf_to_flat(ctx->om,cmd,sizeof cmd,NULL)!=0)
        return BLE_ATT_ERR_INVALID_ATTR_VALUE_LEN;
    bool allowed=false;
    portENTER_CRITICAL(&lock);
    for(int i=0;i<PEERS;i++){
        const peer_t *p=&peers[i];
        if(p->connected && p->handle==conn && p->subscribed && p->power_sub) allowed=true;
    }
    portEXIT_CRITICAL(&lock);
    return allowed && field_power_write(cmd)?0:BLE_ATT_ERR_WRITE_NOT_PERMITTED;
}

static const ble_uuid128_t sim_uuid=SAIL_UUID(12);
static uint16_t sim_handle;
enum { SIM_STATUS=6 };
static void sim_status(uint8_t out[SIM_STATUS])
{
    out[0]=1;
#ifdef C42_RACE
    out[1]=1;
    out[4]=22;
#else
    out[1]=2;
    out[4]=POWER_NONE;
#endif
    out[3]=field_sim_status(out+2);
    out[5]=20;
}
static int access_sim(uint16_t conn,uint16_t attr,struct ble_gatt_access_ctxt *ctx,void *arg)
{
    if(ctx->op==BLE_GATT_ACCESS_OP_READ_CHR){
        uint8_t status[SIM_STATUS];
        sim_status(status);
        return os_mbuf_append(ctx->om,status,sizeof status)==0?0:BLE_ATT_ERR_INSUFFICIENT_RES;
    }
    if(ctx->op!=BLE_GATT_ACCESS_OP_WRITE_CHR) return BLE_ATT_ERR_WRITE_NOT_PERMITTED;
    uint8_t cmd[3];
    if(OS_MBUF_PKTLEN(ctx->om)!=sizeof cmd || ble_hs_mbuf_to_flat(ctx->om,cmd,sizeof cmd,NULL)!=0)
        return BLE_ATT_ERR_INVALID_ATTR_VALUE_LEN;
    bool allowed=false;
    portENTER_CRITICAL(&lock);
    for(int i=0;i<PEERS;i++){
        const peer_t *p=&peers[i];
        if(p->connected && p->handle==conn && p->subscribed && p->sim_sub && p->position_sub) allowed=true;
    }
    portEXIT_CRITICAL(&lock);
    if(!allowed || cmd[0]!=1 || (cmd[2] && plan.record_busy && plan.record_busy()))
        return BLE_ATT_ERR_WRITE_NOT_PERMITTED;
    return field_sim_set(cmd[1],cmd[2])?0:BLE_ATT_ERR_VALUE_NOT_ALLOWED;
}
static const ble_uuid128_t position_uuid=SAIL_UUID(4);
static uint16_t position_handle;
static int read_position(uint16_t conn,uint16_t attr,struct ble_gatt_access_ctxt *ctx,void *arg)
{
    uint8_t packet[FIELD_SIM_POSITION];
    unsigned size=field_own_position(packet);
    return os_mbuf_append(ctx->om,packet,size)==0?0:BLE_ATT_ERR_INSUFFICIENT_RES;
}
#endif

#ifdef C42_COACH
#include "noise_floor.h"
static const ble_uuid128_t noise_uuid=SAIL_UUID(13);
static uint16_t noise_handle;
static int access_noise(uint16_t conn,uint16_t attr,struct ble_gatt_access_ctxt *ctx,void *arg)
{
    if(ctx->op!=BLE_GATT_ACCESS_OP_WRITE_CHR) return BLE_ATT_ERR_WRITE_NOT_PERMITTED;
    uint8_t cmd[3];
    if(OS_MBUF_PKTLEN(ctx->om)!=sizeof cmd || ble_hs_mbuf_to_flat(ctx->om,cmd,sizeof cmd,NULL)!=0)
        return BLE_ATT_ERR_INVALID_ATTR_VALUE_LEN;
    bool allowed=false;
    portENTER_CRITICAL(&lock);
    for(int i=0;i<PEERS;i++){
        const peer_t *p=&peers[i];
        if(p->connected && p->handle==conn && p->subscribed && p->noise_sub) allowed=true;
    }
    portEXIT_CRITICAL(&lock);
    return allowed && coach_noise_request(cmd[1]|(cmd[2]<<8),cmd[0]) ?
           0 : BLE_ATT_ERR_WRITE_NOT_PERMITTED;
}
#endif

static struct ble_gatt_chr_def chars[13]={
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
#ifdef C42_FIELD
            atomic_store(&refresh_ble,true);
#endif
            break;
        }
        if (!p->connected) continue;
        if (type==BLE_GAP_EVENT_DISCONNECT && p->handle==event->disconnect.conn.conn_handle) {
            drop_heading(p->handle);
            *p=(peer_t){0};
        }
        if (type==BLE_GAP_EVENT_SUBSCRIBE && p->connected &&
            p->handle==event->subscribe.conn_handle) {
            if (event->subscribe.attr_handle==live_handle)
                p->subscribed=event->subscribe.cur_notify;
#ifdef C42_FIELD
#ifdef C42_COACH
            if(noise_handle && event->subscribe.attr_handle==noise_handle)
                p->noise_sub=event->subscribe.cur_notify;
#endif
            if (power_handle && event->subscribe.attr_handle==power_handle)
                p->power_sub=event->subscribe.cur_notify;
            if (sim_handle && event->subscribe.attr_handle==sim_handle)
                p->sim_sub=event->subscribe.cur_notify;
            if (position_handle && event->subscribe.attr_handle==position_handle)
                p->position_sub=event->subscribe.cur_notify;
#endif
            if (water_handle && event->subscribe.attr_handle==water_handle)
                p->water_sub=event->subscribe.cur_notify;
            if (p39_handle && event->subscribe.attr_handle==p39_handle)
                p->p39_sub=event->subscribe.cur_notify;
            if (range_handle && event->subscribe.attr_handle==range_handle)
                p->range_sub=event->subscribe.cur_notify;
            if (heading_handle && event->subscribe.attr_handle==heading_handle)
                p->heading_sub=event->subscribe.cur_notify;
            if (!p->heading_sub || !p->subscribed) drop_heading(p->handle);
            if (sd_handle && event->subscribe.attr_handle==sd_handle)
                p->sd_sub=event->subscribe.cur_notify;
            if (desktop_handle && event->subscribe.attr_handle==desktop_handle)
                p->desktop_sub=event->subscribe.cur_notify;
            if (wind_handle && event->subscribe.attr_handle==wind_handle)
                p->wind_sub=event->subscribe.cur_notify;
        }
    }
    bool watching=false;
    for (int i=0;i<PEERS;i++) watching|=peers[i].wind_sub;
    portEXIT_CRITICAL(&lock);
    if (wind_link && !watching) wind_link->set(false);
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
#ifdef C42_FIELD
    atomic_store(&refresh_ble,true);
#endif
    portENTER_CRITICAL(&lock);
    memset(peers,0,sizeof peers);
    drop_heading(requester);
    portEXIT_CRITICAL(&lock);
    if (wind_link) wind_link->set(false);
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
    wireless_start_range(d,NULL);
}

void wireless_start_range(const display_data_t *d,range_provider_t provider)
{
    range_packet=provider;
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
    if (range_packet) {
        chars[link_config.water_packet?2:1]=(struct ble_gatt_chr_def){
            .uuid=&range.u, .access_cb=read_range, .val_handle=&range_handle,
            .flags=BLE_GATT_CHR_F_READ|BLE_GATT_CHR_F_NOTIFY
        };
    }
    if (plan.manual_heading) {
        chars[1+(link_config.water_packet!=NULL)+(range_packet!=NULL)]=(struct ble_gatt_chr_def){
            .uuid=&heading.u, .access_cb=access_heading, .val_handle=&heading_handle,
            .flags=BLE_GATT_CHR_F_READ|BLE_GATT_CHR_F_NOTIFY|BLE_GATT_CHR_F_WRITE
        };
    }
    if (wind_link) {
        chars[1+(link_config.water_packet!=NULL)+(range_packet!=NULL)+(plan.manual_heading!=NULL)]=(struct ble_gatt_chr_def){
            .uuid=&wind.u, .access_cb=access_wind, .val_handle=&wind_handle,
            .flags=BLE_GATT_CHR_F_READ|BLE_GATT_CHR_F_NOTIFY|BLE_GATT_CHR_F_WRITE
        };
    }
    if (link_config.sd) {
        chars[1+(link_config.water_packet!=NULL)+(range_packet!=NULL)+(plan.manual_heading!=NULL)+(wind_link!=NULL)]=(struct ble_gatt_chr_def){
            .uuid=&sd_control.u, .access_cb=access_sd, .val_handle=&sd_handle,
            .flags=BLE_GATT_CHR_F_READ|BLE_GATT_CHR_F_NOTIFY|BLE_GATT_CHR_F_WRITE
        };
    }
    if (link_config.desktop_command) {
        unsigned slot=1+(link_config.water_packet!=NULL)+(range_packet!=NULL)+
            (plan.manual_heading!=NULL)+(wind_link!=NULL)+(link_config.sd!=NULL);
        chars[slot]=(struct ble_gatt_chr_def){
            .uuid=&desktop.u,.access_cb=access_desktop,.val_handle=&desktop_handle,
            .flags=BLE_GATT_CHR_F_NOTIFY|BLE_GATT_CHR_F_WRITE
        };
    }
    if (p39_packet_provider) {
        // Append after all existing handles. Keep one zero terminator.
        unsigned slot=1;
        while (chars[slot].uuid) ++slot;
        chars[slot]=(struct ble_gatt_chr_def){
            .uuid=&p39.u,.access_cb=read_p39,.val_handle=&p39_handle,
            .flags=BLE_GATT_CHR_F_READ|BLE_GATT_CHR_F_NOTIFY
        };
    }
#ifdef C42_FIELD
    unsigned extra_slot=0;
    while(chars[extra_slot].uuid) ++extra_slot;
    chars[extra_slot++]=(struct ble_gatt_chr_def){
        .uuid=&tx_power.u,.access_cb=access_power,.val_handle=&power_handle,
        .flags=BLE_GATT_CHR_F_READ|BLE_GATT_CHR_F_WRITE|BLE_GATT_CHR_F_NOTIFY
    };
    chars[extra_slot++]=(struct ble_gatt_chr_def){
        .uuid=&position_uuid.u,.access_cb=read_position,.val_handle=&position_handle,
        .flags=BLE_GATT_CHR_F_READ|BLE_GATT_CHR_F_NOTIFY
    };
    chars[extra_slot++]=(struct ble_gatt_chr_def){
        .uuid=&sim_uuid.u,.access_cb=access_sim,.val_handle=&sim_handle,
        .flags=BLE_GATT_CHR_F_READ|BLE_GATT_CHR_F_WRITE|BLE_GATT_CHR_F_NOTIFY
    };
#ifdef C42_COACH
    chars[extra_slot++]=(struct ble_gatt_chr_def){
        .uuid=&noise_uuid.u,.access_cb=access_noise,.val_handle=&noise_handle,
        .flags=BLE_GATT_CHR_F_WRITE|BLE_GATT_CHR_F_NOTIFY
    };
#endif
#endif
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
    uint8_t sd[SD_BYTES]={0};
    if (link_config.sd) {
        link_config.sd->snapshot(sd);
        radio_input.recording=sd[1]==SD_ACTIVE;
        radio_input.rec_failed=sd[1]==SD_WRITE_ERROR || sd[1]==SD_STALLED || sd[1]==SD_OPEN_ERROR;
    }
    encode_frame(&f,d,&radio_input,name,ms());
    uint8_t hc[HC_BYTES];
    portENTER_CRITICAL(&lock);
    memcpy(hc,heading_status,sizeof hc);
    uint16_t owner=requester;
    current=f;
    portEXIT_CRITICAL(&lock);
    if (!atomic_load(&synced)) return;
#ifdef C42_FIELD
    bool refresh=atomic_exchange(&refresh_ble,false);
#endif
    peer_t snapshot[PEERS];
    copy_peers(snapshot);
#ifdef C42_FIELD
    uint16_t handles[PEERS];
    unsigned count=0;
    for(int i=0;i<PEERS;i++) if(snapshot[i].connected) handles[count++]=snapshot[i].handle;
    field_power_poll(atomic_load(&wifi_ok),handles,count,refresh);
    static uint32_t next_power;
    static uint8_t last_power[POWER_LEN];
    uint8_t power_status[POWER_LEN];
    field_power_status(power_status);
    bool send_power=(int32_t)(f.ms-next_power)>=0 || memcmp(power_status,last_power,POWER_LEN)!=0;
    if(send_power){
        next_power=f.ms+1000;
        memcpy(last_power,power_status,POWER_LEN);
    }
    static uint8_t last_sim[SIM_STATUS];
    uint8_t sim[SIM_STATUS];
    sim_status(sim);
    bool changed=memcmp(sim,last_sim,SIM_STATUS)!=0;
    if(changed) memcpy(last_sim,sim,SIM_STATUS);
#ifdef C42_COACH
    bool live_requested=false;
    for(int i=0;i<PEERS;++i)
        live_requested |= snapshot[i].connected && snapshot[i].subscribed && snapshot[i].noise_sub;
    static uint8_t sent_window[PEERS][4];
    static bool sent_valid[PEERS];
    uint8_t window[NF_LIVE_BYTES];
    bool have_window=coach_noise_live(live_requested,window);
    for(int i=0;i<PEERS;++i)
        if(!snapshot[i].connected || !snapshot[i].subscribed || !snapshot[i].noise_sub) sent_valid[i]=false;
    uint8_t noise[NOISE_BYTES];
    static uint8_t last_noise[NOISE_BYTES];
    static uint32_t noise_repeat_until;
    coach_noise_read(noise);
    bool noise_changed=memcmp(last_noise,noise,sizeof noise)!=0;
    if(noise_changed) {
        memcpy(last_noise,noise,sizeof noise);
        noise_repeat_until=f.ms+4000;
    }
    bool send_noise=noise[3]!=NF_IDLE && (noise_changed ||
                    (send_power && (int32_t)(noise_repeat_until-f.ms)>0));
    uint8_t position[FIELD_POSITION];
    bool have_position=field_position(position);
#endif
    uint8_t own[FIELD_SIM_POSITION];
    uint8_t quality[GPS_QUALITY_BYTES];
    unsigned own_size=0;
    static uint32_t next_own;
    if(changed || (int32_t)(f.ms-next_own)>=0){
        next_own=f.ms+500;
        own_size=field_own_position(own);
        if(own_size==FIELD_POSITION) encode_gps_quality(quality,&f.display);
    }
#endif
    unsigned clients=0;
    uint8_t payload[EXTRA_BYTES];
    bool water_ready=false, p39_ready=false;
    uint8_t details[EXTRA_BYTES];
    static uint32_t wind_due;
    bool send_wind=wind_link && (int32_t)(f.ms-wind_due)>=0;
    uint8_t wind_data[EXTRA_BYTES];
    if (send_wind) {
        wind_link->read(wind_data);
        wind_due=f.ms+500-(f.ms%500);
    }
    for (int i=0;i<PEERS;++i) {
        if (!snapshot[i].connected) continue;
        ++clients;
        uint16_t c=snapshot[i].handle;
        if (snapshot[i].subscribed) {
            int len=ble_att_mtu(c)>=f.length+3 ? f.length : BASIC_BYTES;
            if (notify_packet(c,live_handle,f.gatt,len)) ++sent;
            else ++missed;
        }
#ifdef C42_FIELD
        if(send_power && snapshot[i].power_sub)
            notify_packet(c,power_handle,power_status,POWER_LEN);
        if((changed || send_power) && snapshot[i].sim_sub)
            notify_packet(c,sim_handle,sim,SIM_STATUS);
        if(own_size && snapshot[i].position_sub) {
            notify_packet(c,position_handle,own,own_size);
            if(own_size==FIELD_POSITION)
                notify_packet(c,position_handle,quality,sizeof quality);
        }
#endif
#ifdef C42_COACH
        if(send_noise && snapshot[i].noise_sub)
            notify_packet(c,noise_handle,noise,noise[0]==1?NF_LEGACY_BYTES:NOISE_BYTES);
        if(have_window && snapshot[i].subscribed && snapshot[i].noise_sub &&
           (!sent_valid[i] || memcmp(sent_window[i],window+2,4)) &&
           notify_packet(c,noise_handle,window,NF_LIVE_BYTES)) {
            memcpy(sent_window[i],window+2,4);
            sent_valid[i]=true;
        }
        if(have_position && snapshot[i].position_sub)
            notify_packet(c,position_handle,position,FIELD_POSITION);
#endif
        if (snapshot[i].water_sub && link_config.water_packet) {
            if (!water_ready) {
                link_config.water_packet(payload);
                water_ready=true;
            }
            if (notify_packet(c,water_handle,payload,sizeof payload)) ++water_sent;
            else ++water_dropped;
        }
        if (snapshot[i].heading_sub && heading_handle && hc[0]==HC_VERSION)
            {
                if (hc_active(hc[1]) && c!=owner) hc[9]|=HC_OTHER;
                else hc[9]&=~HC_OTHER;
                notify_packet(c,heading_handle,hc,sizeof hc);
            }
        if (snapshot[i].sd_sub && link_config.sd) {
            if (notify_packet(c,sd_handle,sd,sizeof sd)) ++sd_sent;
            else ++sd_missed;
        }
        if (snapshot[i].wind_sub && send_wind)
            notify_packet(c,wind_handle,wind_data,wind_link->length);
        if (snapshot[i].range_sub && range_packet) {
            uint8_t report[EXTRA_BYTES];
            range_packet(report);
            if (notify_packet(c,range_handle,report,sizeof report)) ++range_sent;
            else ++range_dropped;
        }
        if (snapshot[i].p39_sub && p39_packet_provider) {
            if (!p39_ready) {
                p39_packet_provider(details);
                p39_ready=true;
            }
            if (notify_packet(c,p39_handle,details,sizeof details)) ++p39_sent;
            else ++p39_dropped;
        }
    }
    // Restart after each connection so the second device can also join.
    advertise(&f,clients);
}

void wireless_status(void)
{
    peer_t snapshot[PEERS];
    copy_peers(snapshot);
    unsigned links=0, subs=0, water_subs=0, range_subs=0, heading_subs=0;
    for (int i=0;i<PEERS;++i) {
        links+=snapshot[i].connected;
        subs+=snapshot[i].subscribed;
        water_subs+=snapshot[i].water_sub;
        range_subs+=snapshot[i].range_sub;
        heading_subs+=snapshot[i].heading_sub;
    }
    printf("LINK name=%s adv=%d peers=%u subs=%u sent=%u drops=%u bytes=%u ap=%d heap=%u\n",
           name,atomic_load(&synced) && ble_gap_adv_active(),links,subs,sent,missed,
           current.length,wifi_ok,(unsigned)esp_get_free_heap_size());
    if (p39_handle) printf("N2K BLE sent=%u drops=%u\n",p39_sent,p39_dropped);
    if (sd_handle) printf("LOG BLE posts=%u skipped=%u\n",sd_sent,sd_missed);
    if (heading_handle) printf("COMPASS BLE subs=%u\n",heading_subs);
    if (range_packet)
        printf("FIELD BLE subs=%u sent=%u drops=%u\n",range_subs,range_sent,range_dropped);
    if (link_config.water_packet)
        printf("WATER BLE subs=%u sent=%u drops=%u\n",water_subs,water_sent,water_dropped);
}
