idf_component_register(SRCS "buzzer.c" INCLUDE_DIRS "../../common"
                       PRIV_REQUIRES esp_driver_ledc esp_driver_gpio esp_driver_i2c esp_driver_usb_serial_jtag)
