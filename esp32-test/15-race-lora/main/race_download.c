// Desktop protocol v3. No SD calls on the BLE, sampling or LoRa tasks.
#include "race_download.h"
#include "race_rec.h"
#include "race_file.h"
#include "wireless.h"
#include <dirent.h>
#include <errno.h>
#include <fcntl.h>
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <unistd.h>
#ifdef ESP_PLATFORM
#include "esp_http_server.h"
#include "esp_random.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#define LOG_DIR "/sd/LOGS"
#endif

static char ssid[32],password[17];
static portMUX_TYPE lease_lock=portMUX_INITIALIZER_UNLOCKED;
static char owner[32];
static int64_t until;
static bool lease(const char *id,int seconds)
{
    int64_t now=esp_timer_get_time();
    portENTER_CRITICAL(&lease_lock);
    bool active=until>now;
    bool allowed=id?(!active || strcmp(id,owner)==0):active;
    if(allowed) {
        if(id) strcpy(owner,id); // caller checked length
        until=now+(int64_t)seconds*1000000;
    }
    portEXIT_CRITICAL(&lease_lock);
    return allowed;
}

int race_desktop_command(const char *cmd,char *out,size_t cap)
{
    bool busy=race_busy();
    if(!strcmp(cmd,"wifi status"))
        return snprintf(out,cap,"status name %s rec %s mode ap ip 192.168.4.1\n",ssid,busy?"on":"off");
    if(strncmp(cmd,"wifi ap",7) || (cmd[7] && cmd[7]!=' '))
        return snprintf(out,cap,"err wifi command\n");
    if(busy) return snprintf(out,cap,"err wifi recording\n");
    const char *id=cmd[7]?cmd+8:"desktop";
    if(!*id || strlen(id)>=sizeof owner ||
       strspn(id,"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_.")!=strlen(id))
        return snprintf(out,cap,"err wifi id\n");
    bool free=lease(id,100); // desktop allows 90 s for the user to join
    return snprintf(out,cap,"ok wifi ap %s pass %s ip 192.168.4.1 users %u by -\n",
                    ssid,free?password:"-",free?0u:1u);
}

static bool filename(const char *name,bool allow_text)
{
    return strlen(name)==10 && name[0]=='S' && strspn(name+1,"0123456789")==5 &&
        (!strcmp(name+6,".HLG") || (allow_text && !strcmp(name+6,".TXT")));
}

static uint32_t le32(const uint8_t *p)
{
    return p[0]|((uint32_t)p[1]<<8)|((uint32_t)p[2]<<16)|((uint32_t)p[3]<<24);
}

static bool valid_header(const uint8_t *p)
{
    if(memcmp(p,"HHLG",4) || p[4]!=1 || p[6]!=HEADER_SIZE || p[7]) return false;
    uint16_t crc=0xffff;
    for(unsigned i=0;i<HEADER_SIZE-2;i++){
        crc^=(uint16_t)p[i]<<8;
        for(int j=0;j<8;j++) crc=(uint16_t)((crc<<1)^((crc&0x8000)?0x1021:0));
    }
    return crc==(p[126]|p[127]<<8);
}

typedef struct {
    httpd_req_t *req;
    const char *name;
    bool sent,missing;
} transfer_t;

static bool send_part(transfer_t *t,const void *bytes,size_t count)
{
    if(race_busy()) return false;
    t->sent=true;
    return httpd_resp_send_chunk(t->req,bytes,count)==ESP_OK;
}

static bool listing(transfer_t *t)
{
    DIR *dir=opendir(LOG_DIR);
    if(!dir && errno!=ENOENT) return false;
    const char prefix[]="{\"ok\":true,\"files\":[";
    bool ok=send_part(t,prefix,sizeof prefix-1);
    unsigned count=0;
    while(dir && ok) {
        if(race_busy()){ok=false;break;}
        errno=0;
        struct dirent *entry=readdir(dir);
        if(!entry){ok=!errno;break;}
        const char *name=entry->d_name;
        if(!filename(name,false)) continue;
        char path[64],line[512];
        snprintf(path,sizeof path,LOG_DIR "/%.10s",name);
        struct stat info;
        if(stat(path,&info)!=0){ok=false;break;}
        if(!S_ISREG(info.st_mode)) continue;
        int fd=open(path,O_RDONLY);
        if(fd<0){ok=false;break;}
        uint8_t h[HEADER_SIZE];
        ssize_t n=read(fd,h,sizeof h);
        if(close(fd)!=0 || n<0){ok=false;break;}
        bool good=n==sizeof h && valid_header(h);
        int len=snprintf(line,sizeof line,"%s{\"name\":\"%.10s\",\"size\":%llu,\"ok\":%s",
                         count?",":"",name,(unsigned long long)info.st_size,good?"true":"false");
        if(len<=0 || len>=(int)sizeof line){ok=false;break;}
        if(good) {
            len+=snprintf(line+len,sizeof line-len,
                ",\"closed\":%s,\"session\":%" PRIu32 ",\"module\":\"%02X:%02X:%02X:%02X:%02X:%02X\","
                "\"utc_start\":%" PRIu32 ",\"utc_start_ms\":%u,\"duration_s\":%" PRIu32
                ",\"nav_rows\":%" PRIu32 ",\"imu_rows\":%" PRIu32 ",\"dropped\":%" PRIu32
                ",\"imu_type\":%u,\"gnss_dyn\":%u,\"nav_hz\":%u,\"imu_hz\":%u,\"fixed\":%s",
                h[64]==1?"true":"false",le32(h+18),h[8],h[9],h[10],h[11],h[12],h[13],
                le32(h+24),h[28]|h[29]<<8,le32(h+48),le32(h+52),le32(h+56),le32(h+60),
                h[41],h[44],h[39],h[40],le32(h+24)?"true":"false");
        }
        if(len<=0 || len>=(int)sizeof line){ok=false;break;}
        line[len++]='}';
        ok=send_part(t,line,len);
        ++count;
    }
    if(dir && closedir(dir)!=0) ok=false;
    return ok && send_part(t,"]}",2);
}

