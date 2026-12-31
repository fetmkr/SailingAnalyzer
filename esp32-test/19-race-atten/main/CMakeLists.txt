idf_component_register(SRCS "main.cpp" "radio.cpp" "current.c" "../../atten-ble/link.c" INCLUDE_DIRS "." "../../atten-ble" "../../common"
   PRIV_REQUIRES bt nvs_flash esp_adc esp_driver_i2c esp_driver_gpio esp_driver_spi esp_driver_usb_serial_jtag esp_timer)
target_compile_definitions(${COMPONENT_LIB} PRIVATE ATT_RACE=1)
