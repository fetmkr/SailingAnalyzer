include("../../common/bringup.cmake")
set(gateway "../../12-coach-ble/main")
idf_component_register(
    SRCS ${bringup_sources} plan.c "../../common/recording/recorder.c" "../../common/recording/log_file.c" ${gateway}/gateway.c ${gateway}/water.c
         "../../common/modules/coach_can.c" "../../common/modules/buttons.c"
         "../../common/ble/wireless.c" "../../common/ble/packet.cpp"
    INCLUDE_DIRS "." "../../common/recording" ${gateway} ${bringup_includes} "../../common/ble" "../../common/modules"
    PRIV_INCLUDE_DIRS "../../../dinghy/firmware-rak/include"
    PRIV_REQUIRES ${bringup_requires} esp_driver_twai esp_driver_sdspi esp_driver_spi sdmmc fatfs nvs_flash bt)
