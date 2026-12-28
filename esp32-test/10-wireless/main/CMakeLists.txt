include("../../common/bringup.cmake")
idf_component_register(SRCS ${bringup_sources} plan.c "../../common/modules/race_adc.c"
                            "../../common/ble/wireless.c" "../../common/ble/packet.cpp" wifi.c
    EMBED_TXTFILES "live.html"
    INCLUDE_DIRS "." "../../common/ble" ${bringup_includes}
    PRIV_INCLUDE_DIRS "../../../dinghy/firmware-rak/include"
    PRIV_REQUIRES ${bringup_requires} esp_adc esp_wifi nvs_flash bt esp_netif esp_event esp_http_server)
