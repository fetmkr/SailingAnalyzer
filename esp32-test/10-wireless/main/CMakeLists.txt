set(panel "../../09-display/main")
set(panel_sources boot.c buzzer.c gnss.c bno.c adc.c bmp.c oled.c screen.c guide.c guide_screen.c)
list(TRANSFORM panel_sources PREPEND "${panel}/")
idf_component_register(SRCS ${panel_sources} wireless.c packet.cpp wifi.c
    EMBED_TXTFILES "live.html"
    INCLUDE_DIRS "." "${panel}" "../../common"
    PRIV_INCLUDE_DIRS "../../../dinghy/firmware-rak/include"
    PRIV_REQUIRES esp_adc esp_driver_gpio esp_driver_i2c esp_driver_uart esp_driver_ledc
                  esp_driver_usb_serial_jtag esp_wifi nvs_flash bt esp_netif esp_event esp_http_server)
target_compile_definitions(${COMPONENT_LIB} PRIVATE C42_WIRELESS_TEST=1)
