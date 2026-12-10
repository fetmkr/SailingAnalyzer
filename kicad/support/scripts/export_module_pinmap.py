#!/usr/bin/env python3
"""Document current netlist and manufacturer module exposure; no CAD mutation."""
from pathlib import Path
import xml.etree.ElementTree as ET
import hashlib,json,re
R=Path(__file__).resolve().parents[2]
t=ET.parse(R/'support/reports/support-netlist.xml').getroot()
comp={x.get('ref'):x for x in t.findall('components/comp')}
pins={};exp={}
for net in t.findall('nets/net'):
 for p in net.findall('node'):
  ref=p.get('ref');num=int(p.get('pin')) if p.get('pin','').isdigit() else None
  if ref=='U1':pins[num]={'name':p.get('pinfunction'),'net':net.get('name').rsplit('/',1)[-1]}
  if ref=='U15':exp[num]=net.get('name').rsplit('/',1)[-1]
assert set(pins)==set(range(1,45))
padmap={0:24,1:26,2:27,4:29,9:28,10:30,11:31,12:32,13:33,14:34,17:40,18:39,19:2,20:3,21:41,33:4,34:5,35:8,36:9,37:10,38:11,39:12,40:13,41:18,42:19,43:7,44:6,45:23,46:25}
external={
 0:('MCU_BOOT_N','입력','부트/다운로드 선택','10k 풀업; 일반 사용자 버튼과 별개'),
 1:('VBAT_ADC','입력','배터리 전압 측정','MCP6002 A → ADC1_CH0; 330k/100k, Vbat=4.3×Vadc; 경기정만 실장'),
 2:('UI_INT_N','입력','버튼 공통 인터럽트 / sleep wake','RTC GPIO2; 외부10k 풀업, active-low'),
 9:('UI_SDA','양방향 OD','UI I²C1 SDA / 기존 OLED / Grove 입력','기존 화면 SDA9 복원; RAK28. Grove는 U19로 분리'),
 10:('SD_MISO','입력','microSD SPI2 MISO','기존 펌웨어 핀 유지; GPIO matrix'),
 11:('SD_MOSI','출력','microSD SPI2 MOSI','기존 펌웨어 핀 유지; GPIO matrix'),
 12:('SD_CS_N','출력','microSD SPI2 CS','active-low; 기존 펌웨어 핀 유지'),
 13:('SD_SCK','출력','microSD SPI2 SCK','20MHz 초기값; 기존 펌웨어 핀 유지'),
 14:('BNO_INT_N','입력','BNO086 데이터 인터럽트','active-low; RTC IO'),
 17:('BNO_SDA','양방향 OD','BNO086 전용 I²C SDA','I²C0 400kHz / 0x4A; 2.2k 풀업'),
 18:('BNO_SCL','출력 OD','BNO086 전용 I²C SCL','I²C0; clock stretching; 2.2k 풀업'),
 19:('USB_DM','양방향','USB D−','내부 J2에서 USB_DM 직접 연결; 개발·복구용'),
 20:('USB_DP','양방향','USB D+','내부 J2에서 USB_DP 직접 연결; 전원 선택과 별도'),
 21:('HOST_PPS_3V3','입력','GNSS PPS','1.8V 레벨 변환; RTC IO'),
 38:('MCU_GPIO38','출력','CAN TX 또는 화면 MOSI','R71=CAN / R73=화면. 둘 중 하나만 실장'),
 39:('BUZZ_PWM','출력','PAM8904E DIN / 부저 PWM','LEDC 등 PWM; 기본 JTAG MTCK 재설정'),
 40:('UI_SCL','출력 OD','TCA9535 I²C1 SCL','4.7k 풀업; 기본 JTAG MTDO 재설정'),
 41:('DISP_SCK_HOST','출력','화면 소프트웨어 SPI SCK','R75 33Ω 선택 실장; SD/LoRa SPI와 분리'),
 42:('MCU_GPIO42','선택','CAN RX 입력 또는 화면 CS 출력','R72=CAN / R74=화면. 둘 중 하나만 실장'),
 43:('HOST_TX_3V3','출력','MCU UART1 TX → GNSS RX','기존 시험기 TX43 유지; 1.8V 레벨 변환; J1 패드3'),
 44:('HOST_RX_3V3','입력','GNSS TX → MCU UART1 RX','기존 시험기 RX44 유지; 1.8V 레벨 변환; J1 패드4')}
