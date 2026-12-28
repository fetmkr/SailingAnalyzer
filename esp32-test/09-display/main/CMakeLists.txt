include("../../common/bringup.cmake")
idf_component_register(SRCS ${bringup_sources} plan.c "../../common/modules/race_adc.c"
    INCLUDE_DIRS ${bringup_includes}
    PRIV_REQUIRES ${bringup_requires} esp_adc)
