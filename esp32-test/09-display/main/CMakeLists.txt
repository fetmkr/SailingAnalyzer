idf_component_register(SRCS "boot.c" "buzzer.c" "gnss.c" "bno.c" "adc.c" "bmp.c" "oled.c" "screen.c" "guide.c" "guide_screen.c" INCLUDE_DIRS "../../common"
    PRIV_REQUIRES esp_adc esp_driver_gpio esp_driver_i2c esp_driver_uart esp_driver_ledc esp_driver_usb_serial_jtag)
