from review_c10_helpers import *
import csv,re,shutil
ROOT=K.parent
note='**2026-12-09 C10 · 전원 복구/절연 급전/배치:** TCA4307 U19·C65·R77–R79·R59·TP13 삭제. **GPIO45(RAK23) → TPS22919 ON**, R58 10k로 부팅 LOW. J13은 UI SDA9/SCL40 직결, R48/R49는 QWIIC_3V3 풀업. BNO17/18 전용 버스 유지. **U20 TMR 6-2411WI 절연5V + D13**을 추가해 D8 USB/D9 Qi와 VEXT_CHG에서 OR, TP4054 입력과 D10 시스템 경로로 분기했다. U17은 CAN측 전용. **현재는 명목12V 설계 초안이며 D5 강하 때문에 NMEA 커넥터9V 동작을 보장하지 않는다.** 기존 AXC1T45×3은 유지; TXS0102 교체는 사용자 우려로 검토 보류했다. 사용자 스케치에 맞춰 상단 BLE/IMU/GNSS, 하단 전원/CAN/SD/부저 순으로 100×62mm·4층·178개 풋프린트를 배치했다. 트랙/비아/구리 채움0. 회로193개 참조·PL80개 그룹. 펌웨어/실물/EMC/제조 검증 전. [상세·한계](kicad/support/docs/review-c10.md).'
rels=['AGENTS.md','specs/README.md','kicad/AGENTS.md','kicad/README.md','kicad/support/docs/support-circuits.md','kicad/support/docs/ui-can.md','kicad/support/docs/module-pinmap.md','kicad/support/docs/unified-board.md','kicad/support/docs/connectors.md','kicad/support/docs/expansion-selection.md','kicad/support/docs/qwiic-connector.md','kicad/support/docs/function-first-layout.md']
for rel in rels:
 p=ROOT/rel;t=p.read_text();first,rest=t.split('\n',1)
 link='kicad/support/docs/review-c10.md' if rel=='AGENTS.md' else '../kicad/support/docs/review-c10.md' if rel.startswith('specs/') else 'support/docs/review-c10.md' if rel.count('/')==1 else 'review-c10.md'
 n=note.replace('(kicad/support/docs/review-c10.md)','('+link+')')
 if '**2026-12-09 C10' not in t:p.write_text(first+'\n\n'+n+'\n\n'+rest.lstrip('\n'))
# Update live pin tables in prose, preserve historical records marked as prior revisions.
p=K/'support/docs/module-pinmap.md';t=p.read_text()
lines=[]
for l in t.splitlines():
 if re.match(r'^\|\s*45\s*\|',l):l='| 45 | 23 | QWIIC_PWR_EN | 출력 | TPS22919 ON 직접 제어 | 부팅 LOW / R58 10k 풀다운, HIGH=전원ON |'
 if re.match(r'^\|\s*P16\s*\|',l):l='| P16 | 19 | NC | 미사용 | 예비 | GPIO45로 전원 제어 이동 |'
 if re.match(r'^\|\s*P17\s*\|',l):l='| P17 | 20 | NC | 미사용 | 예비 | TCA4307 삭제 |'
 lines.append(l)
