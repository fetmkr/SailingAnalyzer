#include "wireless.h"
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
static portMUX_TYPE lock=portMUX_INITIALIZER_UNLOCKED;
static wireless_frame_t current;
sensor_extras_t radio_input;
typedef struct { uint16_t handle; bool connected, subscribed, water_sub, p39_sub, range_sub, heading_sub, wind_sub, sd_sub, desktop_sub; } peer_t;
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
static bool queued, starting;
static uint16_t requester;

static bool take_heading(void)
{
    portENTER_CRITICAL(&lock);
    bool take=queued;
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
    portEXIT_CRITICAL(&lock);
}

const coach_heading_link_t wireless_heading={.take=take_heading,.publish=publish_heading};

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
    uint8_t cmd[2];
    if (OS_MBUF_PKTLEN(ctx->om)!=sizeof cmd ||
        ble_hs_mbuf_to_flat(ctx->om,cmd,sizeof cmd,NULL)!=0)
        return BLE_ATT_ERR_INVALID_ATTR_VALUE_LEN;
    int rc=BLE_ATT_ERR_WRITE_NOT_PERMITTED;
    portENTER_CRITICAL(&lock);
    for (unsigned i=0;i<PEERS;i++) {
        peer_t *p=&peers[i];
        if (p->connected && p->handle==conn && p->heading_sub && p->subscribed &&
            !queued && !starting && hc_accept(heading_status,cmd)) {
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

static struct ble_gatt_chr_def chars[9]={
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
        if (type==BLE_GAP_EVENT_DISCONNECT && p->handle==event->disconnect.conn.conn_handle) {
            if (queued && requester==p->handle) queued=false;
            *p=(peer_t){0};
        }
        if (type==BLE_GAP_EVENT_SUBSCRIBE && p->connected &&
            p->handle==event->subscribe.conn_handle) {
            if (event->subscribe.attr_handle==live_handle)
                p->subscribed=event->subscribe.cur_notify;
            if (water_handle && event->subscribe.attr_handle==water_handle)
                p->water_sub=event->subscribe.cur_notify;
            if (p39_handle && event->subscribe.attr_handle==p39_handle)
                p->p39_sub=event->subscribe.cur_notify;
            if (range_handle && event->subscribe.attr_handle==range_handle)
                p->range_sub=event->subscribe.cur_notify;
            if (heading_handle && event->subscribe.attr_handle==heading_handle)
                p->heading_sub=event->subscribe.cur_notify;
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
    portENTER_CRITICAL(&lock);
    memset(peers,0,sizeof peers);
    queued=false;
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
    current=f;
    portEXIT_CRITICAL(&lock);
    if (!atomic_load(&synced)) return;
    peer_t snapshot[PEERS];
    copy_peers(snapshot);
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
        if (snapshot[i].water_sub && link_config.water_packet) {
            if (!water_ready) {
                link_config.water_packet(payload);
                water_ready=true;
            }
            if (notify_packet(c,water_handle,payload,sizeof payload)) ++water_sent;
            else ++water_dropped;
        }
        if (snapshot[i].heading_sub && heading_handle && hc[0]==HC_VERSION)
            notify_packet(c,heading_handle,hc,sizeof hc);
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
