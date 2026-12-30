include("../../common/bringup.cmake")
idf_component_register(
    SRCS ${bringup_sources} plan.c ../../common/lora/radio.cpp ../../common/lora/link.c ../../common/lora/field_power.c ../../12-coach-ble/main/gateway.c ../../12-coach-ble/main/water.c
         "../../common/modules/coach_can.c" "../../common/modules/buttons.c"
         "../../common/ble/wireless.c" "../../common/ble/packet.cpp"
    INCLUDE_DIRS "." "../../common/lora" "../../12-coach-ble/main" ${bringup_includes} "../../common/ble" "../../common/modules"
    PRIV_INCLUDE_DIRS "../../../dinghy/firmware-rak/include"
    PRIV_REQUIRES ${bringup_requires} esp_driver_twai esp_driver_spi esp_timer nvs_flash bt)
target_compile_definitions(${COMPONENT_LIB} PRIVATE C42_FIELD=1 C42_COACH=1)