for gpio,(net,*_) in external.items():assert pins[padmap[gpio]]['net']==net,(gpio,net,pins[padmap[gpio]])
internal={3:('입력','SX1262 SPI3 MISO'),4:('출력','SX1262 ANT_SW 전원'),5:('출력','SX1262 SPI3 SCK'),6:('출력','SX1262 SPI3 MOSI'),7:('출력','SX1262 SPI3 NSS'),8:('출력','SX1262 NRESET'),47:('입력','SX1262 DIO1'),48:('입력','SX1262 BUSY')}
memory={26:'SPICS1',27:'SPIHD',28:'SPIWP',29:'SPICS0',30:'SPICLK',31:'SPIQ',32:'SPID'}
rows=[]
for gpio in list(range(22))+list(range(26,49)):
 pad=str(padmap.get(gpio,'—'))
 if gpio in external:
  net,direction,role,note=external[gpio]
 elif gpio in internal:
  direction,role=internal[gpio];net='모듈 내부';note='외부 배정 금지'
  if gpio==3:note+='; JTAG 소스 스트랩 겸용'
  if gpio==4:pad='29 (NC)';note+='; 외부29번 사용 금지'
 elif gpio in [15,16]:net='—';direction='—';role='RAK3112 외부 미노출';note='사용 가능한 여유 핀으로 계산하지 않음'
 elif gpio==9:net='NC';direction='미사용';role='여유 GPIO';note='RTC IO / ADC1_CH8 여유; MCP6002 B는 TP2까지만 연결'
 elif gpio in memory:net='모듈 내부';direction='—';role='Flash/PSRAM SPI0/1';note=memory[gpio]+'; 외부 미노출'
 elif gpio in range(33,38):net='NC';direction='—';role='메모리 구성으로 사용 불가';note='패드에 GPIO 이름이 있어도 연결 금지';pad+=' (NC)'
 elif gpio in [45,46]:net='NC';direction='미사용';role='스트랩 핀 보존';note='부팅 조건 확인 없이 추가 배정 금지'
 else:raise AssertionError(gpio)
 rows.append({'gpio':gpio,'rak_pad':pad,'net':net,'direction':direction,'role':role,'note':note,'rtc':gpio<=21})
