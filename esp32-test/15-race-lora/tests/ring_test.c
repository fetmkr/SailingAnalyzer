#include "race_ring.h"
#include "race_capture.h"
#include "race_store.h"
#include <assert.h>
#include <errno.h>
#include <stdio.h>
#include <unistd.h>
uint8_t gnss_rate=10;
char gnss_bands[92]="GPS,GPSL5,GAL,GALE5";

static unsigned failed_writes;
static bool fail_sync, short_write;
static int fail_fd=-1;

static ssize_t inject_write(int fd,const void *data,size_t n)
{
    if(short_write && n>7) {
        short_write=false;
        return write(fd,data,7);
    }
    if(failed_writes) {
        --failed_writes;
        errno=EIO;
        return -1;
    }
    return write(fd,data,n);
}
static int inject_sync(int fd)
{
    if(fd==fail_fd) {errno=EIO;return -1;}
    if(fail_sync) {fail_sync=false;errno=EIO;return -1;}
    return fsync(fd);
}
#define write inject_write
#define fsync inject_sync
#include "../main/race_store.c"
#undef write
#undef fsync

static uint8_t buf[4u<<20];
static race_ring_t q;
static void collect(unsigned begin,unsigned end)
{
    display_data_t d={.heel=-3,.pitch=7};
    gnss_diag_t gps={0};
    float xyz[3]={0,0,1};
    for(unsigned i=begin;i<end;i++) {
        race_row_t r={0};
        if(i%6==0) {
            race_nav(&r,sample_offset(i),&d,&gps,NULL,!i,false);
            if(i%60==0) r.env=(race_env_t){.temp=3.5f,.hpa=950.25f,.ma=47,.due=true};
            assert(ring_push(&q,&r));
        }
        race_imu(&r,sample_offset(i),xyz,xyz);
        assert(ring_push(&q,&r));
    }
}
static void drain(race_store_t *f,unsigned *cursor)
{
    race_row_t r;
    while(ring_read(&q,cursor,&r)) {
        if(r.bytes[0]==0xa1) assert(r.heel==-3 && r.pitch==7);
        assert(race_append(f,&r));
    }
}
int main(void)
{
    race_store_t f;
    uint8_t mac[6]={1,2,3,4,5,6};
    assert(!ring_init(&q,buf,111));
    assert(ring_init(&q,buf,sizeof buf));
    unsigned pos=UINT32_MAX-9;
    atomic_store(&q.head,pos);
    atomic_store(&q.tail,pos);
    assert(race_open(&f,"GAP",mac,0));
    collect(0,60);
    drain(&f,&pos);
    short_write=true; failed_writes=2;
    assert(race_sync(&f) && f.retries==2);
    ring_commit(&q,pos);
    assert(!ring_used(&q));
    // Sync failed. No row since the last successful sync can be freed.
    collect(60,120);
    drain(&f,&pos);
    fail_sync=true;
    assert(!race_sync(&f) && ring_used(&q)==1636);
    assert(!race_close(&f,2000,false));
    collect(120,240);
    assert(race_continue(&f,"GAP",mac,1000,1));
    pos=atomic_load(&q.tail);
    drain(&f,&pos);
    short_write=true; failed_writes=4;
    assert(!race_sync(&f) && f.retries==3);
    assert(!race_close(&f,4000,false));
    // Forty-two minutes total without a successful sync, then replay.
    collect(240,151260);
    assert(ring_used(&q)==2520*1636);
    assert(race_continue(&f,"GAP",mac,1000,2));
    pos=atomic_load(&q.tail);
    drain(&f,&pos);
    assert(race_sync(&f));
    ring_commit(&q,pos);
    assert(!ring_used(&q));
    collect(151260,151320);
    drain(&f,&pos);
    assert(race_close(&f,2522000,true));
    assert(f.meta.imu==151260 && f.meta.nav==25210 && f.meta.previous==2);
    ring_commit(&q,pos);
    // Missing previous directory entry. Never reuse the last known number.
    assert(race_continue(&f,"GAP",mac,2522000,5) && f.meta.session==6);
    assert(race_close(&f,2522000,true));
    race_row_t r={0},readback;
    const float v[3]={0};
    race_imu(&r,1,v,v);
    unsigned n=0;
    while(ring_push(&q,&r)) n++;
    assert(n==sizeof buf/IMU_SIZE);
    unsigned count=0;
    while(ring_read(&q,&pos,&readback)) {
        assert(!memcmp(readback.bytes,r.bytes,IMU_SIZE));
        count++;
    }
    assert(count==n && !ring_push(&q,&r));
    ring_commit(&q,pos);
    assert(ring_push(&q,&r));
    // Card errors in the 1 Hz sidecar must not silently discard the row.
    assert(ring_init(&q,buf,sizeof buf));
    collect(0,60);
    assert(race_open(&f,"GAP",mac,0));
    pos=0;
    drain(&f,&pos);
    fail_fd=f.text;
    assert(!race_sync(&f) && ring_used(&q)==1636);
    fail_fd=-1;
    assert(!race_close(&f,1000,false));
    assert(race_open(&f,"GAP",mac,0));
    pos=0;
    failed_writes=4;
    assert(ring_read(&q,&pos,&r) && !race_append(&f,&r) && f.retries==3);
    assert(!race_close(&f,1000,false) && ring_used(&q)==1636);
    assert(race_open(&f,"GAP",mac,0));
    pos=0;
    short_write=true;
    drain(&f,&pos);
    assert(race_close(&f,1000,true));
    ring_commit(&q,pos);
    assert(!ring_used(&q));
    puts("PASS ring: short writes, failed sync, 2520s backlog, wrap, no overwrite on overflow");
}
