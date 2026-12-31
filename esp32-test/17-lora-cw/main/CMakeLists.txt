idf_component_register(
    SRCS "main.cpp" "radio.cpp"
    INCLUDE_DIRS "." "../../common"
    PRIV_INCLUDE_DIRS "../../../dinghy/firmware-rak/include"
    PRIV_REQUIRES esp_driver_gpio esp_driver_spi esp_driver_usb_serial_jtag esp_timer)
option(CW_BUTTONS "Enable fitted C42 buttons 1 and 2" OFF)
if(CW_BUTTONS)
    target_compile_definitions(${COMPONENT_LIB} PRIVATE CW_BUTTONS=1)
endif()