assert len(rows)==45
modules=[
 ('MCU·LoRa·Wi-Fi·BLE','RAK3112 MHF4형','1','U1','MHF4형을 현재 작업 기준으로 채택. 정확한 주문 품번은 미정'),
 ('GNSS','Telit SE868SY-D / SE868SYD160T001000','1','U10','기본 수신기 확정; 표준1.8V형, 기존 UART1 TX43/RX44 유지'),
 ('GNSS 안테나','L1/L5 칩 안테나 · 품번 미정','1','AE1','방식 확정; PCB에는 영역만 예약, 제조사 정합/keepout 후속; 기존 패치 라이브러리 보존'),
 ('IMU','BNO086 칩','1','U2','직접 실장; 전용 I²C0 SDA17/SCL18,400kHz/0x4A,INT14'),
 ('IMU 크리스털','ABS07-32.768KHZ-T','1','Y1','주변회로 제안'),
 ('부저','Mallory PT-2040PQ','1','BZ1','확정'),
 ('부저 드라이버','PAM8904EGPR','1','U3','확정; EP13 연결 미확인'),
 ('GPIO 확장','TCA9535PWR','1','U15','현재 회로 제안; I²C1 0x20'),
 ('버튼','IP68 외장 패널형, 순간동작 NO','2','J3 / J4','개수·형태·인터럽트 요구 확정; 상세 MPN 미선정'),
 ('LED','단색 독립 on/off','4','D1–D4','방식·개수 확정; 색상·패키지·MPN 미선정'),
 ('NMEA2000 CAN','ISO1042DWVR','1','U16','코치보트형만 실장; IC는 회로 제안; ESP32 내장 TWAI'),
 ('CAN 버스측5V','RECOM R-78E5.0-0.5','1','U17','코치보트형만 실장; CAN측 전용, 본체 급전용 아님'),
 ('배터리','18650 리튬이온 1S1P','1','BT1 / J5','PCB 밖 하부, 경기정만; J5 JST-PH S2B-PH-SM4-TB(LF)(SN), 케이블 PHR-2; 셀 모델·용량 미선정'),
 ('충전 / PowerPath','TP4054-42-SOT235 + RAK19007 방식','1세트','U7 / D8–D12 / Q6','TP4054·RAK 전환 방식 사용자 확정; 2.7kΩ 약298mA 계산; 솔라5V/max5.5V Voc; 코치보트 미실장'),
 ('배터리 내장 보호','보호18650 내장 PCM','0','BT1에 포함','보드 보호부 삭제; 별도 구매/실장 없음'),
 ('시스템3.3V','TPS63070RNMR','1','U8','두 모델 공통; TPS63070 유지 확정; Q1 공식 품번 미확인'),
 ('GNSS1.8V','TPS7A2018PDBVR','1','U11','기존 GNSS 주변회로'),
 ('GNSS 레벨 변환','SN74AXC1T45DCKR','3','U12–U14','UART TX/RX와 PPS; 고정 방향'),
 ('내부 USB 서비스','JST GH4 고정 극성','1','J2','1=5V,2=D-,3=D+,4=GND; 포고 전단 삭제; 보호회로를 갖춘 외부 포트 아님'),
 ('버튼 ESD','USBLC6-2SC6','1','U4','두 채널을 버튼 하나씩 사용'),
 ('CAN 보호','SS14-E3/5AT + SMBJ16CA-E3/52 + PESD1CAN,215','각1','D5–D7','코치보트형만 실장; 상세 보호/필터는 회로 제안'),
 ('로컬 기록 저장','microSD 카드 + 소켓','1세트','J9','SPI2 전용 연결 및 풀업 반영; Hirose DM3D-SF 소켓/풋프린트 반영; 전원 차단부 미정'),
 ('배터리 ADC 버퍼','MCP6002T-I/SN','1','U5','MCP6002 사용자 선정; SOIC8은 설계 선택. A→GPIO1, B예비→TP2; 3.3V, 경기정만 실장')]
modules += [('테스트 확장','PCB 표면 패드2×4 / 2.54mm','0','J12','구매 없음; 기존8개 연결 보존; R73–R76 기본 미실장'),('Grove 전원·버스','TPS22919DCKR + TCA4307DGKR','각1','U18 / U19 / J13','3.3V 전원 리셋·I²C 분리 회로; 실기 검증 전'),('GNSS 외부 RF 선택','Hirose U.FL-R-SMT-1(80)','1','J14 / R81','기본 DNP; R43 제거 후 선택. 능동 안테나 바이어스 미포함')]
port_roles={0:'LED1',1:'LED2',2:'LED3',3:'LED4',4:'버튼1',5:'버튼2',6:'부저 EN1',7:'부저 EN2',8:'GNSS reset 제어',9:'BNO086 RESET_N',10:'화면 DC',11:'화면 RESET_N',12:'화면 BUSY',13:'예비 포트',14:'Grove 전원 EN',15:'Grove 버스 EN'}
port_rows=[]
for i in range(16):
 p=4+i if i<8 else 13+i-8;name=f'P{i//8}{i%8}';net=exp[p];direction='입력' if i in [4,5,12,13] else '출력'
 note='1=켜짐, 0=꺼짐' if i<4 else '0=눌림; INT 발생' if i in [4,5] else '초기0; 기존 풀다운' if i in [6,7,8] else '초기1; 기존10k 풀업' if i==9 else '10k 풀다운; BUSY 극성은 패널별' if i==12 else '10k 풀다운; 예비 입력, J12 연결 없음' if i==13 else '10k 풀다운; latch0 설정 후 출력 전환'
 port_rows.append([name,p,net,direction,port_roles[i],note])
