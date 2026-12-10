"""Synchronize the approved C7 interface without rerunning legacy CAD builders."""
from pathlib import Path
import json,csv,hashlib,re,xml.etree.ElementTree as E
from support_sexpr import *
K=Path(__file__).resolve().parents[2];ROOT=K.parent;O=K/'support/reports/eink-8pin'
notice='**2026-12-09 C7 · 이잉크 드라이버8핀:** 사용자 승인으로 J12를 **JST SM08B-GHS-TB(LF)(SN) / GHR-08V-S**로 변경했다. 1=3.3V,2=GND,3=SCK41,4=MOSI38,5=CS42,6=DC(P12),7=RESET(P13),8=BUSY(P14). 별도 EN·추가GND·I²C 두 핀을 제거했고 U15 P15는 R57 10k 풀다운을 유지한 예비포트다. I²C OLED/센서는 J13 Qwiic9/40, BNO는17/18 전용을 유지한다. J12 앞(34.5,46)mm·하단 접속,100×50mm·4층·192개·무배선. SPI 화면과 CAN38/42는 선택 실장한다. 드라이버/패널 품번과 변환 케이블의 상대측 순서는 미확정이며 생패널 FPC 직결이 아니다. 회로·PCB·프로젝트 라이브러리·PL·핀맵·A4 PDF·로컬 연결도를 동기화했다. FigJam 웹 원본은 별도 확인 상태다. 상세는 `kicad/support/docs/expansion-selection.md`와 `kicad/support/reports/eink-8pin/`를 따른다.'
for p in [ROOT/'AGENTS.md',ROOT/'specs/README.md',K/'AGENTS.md',K/'README.md']:
    s=p.read_text();i=s.index('\n');p.write_text(s[:i+1]+'\n'+notice+'\n'+s[i+1:])
