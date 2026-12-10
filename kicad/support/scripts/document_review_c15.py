"""C15 documentation sync only; workbooks, PL/CSV and diagrams remain on hold."""
from pathlib import Path
import json,hashlib,re
from support_sexpr import *
K=Path(__file__).resolve().parents[2];ROOT=K.parent
notice='**2026-12-09 C15 최신 — 버튼 ESP32 직결:** 사용자 승인으로 **버튼1 GPIO2(RAK27), 버튼2 GPIO21(RAK41), GNSS PPS GPIO41(RAK18)**로 변경했다. J3/J4의 기존 ESD·1k/100nF·10k 풀업은 유지하고 U15 INT는 NC로 분리했다. R60을 P04 풀다운으로 재사용, R82/R83/R84를 P05/P16/P17 10k 풀다운으로 추가했다. J12.3은 R75 기본DNP를 통한 PPS 관측용이며 GPIO41의 화면 SCK 예약은 해제했다. USB19/20 개발·GNSS UART43/44는 유지한다. 회로198개/PCB183개,100×62mm·4층·무배선,11장A4/C15. **배터리 온도 방식은 미정이며 TP4054 유지, Qwiic 추가 보호 확대는 보류, 기존 시험기 펌웨어와 엑셀·PL·FigJam·기존 연결도는 변경하지 않았다.** 상세: '
targets={ROOT/'AGENTS.md':'kicad/support/docs/review-c15.md',K/'AGENTS.md':'support/docs/review-c15.md',ROOT/'specs/README.md':'../kicad/support/docs/review-c15.md',K/'README.md':'support/docs/review-c15.md',K/'support/docs/module-pinmap.md':'review-c15.md',K/'support/docs/connectors.md':'review-c15.md',K/'support/docs/expansion-selection.md':'review-c15.md',K/'support/docs/j12-test-pads.md':'review-c15.md',K/'support/docs/j1-service-pads.md':'review-c15.md',K/'support/docs/support-circuits.md':'review-c15.md'}
for p,link in targets.items():
    s=p.read_text();assert 'C15 최신' not in s
    h,sep,rest=s.partition('\n');p.write_text(h+'\n\n'+notice+f'[변경·검증·미완료]({link}). 아래 날짜별 기록은 이전 판본의 이력이다.\n'+rest)

p=K/'support/docs/module-pinmap.md';s=p.read_text()
changes={
'| 2 | 27 | UI_INT_N | 입력 | 버튼 공통 인터럽트 / sleep wake | RTC GPIO2; 외부10k 풀업, active-low |':'| 2 | 27 | PANEL_BUTTON_N | 입력 | 버튼1 직접 인터럽트 / deep-sleep wake | R13 10k 풀업, R14 1k/C16 100nF; active-low |',
'| 21 | 41 | HOST_PPS_3V3 | 입력 | GNSS PPS | 1.8V 레벨 변환; RTC IO |':'| 21 | 41 | PANEL_BUTTON2_N | 입력 | 버튼2 직접 인터럽트 / deep-sleep wake | R17 10k 풀업, R18 1k/C18 100nF; active-low |',
'| 41 | 18 | DISP_SCK_HOST | 출력 | 화면 소프트웨어 SPI SCK | R75 33Ω 선택 실장; SD/LoRa SPI와 분리 |':'| 41 | 18 | HOST_PPS_3V3 | 입력 | GNSS PPS | U14 레벨 변환 출력; R75 DNP로 J12.3 관측 선택. 화면 SCK 해제 |',
'| 18 | GPIO41 | DISP_SCK_HOST |  |':'| 18 | GPIO41 | HOST_PPS_3V3 | GNSS PPS 입력 |',
'| 27 | GPIO2 | UI_INT_N |  |':'| 27 | GPIO2 | PANEL_BUTTON_N | 버튼1 RTC 입력 |',
'| 41 | GPIO21 | HOST_PPS_3V3 |  |':'| 41 | GPIO21 | PANEL_BUTTON2_N | 버튼2 RTC 입력 |',
'주소는 **0x20**이다. LED/버튼/리셋/부저 설정은 이 표로 찾는다. 버튼은 MCU에 개별 직결하지 않고 **공통 INT → ESP32 GPIO2 / RAK 패드27**로 깨운 뒤 두 입력을 읽어 구분한다.':'주소는 **0x20**이다. LED/리셋/부저 설정은 아래 표를 따른다. **버튼1/2는 ESP32 GPIO2/21에 직결**하며 U15 INT는 NC다. 버튼 읽기·깨우기에 I²C가 필요하지 않다.',
'| P04 | 8 | PANEL_BUTTON_N | 입력 | 버튼1 | 0=눌림; INT 발생 |':'| P04 | 8 | UI_SPARE_P04 | 입력 | 예비 | R60 10k 풀다운 |',
'| P05 | 9 | PANEL_BUTTON2_N | 입력 | 버튼2 | 0=눌림; INT 발생 |':'| P05 | 9 | UI_SPARE_P05 | 입력 | 예비 | R82 10k 풀다운 |',
'| P16 | 19 | NC | 미사용 | 예비 | GPIO45로 전원 제어 이동 |':'| P16 | 19 | UI_SPARE_P16 | 입력 | 예비 | R83 10k 풀다운 |',
'| P17 | 20 | NC | 미사용 | 예비 | TCA4307 삭제 |':'| P17 | 20 | UI_SPARE_P17 | 입력 | 예비 | R84 10k 풀다운 |',
'화면 미실장 시41, CAN/화면 모두 미선택 시38/42는 재사용 검토 가능하다.':'GPIO41은 PPS로 사용한다. CAN/화면 모두 미선택 시38/42는 재사용 검토 가능하다.',
'P12–P14는 화면용, P15/P16/P17은 예비다.':'P12–P14는 화면용, P04/P05/P15/P16/P17은 예비다.',
'C14 현재 실장 구분':'C15 현재 실장 구분',
'보류되어 C14와 일치하지 않는다':'보류되어 C15와 일치하지 않는다',
'C14 Qwiic 복구:':'C15 Qwiic 복구:',
}
for a,b in changes.items():assert a in s,a;s=s.replace(a,b)
s=s.replace('R57, R60, U4, U15','R57, R60, R82, R83, R84, U4, U15')
p.write_text(s)