assert exp[1]=='UI_INT_N' and exp[22]=='UI_SCL' and exp[23]=='UI_SDA'
def table(head,rs):return '| '+' | '.join(head)+' |\n|'+ '|'.join(['---']*len(head))+'|\n'+''.join('| '+' | '.join(str(c).replace('|','/') for c in row)+' |\n' for row in rs)
assembly_rows=[
 ['MCU/GNSS/IMU/SD/UI/부저','실장','실장','기존 핀 배정 유지'],
 ['TPS63070 / GNSS LDO','실장','실장','TPS63070 유지 확정; GNSS1.8V 유지'],
 ['18650 / TP4054 / 셀 보호 / 솔라 / 배터리 측정','실장','미실장','코치보트 전원은 충전 IC를 경유하지 않음'],
 ['NMEA 커넥터 / CAN / CAN 보호 / 버스측 전원','미실장','실장','기존 CAN GPIO38/42 배정은 유지'],
 ['NMEA 본체용 절연5V / USB 입력 선택','미실장','추가 설계','품번·주변회로 미정; 현재 CAD에 없음'],
 ['내부 USB J2 / 개발·복구','선택','선택','고정 극성 5V/D-/D+/GND; 코치보트 입력 선택 후속']]
md='''# 경기정·코치보트 모듈 목록과 ESP32 전체 핀맵

**단일 PCB:** GNSS/RF/1.8V/변환 포함 메인 한 프로젝트. J7/J15 삭제, BNO086 중앙. [통합 배치 기록](unified-board.md).

**2026-12-08 전원:** TP4054 + RAK19007 전환 회로 반영. [제조사 대조·한계](tp4054-rak19007.md). J6=Qi 안정화5V 또는 솔라 GH2, NTC 제거; 통합 PCB에 배치, Qi 수신부/코일/배터리는 외부 하부. GPIO 배정은 유지.

**2026-12-08 선택 회로 반영:** UI SDA9 복원, CAN/화면 0Ω 선택, Grove 전원·버스 분리, 외부 GNSS RF 옵션이 실제 회로에 추가됐다. PCB 배치는 반영했고 펌웨어 적용·실물 검증은 후속이다. [실장 선택표·커넥터](expansion-selection.md).

2026-12-08 현재 KiCad 통합 회로 기준. **RAK3112 MHF4형 / ESP32-S3 / 16MB Flash / 8MB PSRAM** 작업 기준이다(사용자 2026-12-07: “일단 mhf4 로 생각하자”). RAK 또는 Seeed 모듈을 쓴다는 결정은 유지하며, Seeed에 이 핀맵을 그대로 적용하지 않는다. 아래 방향은 ESP32 기준이다. **GPIO 번호와 RAK 모듈 물리 패드 번호는 서로 다르다.**

**현재 연결:** GNSS UART1은 기존 시험기의 TX43/RX44를 유지한다. BNO086은 전용 I²C0 SDA17/SCL18와 INT14, SD는 기존 SPI2 MISO10/MOSI11/CS12/SCK13, LoRa는 내부 SPI3다. UI는 별도 I²C1 SCL40/SDA9, 콘솔은 USB19/20이다. GPIO1/ADC1_CH0은 MCP6002 A 배터리 버퍼 입력이며 330k/100k 분압으로 Vbat=4.3×Vadc다. B채널은 R22로 입력을 정의한 예비 버퍼와 TP2까지만 연결하고 GPIO9는 UI SDA로 복원했다. SD 논리 카드 접점과10k 풀업을 회로에 추가했으며 물리 소켓은 Hirose DM3D-SF로 반영했으며 전원 차단부는 후속 설계다. 버스 번호는 새 PCB 펌웨어 적용 계약이며 실제 보드에 배포한 상태는 아니다.

## 모델별 실장 구성

**2026-12-07 사용자 결정:** TPS63070 유지. 경기정은 배터리·충전/보호를 사용하고 NMEA부를 미실장한다. 코치보트는 NMEA부를 사용하고 배터리·충전/보호를 전부 미실장한다. GNSS 포함 한 PCB다. 경기정/코치보트 실장 변형 상세는 후속이다. 아래는 실장 계획이며 현재 CAD의 실제 DNP 상태나 제조용 BOM을 바꾼 결과가 아니다.

'''+table(['기능 블록','경기정형','코치보트형','상태/조건'],assembly_rows)+'''
코치보트의 새 경로는 NMEA → 보호/필터 → 절연5V → USB와 입력 선택/역류 차단 → TPS63070 → 3.3V다. NMEA5V와 PC USB5V를 직접 묶지 않는다. NMEA 우선·USB 단독 정비는 권장 동작이며 입력 선택 IC와 실제 회로는 미구현이다. GNSS1.8V LDO와 USB D−19/D+20 배정은 유지한다. [최신 전원 구성](support-circuits.md#tps63070-유지-확정과-두-실장-구성--2026-12-07), [전원 연결도](diagrams/power-flow.mmd).

## 모듈과 주요 부품

R/L/C까지 포함한 원본은 [현재 CAD 전체 BOM](../reports/support-bom-review.csv), 회로는 [11장 A4 PDF](../preview/support-circuits.pdf)다. 둘은 실장 변형·코치보트 본체 급전 반영 전의 회로를 보여 준다. 아래 수량은 해당 모델에 실장할 때의 수량이며, “확정”과 “회로 제안”은 별개다.

'''+table(['역할','부품/모듈','수량','참조번호','선정 상태'],modules)+'''
LoRa SX1262와 Wi-Fi/BLE는 RAK3112 내부 기능이다. 별도 LoRa 모듈이나 ESP32 칩을 중복 추가하는 구성이 아니다. LoRa 나이티놀 휩 안테나는 검토 방향이며 상세 사양/품번은 아직 없다.

## ESP32-S3 전체 GPIO

칩의 GPIO는 **0–21과26–48, 총45개**다. GPIO22–25는 존재하지 않는다. RTC IO는0–21이며, 실제 모듈 외부 접근 가능성과 현재 사용 여부는 아래를 따른다. SPI/UART/I²C/TWAI는 표시된 대체 기능 또는 GPIO matrix 설정을 사용한다. [Espressif GPIO 문서](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/gpio.html), [ESP32-S3 데이터시트 v2.2, IO MUX와 스트랩](https://documentation.espressif.com/esp32-s3_datasheet_en.pdf).

'''+table(['GPIO','RAK 패드','회로 net','방향','현재 용도','제약'],[[r['gpio'],r['rak_pad'],r['net'],r['direction'],r['role'],r['note']] for r in rows])+'''
내부 LoRa 연결과 모듈 노출/NC 구분은 [RAK3112 제조사 표](https://docs.rakwireless.com/product-categories/wisduo/rak3112-module/datasheet/)와 대조했다. GPIO15/16은 외부 노출이 없다는 사실만 확인했으며, 내부 미사용이라고 추정하지 않는다. GPIO26–32의 상세 메모리 칩 배선은 임의로 추가하지 않고 메모리 예약 영역으로 표시했다.

## RAK3112 물리 패드 1–44

전원·접지·RF·RESET·NC를 포함한다. MHF4형 기준으로 패드15·37은 NC다. LoRa·Wi-Fi/BLE 안테나는 모듈의 MHF4 커넥터에 연결한다. CAD 풋프린트가 회전돼 있어도 패드 번호는 유지한다. 임의의 좌우 배치도 대신 번호와 신호 대응을 사용한다.

'''
padrows=[]
for p in range(1,45):
 d=pins[p];net=d['net'];raw=d['name'];note=''
 if p in [1,43,44]:name='NC';net='미연결';note='연결 금지'
 elif p in [4,5,8,9,10]:name='GPIO'+str({4:33,5:34,8:35,9:36,10:37}[p])+' / NC';net='미연결';note='16MB 메모리 구성에서 사용 불가'
 elif p==29:name='GPIO4 / NC';net='미연결';note='내부 ANT_SW; 외부 사용 금지'
 elif p in [23,25]:name='GPIO'+str(45 if p==23 else 46);net='미연결';note='스트랩; 현재 미사용'
 elif p==28:name='GPIO9';note='기존 OLED SDA9 복원; UI I²C1 / Grove 호스트 SDA'
 elif p in [14,16,22,35,36,38,42]:name='GND'
 elif p in [20,21]:name='VDD';note='3.3V 시스템 전원'
 elif p==17:name='RESET';note='MCU reset; J1 패드6'
 elif p in [15,37]:name='RF_WIFI / NC' if p==15 else 'RF_LORA / NC';net='미연결';note='MHF4형: 외부 RF 패드 연결 금지'
 elif p in [2,3]:name='USB_D−' if p==2 else 'USB_D+'
 else:name='GPIO'+str(next(g for g,v in padmap.items() if v==p))
 if p in [11,19]:note='CAN 또는 화면 SPI 선택; R71/R72와 R73/R74 동시 실장 금지'
 if p==26:note='MCP6002 A → GPIO1/ADC1_CH0; 330k/100k, Vbat=4.3×Vadc; 경기정만 실장'
 padrows.append([p,name,net,note])
