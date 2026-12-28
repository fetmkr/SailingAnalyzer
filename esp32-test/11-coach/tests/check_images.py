"""Run after building 09/10/11/12. Confirm the actual application link maps and ESP-IDF settings."""
import json
from pathlib import Path

root = Path(__file__).resolve().parents[2]
for folder, name, radio, coach in (
    ('09-display', 'c42_display', False, False),
    ('10-wireless', 'c42_wireless', True, False),
    ('11-coach', 'c42_coach', False, True),
    ('12-coach-ble', 'c42_coach_ble', True, True),
):
    build = root / folder / 'build'
    config = json.loads((build/'config/sdkconfig.json').read_text())
    sources = {Path(r['file']).name for r in json.loads((build/'compile_commands.json').read_text())}
    linked = (build/(name+'.map')).read_text().split('Discarded input sections')[0]
    assert (build/(name+'.bin')).stat().st_size > 0
    assert config['IDF_TARGET']=='esp32s3' and config['ESP_CONSOLE_USB_SERIAL_JTAG']
    assert bool(config.get('BT_ENABLED')) == radio
    assert bool(config.get('BT_NIMBLE_ENABLED')) == radio
    # IDF 6.1 includes Wi-Fi component metadata transitively for NimBLE.
    # Check the actual executable map for Wi-Fi calls and the dashboard.
    if not radio or not coach:
        assert bool(config.get('ESP_WIFI_ENABLED')) == radio
    symbols = (build/(name+'.map')).read_text().split('Linker script and memory map')[-1]
    assert ('nimble_port_init' in symbols) == radio
    assert ('esp_wifi_start' in symbols) == (radio and not coach)
    if coach and radio:
        assert 'water_ingest' in symbols and 'water_encode' in symbols
        for forbidden in ('sdspi_host_init', 'sdmmc_card_init', 'sdmmc_read_sectors', 'sdmmc_write_sectors', 'esp_vfs_fat_sdspi_mount'):
            assert forbidden not in symbols, (folder,forbidden)
        assert 'wifi_dashboard_start' not in symbols and 'esp_wifi_init' not in symbols
    # Race-only legacy builds predate plan.c and call their ADC object adc.c.
    legacy = not coach and not (root/folder/'main/plan.c').exists()
    assert ('plan.c.obj' in linked)==(not legacy), folder
    for src in ('bno.c','gnss.c','oled.c','bmp.c','buzzer.c','boot.c','screen.c'):
        assert src+'.obj' in linked, (folder,src)
    for src, enabled in [('adc.c' if legacy else 'race_adc.c',not coach), ('coach_can.c',coach),
                         ('sd_read.c',folder == '11-coach'),('buttons.c',coach),
                         ('water.c',coach and radio),('wireless.c',radio),('packet.cpp',radio)]:
        assert (src in sources)==enabled and ((src+'.obj') in linked)==enabled, (folder,src)
    if coach:
        for forbidden in ('adc_oneshot_read','twai_node_transmit(', 'sdmmc_write_sectors(',
                          'esp_wifi_start','sx1262','RadioLib'):
            assert forbidden not in linked, forbidden
    print('PASS',name,'module selection, USB console and radio configuration')
