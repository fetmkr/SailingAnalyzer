// One owner for SPI3 + SX1262. SD remains on SPI2.
// Reuse the S3 SPI adapter from dinghy/firmware-idf/main/lora.cpp.
#include "field_link.h"
#include "field_power.h"
#include <cstdio>
#include <cstring>
#include <RadioLib.h>
#include "driver/gpio.h"
#include "driver/spi_master.h"
#include "esp_rom_sys.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "board_rak.h"
#ifdef C42_RACE
#include "race_pa.h"
#include <atomic>
#endif

#ifdef C42_COACH
#include "noise_radio.h"
#endif

namespace {
class IdfHal : public RadioLibHal {
  public:
    IdfHal(int sck, int miso, int mosi)
        : RadioLibHal(GPIO_MODE_INPUT, GPIO_MODE_OUTPUT, 0, 1, GPIO_INTR_POSEDGE, GPIO_INTR_NEGEDGE),
          sck_(sck), miso_(miso), mosi_(mosi) {
        for (auto& t : intrType_) t = GPIO_INTR_DISABLE;
    }

    void init() override { spiBegin(); }
    void term() override { spiEnd(); }

    void pinMode(uint32_t pin, uint32_t mode) override {
        if (pin == RADIOLIB_NC || pin >= kPins) return;
        gpio_config_t c = {};
        c.pin_bit_mask = 1ULL << pin;
        c.mode         = (gpio_mode_t)mode;
        c.pull_up_en   = GPIO_PULLUP_DISABLE;
        c.pull_down_en = GPIO_PULLDOWN_DISABLE;
        c.intr_type    = intrType_[pin];
        gpio_config(&c);
    }
    void digitalWrite(uint32_t pin, uint32_t value) override {
        if (pin == RADIOLIB_NC) return;
        gpio_set_level((gpio_num_t)pin, value);
    }
    uint32_t digitalRead(uint32_t pin) override {
        if (pin == RADIOLIB_NC) return 0;
        return (uint32_t)gpio_get_level((gpio_num_t)pin);
    }

    void attachInterrupt(uint32_t pin, void (*cb)(void), uint32_t mode) override {
        if (pin == RADIOLIB_NC || pin >= kPins) return;
        const esp_err_t e = gpio_install_isr_service(0);
        if (e != ESP_OK && e != ESP_ERR_INVALID_STATE) {   // INVALID_STATE = 이미 깔려 있음
            printf("[LORA] 인터럽트 서비스를 못 깔았습니다 (%s)\n", esp_err_to_name(e));
            return;
        }
        intrType_[pin] = (gpio_int_type_t)mode;
        gpio_set_intr_type((gpio_num_t)pin, intrType_[pin]);
        gpio_isr_handler_remove((gpio_num_t)pin);
        gpio_isr_handler_add((gpio_num_t)pin, &IdfHal::isrTrampoline, (void*)cb);
        gpio_intr_enable((gpio_num_t)pin);
    }
    void detachInterrupt(uint32_t pin) override {
        if (pin == RADIOLIB_NC || pin >= kPins) return;
        gpio_isr_handler_remove((gpio_num_t)pin);
        intrType_[pin] = GPIO_INTR_DISABLE;
        gpio_set_intr_type((gpio_num_t)pin, GPIO_INTR_DISABLE);
    }

    void delay(RadioLibTime_t ms) override { vTaskDelay(pdMS_TO_TICKS(ms)); }
    void delayMicroseconds(RadioLibTime_t us) override { esp_rom_delay_us((uint32_t)us); }
    RadioLibTime_t millis() override { return (RadioLibTime_t)(esp_timer_get_time() / 1000); }
    RadioLibTime_t micros() override { return (RadioLibTime_t)esp_timer_get_time(); }
    void yield() override { taskYIELD(); }

    long pulseIn(uint32_t pin, uint32_t state, RadioLibTime_t timeout) override {
        if (pin == RADIOLIB_NC) return 0;
        pinMode(pin, GPIO_MODE_INPUT);
        const RadioLibTime_t start = micros();
        while (digitalRead(pin) == state) {
            if (micros() - start > timeout) return 0;
        }
        return (long)(micros() - start);
    }