md+=table(['모듈 패드','제조사 신호','현재 연결','비고'],padrows)
md+='''
## TCA9535 확장 핀 전체

주소는 **0x20**이다. LED/버튼/리셋/부저 설정은 이 표로 찾는다. 버튼은 MCU에 개별 직결하지 않고 **공통 INT → ESP32 GPIO2 / RAK 패드27**로 깨운 뒤 두 입력을 읽어 구분한다.

'''+table(['포트','IC 핀','회로 net','방향','기능','동작'],port_rows)+'''
제어·전원 핀:1=INT,2=A1,3=A2,12=GND,21=A0,22=SCL,23=SDA,24=VCC. 주소핀 A0/A1/A2는 모두GND, VCC=3.3V다. [TCA9535 제조사 데이터시트](https://www.ti.com/lit/ds/symlink/tca9535.pdf).

## 사용 시 필요한 조건

- 배터리 ADC: MCP6002 A, 330k/100k 0.1%·10nF 입력, 1kΩ 출력 분리·100nF ADC 필터. 2.5dB 감쇠/보정·평균화를 새 PCB 펌웨어에 적용하고 전원 정착 후 10ms 이상 기다린다. 기존 개발보드의 분압계수0.6은 그대로 보존했으며 새 PCB는100/430을 별도 설정해야 한다. 3.3V가 꺼지면 Q1/Q2로 배터리 측정 입력을 차단한다. 실물 기동·차단·정확도 검증은 남아 있다.

- microSD: SPI2와 GPIO10–13은 기존 코드 기준으로 복구했다. J9은 Hirose DM3D-SF 소켓이다. 카드 감지 접점9/10은 표시하고 NC로 유지했다. 감지 GPIO 배정, 전원 차단·역급전 방지와 순간 쓰기 전류 검증은 남아 있다.
- 버튼 wake: 슬립 중 확장칩3.3V 유지, INT10k 풀업, EXT1 낮은 레벨 깨우기 설정. 설정 순서와 latch 초기값은 [UI/CAN 문서](ui-can.md#버튼-인터럽트와-저전력-깨우기)를 따른다.
- GPS는 현재UART+PPS다. UI I²C 버스 공유로 두 GPIO를 줄일 수 있으나 Telit 펌웨어/프로토콜과 양방향1.8V 변환 검증이 선행돼야 한다.
- GPIO39는 부저,40은 UI SCL,41은 화면 SCK,38/42는 CAN 또는 화면 선택이다. UART0 디버그는 해제하고 기존 USB Serial/JTAG 콘솔을 유지한다. J1의3/4번은 GNSS UART1 TX43/RX44 시험 접점이다.
- 이번 확장 배정에서 일반 여유 GPIO는0개다. 화면 미실장 시41, CAN/화면 모두 미선택 시38/42는 재사용 검토 가능하다. GPIO45/46은 스트랩 조건부이며 P12–P14와 P16/P17은 화면/Qwiic, P15는 예비다. 추가 MCU 직결 INT가 필요한 센서는 별도 재배정이 필요하다.
- BNO I²C0는 clock stretching과 SHTP 패킷 처리가 필요하다. H_INTN에 따라 태스크가 읽으며 기존 MPU-9250 레지스터 드라이버를 그대로 쓰지 않는다. UI I²C1과 컨트롤러를 분리한다.
- 기존 펌웨어의 코어1 수집, 최대1MiB PSRAM 링버퍼, 코어0 SD writer를 재사용한다. 이 문서는 새 PCB 회로 배정이며 드라이버 이식·목표 보고율·절전 동작 실기 검증 완료를 뜻하지 않는다. CAN 논리측 대기전류와 PAM EP13 미확인은 유지한다.

'''
# Ensure every named reference in the primary inventory exists; alternatives and
# external physical buttons remain explicitly unselected.
for ref in ['U1','U2','U10','U11','U12','U13','U14','U3','BZ1','U15','U16','U17','U6','U7','U8','J2','U4','Q3','Q4','Y1','BT1','J3','J4','D1','D2','D3','D4','D5','D6','D7','AE1','U5','Q1','Q2','TP2']:assert ref in comp,ref
board_by_ref={r:'main' for r in comp}
md+='\n## 보드별 회로 부품\n\n'+table(['보드','참조번호'],[[b,', '.join(r for r in comp if board_by_ref[r]==b)] for b in ('main',)])
(R/'support/docs/module-pinmap.md').write_text(md)
report={'date':'2026-12-08','board_by_ref':board_by_ref,'harness':'none; integrated on main PCB; J7/J15 removed','adc_buffer':{'part':'MCP6002T-I/SN','ref':'U5','gpio':1,'rak_pad':26,'divider_ratio':100/430,'battery_multiplier':4.3,'spare_B':'R22 input / TP2 output; GPIO9 is UI SDA','assembly':'athlete only'},'scope':'Current CAD: MCP6002 ADC; BNO dedicated I2C0; SD SPI2; LoRa SPI3; UI I2C1; USB console','gpio_count':len(rows),'module_pad_count':len(padrows),'expander_port_count':len(port_rows),'connected_gpio_crosschecks':len(external),'netlist_sha256':hashlib.sha256((R/'support/reports/support-netlist.xml').read_bytes()).hexdigest(),'doc_sha256':hashlib.sha256(md.encode()).hexdigest(),'gpio_rows':rows,'module_pad_rows':padrows,'expander_rows':port_rows,'module_rows':modules,'free_gpio':[],'conditional_gpio':[45,46]}
report.update({'assembly_variant_rows':assembly_rows,'assembly_status':'Selection links DNP implemented; full population variants and coach supply pending','regulator_decision':'TPS63070 retained; no official TPS63070-Q1 found','pcb_partition':'single integrated main PCB; athlete/coach population variants','usb_role':'PC firmware upload and SD data download; no host VBUS backfeed','unpopulated_function_gpio':{'athlete_without_display':[38,41,42],'coach':[1,41]}})
(R/'support/reports/module-pinmap.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print('Documented and cross-checked45 GPIOs,44 RAK pads,16 expander ports; CAD unchanged.')
