#include "race_store.h"
#include <dirent.h>
#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <string.h>
#include <sys/stat.h>
#include <unistd.h>
#ifdef ESP_PLATFORM
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#endif

// Continue at the first unwritten byte after a short write. Never retry a
// failed fsync in-place: on-card state is then uncertain.
static bool write_all(race_store_t *s,int fd,const void *data,size_t count)
{
    const uint8_t *p=data;
    unsigned failures=0;
    while(count) {
        ssize_t n=write(fd,p,count);
        if(n>0) {
            p+=n;
            count-=(size_t)n;
            failures=0;
            continue;
        }
        if(++failures>3) return false;
        ++s->retries;
#ifdef ESP_PLATFORM
        vTaskDelay(pdMS_TO_TICKS(50*failures));
#endif
    }
    return true;
}

// Never truncate or append to a previous session, even a partial one.
static unsigned next_session(const char *dir)
{
    if(mkdir(dir,0755) && errno!=EEXIST) return 0;
    DIR *d=opendir(dir);
    if(!d) return 0;
    unsigned next=1;
    struct dirent *e;
    while((e=readdir(d))) {
        unsigned n;
        if((e->d_name[0]=='S'||e->d_name[0]=='s') && sscanf(e->d_name+1,"%7u",&n)==1 && n>=next)
            next=n+1;
    }
    closedir(d);
    return next;
}

bool race_open(race_store_t *s,const char *dir,const uint8_t mac[6],uint32_t now)
{
    return race_continue(s,dir,mac,now,0);
}

bool race_continue(race_store_t *s,const char *dir,const uint8_t mac[6],uint32_t now,uint32_t previous)
{
    memset(s,0,sizeof *s);
    s->fd=s->text=-1;
    s->meta.previous=previous;
    s->meta.gnss_hz=gnss_rate;
    unsigned n=next_session(dir);
    if(!n || previous>=99999) return false;
    // A detached card might have lost its last directory entry.
    if(n<=previous) n=previous+1;
    if(n>99999) return false;
    char path[96];
    int len=snprintf(path,sizeof path,"%s/S%05u.HLG",dir,n);
    if(len<4 || len>=(int)sizeof path) return false;
    s->fd=open(path,O_CREAT|O_EXCL|O_RDWR,0644);
    if(s->fd<0) return false;
    s->meta.start_ms=now;
    s->meta.session=n;
    memcpy(s->meta.mac,mac,6);
    uint8_t head[HEADER_SIZE];
    race_header(head,&s->meta,now,false);
    if(!write_all(s,s->fd,head,sizeof head) || fsync(s->fd)) {
        close(s->fd);s->fd=-1;
        return false;
    }
    memcpy(path+len-3,"TXT",3);
    s->text=open(path,O_CREAT|O_EXCL|O_WRONLY,0644);
    char msg[448];
    int len_txt=snprintf(msg,sizeof msg,
        "# C42 BNO086, HLG 1.2, NAV 10 Hz, IMU 60 Hz latest values, hold <=100 ms, EHPE in cm, magnetic HDG\n"
        "# 세션 %u\n# SE868SY-D rate_readback=%u Hz enabled=%s\n"
        "# 1 Hz, NA=unavailable\n# ENV,nav_index,slot_ms,bmp581_C,pressure_hPa,battery_V,rail_3V3_mA,frame_age_ms\n",
        n,gnss_rate,gnss_bands);
    bool ok=s->text>=0 && len_txt>0 && (size_t)len_txt<sizeof msg && write_all(s,s->text,msg,len_txt);
    if(ok && previous) {
        int size=snprintf(msg,sizeof msg,"# resumed after S%05u, unsynced tail may overlap\n",(unsigned)previous);
        ok=size>0 && (size_t)size<sizeof msg && write_all(s,s->text,msg,size);
    }
    if(!ok) {
        if(s->text>=0) close(s->text);
        close(s->fd);
        s->text=s->fd=-1;
        return false;
    }
    s->text_dirty=true;
    return true;
}

bool race_flush(race_store_t *s)
{
    if(!s->used) return true;
    if(!write_all(s,s->fd,s->buffer,s->used)) return false;
    s->used=0;
    return true;
}

bool race_append(race_store_t *s,const race_row_t *r)
{
    bool nav=r->bytes[0]==0xa1;
    size_t size=nav ? NAV_SIZE:IMU_SIZE;
    if(s->used+size>sizeof s->buffer && !race_flush(s)) return false;
    memcpy(s->buffer+s->used,r->bytes,size);
    s->used+=size;
    race_count(&s->meta,r);
    if(nav && (r->env.due || s->meta.nav>=s->next_text)) {
        char line[384];
        size_t used=0;
        if(s->meta.nav>=s->next_text) {
            int len=race_text(line,sizeof line,&s->meta,r);
            if(len<=0 || (size_t)len>=sizeof line) return false;
            used=(size_t)len;
            s->next_text=s->meta.nav+100;
        }
        if(r->env.due) {
            int len=race_env_text(line+used,sizeof line-used,&s->meta,r);
            if(len<=0 || (size_t)len>=sizeof line-used) return false;
            used+=(size_t)len;
        }
        if(!write_all(s,s->text,line,used)) return false;
        s->text_dirty=true;
    }
    return true;
}

bool race_sync(race_store_t *s)
{
    if(!race_flush(s) || fsync(s->fd)) return false;
    // The ring owns the data until BOTH files are durable.
    if(s->text_dirty && fsync(s->text)) return false;
    s->text_dirty=false;
    return true;
}

bool race_close(race_store_t *s,uint32_t now,bool complete)
{
    bool ok=complete && race_sync(s);
    if(ok) {
        uint8_t head[HEADER_SIZE];
        race_header(head,&s->meta,now,true);
        ok=lseek(s->fd,0,SEEK_SET)==0 && write_all(s,s->fd,head,sizeof head) && fsync(s->fd)==0;
    }
    if(close(s->fd)) ok=false;
    if(s->text>=0 && close(s->text)) ok=false;
    s->fd=s->text=-1;
    return ok;
}