    void spiBegin() override {
        if (dev_) return;   // `lora on` 으로 다시 begin 해도 버스를 두 번 안 만든다
        spi_bus_config_t bus = {};
        bus.mosi_io_num     = mosi_;
        bus.miso_io_num     = miso_;
        bus.sclk_io_num     = sck_;
        bus.quadwp_io_num   = -1;
        bus.quadhd_io_num   = -1;
        bus.max_transfer_sz = 512;
        esp_err_t e = spi_bus_initialize(SPI3_HOST, &bus, SPI_DMA_CH_AUTO);
        if (e != ESP_OK) { printf("[LORA] SPI3 버스를 못 열었습니다 (%s)\n", esp_err_to_name(e)); return; }
        spi_device_interface_config_t d = {};
        d.mode           = 0;
        d.clock_speed_hz = 2000000;
        d.spics_io_num   = -1;     // CS 는 RadioLib 이 digitalWrite 로
        d.queue_size     = 1;
        e = spi_bus_add_device(SPI3_HOST, &d, &dev_);
        if (e != ESP_OK) {
            printf("[LORA] SPI3 장치를 못 붙였습니다 (%s)\n", esp_err_to_name(e));
            dev_ = nullptr;
            spi_bus_free(SPI3_HOST);
        }
    }
    void spiBeginTransaction() override {}
    void spiTransfer(uint8_t* out, size_t len, uint8_t* in) override {
        if (!dev_ || len == 0) {
            if (in) memset(in, 0, len);
            return;
        }
        spi_transaction_t t = {};
        t.length    = len * 8;
        t.tx_buffer = out;
        t.rx_buffer = in;
        if (spi_device_polling_transmit(dev_, &t) != ESP_OK && in) memset(in, 0, len);
    }
    void spiEndTransaction() override {}
    void spiEnd() override {
        if (!dev_) return;
        spi_bus_remove_device(dev_);
        dev_ = nullptr;
        spi_bus_free(SPI3_HOST);
    }

  private:
    static constexpr uint32_t kPins = GPIO_NUM_MAX;
    static void IRAM_ATTR isrTrampoline(void* arg) { ((void (*)(void))arg)(); }