p=K/'support/docs/ui-can.md';s=p.read_text().replace('C14','C15')
start=s.index('## 버튼 인터럽트와 저전력 깨우기');end=s.index('## LED와 확장 포트')
s=s[:start]+'''## 버튼 인터럽트와 저전력 깨우기

두 외장 버튼은 J3/J4 → U4 USBLC6-2SC6 → 기존 직렬1k/100nF 및10k풀업 → **ESP32 GPIO2/21**에 직결한다. U15 INT(1)는 NC이며 MCU 버튼 입력에서 완전히 분리했다. 두 버튼 모두 눌림=LOW다. GNSS PPS는GPIO21에서GPIO41로 이동했고, PPS 입력을 화면 클럭으로 설정하지 않는다.

[ESP32-S3 EXT1](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/system/sleep_modes.html)의 `BIT64(2) | BIT64(21)` / ANY_LOW로 두 버튼 각각 깊은 절전 깨우기가 가능하다. GPIO2/21은 RTC IO이며 기존 외부풀업을 유지한다. 실물 wake/debounce 검증은 후속이다.

새 보드 첫 부팅 순서:

1. GPIO2/21을 입력으로 설정하고 디바운스를 적용한다. 인터럽트에서는 알림만 보내고 SD 종료 등 긴 작업은 태스크에서 처리한다. 버튼 읽기에 I²C는 필요하지 않다.
2. GPIO45는10k풀다운으로 부트 LOW를 유지한다. UI 사용 전 HIGH로 올려 Qwiic/UI 풀업을 공급하고 SDA9/SCL40을 초기화한다.
3. U15 주소0x20. Output0(0x02)=0x00, Output1(0x03)=0x02를 방향 설정 전에 쓴다. LED/부저EN은LOW, GNSS reset LOW, BNO reset 해제HIGH다.
4. Configuration0(0x06)=0x30, Configuration1(0x07)=0xFC, Polarity0/1=0x00 유지. P04/P05는 이제 버튼이 아닌 저항으로 정의된 예비 입력이다. P16/P17도10k풀다운이 있다.
5. 절전 직전 두 버튼이 해제된 HIGH 상태인지 확인하고 EXT1 ANY_LOW를 설정한다. wake 원인은RTC핀 상태로 판별하고 누름/해제 디바운스를 적용한다. U15가 유지한 출력 래치를 무조건 초기화해 BNO/GNSS를 리셋하지 않는다.

기존 시험기 코드는 변경하지 않았다. 위 절차와 PPS41은 새PCB 포팅 계약이며 현장 시험 완료 상태가 아니다.

'''+s[end:]
s=s.replace('| P04/P05 | 8/9 | 버튼1/2 | 입력, 눌림LOW |','| P04/P05 | 8/9 | 예비 입력 | R60/R82 각10k풀다운 |').replace('| P16/P17 | 19/20 | 예비 미연결 | GPIO45 직접 전원 제어/TCA4307 삭제 후 비어 있음 |','| P16/P17 | 19/20 | 예비 입력 | R83/R84 각10k풀다운 |')
s=s.replace('확장칩 자체는+3V3에 남아 버튼 INT를 유지한다.','버튼은GPIO2/21 직결이므로 이 버스의 OFF/장애와 무관하게 읽고 깨울 수 있다. 확장칩의 LED·부저·리셋 제어 통신은 여전히 UI 버스 상태에 영향을 받는다.')
s=s.replace('| 버튼 공통INT | 2 | 27 |','| 버튼1 / 버튼2 직접 입력 | 2 / 21 | 27 / 41 |').replace('| GNSS TX/RX/PPS | 43/44/21 | 7/6/41 |','| GNSS TX/RX/PPS | 43/44/41 | 7/6/18 |').replace('| 화면용SCK 예약 | 41 | 18 |','| J12.3 PPS 관측 | 41 (입력) | 18; R75 기본DNP |')
s=s.replace('이전 버전의 회로/부품/검증 기록은 [수정 전 문서](../reports/review-c15/before/docs/kicad/support/docs/ui-can.md)에 보존했다.','직전 C14 기록은 [수정 전 문서](../reports/review-c15/before/docs/kicad/support/docs/ui-can.md)에 보존했다.')
p.write_text(s)

