"""Synchronize approved C9 facts and prepare narrow Artifact workbook edits."""
from pathlib import Path
import json,re,hashlib,csv
from copy import deepcopy
from openpyxl import load_workbook
ROOT=Path(__file__).resolve().parents[3];K=ROOT/'kicad';O=K/'support/reports/review-c9'
REMOVED={'U6','Q3','Q4','R23','R24','R25','R26','C22','R50','R51','R52','R53'}
note='**2026-12-09 C9 회로 리뷰 반영:** 버튼 J3/J4–U4–필터–U15를 직접 배선으로 정리했다. D1–D4는 **HIGH=ON / LOW=OFF**, R44–R47 각1kΩ 한 개만 사용하고 R50–R53 풀업을 삭제했다. 전원 투입 후 출력 latch를0으로 쓴 다음 LED 포트를 출력으로 전환해야 한다. **KC 인증·보호회로 내장18650 1S1P**를 사용하므로 U6 BQ29700·Q3/Q4·R23–R26·C22를 회로/PCB/현 PL에서 제거했다. J5.2와 BT1.2는 시스템GND이며 VBAT_PROT는 외장 팩의 보호된 양극이다. Q1/Q2·MCP6002 배터리 측정 회로는 유지했다. 100×50mm·4층·180개 풋프린트·무배선. **NMEA → 절연5V → USB/Qi와 쇼트키 OR → 충전 입력 및 시스템 전원 분기**는 최신 설계 요구이며 상세 부품/회로는 아직 미구현이다. NMEA12V를5V노드에 직접 붙이지 않는다. 기존 코치보트 배터리 미실장 원칙은 유지하며 공통 입력 구조가 이를 지원하도록 한다. Qwiic 복구·안테나·레벨 변환은 이번 변경 대상이 아니다. [검토·구현 범위](kicad/support/docs/review-c9.md).'
for rel in ['AGENTS.md','specs/README.md','kicad/AGENTS.md','kicad/README.md','kicad/support/docs/support-circuits.md','kicad/support/docs/ui-can.md','kicad/support/docs/module-pinmap.md','kicad/support/docs/unified-board.md']:
 p=ROOT/rel;t=p.read_text()
 if 'C9 회로 리뷰 반영' not in t:
  first,rest=t.split('\n',1);link=note.replace('(kicad/support/docs/review-c9.md)','('+('kicad/support/docs/review-c9.md' if rel=='AGENTS.md' else '../kicad/support/docs/review-c9.md' if rel=='specs/README.md' else 'support/docs/review-c9.md' if rel.count('/')==1 else 'review-c9.md')+')');p.write_text(first+'\n\n'+link+'\n\n'+rest.lstrip('\n'))
for rel in ['kicad/support/docs/module-pinmap.md','kicad/support/docs/connectors.md','kicad/support/scripts/export_module_pinmap.py']:
 p=ROOT/rel;t=p.read_text()
 for i in range(1,5):t=t.replace(f'LED{i}_N',f'LED{i}_ON')
 t=t.replace('0=켜짐, 1=꺼짐','1=켜짐, 0=꺼짐').replace('CELL_MINUS','GND')
 if rel.endswith('.py'):
  t=t.replace("('배터리 보호','BQ29700DSER + CSD16301Q2 ×2','1세트','U6 / Q3 / Q4','경기정형만 실장; 코치보트 측정부도 미실장; TP4054 NTC 기능 없음')","('배터리 내장 보호','보호18650 내장 PCM','0','BT1에 포함','보드 보호부 삭제; 별도 구매/실장 없음')")
 else:
  t=re.sub(r'^\| 배터리 보호 \|.*$', '| 배터리 내장 보호 | 보호18650 내장 PCM | 별도0 | BT1에 포함 | 보드의 BQ29700 보호부 삭제 |',t,flags=re.M)
  t=t.replace('셀 음극 GND와 시스템 GND를 혼동하지 않음','보호 팩 음극은 시스템 GND에 연결').replace('보호회로의 시스템GND와 구분','보호 팩 음극과 시스템GND 공통')
 p.write_text(t)

