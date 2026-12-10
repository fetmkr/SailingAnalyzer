#!/usr/bin/env python3
"""One-time, backed-up pin swap requested by the user on 2026-12-07."""
if __name__ == '__main__':
    raise SystemExit('Historical one-time generator: current edited project is in sheets/ and tests/. Do not regenerate. See kicad/README.md.')

from pathlib import Path
import json,shutil,hashlib
from support_sexpr import *
R=Path(__file__).resolve().parents[2];P=R.parent
B=R/'support/reports/gnss-compatible-before'
if B.exists():raise SystemExit('Already migrated; do not replay over edited files.')
B.mkdir()
for name in ['support_rak3112.kicad_sch','support_bno086.kicad_sch','reports/support-netlist.xml','reports/bno-i2c-sd-verification.json','reports/ui-can-verification.json','reports/support-verification.json','reports/module-pinmap.json','preview/support-circuits.pdf']:
 dest=B/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(R/name,dest)
t=parse((R/'support_rak3112.kicad_sch').read_text())
mapping={'BNO_SDA':'HOST_TX_3V3','BNO_SCL':'HOST_RX_3V3','HOST_TX_3V3':'BNO_SDA','HOST_RX_3V3':'BNO_SCL'}
for z in children(t,'global_label')+children(t,'label'):
 if z[1] in mapping:z[1]=mapping[z[1]]
for s in children(t,'symbol'):
 if getprop(s,'Reference')=='J101':setprop(s,'Design_Note','1=3V3,2=GND,3=GNSS_UART1_TX43,4=GNSS_UART1_RX44,5=BOOT0,6=RESET. USB19/20 console. Shared GNSS service pads, not a separate debug UART.')
for z in children(t,'text'):
 if str(z[1]).startswith('RAK3112 RF'):z[1]='RAK3112 RF / 16MB Flash / 8MB PSRAM\nGNSS UART1 TX43/RX44 retained; BNO I2C SDA17/SCL18, INT14.\nSD SPI2 MISO10/MOSI11/CS12/SCK13; UI40/41; CAN38/42; button wake2. GPIO9 spare; USB19/20 console.'
child(child(t,'title_block'),'rev')[1]='A4-reference'
(R/'support_rak3112.kicad_sch').write_text(dump(t)+'\n')
p=R/'support_bno086.kicad_sch';t=parse(p.read_text())
for z in children(t,'text'):z[1]=str(z[1]).replace('SDA43 / SCL44','SDA17 / SCL18')
child(child(t,'title_block'),'rev')[1]='A4-reference';p.write_text(dump(t)+'\n')
manifest={'date':'2026-12-07','reason':'User: 이왕이면 비슷하게 가라고. Retain working prototype GPS UART1 TX43/RX44; move BNO dedicated I2C to SDA17/SCL18.','before_sha256':{f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in B.glob('*.kicad_sch')},'after_sha256':{f.name:hashlib.sha256((R/f.name).read_bytes()).hexdigest() for f in B.glob('*.kicad_sch')},'unchanged':'GPS 1.8V level shifters, PPS21, SD SPI2, LoRa SPI3, UI, CAN, chip/footprint selection and prototype firmware'}
(R/'support/reports/gnss-compatible-migration.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
print('Restored GPS TX43/RX44; BNO SDA17/SCL18. Previous circuit backed up.')
