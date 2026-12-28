#include "selftest.h"
#include "can_rx.h"
#include "esp_twai.h"
#include "esp_twai_onchip.h"

static twai_node_handle_t node;
static esp_err_t init_result = ESP_ERR_INVALID_STATE;
static portMUX_TYPE lock = portMUX_INITIALIZER_UNLOCKED;
static can_rx_t rx;

static bool received(twai_node_handle_t handle, const twai_rx_done_event_data_t *event,
                     void *context)
{
    uint8_t bytes[8];
    twai_frame_t frame = { .buffer = bytes, .buffer_len = sizeof bytes };
    esp_err_t result = twai_node_receive_from_isr(handle, &frame);
    TickType_t now = xTaskGetTickCountFromISR();
    // Only classic 29-bit data frames with eight received bytes reach the decoder.
    if (result == ESP_OK && frame.header.ide && !frame.header.rtr &&
        frame.header.dlc == 8 && plan.rx_isr)
        plan.rx_isr(now, frame.header.id, bytes);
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
    // No TX matrix route or acknowledgement. Bias TXD recessive even if init fails.
    const gpio_config_t tx = {
        .pin_bit_mask = 1ULL << C42_CAN_TX, .mode = GPIO_MODE_INPUT,
        .pull_up_en = GPIO_PULLUP_ENABLE, .intr_type = GPIO_INTR_DISABLE
    };
    init_result = gpio_config(&tx);
    if (init_result != ESP_OK) return;
    const twai_onchip_node_config_t config = {
        .io_cfg = { .tx = GPIO_NUM_NC, .rx = C42_BAT_OR_CAN_RX,
                    .quanta_clk_out = GPIO_NUM_NC, .bus_off_indicator = GPIO_NUM_NC },
        .bit_timing.bitrate = 250000,
        .flags.enable_listen_only = true,
    };
    const twai_event_callbacks_t callbacks = { .on_rx_done = received };
    init_result = twai_new_node_onchip(&config, &node);
    if (init_result != ESP_OK) return;
    init_result = twai_node_register_event_callbacks(node, &callbacks, NULL);
    if (init_result == ESP_OK) init_result = twai_node_enable(node);
    if (init_result != ESP_OK) {
        twai_node_delete(node);
        node = NULL;
    }
}

static void report(void)
{
    if (init_result != ESP_OK) {
        printf("CAN INIT_FAIL err=%s\n", esp_err_to_name(init_result));
        return;
    }
    portENTER_CRITICAL(&lock);
    can_rx_t snapshot = rx;
    portEXIT_CRITICAL(&lock);
    TickType_t now = xTaskGetTickCount();
    twai_node_record_t record;
    printf("CAN LISTEN %s frames=%u ext=%u readErr=%u",
           can_state(&snapshot, now, pdMS_TO_TICKS(3000)), (unsigned)snapshot.frames,
           (unsigned)snapshot.extended, (unsigned)snapshot.errors);
    if (snapshot.seen)
        printf(" lastPGN=%u ageMs=%u", (unsigned)can_pgn(snapshot.last_id),
               (unsigned)((now-snapshot.last_tick)*portTICK_PERIOD_MS));
    if (twai_node_get_info(node, NULL, &record) == ESP_OK)
        printf(" busErr=%u", (unsigned)record.bus_err_num);
    putchar('\n');
}

const c42_module_t coach_can = { .start = start, .report = report };
