#include "selftest.h"
#include "field_link.h"
#include "field_power.h"
#include "field_nav.h"

_Static_assert((int)FIELD_LEN==(int)RACE_BYTES && (int)FIELD_REPORT==(int)RANGE_BYTES,"wire format");
static portMUX_TYPE lock=portMUX_INITIALIZER_UNLOCKED;
static field_nav_t nav={ .heading=RACE_NA,.utc_ms=-1 };
static range_stats_t stats;
static sim_clock_t sim;
static bool is_race;
static bool blink;
static uint32_t blink_start;
static uint32_t clock_ms(void) { return xTaskGetTickCount()*portTICK_PERIOD_MS; }

bool field_sim_status(uint8_t *revision)
{
    portENTER_CRITICAL(&lock);
    bool on=sim_active(&sim,clock_ms());
    if(revision) *revision=sim.revision;
    portEXIT_CRITICAL(&lock);
    return on;
}
bool field_sim_set(uint8_t revision,uint8_t on)
{
    portENTER_CRITICAL(&lock);
    bool ok=sim_change(&sim,clock_ms(),revision,on);
    portEXIT_CRITICAL(&lock);
    return ok;
}
// Reading the clock inside the lock avoids expiring a just-started test
// against a timestamp taken before the other core received the command.
static bool simulation(sim_fix_t *fix,uint32_t *at)
{
    portENTER_CRITICAL(&lock);
    *at=clock_ms();
    bool on=sim_active(&sim,*at);
    uint32_t elapsed=*at-sim.start;
    portEXIT_CRITICAL(&lock);
    if(on) *fix=sim_track(is_race,elapsed);
    return on;
}

void field_publish(const display_data_t *d)
{
    uint32_t now=clock_ms();
    gnss_diag_t g=gnss_diag(now);
    bno_diag_t b=bno_diag(now);
    field_nav_t sample=field_sample(now,&g,&b,d);
    portENTER_CRITICAL(&lock);
    nav=sample;
    portEXIT_CRITICAL(&lock);
}

void field_start(bool sender)
{
    is_race=sender;
    field_power_init(sender);
    if(!field_worker_start(sender)) puts("FIELD worker unavailable");
}
void field_online(bool ready)
{
    portENTER_CRITICAL(&lock);
    stats.ready=ready;
    portEXIT_CRITICAL(&lock);
}
void field_next(uint8_t out[FIELD_LEN],uint32_t sequence)
{
    static int previous_utc=-1;
    portENTER_CRITICAL(&lock);
    field_nav_t n=nav;
    portEXIT_CRITICAL(&lock);
    race_fix_t f=field_frame(&n,clock_ms(),previous_utc,sequence);
    if(n.utc_ms>=0) previous_utc=n.utc_ms;
    sim_fix_t p;
    uint32_t at;
    if(simulation(&p,&at)){
        f.lat=p.lat; f.lon=p.lon; f.speed=p.speed; f.simulated=true;
    }
    if(!race_pack(out,&f)) abort();
}
void field_sent(void)
{
    uint32_t now=clock_ms();
    portENTER_CRITICAL(&lock);
    blink_start=now; blink=true;
    portEXIT_CRITICAL(&lock);
}
bool field_light(void)
{
    uint32_t now=clock_ms();
    portENTER_CRITICAL(&lock);
    if(now-blink_start>=180) blink=false;
    bool lit=blink;
    portEXIT_CRITICAL(&lock);
    return lit;
}
bool field_received(const uint8_t in[FIELD_LEN],float rssi,float snr)
{
    race_fix_t f;
    if(!race_unpack(in,FIELD_LEN,&f)) return false;
    portENTER_CRITICAL(&lock);
    range_stats_t next=stats;
    portEXIT_CRITICAL(&lock);
    uint32_t now=clock_ms();
    uint32_t dt=next.received ? now-next.last_ms : 0;
    if(!range_accept(&next,now,&f,rssi,snr)) return false;
    portENTER_CRITICAL(&lock);
    stats=next;
    portEXIT_CRITICAL(&lock);
    field_sent();
    printf("FIELD RX n=%lu expected=%lu seq=%u dt=%lums uncertain=%lu fix=%d rssi=%.0f snr=%.2f\n",
        (unsigned long)next.received,(unsigned long)next.expected,(unsigned)f.sequence,
        (unsigned long)dt,(unsigned long)next.uncertain,f.lat!=GEO_NA,rssi,snr);
    return true;
}
void field_report(uint8_t out[FIELD_REPORT])
{
    portENTER_CRITICAL(&lock);
    range_stats_t s=stats;
    local_point_t own=nav.point;
    portEXIT_CRITICAL(&lock);
    sim_fix_t p;
    uint32_t at;
    bool mock=simulation(&p,&at);
    if(mock) own=(local_point_t){p.lat,p.lon,at,true};
    // Never report a distance between two different coordinate sources.
    if(s.received && s.fix.simulated!=mock) own.valid=false;
    range_encode(out,&s,&own,at);
    if(s.received && s.fix.simulated) out[1]|=32;
    if(mock) out[1]|=64;
}

unsigned field_own_position(uint8_t out[FIELD_SIM_POSITION])
{
    sim_fix_t p;
    uint32_t at;
    if(simulation(&p,&at)){
        sim_encode(out,p,at);
        return FIELD_SIM_POSITION;
    }
    portENTER_CRITICAL(&lock);
    local_point_t own=nav.point;
    portEXIT_CRITICAL(&lock);
    own_encode(out,&own,clock_ms());
    return FIELD_POSITION;
}
bool field_position(uint8_t out[FIELD_POSITION])
{
    _Static_assert((int)FIELD_POSITION==(int)POSITION_BYTES,"position format");
    portENTER_CRITICAL(&lock);
    range_stats_t s=stats;
    portEXIT_CRITICAL(&lock);
    return position_encode(out,&s,clock_ms());
}

// USB output belongs to the low priority status loop, never the transmitter.
typedef struct {
    unsigned count,busy_count,errors,max_late,skips,slots,last_late;
    int rc;
    bool busy;
} tx_stats_t;
static tx_stats_t tx;
void field_tx_result(unsigned count,bool busy,int rc,unsigned late_ms,unsigned missed)
{
    portENTER_CRITICAL(&lock);
    tx.count=count;
    tx.busy=busy;
    tx.rc=rc;
    tx.busy_count+=busy;
    tx.errors+=rc!=0;
    tx.skips+=missed;
    ++tx.slots;
    tx.last_late=late_ms;
    if(late_ms>tx.max_late) tx.max_late=late_ms;
    portEXIT_CRITICAL(&lock);
}
#ifdef C42_RACE
extern void field_pa_diagnostics(void);
#endif
void field_tx_diagnostics(void)
{
#ifdef C42_RACE
    field_pa_diagnostics();
#endif
    portENTER_CRITICAL(&lock);
    tx_stats_t t=tx;
    portEXIT_CRITICAL(&lock);
    printf("FIELD TX n=%u busy=%d rc=%d slots=%u skipped=%u occupied=%u errors=%u late=%u maxLate=%ums\n",
       t.count,t.busy,t.rc,t.slots,t.skips,t.busy_count,t.errors,t.last_late,t.max_late);
}
