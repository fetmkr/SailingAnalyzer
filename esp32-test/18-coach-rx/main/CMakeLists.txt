idf_component_register(SRCS "main.cpp" "radio.cpp" "loads.c"
    INCLUDE_DIRS "." "../../common" "../../common/lora"
    PRIV_REQUIRES esp_driver_gpio esp_driver_spi esp_driver_usb_serial_jtag esp_timer
                  esp_driver_uart esp_driver_twai bt nvs_flash)
