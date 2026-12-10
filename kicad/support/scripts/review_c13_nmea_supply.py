"""Apply the user's battery-free wired configuration to the C13 schematic.

NMEA isolated 5V -> D13 -> SYS_RAW, upstream of TPS63070.
USB/Qi still feed VEXT_CHG -> D10 -> SYS_RAW. No NMEA battery charging.
One-time migration; do not rerun after manual edits.
"""
from pathlib import Path
import sys
if (Path(__file__).resolve().parents[2]/"support/reports/review-c13/verification.json").exists():
    raise SystemExit("C13 migration already applied; do not overwrite subsequent manual edits.")
from copy import deepcopy
import uuid
from support_sexpr import *
K=Path(__file__).resolve().parents[2]
def save(p,t):p.write_text('(\n'+'\n'.join(dump(x) for x in t)+'\n)\n')
def points(x):return [tuple(map(float,p[1:])) for p in child(x,'pts')[1:]]
p=K/'sheets/main_battery.kicad_sch';t=parse(p.read_text())
# Separate D13 cathode from the vertical USB/Qi charger-input rail.
target=[(80.01,101.6),(101.6,101.6)]
w=next(x for x in children(t,'wire') if points(x)==target)
child(w,'pts')[2][1:]=[Atom('88.9'),Atom('101.6')]
t=[x for x in t if not(isinstance(x,list) and x[0]=='junction' and tuple(map(float,child(x,'at')[1:3]))==(101.6,101.6))]
label=deepcopy(next(x for x in children(t,'global_label') if x[1]=='SYS_RAW'))
child(label,'at')[1:3]=[Atom('88.9'),Atom('101.6')];child(label,'uuid')[1]=str(uuid.uuid4());t.append(label)
for x in children(t,'text'):
 if x[1].startswith('1  INPUTS'):x[1]='1  USB / QI INPUTS + ISOLATED NMEA SUPPLY'
 if x[1].startswith('USB and Qi:'):x[1]='USB and Qi: regulated 5V -> D8/D9 -> VEXT_CHG.\nNMEA isolated 5V -> D13 -> SYS_RAW (TPS63070 input).\nNMEA does not feed TP4054. D10/D13 prevent source backfeed.\nCoachboat: NO BATTERY; omit Q6 and the charging branch.'
 if x[1].startswith('TP4054 is NOT'):x[1]='Battery build: USB/Qi -> TP4054 charging; D10/Q6 load sharing. NMEA parts omitted.\nWired build: U20 -> D13 -> SYS_RAW -> TPS63070 -> 3.3V. No battery or TP4054/Q6.\nKeep D8 and D10 for USB service power; do not fit a battery to this wired variant.\nR27=2.7k: approximately 298mA nominal. USB current budget includes system + charging.\nOPEN: charge headroom, source current, assembled thermal and surge tests.'
for s in children(t,'symbol'):
 ref=getprop(s,'Reference')
 if ref in {'U7','Q6','R27','R28','R29','D12','C24','J5','BT1'}:
  setprop(s,'Assembly_Variant','Battery build only; omit in NMEA wired build')
 if ref=='D13':setprop(s,'Design_Note','NMEA wired build only. Cathode to SYS_RAW before TPS63070, not VEXT_CHG. Battery/TP4054/Q6 omitted.')
child(child(t,'title_block'),'rev')[1]='C13';save(p,t)
p=K/'sheets/main_can.kicad_sch';t=parse(p.read_text())
for x in children(t,'text'):
 if x[1].startswith('U20:'):x[1]='U20: ISOLATED WHOLE-BOARD SUPPLY\n5V -> D13 -> SYS_RAW -> TPS63070 (no battery).'
 if 'Shared 5V diode path:1A' in x[1]:x[1]=x[1].replace('Shared 5V diode path:1A','D13 system path:1A')
save(p,t)
print('NMEA isolated supply connected directly through D13 to TPS63070 input; battery-free variant recorded.')
