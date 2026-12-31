#!/usr/bin/env python3
"""Run host checks with no board, radio, serial port or ESP-IDF required."""
import pathlib
import subprocess
import tempfile
import os
root = pathlib.Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as d:
    for f in ["driver/gpio.h","driver/spi_master.h","driver/usb_serial_jtag.h",
              "esp_timer.h","esp_mac.h","esp_rom_sys.h","freertos/FreeRTOS.h","freertos/task.h"]:
        p=pathlib.Path(d)/f
        p.parent.mkdir(exist_ok=True,parents=True)
        p.touch()
    for src in ["test","session"]:
        binary=pathlib.Path(d)/src
        subprocess.run([os.getenv("CXX","c++"),"-std=c++17","-Werror","-Wall","-Wextra","-I"+d,
                        "-Imain","-I../common","-I../common/lora","tests/"+src+".cpp",
                        "-o",str(binary)],check=True,cwd=root)
        subprocess.run([str(binary)],check=True)

import sys
subprocess.run([sys.executable, str(root/"tests"/"collector.py")],check=True)
