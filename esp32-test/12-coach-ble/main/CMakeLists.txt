include("../../common/bringup.cmake")
idf_component_register(
    SRCS ${bringup_sources} plan.c gateway.c water.c
         "../../common/modules/coach_can.c" "../../common/modules/buttons.c"
         "../../common/modules/sd_read.c" "../../common/ble/wireless.c" "../../common/ble/packet.cpp"
    INCLUDE_DIRS "." ${bringup_includes} "../../common/ble" "../../common/modules"
    PRIV_INCLUDE_DIRS "../../../dinghy/firmware-rak/include"
    PRIV_REQUIRES ${bringup_requires} esp_driver_twai esp_driver_sdspi esp_driver_spi sdmmc nvs_flash bt)