static bool stream(void *arg)
{
    transfer_t *t=arg;
    if(!t->name) return listing(t);
    char path[64];
    snprintf(path,sizeof path,LOG_DIR "/%.10s",t->name);
    struct stat info;
    if(stat(path,&info)!=0){t->missing=errno==ENOENT;return false;}
    if(!S_ISREG(info.st_mode) || info.st_size<0) return false;
    int fd=open(path,O_RDONLY);
    if(fd<0) return false;
    char *block=malloc(4096);
    off_t left=info.st_size;
    bool ok=block!=NULL;
    while(ok && left>0 && !race_busy()) {
        ssize_t got=read(fd,block,left>4096?4096:(size_t)left);
        if(got<=0){ok=false;break;}
        ok=send_part(t,block,(size_t)got);
        left-=got;
    }
    free(block);
    return close(fd)==0 && ok && !left;
}

static esp_err_t reply_error(httpd_req_t *req,const char *status)
{
    httpd_resp_set_status(req,status);
    httpd_resp_set_type(req,"application/json");
    return httpd_resp_sendstr(req,"{\"ok\":false}");
}

static esp_err_t handle(httpd_req_t *req)
{
    httpd_resp_set_hdr(req,"Cache-Control","no-store");
    httpd_resp_set_type(req,"application/json");
    if(!strcmp(req->uri,"/api/wifi/off")) {
        lease(NULL,0);
        return httpd_resp_sendstr(req,"{\"ok\":true}");
    }
    if(race_busy()) return reply_error(req,"409 Conflict");
    bool status=!strcmp(req->uri,"/api/status");
    bool ping=!strcmp(req->uri,"/api/ping") || !strncmp(req->uri,"/api/ping?",10);
    if(!lease(NULL,status?100:ping?15:100)) return reply_error(req,"403 Forbidden");
    if(status || ping) return httpd_resp_sendstr(req,
        "{\"ok\":true,\"users\":1,\"you\":\"\",\"busy\":\"\",\"busy_file\":\"\","
        "\"last_ip\":\"\",\"last_file\":\"\",\"last_ago_s\":0,\"last_took_ms\":0}");
    transfer_t t={.req=req};
    if(!strncmp(req->uri,"/file/",6)) {
        t.name=req->uri+6;
        if(!filename(t.name,true)) return reply_error(req,"404 Not Found");
        httpd_resp_set_type(req,"application/octet-stream");
    } else if(strcmp(req->uri,"/api/files")) return reply_error(req,"404 Not Found");
    if(!race_read_files(stream,&t)) {
        // Abort incomplete chunks. Never make a partial body look complete.
        if(t.sent) return ESP_FAIL;
        return reply_error(req,t.missing?"404 Not Found":race_busy()?"409 Conflict":"503 Service Unavailable");
    }
    lease(NULL,15);
    return httpd_resp_send_chunk(req,NULL,0);
}

static bool routes(void *server)
{
    static const char *const paths[]={"/api/status","/api/ping","/api/wifi/off","/api/files","/file/*"};
    for(unsigned i=0;i<sizeof paths/sizeof *paths;i++) {
        const httpd_uri_t route={.uri=paths[i],.method=HTTP_GET,.handler=handle};
        if(httpd_register_uri_handler(server,&route)!=ESP_OK) return false;
    }
    return true;
}

bool race_dashboard(const char *name)
{
    // Never transmit the development network's static key on the BLE control channel.
    uint8_t random[20];
    esp_fill_random(random,sizeof random);
    snprintf(ssid,sizeof ssid,"%s-%02X%02X",name,random[16],random[17]);
    const char alphabet[]="23456789ABCDEFGHJKLMNPQRSTUVWXYZ";
    for(size_t i=0;i<sizeof password-1;i++) password[i]=alphabet[random[i]&31];
    return wifi_dashboard_with_files(ssid,password,routes);
}
