include("../../common/bringup.cmake")
idf_component_register(SRCS ${bringup_sources} plan.c "../../common/modules/coach_can.c"
                            "../../common/modules/buttons.c" "../../common/modules/sd_read.c"
    INCLUDE_DIRS ${bringup_includes}
    PRIV_REQUIRES ${bringup_requires} esp_driver_twai esp_driver_sdspi esp_driver_spi sdmmc)
