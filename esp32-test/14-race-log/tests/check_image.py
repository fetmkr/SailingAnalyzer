"""Inspect the linked race SD image, not merely the list of candidate sources."""
import json
import re
from pathlib import Path

root = Path(__file__).resolve().parents[2]
build = root/'14-race-log/build'
settings = json.loads((build/'config/sdkconfig.json').read_text())
assert settings['IDF_TARGET']=='esp32s3' and settings['ESP_CONSOLE_USB_SERIAL_JTAG']
assert settings['BT_NIMBLE_ENABLED'] and settings['ESP_WIFI_ENABLED']
assert (build/'c42_race_log.bin').stat().st_size>0
assert (build/'partition_table/partition-table.bin').read_bytes()==(
    root/'10-wireless/build/partition_table/partition-table.bin').read_bytes()
content=(build/'c42_race_log.map').read_text().split('Linker script and memory map')[-1]
linked=set(re.findall(r'^[ \t]+0x[0-9a-f]+[ \t]+(\w+)[ \t]*$',content,re.M))
for symbol in ('esp_wifi_start','nimble_port_init','wifi_dashboard_start','adc_oneshot_read',
               'record_sample','sdmmc_write_sectors','button_presses','compass_complete',
               'esp_vfs_fat_sdspi_mount'):
    assert symbol in linked, symbol
for symbol in ('twai_node_transmit','twai_new_node_onchip','coach_can','water_ingest','sd_read'):
    assert symbol not in linked, symbol
assert not any('sx126' in s.lower() for s in linked)
print('PASS race log, native USB, calibration, ADC, BLE, Wi-Fi, buttons and SD, no CAN or LoRa')
