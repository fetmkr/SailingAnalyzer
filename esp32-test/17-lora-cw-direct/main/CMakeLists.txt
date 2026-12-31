idf_component_register(SRCS "main.cpp" "radio.cpp" INCLUDE_DIRS "." "../../common"
   PRIV_REQUIRES esp_driver_gpio esp_driver_spi esp_driver_usb_serial_jtag esp_timer)