p.write_text('\n'.join(lines)+'\n')
text='''# C10 전원 복구·NMEA 급전·기능별 배치

2026-12-09 사용자 요청을 반영했다. 기존 보호18650, TP4054, TPS63070, LED HIGH 구동, 버튼 직접 회로와 기존 GNSS UART·BNO·SD GPIO는 유지한다. 회로193개 참조/PCB178개/PL80개 그룹이며 모든 11장 회로와 PDF는 가로 A4다. 배선·제조 승인·실물 검증을 의미하지 않는다.

## Qwiic 복구

GPIO45(RAK3112 pad23)는 종전 NC였으며 U18 TPS22919 ON으로 연결했다. R58 10kΩ 풀다운으로 부팅 시 LOW를 유지한다. 이 핀은 ESP32-S3 VDD_SPI 스트랩이므로 부팅 시 HIGH가 되지 않도록 한다. 확장칩 P16/P17은 모두 표시된 NC 예비핀이다.

TCA4307 U19, C65, R77/R78/R79, READY TP13, BUS_EN R59를 삭제했다. J13.3=UI_SDA(GPIO9), J13.4=UI_SCL(GPIO40). R48/R49는 QWIIC_3V3로 옮겨 외부 전원을 끈 동안 상시3.3V 풀업이 센서를 역급전하지 않도록 했다. U18의 R80 QOD/바이패스는 유지하고 R58을 스위치 옆으로 옮겼다. BNO086은 별도17/18 버스이며 이번 스위치로 차단되지 않는다.

펌웨어 복구 계약(아직 구현하지 않음): 모든 I2C 작업에 제한된 timeout을 적용하고 UI 버스 사용자를 정지한다. 내부 풀업을 끄고 SDA/SCL을 LOW 또는 적절한 고임피던스로 놓은 뒤 GPIO45 LOW, 충분한 출력 방전 대기, HIGH, 장치 부팅 대기, 드라이버/센서 재초기화 순서다. 전원을 끄는 동안 같은 UI 버스의 TCA9535를 읽을 수 없으므로 복구 태스크가 무한 대기하지 않게 한다. TCA9535 자체와 버튼 인터럽트 전원은 유지한다. 다른 전원/신호가 달린 외부 모듈의 역급전과 하드 쇼트는 전원 재인가만으로 해결되지 않는다. 센서 종류/외부 용량에 맞춰 off-time과 파형을 실측한다. GPIO40 기본 JTAG 기능도 펌웨어에서 해제한다.

## NMEA 절연5V와 세 입력 OR

NMEA J8.2 → 기존 D5 SS14·D6 SMBJ16CA 보호 → N2K_VIN에서 두 경로로 분기한다.

- U17 R-78E5.0-0.5: CAN 버스측 N2K_5V/N2K_GND만 공급한다.
- U20 TRACO TMR 6-2411WI: +VIN2/−VIN1은 NMEA측, +VOUT6/−VOUT7은 NMEA_ISO_5V/시스템GND다. Remote3은 open=ON, NC5/8은 실제 핀을 표시하고 NC 처리했다. C67=10µF/50V 입력, C68=10µF/16V와 C69=100nF 출력.

D8 USB5V, D9 J6의 안정화 Qi5V, D13 NMEA_ISO_5V를 각각 쇼트키로 VEXT_CHG에 합류시킨다. 여기서 TP4054 VCC와 D10/SYS_RAW 시스템 경로로 나뉜다. TP4054 BAT 출력을 직렬로 통과해야 본체가 켜지는 구조가 아니다. 코치보트는 팩·TP4054를 미실장해도 D13/D10/TPS63070 경로를 사용한다. 배터리 충전부를 실장하면 NMEA 입력으로도 충전할 수 있다. D8/D10/C23/C25 등 공통 경로를 코치보트에서 함께 미실장하면 안 된다.

절연 입력 GND와 출력 GND는 합치지 않았다. 다이오드 OR은 전압이 높은 소스가 공급하며 고정 우선순위·균등 부하 분담은 보장하지 않는다. 출력만 USB/Qi와 합류하며 NMEA12V를5V에 직접 연결하지 않는다.

**설계 한계:** U20은 모듈 단자에서9–36V,5V/1.2A/6W, 기능 절연1600VDC 시험 정격이다. 입력D5 강하가 추가되므로 커넥터에서9V를 넣었을 때 동작을 보장하지 않는다. 현재는 명목12V 운용 초안이며 NMEA2000 전체 입력 범위/인증을 충족했다고 하지 않는다. U20 정격과 달리 기존 MBR140SF 경로는1A 부품이므로 본체+약298mA 충전 합계의 피크/열 예산을 확인해야 한다. TP4054 만충 여유전압도 최저5V/다이오드 강하 조건에서 실측한다. Traco의1.6A slow-blow 입력 퓨즈 권고는 외부 분기 퓨즈 선정 시 반영한다. EMC 시험에 필요한 제조사 외부 필터·서지 시험 조건은 현재 소형 바이패스 회로만으로 충족하지 않는다. RF/헤딩 잡음 및 케이스 발열 검증이 남아 있다.

## TXS0102 검토 보류

사용자 우려에 따라 TXS0102가 적용된 중간 초안을 보고서 폴더에 보존하고, 실제 회로/보드는 기존 U12/U13/U14 SN74AXC1T45DCKR×3으로 돌려놓았다. TXS는 UART와 I2C 전기 신호 모두를 지원하지만 자동방향·one-shot 회로 때문에 부하/배선/풀업 영향을 더 받는다. TI는 짧은 배선과 OE LOW 유지 후 두 전원 안정화를 요구한다. 저항 분압식 OE 초안만으로 전원 안정화를 보장했다고 볼 수 없다. 현재 고정 UART43/44와 PPS21에는 기존 고정방향 회로가 더 단순하다. TXS 라이브러리는 검토 자산으로만 보존하며 현 PL 구매 수량에 포함하지 않는다. 프로토콜을 변환하는 IC가 아니다.

## 사용자 스케치 배치

100×62mm 임시 외곽, 4층, 상단 BLE/Wi-Fi 영역—BNO086—GNSS 안테나/수신기. 하단 왼쪽 전원, 그 오른쪽 CAN, 중앙 SD, 오른쪽 PT-2040PQ 부저. USB/Qi/배터리/NMEA/버튼/Qwiic 커넥터와 SD 출입 방향은 아래쪽이다. 안테나 품번과 실제 keepout/기구는 아직 미확정이며 예약 영역이다. BNO 바로 뒷면 중앙 공간은 유지했다. NMEA 부품을 우하단에서 하단 중앙 왼쪽으로 이동했고 부저/드라이버는 우하단으로 모았다.

CAN 신호 경계에는8mm 구리 금지 구획을 이동했다. TMR의 좁은 SIP 핀 간격 구간은 별도 약3mm 금지 영역으로 예약했으므로 **전체 경계8mm 확보라고 표현하지 않는다**. 이는 기능 절연용 배치 초안이며 최종 절연거리/환경 규격 검증은 후속이다. PCB 배선·비아·구리 채움은0이다. 절연 모듈과 RECOM은 양면 배치이므로 11.2/10.4mm 높이, 핀 돌출·하네스·케이스 조립 여유를 실물로 확인한다.

## 제조사 근거와 파일

- [RAK3112 datasheet](https://docs.rakwireless.com/product-categories/wisduo/rak3112-module/datasheet/), [ESP32-S3 datasheet](https://documentation.espressif.com/esp32-s3_datasheet_en.pdf): RAK pad23/GPIO45와 스트랩.
- [TPS22919](https://www.ti.com/lit/ds/symlink/tps22919.pdf): ON 제어와 QOD.
- [TRACO TMR6WI](https://www.tracopower.com/products/tmr6wi.pdf):2026-04-15 전기사양 확인. 로컬 보존된2024-02-07 도면 p4를 실제 렌더링해 핀 위치·bottom view를 대조했다. 21.8×9.1×11.2mm, 핀1 왼쪽2mm, 피치2.54mm, 핀4 없음, row offset3.5mm. **4.1mm는 핀 돌출이며 핀열 오프셋이 아니다.** 패드1.7/드릴0.9mm는 제조사 지정 랜드가 아니라 최대 핀 치수에 근거한 프로젝트 normal 공정값이다. STEP은 명목 body/max-height envelope이며 핀 상세를 추측하지 않았다.
- [TXS0102 RevL](https://www.ti.com/lit/ds/symlink/txs0102.pdf):7.3/8.3/8.4절. 현재 보드에는 미적용.
- [U20 DigiKey](https://www.digikey.com/en/products/detail/traco-power/TMR-6-2411WI/9383642), [JLC C7401038](https://jlcpcb.com/partdetail/TRACOPOWER-TMR_62411WI/C7401038):품번/패키지/웨이브 실장 등록 확인, 현재 수량은 공개 응답에서 확인되지 않아 미확인으로 기록했다. 기존 JLC 수량은2026-12-08 스냅샷이며 갱신한 실시간 수량으로 포장하지 않는다.

검증 결과는 `../reports/review-c10/verification.json`, 수정 전 원본은 같은 폴더의 `before/`에 있다. FigJam 웹 원본은 이번 작업에서 편집하지 않았다. 로컬 다이어그램과 엑셀/PL/핀맵은 C10으로 맞춘다.
'''
(K/'support/docs/review-c10.md').write_text(text)
# Exact connector pin names and current poses from netlist + PCB, not stale tables.
pl=json.loads((O/'placement.json').read_text());cp=K/'support/reports/connector-pinmap.json';c=json.loads(cp.read_text())
for row in c['summary_rows']:
 ref=row[0]
 if ref in pl:
  v=pl[ref];row[4]=f'{"앞" if v["side"]=="F" else "뒤"} ({v["x"]:g}, {v["y"]:g})'
