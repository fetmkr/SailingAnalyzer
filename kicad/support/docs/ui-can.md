**2026-12-12 · C31 회로 기준**　[실장표와 검증](C31/README.md) · [핀맵](module-pinmap.md)

기본 Race_I2C. BNO086은 GPIO17/18로 I²C를 쓰며 R97·R99·R8·R9 대신 R98을 넣으면 UART-SHTP를 선택할 수 있다. Qwiic은 GPIO45로 U18·U24를 제어하며 UI 풀업은 상시 3.3V다. GNSS U12는 SN74AXC4T245PWR 한 개, R39·40은 5.1kΩ이다. J2는 GCT USB4105-GF-A-120이다. 코치보트는 ISO1044BD와 MCP1792T-5002H/DB, TMR 6-2411WI 및 D13을 사용하며 Q6와 배터리·충전부를 제외한다.

**기존 PCB는 C31과 불일치한다.** 제작 전 동기화와 검증이 필요하다. U3 EP13 미확인으로 ERC 1건이 남아 U3·BZ1은 첫 실장에서 제외한다. C30 이전의 품번과 실장 지시는 이력으로만 본다.

R71·72는 코치보트에서만 실장한다. R73·74는 비운다. P04는 입력 전용이며 코치형 R106으로 LOW에 둔다. P05는 R82를 유지한다.
---

## 이전 설계 기록

# 버튼·LED·Qwiic·CAN 현재 회로 · C15 · 2026-12-09

현재 기준은 `sailing_device_main`의 C21 netlist다. 버튼2개, 단색LED4개, TCA9535, ISO1050, Qwiic 전원 리셋을 포함한다. **기존 시험기 펌웨어는 수정하지 않았다.** 아래 초기화 절차는 새 PCB용 구현 계약이다. 이전 버전의 회로/부품/검증 기록은 [수정 전 문서](../reports/review-c14/before/docs/kicad/support/docs/ui-can.md)에 보존했다. 현재 검증과 미완료 항목은 [C15](review-c14.md), 전원 계산과 공개 사례는 [C13](review-c13.md)을 따른다.

## 버튼 인터럽트와 저전력 깨우기

두 외장 버튼은 J3/J4 → U4 USBLC6-2SC6 → 기존 직렬1k/100nF 및10k풀업 → **ESP32 GPIO2/21**에 직결한다. U15 INT(1)는 NC이며 MCU 버튼 입력에서 완전히 분리했다. 두 버튼 모두 눌림=LOW다. GNSS PPS는GPIO21에서GPIO41로 이동했고, PPS 입력을 화면 클럭으로 설정하지 않는다.

[ESP32-S3 EXT1](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/system/sleep_modes.html)의 `BIT64(2) | BIT64(21)` / ANY_LOW로 두 버튼 각각 깊은 절전 깨우기가 가능하다. GPIO2/21은 RTC IO이며 기존 외부풀업을 유지한다. 실물 wake/debounce 검증은 후속이다.

새 보드 첫 부팅 순서:

1. GPIO2/21을 입력으로 설정하고 디바운스를 적용한다. 인터럽트에서는 알림만 보내고 SD 종료 등 긴 작업은 태스크에서 처리한다. 버튼 읽기에 I²C는 필요하지 않다.
2. GPIO45는10k풀다운으로 부트 LOW를 유지한다. UI 사용 전 HIGH로 올려 Qwiic/UI 풀업을 공급하고 SDA9/SCL40을 초기화한다.
3. U15 주소0x20. Output0(0x02)=0x00, Output1(0x03)=0x02를 방향 설정 전에 쓴다. LED/부저EN은LOW, GNSS reset LOW, BNO reset 해제HIGH다.
4. Configuration0(0x06)=0x30, Configuration1(0x07)=0xFC, Polarity0/1=0x00 유지. P04/P05는 이제 버튼이 아닌 저항으로 정의된 예비 입력이다. P16/P17도10k풀다운이 있다.
5. 절전 직전 두 버튼이 해제된 HIGH 상태인지 확인하고 EXT1 ANY_LOW를 설정한다. wake 원인은RTC핀 상태로 판별하고 누름/해제 디바운스를 적용한다. U15가 유지한 출력 래치를 무조건 초기화해 BNO/GNSS를 리셋하지 않는다.

