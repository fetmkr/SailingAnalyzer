#include "selftest.h"
#include "can_rx.h"
#include "esp_twai.h"
#include "esp_twai_onchip.h"

static twai_node_handle_t node;
static esp_err_t init_result = ESP_ERR_INVALID_STATE;
static portMUX_TYPE lock = portMUX_INITIALIZER_UNLOCKED;
static can_rx_t rx;

// Report error categories only. No allocation, console IO, or retries in ISR.
typedef struct { unsigned bit,form,stuff,ack,other; } bus_errors_t;
static bus_errors_t errors;
static bool on_bus_error(twai_node_handle_t handle, const twai_error_event_data_t *event,
                         void *context)
{
    const twai_error_flags_t f = event->err_flags;
    portENTER_CRITICAL_ISR(&lock);
    if (f.bit_err) ++errors.bit;
    else if (f.form_err) ++errors.form;
    else if (f.stuff_err) ++errors.stuff;
    else if (f.ack_err) ++errors.ack;
    else ++errors.other;
    portEXIT_CRITICAL_ISR(&lock);
    return false;
}

static bool received(twai_node_handle_t handle, const twai_rx_done_event_data_t *event,
                     void *context)
{
    uint8_t bytes[8];
    twai_frame_t frame = { .buffer = bytes, .buffer_len = sizeof bytes };
    esp_err_t result = twai_node_receive_from_isr(handle, &frame);
    TickType_t now = xTaskGetTickCountFromISR();
    // Allow a short final fast-packet fragment only in the length-aware callback.
    if (result == ESP_OK && frame.header.ide && !frame.header.rtr && frame.header.dlc <= 8) {
        if (frame.header.dlc == 8 && plan.rx_isr) plan.rx_isr(now, frame.header.id, bytes);
        if (plan.can_tap) plan.can_tap(now, frame.header.id, bytes, frame.header.dlc);
    }
    portENTER_CRITICAL_ISR(&lock);
    if (result == ESP_OK)
        can_count(&rx, now, frame.header.id, frame.header.ide, frame.header.rtr);
    else
        ++rx.errors;
    portEXIT_CRITICAL_ISR(&lock);
    return false;
}

static void start(void)
{
    // Keep TXD recessive until the controller takes over. Passive test images
    // leave it disconnected. Normal mode lets the controller ACK valid CAN
    // frames and signal CAN errors. There is no software transmission of PGNs.
    const gpio_config_t tx = {
        .pin_bit_mask = 1ULL << C42_CAN_TX, .mode = GPIO_MODE_INPUT,
        .pull_up_en = GPIO_PULLUP_ENABLE, .intr_type = GPIO_INTR_DISABLE
    };
    init_result = gpio_config(&tx);
    if (init_result != ESP_OK) return;
    const twai_onchip_node_config_t config = {
        .io_cfg = { .tx = plan.can_ack ? C42_CAN_TX : GPIO_NUM_NC, .rx = C42_BAT_OR_CAN_RX,
                    .quanta_clk_out = GPIO_NUM_NC, .bus_off_indicator = GPIO_NUM_NC },
        .bit_timing.bitrate = 250000,
        .tx_queue_depth = plan.can_ack ? 1 : 0, // ESP-IDF requires a queue for normal mode.
        .flags.enable_listen_only = !plan.can_ack,
    };
    const twai_event_callbacks_t callbacks = {
        .on_rx_done = received,
        .on_error = plan.can_ack ? on_bus_error : NULL,
    };
    init_result = twai_new_node_onchip(&config, &node);
    if (init_result != ESP_OK) return;
    init_result = twai_node_register_event_callbacks(node, &callbacks, NULL);
    if (init_result == ESP_OK) init_result = twai_node_enable(node);
    if (init_result != ESP_OK) {
        twai_node_delete(node);
        node = NULL;
        gpio_config(&tx);
    }
}

// When no valid frames arrive, sample only the existing input. Normal operation
// never busy-polls. One bounded window per diagnostic report, with interrupts on.
static void line_sample(void)
{
    unsigned edges=0, low=0, runs[12]={0};
    unsigned run=0, shortest=4096, longest=0;
    int last=-1;
    for (unsigned i=0; i<4096; ++i) {
        const int level=gpio_get_level(C42_BAT_OR_CAN_RX);
        low+=!level;
        if (last!=level && last>=0) {
            if (edges && run<shortest) shortest=run;
            if (edges && run>longest) longest=run;
            if (edges<12) runs[edges]=run;
            ++edges;
            run=0;
        }
        ++run;
        last=level;
    }
    printf("CAN RX_PIN low=%u/4096 edges=%u min=%u max=%u first=%d runs=",low,
           edges,edges>1?shortest:0,longest,last^(int)(edges&1));
    for (unsigned i=0;i<12 && i<edges;++i) printf("%s%u",i?",":"",runs[i]);
    putchar('\n');
}

static void report(void)
{
    if (init_result != ESP_OK) {
        printf("CAN INIT_FAIL err=%s\n", esp_err_to_name(init_result));
        return;
    }
    portENTER_CRITICAL(&lock);
    can_rx_t snapshot = rx;
    const bus_errors_t faults = errors;
    portEXIT_CRITICAL(&lock);
    TickType_t now = xTaskGetTickCount();
    twai_node_record_t record;
    twai_node_status_t status;
    printf("CAN %s %s frames=%u ext=%u readErr=%u",
           plan.can_ack ? "NORMAL" : "LISTEN",
           can_state(&snapshot, now, pdMS_TO_TICKS(3000)), (unsigned)snapshot.frames,
           (unsigned)snapshot.extended, (unsigned)snapshot.errors);
    if (snapshot.seen)
        printf(" lastPGN=%u ageMs=%u", (unsigned)can_pgn(snapshot.last_id),
               (unsigned)((now-snapshot.last_tick)*portTICK_PERIOD_MS));
    if (twai_node_get_info(node, &status, &record) == ESP_OK)
        printf(" busErr=%u rec=%u tec=%u", (unsigned)record.bus_err_num,
               (unsigned)status.rx_error_count, (unsigned)status.tx_error_count);
    putchar('\n');
    if (plan.can_ack && (faults.bit || faults.form || faults.stuff || faults.ack || faults.other)) {
        printf("CAN ERR bit=%u form=%u stuff=%u ack=%u other=%u\n",
               faults.bit, faults.form, faults.stuff, faults.ack, faults.other);
        if (!snapshot.frames) line_sample();
    }
}

const c42_module_t coach_can = { .start = start, .report = report };