detail='''# C9 회로 리뷰와 변경 범위

2026-12-09 사용자 승인 1–3번을 구현했다. 번호 재정렬, 다른 GPIO 변경, 새 배선이나 전원 IC 교체는 하지 않았다. 이전 회로는 `support/reports/review-c9/before/`에 보존했다.

- 버튼: J3/J4 두 경로를 나란히 배치하고 U4 두 ESD 채널, 각1k 직렬저항/10k 풀업/100nF, U15 P04/P05를 직접 연결했다. 기존 연결은 유지했다.
- LED: U15 P00–P03 → R44–R47 각1k → D1–D4 anode, cathode → GND. R50–R53 삭제. HIGH로 켠다. LED MPN·색상·밝기는 미확정이므로 최종 전류값은 후속 확인한다. 부팅 시 output latch LOW를 먼저 기록한 다음 출력으로 전환한다. 시험기 펌웨어는 변경하지 않았다.
- 배터리: KC 인증·보호회로 내장18650을 사용한다는 사용자 조건을 반영했다. U6/Q3/Q4/R23/R24/R25/R26/C22 삭제. J5.1=VBAT_PROT, J5.2=GND. 보호 팩의 외부 양/음극을 받으며 셀 보호 IC를 우회한 생셀 접점은 사용하지 않는다. 정확한 팩 모델·보호 정격은 미선정이다.
- 배터리 측정 Q1/Q2·MCP6002, TPS63070, TP4054, GNSS LDO·UART/PPS 변환, Qwiic 복구회로는 유지했다. 기존 라이브러리 자산도 보존했다.

## I²C 장애 복구 검토

외부 장치가 SDA/SCL을 LOW로 유지하면 해당 버스의 다른 장치도 통신할 수 없다. 소프트웨어 무한 대기·과도한 재시도·공용 태스크/잠금이 전체 기능 정지로 이어지는 것을 막아야 한다. 기존 `imu.cpp`/`display.cpp`에는 이미50ms 전송 timeout이 있다. 단순 timeout 추가를 신규 대안으로 제시하지 않는다. 외부장치 연속 오류 시 해당 장치 중지, 드라이버 bus reset, 가능하면 bus-clear, reset/power cycle, 제한된 횟수로 복구하고 기록·무선 태스크는 계속 운전하는 정책을 추가 검토한다. 기존 코드 수정은 하지 않았다.

TCA4307는 외부 선이 약40ms 동안 LOW이면 자동으로 버스를 분리하고 최대16클록으로 복구를 시도한다. TPS22919는 외부전원을 끊어 재시작한다. 두 IC를 제거한 단순 GPIO 전원차단은 가능하지만 GPIO 확보·SDA/SCL 역급전 방지와 실패 시 내부 UI 버스 보존을 다시 해결해야 한다. 현재 복구 제어가 같은 내부 I²C의 TCA9535에 있으므로 TCA4307 삭제만으로 단순화하면 복구 명령 자체가 막힐 수 있다. 전체 보드 리셋은 SD 기록 중단을 초래하므로 최후 수단이다.

근거: [Espressif I²C timeout/bus reset](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/i2c.html), [TI TCA4307](https://www.ti.com/product/TCA4307).

## NMEA 절연 급전과 세 입력 OR

최신 요구: NMEA 전원으로 본체 전체를 구동한다. NMEA12V → 보호/필터 → **절연 DC/DC 5V** → 쇼트키, USB5V → 쇼트키, Qi수신5V → 쇼트키를 VEXT_CHG에 합류시킨다. 각 소스별 역류 차단이 필요하다. 합류점에서 TP4054의 **입력**과 기존 시스템 power path로 분기한다. TP4054 BAT 출력만 거쳐 전체 보드를 구동하지 않는다. 배터리 없는 코치보트도 시스템 경로로 동작하도록 한다. 팩을 연결하는 실장 구성에서는 같은 입력으로 충전할 수 있지만 코치보트에 배터리를 새로 추가하는 결정은 아니다.

현재 R-78E5.0-0.5는 NMEA/CAN 버스측 전용 비절연 강압기로 남아 있다. 새 본체용 절연 전원은 별도 선정/구현 대상이다. 절연 DC/DC 출력 GND는 시스템GND, 입력 GND는 N2K_GND이며 합치지 않는다. 쇼트키 OR은 높은 쪽 전압이 공급하며 고정 우선순위·균등전류 분담은 보장하지 않는다. 순방향전압·5V 허용오차에서 TP4054 만충 headroom, 본체 피크전류+충전전류, 발열을 확인한다. 설계 방향 기록이며 이번 CAD에는 추가하지 않았다.

## UART와 I²C 겸용 레벨 변환

[TI TXS0102](https://www.ti.com/lit/ds/symlink/txs0102.pdf)는 자동방향2채널, open-drain(I²C)와 push-pull(UART)를 모두 지원한다. A측1.65–3.6V/B측2.3–5.5V라서1.8↔3.3V에 맞는다. UART TX/RX 또는 I²C SDA/SCL 두 신호에 사용 가능하나 프로토콜을 변환하지 않는다. PPS는 추가 채널이 필요하고 SE868SY-D의 I²C 호스트 사용 가능 핀/펌웨어 조건을 별도로 확인해야 한다. 짧은 보드 배선과 부하/풀업 조건이 중요하다. 현재 AXC1T45×3은 유지하고 TXS0102는 후보로만 기록한다.

## 산출물과 검증

회로도·PCB·현 PL/핀맵·A4 PDF·로컬 연결도를 동기화한다. FigJam 웹 원본은 이번에 편집하지 않았다. 보드의 기존 배치·100×50mm 외곽·4층·배선 없음은 유지했다. 전기 검사/PCB 검증 결과는 `../reports/review-c9/verification.json`을 따른다. 제조·실물 동작 검증 완료를 의미하지 않는다.
'''
(K/'support/docs/review-c9.md').write_text(detail)

