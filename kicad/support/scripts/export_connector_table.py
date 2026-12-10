"""Read connector pins and ownership from the two actual project netlists."""
from pathlib import Path
import json,csv,xml.etree.ElementTree as ET
from support_sexpr import parse,children,getprop,child
K=Path(__file__).resolve().parents[2];m=json.loads((K/'support/reports/two-board-migration.json').read_text())
old=json.loads((K/'support/reports/connectors-definition.json').read_text())['connectors']
roles={'J1':'MCU 서비스','J2':'기존 USB 전단(CAD)','J3':'버튼1','J4':'버튼2','J5':'18650 배터리','J6':'솔라 입력','J7':'메인 J15 연결','J8':'NMEA2000','J9':'microSD','J12':'화면 어댑터','J13':'Grove I²C','J14':'외부 GNSS RF 선택','J15':'GNSS 도터 J7 연결'}
rows=[];pins=[];board_by_ref={}
for b in ('main','gnss'):
 t=ET.parse(K/f'support/reports/{b}-netlist.xml');cs={c.get('ref'):c for c in t.findall('components/comp')};ns={(q.get('ref'),q.get('pin')):n.get('name') for n in t.findall('nets/net') for q in n.findall('node')}
 pcb=parse((K/f'sailing_device_{b}.kicad_pcb').read_text());fps={getprop(f,'Reference'):f for f in children(pcb,'footprint')}
 for ref in sorted(set(roles)&set(cs),key=lambda r:int(r[1:])):
  c=cs[ref];f={z.get('name'):z.text or '' for z in c.findall('fields/field')};fp=fps[ref];at=child(fp,'at');board_by_ref[ref]=b
  pos='미배치 (외곽 밖)' if ref in m['boards'][b]['parked_unplaced'] else ('앞' if child(fp,'layer')[1]=='F.Cu' else '뒤')+f' ({float(at[1])-100:g}, {float(at[2])-100:g})'
  mapping=[]
  for key,full in sorted(ns.items(),key=lambda x:(x[0][0],int(x[0][1]) if x[0][1].isdigit() else 999)):
   if key[0]!=ref:continue
   pin=key[1];net='NC' if full.startswith('unconnected-') else full.rsplit('/',1)[-1];mapping.append(pin+'='+net);pins.append([ref,pin,net,full,b])
  mate=f.get('Mating_Part') or old.get(ref,{}).get('Mating_Part') or {'J12':'GHR-12V-S','J13':'Grove4핀','J14':'U.FL 케이블','J15':'GHR-06V-S'}.get(ref,'')
  # Current solar GH2 supersedes the archived NTC GH3; resolve from actual selected header.
  if ref=='J6' and f.get('MPN','').startswith('SM02B-GHS-TB'):mate='GHR-02V-S'
  if ref=='J5' and f.get('MPN','').startswith('S2B-PH-SM4-TB'):mate='PHR-2'
  variant='경기정' if ref in ('J5','J6') else '코치보트' if ref=='J8' else '선택' if ref in ('J12','J14') else '공통'
  rows.append([ref,roles[ref],f.get('MPN',''),mate,pos,'후속 배치','; '.join(mapping),variant,b])
rows.sort(key=lambda r:int(r[0][1:]));report={'date':'2026-12-08','summary_rows':rows,'pin_rows':pins,'board_by_ref':board_by_ref,'coordinates':'Each board top-view origin (100,100) in CAD = (0,0) here. Transferred positions, not final layout.'}
(K/'support/reports/connector-pinmap.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
with (K/'support/reports/connector-pinmap.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['Reference','Pin','Signal','Full KiCad net','Board']);w.writerows(pins)
text='''# 커넥터와 보드 간 연결 · 2026-12-08

메인과 GNSS 도터를 실제 두 KiCad 프로젝트로 분리했다. **J15(메인) ↔ J7(GNSS)**은 핀 번호1↔1부터6↔6까지 연결한다. TX/RX는 이미 MCU 기준으로 정의돼 있으므로 케이블에서 교차하지 않는다. [프로젝트 구성·검증](two-board-projects.md).

각70×70mm 임시 외곽·4층·무배선이다. 좌표는 각 보드 좌상단 기준이며 뒤쪽 부품도 위에서 본 좌표계다. 원래 배치가 있는 부품만 이관했고, 외곽 밖 부품은 미배치다. 두 보드의 좌표가 같아도 적층/중첩 기구 설계를 뜻하지 않는다.

| 참조 | 용도 | PCB 부품 | 상대 부품 | 면·좌표 mm | 출선 | 핀 순서 | 실장 계획 | 보드 |
|---|---|---|---|---|---|---|---|---|
'''
for row in rows:text+='| '+' | '.join(row)+' |\n'
text+='''
- J15/J7: 3.3V 내부 하네스. J1은5·6번 기능이 다른 MCU 서비스 포트이므로 혼용하지 않는다. J1 UART는 GNSS와 공유하므로 외부 송신 충돌을 피해야 한다.
- J5는 JST-PH 배터리, J6는 JST-GH2 솔라(5V, Voc 포함 최대5.5V). J5의 CELL_MINUS는 시스템 GND와 합치지 않는다. J6의 이전 NTC3핀 표기는 폐기했다.
- 외부 USB는 사용자의 방수 USB-C 패널을 쓴다. 현재 J2/OCVPB21과 POGO 이름은 기존 전단 CAD이며 USB-C 패널 전환 작업은 아직이다.
- J8은 절연된 NMEA 버스 연결이다. N2K_GND와 시스템 GND를 합치지 않는다. 코치보트 본체 급전·USB 역류 방지 회로는 후속이다.
- J12 화면 소프트웨어 SPI38/42는 CAN과 선택 실장한다. J13은 전원 재인가·버스 분리가 있는3.3V Grove다. J14는 GNSS 도터에 있고 R81/R43 상호 선택, 능동 안테나 DC 바이어스가 없다.
- GH는 케이스 내부용 잠금식이며 방수 커넥터가 아니다. 기존 GH 패드와 로컬 라이브러리를 재사용했다. J15 추가는 접속을 완성하기 위한 설계 선택이며 최종 케이블 길이·구매 확정은 아니다.

제조사 근거: [JST GH 공식 도면](https://www.jst.com/wp-content/uploads/2025/06/eGH.pdf), [Hirose DM3D-SF 도면](https://media.digikey.com/PDF/Data%20Sheets/Hirose%20PDFs/DM3D-SF.pdf), [배터리 PH 기록](jst-battery.md), [확장 선택 회로](expansion-selection.md). 이전 일체형 배치와 제조사 대조 이력은 [분리 전 기록](../reports/two-board-before/kicad/support/docs/connectors.md)에 보관했다.
'''
(K/'support/docs/connectors.md').write_text(text);print(len(rows),'connectors',len(pins),'pins')
