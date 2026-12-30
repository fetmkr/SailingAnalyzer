include("../../common/bringup.cmake")
set(dashboard "../../10-wireless/main")
idf_component_register(
    SRCS ${bringup_sources} plan.c ../../common/lora/radio.cpp ../../common/lora/link.c ../../common/lora/field_power.c ${dashboard}/wifi.c
         race_download.c race_rec.c race_store.c race_file.cpp
         "../../common/modules/race_adc.c" "../../common/modules/buttons.c"
         "../../common/ble/wireless.c" "../../common/ble/packet.cpp"
    EMBED_TXTFILES "${dashboard}/live.html"
    INCLUDE_DIRS "." "../../common/lora" ${bringup_includes} "../../common/ble" "../../common/modules" "../../common/recording"
    PRIV_INCLUDE_DIRS "../../../dinghy/firmware-rak/include"
    PRIV_REQUIRES ${bringup_requires} esp_adc esp_driver_sdspi esp_driver_spi sdmmc fatfs
                  esp_timer esp_hw_support esp_psram nvs_flash bt esp_wifi esp_netif esp_event esp_http_server)
target_compile_definitions(${COMPONENT_LIB} PRIVATE C42_FIELD=1 C42_RACE=1)
