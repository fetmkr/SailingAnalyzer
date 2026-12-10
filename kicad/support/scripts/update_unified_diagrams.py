from pathlib import Path
import json, hashlib, html
K=Path(__file__).resolve().parents[2]
D=K/'support/docs/diagrams'
for name in ['module-connections.mmd','minimal-connections.mmd','power-flow.mmd']:
 p=D/name;s=p.read_text()
 s=s.replace('GNSS 도터<br/>SE868SY-D<br/>ANT-GNCP-TH258L15','통합 GNSS<br/>SE868SY-D<br/>L1/L5 칩 안테나 · 품번 미정')
 s=s.replace('J7 ↔ J15 · 6핀<br/>3.3V/GND · UART/PPS/reset','동일 PCB 내부<br/>UART43/44 · PPS21 · reset')
 s=s.replace('TE/Linx ANT-GNCP-TH258L15 확정','L1/L5 칩 안테나 · 품번 미정')
 s=s.replace('PC USB-C 패널<br/>펌웨어 · SD 데이터<br/>USB 전단 CAD 전환 전','내부 USB 서비스 J2<br/>고정 극성 · 펌웨어/SD 데이터')
 s=s.replace('메인 + GNSS 도터 2보드<br/>경기정/코치보트는 메인 실장 변형','GNSS 통합 한 PCB<br/>경기정/코치보트는 선택 실장')
 s=s.replace('메인 + GNSS 도터 2보드<br/>메인 전원 실장 변형은 후속','GNSS 통합 한 PCB<br/>전원 실장 변형은 후속')
 s=s.replace('18650 1S1P','PCB 밖 하부 · 18650 1S1P').replace('18650 리튬이온 1S1P','PCB 밖 하부 · 18650 리튬이온 1S1P')
 s=s.replace('SOLAR["솔라5V / max5.5V Voc"]','SOLAR["J6: 기판 밖 Qi 수신부5V 또는 솔라<br/>한 소스씩 / max5.5V Voc"]')
 s=s.replace('SOLAR["J6 솔라 입력5V<br/>최대5.5V Voc 포함"]','SOLAR["J6: 기판 밖 Qi 수신부5V 또는 솔라<br/>한 소스씩 / 최대5.5V Voc 포함"]')
 if name=='module-connections.mmd':
  start=s.index('  MCU <-->|"TX43');end=s.index('  BNO[',start)
  s=s[:start]+'  MCU <-->|"TX43 / RX44 / PPS21 · PCB 내부"| LS\n  BB -->|3.3V| LDO["TPS7A2018 · 1.8V"] --> GNSS\n'+s[end:]
  start=s.index('  POGO[');end=s.index('  MCU <-->|"SPI2',start)
  s=s[:start]+'  USB["J2 내부 USB 서비스<br/>1=5V · 2=D− · 3=D+ · 4=GND"] <-->|"D−19 / D+20<br/>PC 펌웨어 · SD 데이터"| MCU\n'+s[end:]
  s=s.replace('RAK19007 USB/솔라/배터리 전환','RAK19007 내부 USB/Qi·솔라/배터리 전환')
  s=s.replace('CAN; OCV; BB','CAN; USB; BB').replace('; JM; RESET','; RESET; ANT; GNSS; LS; LDO; RFALT')
  s=s[:s.index('  subgraph GNSSPCB')]
 elif name=='minimal-connections.mmd':
  s=s.replace('ADC; DISP; GB; GP; GR','ADC; DISP; GB; GP; GR; GNSS; RFALT')
  s=s[:s.index('  subgraph GNSSPCB')]
 else:
  start=s.index('  USB[');end=s.index('  subgraph ATHLETE')
  s=s[:start]+'  USB["J2 내부 USB 서비스<br/>5V / D− / D+ / GND · 고정 극성"] <-->|"D−19 / D+20"| MCU["RAK3112 · ESP32-S3"]\n'+s[end:]
  s=s.replace('OCV --> OR','USB --> OR').replace('OCV -.->','USB -.->')
  s=s.replace('  RAIL --> LINK["메인 J15 ↔ GNSS J7<br/>pin1=3.3V / pin2=GND"]\n  LINK --> LDO','  RAIL --> LDO')
  s=s.replace('GNSS 도터 PCB','동일 PCB GNSS 구역').replace('  LINK -->|3.3V| LS','  RAIL -->|3.3V| LS')
 p.write_text(s)