p=K/'support/docs/expansion-selection.md';s=p.read_text();start=s.index('## 디버그 디스플레이 핀 정리안');end=s.index('**GitHub 확인 보완:**',start)
current='''## 이잉크 드라이버 연결 확정 · C7 · 2026-12-09

사용자 “eink driver 보드에 연결하는 핀구성으로 해줘” 승인으로 **J12 GH8을 실제 회로·PCB·라이브러리에 반영**했다. 드라이버용 전원2선과 신호6선이며, 생패널 FPC에 직접 연결하지 않는다. 기존1–8번 기능과 MCU GPIO를 유지한다. [이전12핀 구성 보존본](../reports/eink-8pin/before/kicad/support/docs/expansion-selection.md).

| 핀 | 신호 | 연결 |
|---|---|---|
| 1 | DISP_3V3 | R76을 거친3.3V, C61=1µF/C62=100nF |
| 2 | GND | 시스템 접지 |
| 3 | DISP_SCK | GPIO41 → R75=33Ω |
| 4 | DISP_MOSI | GPIO38 → R73=0Ω |
| 5 | DISP_CS | GPIO42 → R74=0Ω |
| 6 | DISP_DC | TCA9535 P12 / 물리핀15 |
| 7 | DISP_RST_N | TCA9535 P13 / 물리핀16 |
| 8 | DISP_BUSY | TCA9535 P14 / 물리핀17, 입력 |

커넥터는 **JST SM08B-GHS-TB(LF)(SN)**, 상대 **GHR-08V-S**, 압착단자 **SSHL-002T-P0.2**다. 앞(34.5,46)mm·0°에서 아래로 접속한다. 핀 순서는 프로젝트 규격이므로 [Seeed ePaper Breakout](https://wiki.seeedstudio.com/XIAO-eInk-Expansion-Board/) 등 드라이버의 신호명에 맞춰 변환 케이블을 만든다. 3.3V 전원/논리 드라이버를 사용하고 전원 전류·BUSY 극성·reset 시간은 실제 보드 선정 후 대조한다. 별도5V 전원이나 부가 SD/터치의 MISO는 이8핀에 없다.

**이잉크 사용 시:** R73/R74/R76=0Ω, R75=33Ω을 실장하고 R71/R72는 미실장한다. 현재 기본 CAD의 선택저항 DNP 표시는 유지했다. 화면 없는 경기정과 CAN 코치보트 구성을 보존하기 위한 조립 선택이며, 커넥터만 꽂아 기본 DNP 경로로 동작한다고 설명하지 않는다. 펌웨어는 소프트웨어 SPI와 확장칩의 DC/RESET/BUSY 접근을 구현해야 하며 실물 구동 검증 전이다. SD 전용SPI2와 LoRa SPI3는 그대로다.

이전9번 EN·10번 추가GND·11/12번 I²C는 삭제했다. U15 P15/핀18은 **UI_SPARE_P15**, R57 10k 풀다운을 유지한 예비 입력으로 남겼다. BUSY 변화로 TCA9535 공통 INT가 발생할 수 있으므로 버튼과 구분해 읽는다. R76은 선택저항이며 전자식 전원 차단기가 아니다. I²C OLED는 **J13 Qwiic:1=GND,2=3.3V,3=SDA9,4=SCL40**을 사용한다. BNO086 전용17/18과 분리는 유지한다. 코치보트 CAN과 SPI 화면은38/42를 공유해 동시에 연결하지 않는다.

**제조사/라이브러리 대조:** [JST 공식 GH 도면](https://www.jst.com/wp-content/uploads/2025/06/eGH.pdf) p2–3의 피치1.25mm·8극A8.75mm·몸체B13.25mm·깊이4.05mm·높이4.25mm를 대조했다. 공식 KiCad10.0.8의 normal 풋프린트/STEP를 프로젝트 안으로 복사하고 모델 상대경로만 바꿨다. 신호 패드는 **0.6×1.7mm**, 고정부는 **1×2.7mm**다. JST 참조 랜드의0.6×1.35mm와 다른 추가 toe 길이는 KiCad 라이브러리 선택이며 제조사 수치로 혼동하지 않는다. 기존 GH12 라이브러리는 보존했다.

검증은 [C7 보고서](../reports/eink-8pin/verification.json)를 따른다. 회로/PCB의 나머지 연결·외곽·4층·절연 예약 영역·배선0 유지,11장 A4 PDF를 확인한다. 기존 PAM EP13 ERC와 내부랜드 간격 DRC는 남아 있다. JLC C265111의 등록과 정확한 MPN은 확인했으며 재고 수량은 확인 증거에 따른다. 이전 GH12의33,700개 재고를 새 품번으로 이월하지 않는다.

'''
s=s[:start]+current+s[end:]
s=s.replace('**J12 축소는 아직 제안이며 CAD·PL·핀맵의12핀은 변경하지 않았다.**','아래는 C7 적용 전 비교 이력이며 현재 구현은 위8핀 표를 따른다.')
s=s.replace('현재 netlist에서 J12는','C7 이전 netlist에서 J12는').replace('축소 선택은 다음과 같다.','아래는 C7 이전에 비교한 선택안이다. 현재는8핀 SPI + 별도 Qwiic으로 확정했다.')
s=s.replace('| 기존 I²C OLED | R76, J12 | R71–R75 | SDA9/SCL40 복원, 3.3V 어댑터. 다른 주소와 중복 확인 |','| 기존 I²C OLED | J13 Qwiic | 화면용 R73–R76 불필요 | SDA9/SCL40, Qwiic 전원·버스 EN 초기화. 주소/풀업 확인 |')
s=s.replace('I²C OLED는 R76/J12로 별도 가능','I²C OLED는 J13 Qwiic으로 별도 가능')
start=s.index('## J12 화면 커넥터');end=s.index('## J13 Qwiic',start)
s=s[:start]+'''## J12 이잉크 드라이버 커넥터

현재8핀 순서·품번·드라이버 연결·선택 실장 조건은 위 C7 표를 따른다. 별도 EN과I²C는 J12에 없다.3.3V 전원/논리이며 표시기측 FPC·승압·리셋/BUSY 타이밍은 드라이버 보드에 맞춘다. 일반 MCU GPIO API만 사용하는 화면 라이브러리는 DC/RESET/BUSY를 TCA9535로 접근하도록 수정해야 한다. 빠른 컬러 TFT 전체화면 갱신은 검증하지 않았다.

'''+s[end:]
s=s.replace('TCA9535 예비 P12–P17도 모두 배정했으므로','TCA9535 P15는 풀다운을 유지한 예비포트이며 MCU 직접 GPIO와 다르므로')
s=s.replace('| JST GH12 | JST GH p2 side-entry:신호0.6×1.35mm/pitch1.25, 고정부1.0×2.7mm. 공식 KiCad 랜드/STEP를 프로젝트 내부로 복사 |','| JST GH8 | 현재 C7: 공식 KiCad 신호0.6×1.7mm/pitch1.25, 고정부1.0×2.7mm. JST 참조랜드와의 차이는 위 대조 기록 참조 |')
p.write_text(s)

p=K/'support/docs/module-pinmap.md';s=p.read_text();start=s.index('**2026-12-09 디버그 화면');end=s.index('\n\n',start)
s=s[:start]+notice+s[end:]
s=s.replace('JST GH12 SM12B-GHS-TB','JST GH8 SM08B-GHS-TB').replace('3.3V SPI/I²C 어댑터용; 패널 미정','3.3V 이잉크 드라이버8핀; 패널/드라이버 품번 미정')
s=re.sub(r'^\| P15 \|.*$', '| P15 | 18 | UI_SPARE_P15 | 입력(예비) | 예비 포트 | R57 10k 풀다운 유지; J12 연결 없음 |', s,flags=re.M)
s=s.replace('P12–P17도 화면/Qwiic에 배정됐다','P12–P14와 P16/P17은 화면/Qwiic, P15는 예비다').replace('P12–P17도 화면/Grove에 배정됐다','P12–P14와 P16/P17은 화면/Qwiic, P15는 예비다')
p.write_text(s)

