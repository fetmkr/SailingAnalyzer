// Host integration test: real recorder output, GATT parser and HTTP handlers.
#include <assert.h>
#include <stdint.h>
#include <stdbool.h>
#include <string.h>
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#define LOG_DIR "LOGS"
#define portENTER_CRITICAL(l) ((void)(l))
#define portEXIT_CRITICAL(l) ((void)(l))
enum { ESP_OK=0,ESP_FAIL=-1,HTTP_GET=1,portMUX_INITIALIZER_UNLOCKED=0 };
typedef int portMUX_TYPE,esp_err_t;
typedef struct {const char *uri;int status;unsigned n;bool end;} httpd_req_t;
typedef struct {const char *uri;int method;esp_err_t (*handler)(httpd_req_t*);} httpd_uri_t;
static int64_t now;
static unsigned routes_count,opens;
static bool busy,cut;
static char response[131072];
static int64_t esp_timer_get_time(void){return now;}
static void esp_fill_random(void *out,size_t count){memset(out,31,count);}
static int httpd_register_uri_handler(void *h,const httpd_uri_t *uri){++routes_count;return ESP_OK;}
static void httpd_resp_set_type(httpd_req_t *r,const char *type){}
static void httpd_resp_set_hdr(httpd_req_t *r,const char *k,const char *v){}
static void httpd_resp_set_status(httpd_req_t *r,const char *s){r->status=atoi(s);}
static int httpd_resp_send_chunk(httpd_req_t *r,const char *d,size_t n){
    if(!n)r->end=true;
    else {
        assert(!r->end && r->n+n<sizeof response);
        memcpy(response+r->n,d,n);
        r->n+=n;response[r->n]=0;
        if(cut) busy=true;
    }
    return ESP_OK;
}
static int httpd_resp_sendstr(httpd_req_t *r,const char *s){
    httpd_resp_send_chunk(r,s,strlen(s));
    return httpd_resp_send_chunk(r,NULL,0);
}
bool wifi_dashboard_with_files(const char *ap,const char *pass,bool (*cb)(void *)){
    assert(strlen(ap)<32 && strlen(pass)==16);
    return cb(NULL);
}
bool race_busy(void){return busy;}
bool race_read_files(bool (*cb)(void *),void *a){++opens;return cb(a);}
#include "../main/race_download.c"
static unsigned get(const char *path,int expected){
    httpd_req_t r={.uri=path,.status=200};
    int rc=handle(&r);
    if(!expected){assert(rc==ESP_FAIL && !r.end);}
    else assert(rc==ESP_OK && r.end && r.status==expected);
    return r.n;
}
int main(void){
    char reply[144];
    assert(race_dashboard("SAIL-C42-TEST") && routes_count==5);
    get("/api/files",403);
    race_desktop_command("wifi status",reply,sizeof reply);
    assert(strstr(reply," rec off mode ap ip ") && !strstr(reply," pass "));
    busy=true;
    race_desktop_command("wifi ap macos-test",reply,sizeof reply);
    assert(!strncmp(reply,"err wifi recording",18));
    busy=false;
    race_desktop_command("wifi ap macos-test",reply,sizeof reply);
    assert(!strncmp(reply,"ok wifi ap SAIL-",16) && strstr(reply," users 0 by -"));
    race_desktop_command("wifi ap other",reply,sizeof reply);
    assert(strstr(reply," users 1 by -") && !strstr(reply,password));
    get("/api/status",200);
    get("/api/ping?lease=15&id=macos-test",200);
    get("/file/../../etc/passwd",404);
    get("/file/S00001.HLG?x",404);
    get("/file/S00001.CSV",404);
    get("/file/S00001.TXT/xx",404);
    get("/file/S00001%2ETXT",404);
    busy=true;get("/file/S00001.HLG",409);busy=false;assert(!opens);
    get("/api/files",200);
    assert(strstr(response,"\"nav_rows\":600,\"imu_rows\":3600,\"dropped\":0"));
    assert(strstr(response,"\"closed\":false") && !strstr(response,".TXT"));
    FILE *list=fopen("test-list.json","wb");assert(list);
    assert(fputs(response,list)>=0 && fclose(list)==0);
    cut=true;assert(get("/file/S00001.HLG",0)==4096);
    busy=false;cut=false;
    assert(get("/file/S00001.HLG",200)==128+600*40+3600*19);
    FILE *f=fopen("copy.hlg","wb");assert(f);
    assert(fwrite(response,1,92528,f)==92528 && fclose(f)==0);
    assert(get("/file/S00001.TXT",200)>0);
    assert(strstr(response,"ENV,1,100,-1.25,1017.50,3.920,41.50,0\n"));
    assert(strstr(response,"ENV,591,59100,"));
    get("/file/S99999.HLG",404);
    get("/api/wifi/off",200);get("/api/files",403);
    race_desktop_command("wifi ap macos-test",reply,sizeof reply);
    now+=101000000;
    get("/api/files",403);
    puts("PASS desktop status, AP, expiry, deny while recording, preemption, HLG/TXT and path checks");
}