# Keep historical evidence, explicitly separate it from the current state.
p=D/'module-diagram.json';old=json.loads(p.read_text())
data={
 'title':old['title'],'date':'2026-12-08','figjam_url':old['figjam_url'],
 'figjam_status':'verified_unified_board_saved_reload_2026-12-08',
 'project':'sailing_device_main','pcb':'100×85mm temporary, 4 layers, 192 footprints, no tracks/vias/copper fills',
 'current':{'GNSS':'SE868SY-D + 1.8V LDO + translators on main PCB; chip antenna MPN TBD','IMU':'BNO086 at (50,42.5)mm; center back kept clear','USB':'J2 internal fixed-polarity service connector. OCVPB21/pogo removed.','removed':['J7','J15','U9','R37','R38','C34','TP3'],'off_board':'Qi receiver, coil and 18650 in lower case compartment','Qi_input':'regulated 5V/GND to J6; Qi OR solar, one source at a time','GPIO':'All existing GPIO assignments retained; UI SCL40/SDA9; GNSS43/44 PPS21; BNO17/18 INT14','external_RF':'J14/R81 retained; active antenna bias not implemented'},
 'verification':['Edited existing detailed/minimal diagrams and replaced old layout diagram with unified PCB layout.','Copied all canvas text to check GPIO, power, no daughter link, chip antenna TBD and pogo removal.','Reloaded live FigJam and visually verified all three diagrams persisted.'],
 'layout_node':'54-336',
 'unresolved':['Chip antenna MPN/keepout/matching','PAM8904E EP13','Coachboat main isolated supply/USB input selection','Active external antenna bias','Qi receiver/coil MPN, case fit, RF/heading/thermal verification'],
 'source_files':['module-connections.mmd','minimal-connections.mmd','power-flow.mmd','unified-placement.svg'],
 'history_before_unification':old
}
def tx(x,y,t,sz=18):return f'<text x="{x}" y="{y}" font-family="Arial,sans-serif" font-size="{sz}" fill="#223746">{html.escape(t)}</text>'
def bx(x,y,w,h,col,lines):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{col}" stroke="#708693" stroke-width="1.5"/>'+''.join(tx(x+10,y+24+22*i,t,16) for i,t in enumerate(lines))
svg='<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="900" viewBox="0 0 1000 900"><rect width="1000" height="900" fill="white"/>'
svg+=tx(40,46,'03  GNSS 통합 PCB · 기능별 배치',28)+tx(40,78,'100 × 85 mm 임시 외곽 · 4층 · 192개 풋프린트 · 배선 없음')
svg+='<rect x="170" y="130" width="600" height="510" rx="6" fill="#F8FAFC" stroke="#2C4658" stroke-width="3"/>'
svg+=bx(350,136,180,48,'#FFF0CE',['칩 안테나 / 정합 예약'])+tx(370,204,'품번·keepout 미정',14)
for v in [(406,210,115,64,'#DCEEFF',['SE868SY-D','GNSS / RF']),(545,210,92,64,'#DCEEFF',['1.8V LDO','U11']),(650,210,105,64,'#DCEEFF',['레벨 변환','U12–U14']),(175,215,92,66,'#DBE9FA',['microSD','J9 ←']),(248,315,125,126,'#DCEEFF',['RAK3112','MCU · LoRa','MHF4 연결'])]:svg+=bx(*v)
svg+='<rect x="410" y="325" width="120" height="120" rx="12" fill="#EDF8EF" stroke="#4E9463" stroke-dasharray="5 5"/>'+bx(425,355,90,62,'#CFECD6',['BNO086','중앙 U2'])+tx(403,468,'중앙 뒷면도 비움',14)
for v in [(175,397,68,60,'#EAE3FA',['J1/J2','정비 ←']),(700,300,66,70,'#EAE3FA',['버튼','J3/J4']),(667,383,99,72,'#EAE3FA',['Grove J13','화면 J12']),(584,468,90,54,'#EAE3FA',['UI · LED']),(220,490,125,105,'#DCEEFF',['PT-2040PQ','부저 / 구동']),(366,510,160,78,'#FFE3C2',['TPS63070 / 3.3V','뒤: 충전·셀 보호','TP4054 유지']),(681,525,85,108,'#F5E6D6',['NMEA','절연 구역','코치보트'])]:svg+=bx(*v)
for x,t in [(185,'J5 배터리 ↓'),(355,'J6 Qi/솔라 ↓'),(600,'J14 외부 RF 옵션')]:svg+=tx(x,665,t,16)
svg+=bx(185,706,210,70,'#FFF0D8',['18650 · PCB 밖 하부','J5 / 셀+ · CELL_MINUS'])+bx(425,706,300,70,'#FFF0D8',['Qi 코일 + 수신 회로 · PCB 밖 하부','안정화 5V/GND → J6'])
svg+=tx(40,825,'L1 신호 / L2 GND / L3 전원+국부 RF GND / L4 신호',17)+tx(40,854,'포고·J7/J15 삭제 · 기존 GPIO 유지 · Qi/솔라는 J6에 한 소스씩',17)+tx(40,881,'기구·안테나 정합·헤딩·코치보트 본체 전원은 후속 검증',15)+'</svg>'
(D/'unified-placement.svg').write_text(svg)
data['source_sha256']={n:hashlib.sha256((D/n).read_bytes()).hexdigest() for n in data['source_files']}
p.write_text(json.dumps(data,ensure_ascii=False,indent=2))
print('Local diagrams synchronized with saved live FigJam.')