for name in ['connectors.md','j12-test-pads.md']:
 p=K/'support/docs'/name;s=p.read_text().replace('3=DISP_SCK','3=PPS_MON');
 if name=='connectors.md':s=s.replace('· C14 ·','· C15 ·').replace('무배선 C14다','무배선 C15다')
 p.write_text(s)
p=K/'support/docs/expansion-selection.md';s=p.read_text();s=s.replace('Qwiic P16 전원/P17 버스 EN 순서 적용','GPIO45 전원 재인가 적용; TCA4307 제거, UI/Qwiic 공유 상태')
s=s.replace('| SPI e-paper / Sharp Memory LCD | R73/R74=0Ω, R75=33Ω, R76=0Ω, J12 | R71/R72, NMEA CAN부 | SCK41/MOSI38/CS42 소프트웨어 SPI. SD 전용 SPI2와 LoRa SPI3 유지 |','| SPI e-paper / Sharp Memory LCD | 후속 재설계 | 기존 GPIO41 SCK 예약 해제 | C15부터 GPIO41은 GNSS PPS 입력. 현재 J12는 완성된 SPI 화면 인터페이스가 아님 |')
p.write_text(s)
p=K/'README.md';s=p.read_text().replace('C14,195개 부품','C15,198개 부품').replace('C14,100×62mm 임시 외곽,4층,180개','C15,100×62mm 임시 외곽,4층,183개').replace('최신 C14 CAD와 불일치','최신 C15 CAD와 불일치');p.write_text(s)
p=K/'support/README.md';s=p.read_text().replace('C14','C15').replace('180개 풋프린트','183개 풋프린트').replace('회로195개','회로198개').replace('미배선418','미배선423').replace('현재 연결·부품·보존 검사426개','현재 연결·부품·보존 검사').replace('USB ESD U21/C70을 추가했다.','버튼GPIO2/21 직결·PPS41·미사용입력 풀다운을 반영했다.');p.write_text(s)

p=K/'support/reports/module-pinmap.json';d=json.loads(p.read_text())
gpio={2:('PANEL_BUTTON_N','버튼1 직접 인터럽트 / deep-sleep wake','R13 10k 풀업, R14/C16 필터; active-low'),21:('PANEL_BUTTON2_N','버튼2 직접 인터럽트 / deep-sleep wake','R17 10k 풀업, R18/C18 필터; active-low'),41:('HOST_PPS_3V3','GNSS PPS','U14 출력; J12.3은 R75 DNP를 통한 관측용. 화면 SCK 예약 해제')}
for row in d['gpio_rows']:
 if row['gpio'] in gpio:
  net,role,note=gpio[row['gpio']];row.update(net=net,direction='입력',role=role,note=note)
for row in d['module_pad_rows']:
 if row[0] in [27,41,18]:row[2]=gpio[{27:2,41:21,18:41}[row[0]]][0]
pulls={'P04':'R60','P05':'R82','P16':'R83','P17':'R84'}
for row in d['expander_rows']:
 if row[0] in pulls:row[2:]=['UI_SPARE_'+row[0],'입력','예비 포트',pulls[row[0]]+' 10k 풀다운']
for r in ['R82','R83','R84']:d['board_by_ref'][r]='main'
d['spare_expander_ports']=['P04','P05','P15','P16','P17']
d['unpopulated_function_gpio']={'athlete_without_display':[38,42],'coach':[1]}
d['review_c15']={'revision':'C15','buttons':[2,21],'pps':41,'u15_int':'NC','new':['R82','R83','R84'],'reused':'R60 P04 pull-down','firmware':'not modified','battery_temperature':'undecided; TP4054 retained','usb':'development USB19/20; J1 shared GNSS probe only'}
d['netlist_sha256']=hashlib.sha256((K/'support/reports/review-c15/netlist.xml').read_bytes()).hexdigest();d['doc_sha256']=hashlib.sha256((K/'support/docs/module-pinmap.md').read_bytes()).hexdigest()
p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
# connector CSV is held. Its JSON companion receives only the authorized pin-role change.
p=K/'support/reports/connector-pinmap.json';s=p.read_text().replace('DISP_SCK','PPS_MON');d=json.loads(s);d['review_c15']={'J12.3':'PPS observation through DNP R75; not display SCK','J3':'button1 -> GPIO2','J4':'button2 -> GPIO21','J1':'GNSS-shared observation pads; use USB J2 for development'};p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
print('C15 pinmap and project records synchronized; held files not written.')