for r in c.get('coordinates',[]):pass
c['coordinates']= {ref:pl[ref] for ref in pl if ref.startswith('J')}
cp.write_text(json.dumps(c,ensure_ascii=False,indent=2)+'\n')
with (K/'support/reports/connector-pinmap.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['reference','pin','net','description','board']);w.writerows(c['pin_rows'])
# Current local block diagrams.
for name in ['minimal-connections.mmd','module-connections.mmd']:
 p=K/'support/docs/diagrams'/name;t=p.read_text()
 t=t.replace('  MCU <-->|"UI I²C40/9"| GB["U19 TCA4307<br/>버스 분리"]\n  GB <-->|"SCL / SDA"| GR["J13 Qwiic · 3.3V만"]','  MCU <-->|"UI I²C SDA9/SCL40 직접"| GR["J13 Qwiic · 스위치3.3V"]')
 t=t.replace('DISP; GB; GP;','DISP; GP;').replace('P00–P03 · active LOW','P00–P03 · HIGH=ON')
 if 'GPIO45 / RAK23 직접 ON' not in t:t+='\n  MCU -->|"GPIO45 / RAK23 직접 ON"| GP\n'
 if name.startswith('minimal'):
  t=t.replace('N2K -.-> P5["보호 · 절연5V<br/>신규 설계"]','N2K --> P5["U20 TMR 6-2411WI<br/>절연5V"]')
  t=t.replace('P5 -.-> SELECT["USB 입력 선택<br/>역류 차단 · 신규 설계"]','P5 --> SELECT["D8 USB / D9 Qi / D13 NMEA<br/>VEXT_CHG 쇼트키 OR"]')
  t=t.replace('USB -.->|5V| SELECT','USB -->|5V| SELECT').replace('SELECT -.-> COMMON','SELECT -->|D10 시스템 경로| COMMON\n  SELECT -->|TP4054 입력| CHG').replace('  class P5,SELECT pending;','')
 else:
  t=t.replace('잠든 동안 RAK/TCA9535의 3.3V와 풀업 유지','잠든 동안 RAK/TCA9535 전원 유지; UI 풀업은 Qwiic 스위치 전원')
  t=t.replace('보호 · 절연5V · USB입력 선택<br/>신규 설계','U20 절연5V + D13 OR<br/>D10 시스템 경로')
  t=t.replace('  class COACH pending;','')
 p.write_text(t)
p=K/'support/docs/diagrams/power-flow.mmd';t=p.read_text().replace('SAFE -.-> ISO5["본체용 절연 DC/DC 5V<br/>미선정·CAD 미구현"]','SAFE --> ISO5["U20 TMR 6-2411WI<br/>절연5V / 1.2A 모듈"]')
t=t.replace('ISO5 -.-> DN["NMEA 출력 쇼트키<br/>CAD 미구현"]','ISO5 --> DN["D13 MBR140SF"]')
t=t.replace('DN -.-> OR','DN --> OR').replace('C9: 보드 BQ29700 보호부 삭제','C10: GPIO45 Qwiic 직접 제어; 보호 팩 유지').replace('NMEA 절연5V 및 세 입력 OR 확장은 설계 요구만 반영','NMEA 절연5V 및 세 입력 OR 회로 반영; 실물 검증 전').replace('  class ISO5,DN pending;','');p.write_text(t)
p=K/'support/docs/diagrams/module-diagram.json';d=json.loads(p.read_text());d['date']='2026-12-09';d['review_c10']={'gpio45':'Qwiic direct power enable','power':'U20 TMR6-2411WI + D13 three-source OR implemented','gnss_level':'AXC1T45 x3 retained; TXS deferred','footprints':178,'outline_mm':[100,62],'placement':'user sketch: upper BLE/BNO/GNSS, lower power/CAN/SD/buzzer'};d['figjam_status']='C10 local update only; web source not edited';p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
# Add latest connector coordinates to existing workbook edit plan.
p=O/'edits-1.json';s=json.loads(p.read_text());w=__import__('openpyxl').load_workbook(B/'outputs/01a24af4-7313-7d73-ad4b-991217d8d4cc'/s['name'])
for row in w['커넥터']:
 ref=row[1].value
 if ref in pl:
  v=pl[ref];s['edits'].append(['커넥터','F'+str(row[0].row),f'{"앞" if v["side"]=="F" else "뒤"} ({v["x"]:g}, {v["y"]:g})'])
p.write_text(json.dumps(s,ensure_ascii=False,indent=2)+'\n')
# Corrupt download response was HTML, never treat as a datasheet.
p=K/'support/sources/review-c10/TMR6WI-2017.pdf'
if p.exists() and not p.read_bytes().startswith(b'%PDF'):p.rename(p.with_suffix('.failed-download.html'))
print('C10 docs, diagrams and connector coordinates saved')