def load(p):return json.loads(p.read_text())
def save(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
p=K/'support/reports/parts-list/pl-data.json';d=load(O/'before/kicad/support/reports/parts-list/pl-data.json')
d['components']=[r for r in d['components'] if r['ref'] not in REMOVED]
for r in d['components']:
 if r['ref'] in [f'R{i}' for i in range(44,48)]:r['value']='1k';r['notes']='LED HIGH 구동 직렬저항. LED MPN/밝기 확인 후 전류 확정.'
 if r['ref']=='BT1':r.update(value='18650 1S1P PROTECTED',notes='KC 인증·보호회로 내장18650. J5.1=PACK+, J5.2=GND. 모델·용량·보호 정격 확인 필요.',size=[None,None,None],basis='보호회로/포장 포함 실제 길이는 최종 팩 도면 확인')
 if r['ref']=='J5':r['notes']='보호18650 팩 입력. 1=VBAT_PROT, 2=GND. 상대 PHR-2.'
newgroups=[]
for r in d['boards']['main']:
 members=r.get('members',[r['ref']]);keep=[x for x in members if x not in REMOVED]
 if not keep:continue
 r['members']=keep;r['refs']=', '.join(keep);r['ref']=keep[0];r['total']=len(keep)
 gr=[]
 for g in r.get('member_groups',[]):
  mm=[x for x in g['members'] if x not in REMOVED]
  if mm:g['members']=mm;g['refs']=', '.join(mm);gr.append(g)
 r['member_groups']=gr
 for key in ['base','optional','nobuy']:
  r[key]=sum(len(g['members']) for g in gr if ('nobuy' if g.get('exclude') else 'optional' if g.get('dnp') else 'base')==key)
 if r['ref'] in [f'R{i}' for i in range(44,48)]:r['value']='1k';r['notes']='HIGH=ON. LED마다 직렬1k 한 개. 최종 LED 전류/밝기는 확인 필요.'
 if r['ref']=='BT1':r.update(value='18650 1S1P PROTECTED',notes='KC 인증·보호회로 내장. J5.1=PACK+, J5.2=GND. 최종 모델/팩 외형 확인.',size=[None,None,None],basis='보호회로/포장 포함 실제 치수는 팩 선정 후 확인')
 if r['ref']=='J5':r['notes']='보호 팩 입력. 1=VBAT_PROT, 2=GND. 상대 PHR-2.'
 newgroups.append(r)
d['boards']['main']=newgroups;d['review_c9']={'date':'2026-12-09','removed':sorted(REMOVED),'schematic_components':len(d['components']),'pcb_footprints':180,'groups':len(newgroups)};save(p,d)
for name in ['module-pinmap.json','connector-pinmap.json']:
 p=K/'support/reports'/name;d=load(O/'before/kicad/support/reports'/name)
 def change(v):
  if isinstance(v,str):
   for i in range(1,5):v=v.replace(f'LED{i}_N',f'LED{i}_ON')
   return v.replace('CELL_MINUS','GND').replace('0=켜짐, 1=꺼짐','1=켜짐, 0=꺼짐')
  if isinstance(v,list):return [change(x) for x in v]
  if isinstance(v,dict):return {k:change(x) for k,x in v.items() if k not in REMOVED}
  return v
 d=change(d);d['date']='2026-12-09';d['review_c9']={'removed':sorted(REMOVED),'led':'HIGH=ON; latch0 before output configuration','battery':'protected pack, J5.2=GND'}
 if name.startswith('module'):
  for r in d['module_rows']:
   if r[0]=='배터리 보호':r[:]=['배터리 내장 보호','보호18650 내장 PCM','0','BT1에 포함','보드 보호부 삭제; 별도 실장 없음']
  d['netlist_sha256']=hashlib.sha256((K/'support/reports/main-netlist.xml').read_bytes()).hexdigest()
 save(p,d)
for name in ['module-connections.mmd','minimal-connections.mmd']:
 p=K/'support/docs/diagrams'/name;t=p.read_text().replace('18650 · 셀 보호 · TP4054','보호18650 · TP4054').replace('TP4054 · 셀 보호','TP4054 충전').replace('PCB 밖 하부 · 18650 1S1P','PCB 밖 하부 · 보호18650 1S1P');p.write_text(t)
p=K/'support/docs/diagrams/module-diagram.json';d=load(p);d['date']='2026-12-09';d['review_c9']={'led':'HIGH=ON, one resistor each','battery':'protected 18650; board BQ29700 block removed','pcb_footprints':180,'power_plan':'NMEA isolated5V / USB5V / Qi5V diode OR; CAD pending'};d['figjam_status']='C9 local diagrams updated; FigJam web source not edited in this review.';save(p,d)

# Typed workbook input -> Artifact cell changes; native links and unrelated styles preserved later.
rel=Path('outputs/01a24af4-7313-7d73-ad4b-991217d8d4cc')
names=['경기정_통합보드_PL.xlsx','경기정_부품목록_ESP32_전체핀맵.xlsx']
for i,name in enumerate(names):
 w=load_workbook(O/'before'/rel/name);edits={};rowsources={};clearlinks=[];tableends=[]
 def put(sh,cell,v):edits[sh,cell]=v
 def change(sh,row,**kv):
  for col,v in kv.items():put(sh,f'{col}{row}',v)
 if i==0:
  sh='통합 PL';s=w[sh];dest=11
  for src in range(11,95):
   vals=[s.cell(src,c).value for c in range(2,10)];text=vals[0] or '';refs=set(re.findall(r'\b[A-Z]+\d+\b',text.split('\n',1)[-1]))
   if refs and refs<=REMOVED:continue
   keep=refs-REMOVED
   if refs&REMOVED:
    oldrefs=text.split('\n',1)[-1];tokens=[x.strip() for x in oldrefs.split(',') if x.strip() not in REMOVED];vals[0]=text.split('\n',1)[0]+'\n'+', '.join(tokens);vals[3]=len(tokens)
    if src==53:vals[4]='공통'
   if src==44:vals[7]='보호 팩 입력. 1=PACK+, 2=GND. 상대 PHR-2.'
   if src==51:vals[0]='보호18650 1S1P\nBT1';vals[1]='KC 인증·보호회로 내장\n셀 모델 미선정';vals[2]='18650 보호 팩\n실제 길이/외형은 모델별 확인';vals[7]='기판 밖 하부. J5: 보호 팩+ / GND. 모델·용량·보호 정격 확인 필요.'
   if src==67:vals[0]='1k (LED 직렬)\nR44, R45, R46, R47';vals[7]='HIGH=ON. LED마다 저항1개. 최종 LED 선정 후 밝기/전류 확인.'
   for col,v in zip('BCDEFGHI',vals):put(sh,f'{col}{dest}',v)
   rowsources[sh,str(dest)]=src;dest+=1
  for r in range(dest,95):
   for col in 'BCDEFGHI':put(sh,f'{col}{r}',None)
  tableends.append([sh,'unifiedParts',f'B10:I{dest-1}'])
  put('구매 검토','B5',f'2026-12-09 / 통합 PL {dest-11}행 / 회로195개 참조번호 / PCB180개 풋프린트')
  change('구매 검토',28,D='절연5V·USB/Qi 다이오드 OR 미구현',F='본체 전원과 충전 입력으로 분기',G='절연 전원 정격·다이오드·충전 여유전압 확인')
  put('구매 검토','B38','버튼 직접 연결, LED HIGH 구동, 중복 셀 보호부 삭제. GPIO 배정 유지.')
  # Remove the obsolete protection-FET comparison from the existing compact table.
  sh='품번 비교';dest=8
  for src in range(8,20):
   if src==13:continue
   for c in range(2,12):put(sh,f'{chr(64+c)}{dest}',w[sh].cell(src,c).value)
   rowsources[sh,str(dest)]=src;dest+=1
  for col in 'BCDEFGHIJK':put(sh,f'{col}19',None)
  tableends.append([sh,'PackageCompare','B7:K18'])
  put('외장과 하네스','G10','보호 팩 양극/음극 확인. J5.1=PACK+, J5.2=GND. 단자·전선·팩 모델 미선정.')
  change('외장과 하네스',22,C='보호18650 팩',D='KC 인증·보호회로 내장 / 모델 미선정',F='보호회로 포함 실제 치수 확인')
  previews=[['통합 PL','B14:I18'],['통합 PL','B48:I56']]
 else:
  change('부품 목록',21,C='KC 인증·보호18650 1S1P',G='기판 밖 보호 팩. J5.1=PACK+, J5.2=GND. 모델·용량·보호 정격 확인.')
  change('부품 목록',23,B='배터리 내장 보호',C='18650 팩 내장 PCM',D=0,E='BT1에 포함',F='별도 실장 없음',G='보드의 U6/Q3/Q4/R23–R26/C22 삭제. 별도 구매 없음.')
  change('부품 목록',44,C='보호18650 / TP4054 / Qi / 배터리 측정',G='공통5V 입력은 충전기 입력과 본체 전원으로 분기. NMEA 절연5V OR 추가 설계.')
  for r in range(12,16):change('TCA9535 핀맵',r,D=f'LED{r-11}_ON',G='1=켜짐, 0=꺼짐. 직렬저항1개')
  put('TCA9535 핀맵','C37','LED HIGH=ON. P00–P03 출력 latch를0으로 기록한 뒤 출력으로 설정. R50–R53 풀업 삭제.')
  for s in w:
   for row in s:
    for c in row:
     if isinstance(c.value,str) and 'CELL_MINUS' in c.value:put(s.title,c.coordinate,c.value.replace('CELL_MINUS','GND').replace('보호회로의 시스템GND와 구분','보호 팩 음극은 시스템GND'))
  previews=[['TCA9535 핀맵','B10:G16'],['부품 목록','B21:G24']]
 save(O/f'edits-{i}.json',{'edits':[[s,c,v] for (s,c),v in edits.items()], 'row_sources':[[s,int(r),v] for (s,r),v in rowsources.items()], 'tableends':tableends,'clearLinks':clearlinks,'previews':previews,'heights':[],'name':name})
print('C9 records, pinmaps, PL data and workbook plans prepared.')
