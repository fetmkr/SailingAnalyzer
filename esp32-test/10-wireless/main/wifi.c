#include "wireless.h"
#include "esp_wifi.h"
#include "esp_netif.h"
#include "esp_event.h"
#include "esp_http_server.h"
#include <math.h>
#include <stdio.h>
#include <string.h>
#include "secrets.h"

_Static_assert(sizeof(SAIL_AP_PASS)>=9 && sizeof(SAIL_AP_PASS)<=64,
               "Configure local SAIL_AP_PASS (8-63 characters)");
extern const char dashboard[] asm("_binary_live_html_start");

static esp_err_t page(httpd_req_t *req)
{
    httpd_resp_set_type(req,"text/html; charset=utf-8");
    return httpd_resp_sendstr(req,dashboard);
}
static esp_err_t sample(httpd_req_t *req)
{
    wireless_frame_t f;
    httpd_resp_set_type(req,"application/json");
    httpd_resp_set_hdr(req,"Cache-Control","no-store");
    if (!radio_snapshot(&f)) {
        httpd_resp_set_status(req,"503 Service Unavailable");
        return httpd_resp_sendstr(req,"{}");
    }
    const display_data_t *d=&f.display;
    float v[]={d->hdg,d->heel,d->pitch,d->cog,d->sog,d->ehpe_m,d->temp,d->hpa,d->vb,d->ma,d->heading_error_deg};
    const char *keys[]={"hdgM","heel","pitch","cogT","sogKn","accM","tempC","hPa","volts","mA","errDeg"};
    char json[420];
    int n=snprintf(json,sizeof json,"{\"ms\":%lu",(unsigned long)f.ms);
    for (unsigned i=0;i<sizeof v/sizeof *v;i++) {
        char value[20]="null";
        if (isfinite(v[i])) snprintf(value,sizeof value,"%.3f",v[i]);
        int r=snprintf(json+n,sizeof json-n,",\"%s\":%s",keys[i],value);
        if (r<0 || r>=sizeof json-n-1) return ESP_FAIL;
        n+=r;
    }
    json[n++]='}';
    return httpd_resp_send(req,json,n);
}

bool wifi_dashboard_start(const char *name)
{
    return wifi_dashboard_with_files(name,SAIL_AP_PASS,NULL);
}

bool wifi_dashboard_with_files(const char *name,const char *password,bool (*routes)(void *))
{
    if(!name || !*name || strlen(name)>32 || !password ||
       strlen(password)<8 || strlen(password)>63) return false;
    if (esp_netif_init()!=ESP_OK || esp_event_loop_create_default()!=ESP_OK ||
        !esp_netif_create_default_wifi_ap()) return false;
    wifi_init_config_t cfg=WIFI_INIT_CONFIG_DEFAULT();
    wifi_config_t settings={0};
    memcpy(settings.ap.ssid,name,strlen(name));
    settings.ap.ssid_len=strlen(name);
    memcpy(settings.ap.password,password,strlen(password)+1);
    settings.ap.channel=6;
    settings.ap.authmode=WIFI_AUTH_WPA2_PSK;
    settings.ap.max_connection=3;
    if (esp_wifi_init(&cfg)!=ESP_OK || esp_wifi_set_storage(WIFI_STORAGE_RAM)!=ESP_OK ||
        esp_wifi_set_mode(WIFI_MODE_AP)!=ESP_OK ||
        esp_wifi_set_config(WIFI_IF_AP,&settings)!=ESP_OK || esp_wifi_start()!=ESP_OK) return false;
    httpd_handle_t server=NULL;
    httpd_config_t conf=HTTPD_DEFAULT_CONFIG();
    conf.stack_size=6144;
    conf.lru_purge_enable=true;
    if(routes) {
        conf.uri_match_fn=httpd_uri_match_wildcard;
        conf.stack_size=12288;
        conf.task_priority=3;
        conf.core_id=0;
        conf.send_wait_timeout=2;
    }
    const httpd_uri_t root={.uri="/",.method=HTTP_GET,.handler=page};
    const httpd_uri_t live={.uri="/live",.method=HTTP_GET,.handler=sample};
    if (httpd_start(&server,&conf)==ESP_OK &&
        httpd_register_uri_handler(server,&root)==ESP_OK &&
        httpd_register_uri_handler(server,&live)==ESP_OK && (!routes || routes(server))) return true;
    if (server) httpd_stop(server);
    esp_wifi_stop();
    return false;
}
