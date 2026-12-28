# Include from a test's main/CMakeLists.txt. The target lists just its own
# modules. Linking a test plan never pulls in another project's app_main.
set(common_dir "${CMAKE_CURRENT_LIST_DIR}")
set(bringup_sources boot.c buzzer.c gnss.c bno.c bmp.c oled.c screen.c guide.c guide_screen.c)
list(TRANSFORM bringup_sources PREPEND "${common_dir}/bringup/")
set(bringup_includes "${common_dir}" "${common_dir}/bringup")
set(bringup_requires esp_driver_gpio esp_driver_i2c esp_driver_uart esp_driver_ledc
                     esp_driver_usb_serial_jtag)