기존 시험기 코드는 변경하지 않았다. 위 절차와 PPS41은 새PCB 포팅 계약이며 현장 시험 완료 상태가 아니다.

## LED와 확장 포트

| 포트 | IC 핀 | 현재 용도 | 동작 |
|---|---:|---|---|
| P00–P03 | 4–7 | LED1–4 | **HIGH=켜짐**, 각1k직렬저항, LED캐소드=GND |
| P04/P05 | 8/9 | 예비 입력 | R60/R82 각10k풀다운 |
| P06/P07 | 10/11 | PAM EN1/EN2 | 초기LOW, 기존100k풀다운 |
| P10 | 13 | GNSS HOST_RESET_HIGH | 초기LOW |
| P11 | 14 | BNO_RST_N | 초기HIGH, 기존10k풀업 |
| P12/P13/P14 | 15/16/17 | 예비 화면 DC/RESET/BUSY | 현재 화면 미사용, J12 표면 테스트 패드 |
| P15 | 18 | 예비 | R57 10k풀다운 |
| P16/P17 | 19/20 | 예비 입력 | R83/R84 각10k풀다운 |

LED 색상·패키지·광학구조/밝기는 미선정이다. 1k는 현재 설계값이며 최종LED의Vf·실외 시인성 검증을 대신하지 않는다. 사용자 인터페이스의 핵심은 연결/기록 상태이며 표시 패턴 최종 구현과는 구분한다.

## Qwiic 전원 복구

