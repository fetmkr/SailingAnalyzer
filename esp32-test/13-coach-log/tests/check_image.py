"""Verify selected objects and actual linked addresses, excluding discarded sections."""
import json
import re
from pathlib import Path

root = Path(__file__).resolve().parents[2]
build = root / '13-coach-log/build'
config = json.loads((build/'config/sdkconfig.json').read_text())
assert config['IDF_TARGET'] == 'esp32s3' and config['ESP_CONSOLE_USB_SERIAL_JTAG']
assert config['BT_NIMBLE_ENABLED'] and config['FREERTOS_HZ'] == 1000
assert (build/'c42_coach_log.bin').stat().st_size > 0
def symbols(folder, target):
    content = (folder/(target+'.map')).read_text().split('Linker script and memory map')[-1]
    return set(re.findall(r'^[ \t]+0x[0-9a-f]+[ \t]+(\w+)[ \t]*$', content, re.M))
current = symbols(build, 'c42_coach_log')
for name in ('nimble_port_init','water_ingest','water_encode','log_create','record_sample',
             'sdmmc_write_sectors','esp_vfs_fat_sdspi_mount','compass_complete'):
    assert name in current, name
for name in ('adc_oneshot_read','twai_node_transmit','esp_wifi_start','esp_wifi_init',
             'wifi_dashboard_start','sd_read'):
    assert name not in current, name
for test, app in [('11-coach','c42_coach'), ('12-coach-ble','c42_coach_ble')]:
    other = root/test/'build'
    if (other/(app+'.map')).exists():
        assert 'sdmmc_write_sectors' not in symbols(other, app)
        assert (other/'partition_table/partition-table.bin').read_bytes()==(build/'partition_table/partition-table.bin').read_bytes()
print('PASS coach log, BLE, native USB, calibration, water and SD selection')
