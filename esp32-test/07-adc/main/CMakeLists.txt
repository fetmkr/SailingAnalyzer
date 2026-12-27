idf_component_register(SRCS "adc.c" INCLUDE_DIRS "../../common"
                       PRIV_REQUIRES esp_adc esp_driver_gpio esp_driver_i2c esp_driver_usb_serial_jtag)