    int sck_, miso_, mosi_;
    spi_device_handle_t dev_ = nullptr;
    gpio_int_type_t intrType_[GPIO_NUM_MAX];
};

IdfHal hal(rak::kLoraSck,rak::kLoraMiso,rak::kLoraMosi);
Module mod(&hal,rak::kLoraCs,rak::kLoraDio1,rak::kLoraReset,rak::kLoraBusy);
#ifdef C42_RACE
RaceRadio rf(&mod);
std::atomic<uint32_t> pa_status{0};
#else
SX1262 rf(&mod);
#endif
constexpr float channel=922.5f;

int setup()
{
    // RAK3112 internal antenna switch supply.
    if(gpio_set_direction(GPIO_NUM_4, GPIO_MODE_OUTPUT)!=ESP_OK ||
       gpio_set_level(GPIO_NUM_4,1)!=ESP_OK) return -30001;
    int rc=rf.begin(channel,250.0f,7,7,0x12,field_lora_start(),10,rak::kLoraTcxoVolts);
    if(!rc) rc=rf.setDio2AsRfSwitch(rak::kLoraDio2AsRfSwitch);
    if(!rc) rc=rf.setRxBoostedGainMode(true);
    if(!rc) rc=rf.implicitHeader(FIELD_LEN);
    if(!rc) rc=rf.setCRC(2);
    if(!rc) printf("FIELD SF7 BW250 CR4/7 implicit=%d CRC=2 air=%luus\n",FIELD_LEN,
                   (unsigned long)rf.getTimeOnAir(FIELD_LEN));
    return rc;
}

void send_loop()
{
    // Start channel assessment ahead of each fixed one-second deadline.
    constexpr TickType_t period=pdMS_TO_TICKS(1000), lead=pdMS_TO_TICKS(10);
    TickType_t slot=xTaskGetTickCount()+period;
    unsigned count=0;
    field_lora_ready();
    for(;;) {
        uint8_t requested_dbm,previous_dbm;
        if(field_lora_pending(&requested_dbm,&previous_dbm)){
            bool ok=rf.setOutputPower(requested_dbm)==0;
            bool restored=ok || rf.setOutputPower(previous_dbm)==0;
            field_lora_done(ok,restored);
            if(!restored){
                printf("FIELD output power unknown, stopping transmitter\n");
                vTaskDelete(nullptr);
                return;
            }
        }
        unsigned missed=field_skip(xTaskGetTickCount(),slot-lead,period);
        slot+=missed*period;
        TickType_t wake=slot-period;
        xTaskDelayUntil(&wake,period-lead);
        uint8_t bytes[FIELD_LEN]={};
        int rc=rf.startReceive();
        bool busy=false;
        int64_t start=esp_timer_get_time();
        while(!rc && esp_timer_get_time()-start<6000) {
            if(rf.getRSSI(false)>-65.0f) busy=true;
            vTaskDelay(pdMS_TO_TICKS(1));
        }
        // Keep listening through the last scheduled tick. No catch-up burst.
        while(!rc && (int32_t)(slot-xTaskGetTickCount())>0) {
            if(rf.getRSSI(false)>-65.0f) busy=true;
            vTaskDelay(1);
        }
        if(!rc) rc=rf.standby();
        TickType_t requested=xTaskGetTickCount();
#ifdef C42_RACE
        if(!rc && !busy) {
            rc=rf.checkBeforeTx();
            // Publish one coherent sample for the low-priority USB reporter.
            const auto *p=rf.active;
            const uint32_t tuple=p ? (uint32_t(p->requested)<<24) |
                (uint32_t(p->duty)<<20) | (uint32_t(p->hp)<<16) | (uint32_t(p->param)<<8) : 0;
            pa_status.store(tuple | rf.last_ocp, std::memory_order_relaxed);
        }
#endif
        if(!rc && !busy) {
            // A busy channel does not consume a transmission number.
            field_next(bytes,count);
            requested=xTaskGetTickCount();
            rc=rf.transmit(bytes,FIELD_LEN);
            if(!rc) {
                ++count;
                field_sent();
            }
        }
        field_tx_result(count,busy,rc,(requested-slot)*portTICK_PERIOD_MS,missed);
        slot+=period;
    }
}

void listen_loop()
{
    for(;;) {
        int rc=rf.startReceive();
        field_online(rc==0);
#ifdef C42_COACH
        noise_ready.store(rc==0);
        if(rc) noise_tick(mod,false,true);
#endif
        if(rc) {
            printf("FIELD listen error=%d\n",rc);
            vTaskDelay(pdMS_TO_TICKS(1000));
            continue;
        }
        while(!hal.digitalRead(rak::kLoraDio1)) {
#ifdef C42_COACH
            noise_tick(mod,false);
#endif
            vTaskDelay(pdMS_TO_TICKS(2));
        }
#ifdef C42_COACH
        noise_tick(mod,true);
#endif
        uint8_t bytes[FIELD_LEN]={};
        rc=rf.readData(bytes,FIELD_LEN);
        if(rc) printf("FIELD RX rejected rc=%d\n",rc);
        else field_received(bytes,rf.getRSSI(),rf.getSNR());
    }
}
void run(void *arg)
{
    int rc=setup();
    if(rc) {
        printf("FIELD disabled, init error=%d\n",rc);
        vTaskDelete(nullptr);
        return;
    }
    if(arg) send_loop();
    else listen_loop();
}
}
#ifdef C42_RACE
extern "C" void field_pa_diagnostics(void)
{
    const unsigned v=pa_status.load(std::memory_order_relaxed);
    printf("FIELD PA set=%u duty=%u hp=%u param=%u ocp=0x%02X\n",
           v>>24,(v>>20)&15,(v>>16)&15,(v>>8)&255,v&255);
}
#endif
bool field_worker_start(bool sender)
{
    if(sender) return xTaskCreatePinnedToCore(run,"field_radio",8192,&rf,6,nullptr,0)==pdPASS;
    return xTaskCreate(run,"field_radio",8192,nullptr,4,nullptr)==pdPASS;
}