p=K/'support/docs/connectors.md';s=p.read_text().replace('C6 · 2026-12-08','C7 · 2026-12-09',1)
s=s.replace('| J12 | 화면 어댑터 | SM12B-GHS-TB(LF)(SN) | GHR-12V-S |','| J12 | 이잉크 드라이버 | SM08B-GHS-TB(LF)(SN) | GHR-08V-S |')
s=s.replace('; 9=DISP_EN; 10=GND; 11=UI_SCL; 12=UI_SDA','')
s=s.replace('현재 실제 소켓은10개이며 버튼 통합·화면 축소는 미적용 제안이다.','현재 실제 소켓은10개다. 이후 C7에서 J12 화면 커넥터는8핀으로 축소했고 버튼 통합은 미적용이다.')
s += '\n**C7 추가:** J12는8핀 이잉크 드라이버 연결로 적용했다. 위 축소 비교 중10/12핀 유지안은 과거 이력이다. I²C OLED는 J13 Qwiic을 사용한다.\n';p.write_text(s)

# Current JSON tables: use saved CAD/netlist and current connector documentation.
netroot=E.parse(K/'support/reports/main-netlist.xml').getroot();nets={(n.get('ref'),n.get('pin')):net.get('name') for net in netroot.findall('nets/net') for n in net.findall('node')}
p=K/'support/reports/module-pinmap.json';data=json.loads(p.read_text())
for row in data['module_rows']:
    if row[3]=='J12':row[0]='이잉크 드라이버 연결';row[1]='JST GH8 SM08B-GHS-TB';row[4]='3.3V SPI8핀; 화면/CAN 선택, 드라이버 품번 미정'
for row in data['expander_rows']:
    if row[0]=='P15':row[2:]=['UI_SPARE_P15','입력(예비)','예비 포트','R57 10k 풀다운 유지; J12 연결 없음']
data['date']='2026-12-09';data['netlist_sha256']=hashlib.sha256((K/'support/reports/support-netlist.xml').read_bytes()).hexdigest();data['doc_sha256']=hashlib.sha256((K/'support/docs/module-pinmap.md').read_bytes()).hexdigest();data['spare_expander_ports']=['P15']
p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
rows=[]
for line in (K/'support/docs/connectors.md').read_text().splitlines():
    if re.match(r'^\| J\d+ \|',line):rows.append([c.strip() for c in line.strip('|').split('|')])
pins=[]
for row in rows:
    for (ref,pin),net in sorted(nets.items(),key=lambda x:(x[0][0],int(x[0][1]) if x[0][1].isdigit() else 999)):
        if ref==row[0]:pins.append([ref,pin,'NC' if net.startswith('unconnected-') else net,net,'main'])
data={'date':'2026-12-09','summary_rows':rows,'pin_rows':pins,'board_by_ref':{r[0]:'main' for r in rows},'coordinates':'PCB top-left (100,100) is local (0,0), both faces viewed from front.'}
(K/'support/reports/connector-pinmap.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
with (K/'support/reports/connector-pinmap.csv').open('w',encoding='utf-8-sig',newline='') as f:w=csv.writer(f);w.writerow(['Reference','Pin','Signal','Full KiCad net','Board']);w.writerows(pins)

for name in ['module-connections.mmd','minimal-connections.mmd']:
    p=K/'support/docs/diagrams'/name;s=p.read_text();s=s.replace('J12 화면 어댑터<br/>소프트웨어 SPI / I²C9·40','J12 이잉크 드라이버 · GH8<br/>3.3V/GND + SCK/MOSI/CS/DC/RST/BUSY')
    host='IO' if name.startswith('module-') else 'UI'
    s += f'\n  {host} <-->|"P12 DC / P13 RST / P14 BUSY"| DISP\n'
    p.write_text(s)
p=K/'support/docs/diagrams/module-diagram.json';d=json.loads(p.read_text());d['date']='2026-12-09';d['current']['eink']='J12 GH8: 3.3V/GND/SCK41/MOSI38/CS42/DC P12/RST P13/BUSY P14. I2C via Qwiic J13; P15 spare.';d['figjam_status']='C7_local_updated_remote_not_yet_verified';d['source_sha256']={n:hashlib.sha256((p.parent/n).read_bytes()).hexdigest() for n in d['source_files']};p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')

# Update future pinmap exports, but do not run the legacy document generator.
p=K/'support/scripts/export_module_pinmap.py';s=p.read_text().replace('JST GH12 SM12B-GHS-TB','JST GH8 SM08B-GHS-TB').replace('3.3V SPI/I²C 어댑터용; 패널 미정','3.3V 이잉크 드라이버8핀; 패널 미정').replace("13:'화면 DISP_EN'","13:'예비 포트'")
s=s.replace("i in [4,5,12] else '출력'","i in [4,5,12,13] else '출력'")
s=s.replace("else '10k 풀다운; latch0 설정 후 출력 전환'","else '10k 풀다운; 예비 입력, J12 연결 없음' if i==13 else '10k 풀다운; latch0 설정 후 출력 전환'")
s=s.replace('P12–P17도 화면/Grove에 배정됐다','P12–P14와 P16/P17은 화면/Qwiic, P15는 예비다');p.write_text(s)
print('C7 design records, current JSON/CSV pinmaps and local diagrams synchronized.')
