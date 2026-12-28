#include "field_link.h"
#include "selftest.h"
#include "wireless.h"
#include "gateway.h"
#include "can_rx.h"
#include "wind.h"
#include "nav_diag.h"
#include "pgn_tap.h"

static portMUX_TYPE wind_lock=portMUX_INITIALIZER_UNLOCKED;
static wind_state_t wind;
_Static_assert((int)WIND_SIZE<=(int)EXTRA_BYTES,"Wind packet exceeds minimum MTU");

// USB diagnostics: count all target PGNs, even when the sensor reports NA.
// Only this field receiver counts them. No printing from the CAN interrupt.
static portMUX_TYPE pgn_lock=portMUX_INITIALIZER_UNLOCKED;
typedef struct { uint32_t speed,depth,env310,env311,temp312; } pgn_counts_t;
static pgn_counts_t pgn_counts;

static void count_water(uint32_t pgn)
{
    uint32_t *counter;
    switch (pgn) {
        case 128259: counter=&pgn_counts.speed; break;
        case 128267: counter=&pgn_counts.depth; break;
        case 130310: counter=&pgn_counts.env310; break;
        case 130311: counter=&pgn_counts.env311; break;
        case 130312: counter=&pgn_counts.temp312; break;
        default: return;
    }
    portENTER_CRITICAL_ISR(&pgn_lock);
    ++*counter;
    portEXIT_CRITICAL_ISR(&pgn_lock);
}

static void receive(uint32_t tick, uint32_t id, const uint8_t bytes[8])
{
    uint32_t pgn=can_pgn(id);
    if (pgn!=WIND_PGN) {
        if ((uint8_t)id<254) count_water(pgn);
        coach_receive(tick,id,bytes);
        return;
    }
    if ((uint8_t)id>=254) return;
    portENTER_CRITICAL_ISR(&wind_lock);
    wind_receive(&wind,tick*portTICK_PERIOD_MS,bytes);
    portEXIT_CRITICAL_ISR(&wind_lock);
}

static bool demo(bool on)
{
    portENTER_CRITICAL(&wind_lock);
    bool changed=wind.demo!=on;
    bool accepted=wind_set(&wind,xTaskGetTickCount()*portTICK_PERIOD_MS,on);
    portEXIT_CRITICAL(&wind_lock);
    if (accepted && changed) printf("WIND demo=%d\n",on);
    return accepted;
}

static void wind_packet(uint8_t *out)
{
    wireless_frame_t current;
    float heading=radio_snapshot(&current)?current.display.hdg:NAN;
    portENTER_CRITICAL(&wind_lock);
    uint32_t now=xTaskGetTickCount()*portTICK_PERIOD_MS;
    wind_fresh(&wind,now);
    wind_state_t snapshot=wind;
    portEXIT_CRITICAL(&wind_lock);
    wind_frame(snapshot,now,heading,out);
}

static const wind_link_t wind_link={.read=wind_packet,.set=demo,.length=WIND_SIZE};

// The coach board has no recorder. Only the calibration chase uses D1.
static bool recording_off(void) { return false; }

static void report(void)
{
    coach_report();
    pgn_status();
    portENTER_CRITICAL(&pgn_lock);
    pgn_counts_t counts=pgn_counts;
    portEXIT_CRITICAL(&pgn_lock);
    printf("WATER PGN 128259=%u 128267=%u 130310=%u 130311=%u 130312=%u\n",
           (unsigned)counts.speed,(unsigned)counts.depth,(unsigned)counts.env310,
           (unsigned)counts.env311,(unsigned)counts.temp312);
    uint32_t now=xTaskGetTickCount()*portTICK_PERIOD_MS;
    gnss_diag_t gps=gnss_diag(now);
    printf("COACH GNSS ms=%u hz=%u rmc=%u utc=%u delta100=%u fixed=%u bands=%s\n",
           (unsigned)now,gnss_rate,(unsigned)gps.rmc_seq,gps.rmc_utc,gps.rmc_step100,gps.rmc_fix,gnss_bands);
    uint8_t packet[WIND_SIZE];
    wind_packet(packet);
    printf("WIND source=%s ref=%u cms=%u mag10=%u\n",
        packet[1]==WIND_REAL?"CAN":packet[1]==WIND_DEMO?"DEMO":"OFF",
        packet[7]&7,wind_u16(packet+3),wind_u16(packet+10));
}

static const c42_module_t *const probes[] = { &button_probe, NULL };
_Static_assert((int)FIELD_REPORT==(int)EXTRA_BYTES,"BLE report length");
static void start(const display_data_t *d)
{
    field_start(false);
    wireless_enable_p39(p39_packet);
    wireless_enable_wind(&wind_link);
    wireless_start_range(d,field_report);
}

static void publish(const display_data_t *d)
{
    field_publish(d);
    wireless_publish(d);
}

const c42_plan_t plan = {
    .name = "COACH-LORA",
    .quiet_start = true,
    .telit_10hz = true,
    .compass_probe = true,
    .manual_heading = &wireless_heading,
    .board = &coach_can,
    .can_ack = true,
    .extras = probes,
    .can_tap = pgn_tap,
    .rx_isr = receive,
    .vector = coach_vector,
    .start_stream = start,
    .lora_led = field_light,
    .ble_led = wireless_connected,
    .rec_led = recording_off,
    .publish = publish,
    .link_status = report,
};