**TCA4307은 삭제했다.** U18 TPS22919 ON(3)=GPIO45/RAK23, R58=10k풀다운이다. R80=1k는QOD(5)와출력(6) 사이 방전 경로다. J13은1=GND,2=QWIIC_3V3,3=UI_SDA(GPIO9),4=UI_SCL(GPIO40)이다. R48/R49 각4.7k풀업도QWIIC_3V3에 연결된다. [TI TPS22919](https://www.ti.com/lit/ds/symlink/tps22919.pdf)와 제조사 EVM 연결을 기준으로 유지한다.

버스 읽기에 유한 timeout을 사용하고 장애 시 전송 중단→SDA/SCL 내부풀업OFF/High-Z→GPIO45 LOW→방전 확인에 필요한 대기→HIGH→센서 기동 대기→I²C 및 센서 재초기화 순서로 복구한다. 지연시간은 최종 Qwiic 보드의 출력 용량·부팅 요구로 정하며 임의 고정값을 검증된 시간으로 쓰지 않는다.

UI와 Qwiic은 데이터선/풀업을 공유하므로 **전원OFF 중에는 TCA9535도 읽지 못한다.** 버튼은GPIO2/21 직결이므로 이 버스의 OFF/장애와 무관하게 읽고 깨울 수 있다. 확장칩의 LED·부저·리셋 제어 통신은 여전히 UI 버스 상태에 영향을 받는다. 외부 센서 보드에 별도 전원이 있으면 이 전원 스위치만으로 완전 차단되지 않으므로 표준3.3V 단일급전 조건을 따른다. BNO는 별도17/18 버스와 상시3.3V에 있으며 이 스위치로 꺼지지 않는다. BNO 고장은 별도 RESET_N/드라이버 복구 대상이다. MCU 워치독만으로 외부 센서 전원 재인가가 되지는 않는다.

## MCU 핀 배정

| 기능 | ESP32 GPIO | RAK 패드 |
|---|---|---|
| 버튼1 / 버튼2 직접 입력 | 2 / 21 | 27 / 41 |
| UI/Qwiic SDA/SCL | 9/40 | 28/13 |
| Qwiic 전원ON | 45 | 23 |
| CAN TX/RX | 38/42 | 11/19 |
| BNO SDA/SCL/INT | 17/18/14 | 40/39/34 |
| GNSS TX/RX/PPS | 43/44/41 | 7/6/18 |
| SD MISO/MOSI/CS/SCK | 10/11/12/13 | 30/31/32/33 |
| 부저PWM | 39 | 12 |
| 배터리ADC | 1 | 26 |
| USB D−/D+ | 19/20 | 2/3 |
| J12.3 PPS 관측 | 41 (입력) | 18; R75 기본DNP |

38/42는 R71/R72 CAN과 R73/R74 화면 중 선택이며 동시에 실장하지 않는다. OLED 디버그는 J13 Qwiic의 SparkFun LCD-23453/주소0x3D다. 기존 펌웨어의0x3C·IMU 버스 공유와 구분한다. [전체45 GPIO/RAK44패드 표](module-pinmap.md).

## CAN 전원과 필수 주변회로

ESP32-S3 내장TWAI로 Classical CAN250kbit/s를 사용한다. ISO1050 논리측은+3V3/GND, 버스측은N2K_5V/N2K_GND다. 두 접지는 연결하지 않는다. U16 핀3 TXD←GPIO38, 핀2 RXD→GPIO42. 버스측 허용4.75–5.25V에 대해 U17의 전체 조건 오차4.85–5.15V가 들어온다.

- 입력 목표: 명목12V, 커넥터10–18V. F1 SCHURTER3403.0168.24 T1.6A → D5 STPS2H100A. D6 SMBJ26CA는F1 뒤/D5 앞에서N2K_GND로 연결한다.
- CAN 버스측: **U17 TPS7B6950QDCYRQ1**,5V/150mA LDO. C53/C67 10µF50V1210, C54 10µF25V1206. 탭4/핀2는N2K_GND 방열 구리에 연결한다. 기존RECOM/L2는 제거했다.
- 본체측: **U20 TMR 6-2411WI,6W 사용자 확정**. N2K전원→절연5V→D13→SYS_RAW→TPS63070→3.3V. USB는D8/D10으로SYS_RAW에OR하며 NMEA는TP4054를 통과하지 않는다.
- 코치보트는배터리·TP4054·Q6·충전부미실장. NMEA가 들어온 상태에서배터리/Q6를 추가한 혼합구성으로 쓰지 않는다.
- D7 SM712.TCT 데이터선보호를 사용한다. R61은 CAN_TX 풀업, C51은 논리측 3.3V 바이패스다. R62 120Ω 종단은 기본미실장이다.

현재 열/서지 조건은 [C21 검토](can-iso1050-c21.md)를 따른다. C13은 이전 부품 이력이다. U17의 최대 정상조건 발열 예산0.97W, 국부Ta≤60°C/유효θJA≤79°C/W는 미배선 상태에서 실현됐다고 주장할 수 없다. 최종 케이스에서 온도 상승과 과도 응답을 검증한다.

공개 사례의 역할은 구분한다. [OpenBoat Keypad](https://open-boat-projects.org/en/obpkeypad-6-1/)는SN65HVD230 모듈 사례, [Hat SH-ESP32 회로](https://docs.hatlabs.fi/sh-esp32/revisions/assets/SH-ESP32-2.0.3-schema.pdf)는 별도 디지털절연/버스측전원 사례, [Timo NMEA2000](https://ttlappalainen.github.io/NMEA2000/page_h_w_set_up.html)은 절연 본체급전 구조의 참고다. 이들을 정확히 같은TMR/TPS7B6950를 채택한 사례로 표시하지 않는다.

## 1.8V와 3.3V 변환

BNO/TCA9535/Qwiic은3.3V라 레벨변환이 필요 없다. GNSS UART/PPS만SN74AXC1T45×3을 사용한다. U12/U14의DIR=1.8V로A→B, U13의DIR=GND로B→A다. AXC는 고정 방향push-pull변환이므로I²C 자동양방향용으로 쓰지 않는다. **TXS0102로 교체하지 않았다.** [TI 데이터시트](https://www.ti.com/lit/ds/symlink/sn74axc1t45.pdf).

## SD/IMU 독립 버스와 검증

BNO 전용I²C17/18, UI/Qwiic9/40, SD전용SPI2 GPIO10–13, 내부LoRa SPI3를 유지한다. 기존 동작코드의 코어1 수집→PSRAM버퍼→코어0 SD writer를 재사용한다. J9=Hirose DM3D-SF, 카드감지9/10은NC,카드전원은상시3.3V다. 새BNO SHTP드라이버·실제속도·기록중전원상실복구는 별도실기항목이다.

C15 독립검사426개 통과, 기타DRC0/미배선418, ERC는PAM EP13 미확인1건이다. 배선·제조승인 상태가 아니다. 최신 명령은 [support README](../README.md)를 따른다.
