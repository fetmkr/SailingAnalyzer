// Optional, bounded interference probes. No CAN ACK, GNSS commands or SD writes.
#include "loads.h"
#include "c42_pins.h"
#include <stdatomic.h>
#include "driver/uart.h"
#include "esp_twai.h"
#include "esp_twai_onchip.h"
#include "esp_bt.h"
#include "nvs_flash.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "host/ble_hs.h"
#include "host/util/util.h"
#include "nimble/nimble_port.h"
#include "nimble/nimble_port_freertos.h"
#include "services/gap/ble_svc_gap.h"
#include "services/gatt/ble_svc_gatt.h"

static char active;
static twai_node_handle_t node;
static atomic_uint frames;
static unsigned bytes;
static atomic_bool synced;
static bool requested;
static uint8_t address;
static bool on_can(twai_node_handle_t h,const twai_rx_done_event_data_t *ev,void *ctx){
    uint8_t buf[8];
    twai_frame_t f={.buffer=buf,.buffer_len=sizeof buf};
    if(twai_node_receive_from_isr(h,&f)==ESP_OK) atomic_fetch_add(&frames,1);
    return false;
}
bool loads_init(void){
    const gpio_config_t in={.pin_bit_mask=1ULL<<C42_CAN_TX,
        .mode=GPIO_MODE_INPUT,.pull_up_en=GPIO_PULLUP_ENABLE};
    return gpio_config(&in)==ESP_OK;
}
static void reset_cb(int rc){atomic_store(&synced,false);}
static void sync_cb(void){
    if(!ble_hs_util_ensure_addr(0) && !ble_hs_id_infer_auto(0,&address))
        atomic_store(&synced,true);
}
static void host(void *unused){nimble_port_run();nimble_port_freertos_deinit();}
bool ble_prepare(void){
    // Initialize once before both quiet and advertising measurement windows.
    // No erase/reformat fallback if the shared NVS partition cannot be read.
    if(!requested){
        requested=true;
        if(nvs_flash_init()!=ESP_OK || nimble_port_init()!=ESP_OK) return false;
        ble_hs_cfg.sync_cb=sync_cb;
        ble_hs_cfg.reset_cb=reset_cb;
        ble_svc_gap_init(); ble_svc_gatt_init();
        nimble_port_freertos_init(host);
    }
    for(int i=0;i<300 && !atomic_load(&synced);i++) vTaskDelay(10);
    if(!atomic_load(&synced)) return false;
    return esp_ble_tx_power_set(ESP_BLE_PWR_TYPE_ADV,ESP_PWR_LVL_N0)==ESP_OK &&
           esp_ble_tx_power_get(ESP_BLE_PWR_TYPE_ADV)==ESP_PWR_LVL_N0;
}
bool ble_running(void){return atomic_load(&synced) && ble_gap_adv_active();}
bool loads_start(char kind,unsigned ms){
    if(active) return false;
    bytes=0;
    atomic_store(&frames,0);
    if(kind=='G'){
        const uart_config_t u={.baud_rate=115200,.data_bits=UART_DATA_8_BITS,
            .parity=UART_PARITY_DISABLE,.stop_bits=UART_STOP_BITS_1,
            .flow_ctrl=UART_HW_FLOWCTRL_DISABLE,.source_clk=UART_SCLK_DEFAULT};
        if(uart_param_config(UART_NUM_1,&u)!=ESP_OK ||
           uart_set_pin(UART_NUM_1,UART_PIN_NO_CHANGE,C42_GNSS_RX,
                        UART_PIN_NO_CHANGE,UART_PIN_NO_CHANGE)!=ESP_OK ||
           uart_driver_install(UART_NUM_1,4096,0,0,NULL,0)!=ESP_OK) return false;
    } else if(kind=='C'){
        const twai_onchip_node_config_t cfg={
            .io_cfg={.tx=GPIO_NUM_NC,.rx=C42_BAT_OR_CAN_RX,
                     .quanta_clk_out=GPIO_NUM_NC,.bus_off_indicator=GPIO_NUM_NC},
            .bit_timing.bitrate=250000,.tx_queue_depth=0,.flags.enable_listen_only=true};
        const twai_event_callbacks_t cb={.on_rx_done=on_can};
        if(twai_new_node_onchip(&cfg,&node)!=ESP_OK) return false;
        if(twai_node_register_event_callbacks(node,&cb,NULL)!=ESP_OK ||
           twai_node_enable(node)!=ESP_OK){twai_node_delete(node);node=NULL;return false;}
    } else if(kind=='B'){
        if(!atomic_load(&synced) || ms>61000) return false;
        const struct ble_gap_adv_params p={.conn_mode=BLE_GAP_CONN_MODE_NON,
            .disc_mode=BLE_GAP_DISC_MODE_NON,.itvl_min=160,.itvl_max=160};
        const uint8_t data[]={2,1,6, 9,9,'C','4','2','-','R','X','1','8'};
        if(ble_gap_adv_set_data(data,sizeof data) ||
           ble_gap_adv_start(address,NULL,(int32_t)ms,&p,NULL,NULL)) return false;
    } else if(kind!='Q') return false;
    active=kind;
    return true;
}
unsigned loads_counts(void){
    if(active=='G'){
        uint8_t b[128];
        int n=uart_read_bytes(UART_NUM_1,b,sizeof b,0);
        if(n>0) bytes+=n;
        return bytes;
    }
    return active=='C'?atomic_load(&frames):0;
}
bool loads_stop(void){
    bool ok=true;
    if(active=='B' && ble_running()) ok=ble_gap_adv_stop()==0;
    if(active=='G') ok=uart_driver_delete(UART_NUM_1)==ESP_OK;
    if(active=='C'){
        ok=twai_node_disable(node)==ESP_OK && twai_node_delete(node)==ESP_OK;
        node=NULL;
    }
    active=0;
    return ok;
}
