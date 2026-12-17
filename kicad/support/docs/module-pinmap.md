# C38 모듈과 핀맵

2026-12-16 · [메인 실장표와 배선 검토](C38/README.md) · [C34 주문 당시 PL](C34/C34.xlsx)

C38 · 메인 A4 13장, NMEA A4 1장. 6장 U27 출력과 +3V3 사이에 7장 R117 20mΩ을 넣고 U29 INA190A2QDDFRQ1로 측정한다. GPIO10 ADC1_CH9, U15 P16 측정 활성화, SD SPI2 MISO13·MOSI11·CS12·SCK46이다. 기존 SD 설정으로 실행하지 않는다. GPIO9 DONE, GPIO39/40 UI, GPIO45 부저, GPIO2·21 기상은 유지한다. 펌웨어 적용 전 R114를 열어 둔다. J1 외부 UART 사용 전 R108·109를 분리한다. Q6와 D13은 동시에 실장하지 않는다.

**U30 BMP581** · GPIO39 SDA, GPIO40 SCL, I²C 0x46. R48·R49 공유. U30.7 INT 접지, INT_CONFIG.bit3=0 유지. CHIP_ID(0x01) = 0x50. BNO086의 GPIO17/18은 별도 버스다.

## [코치보트 전용 내부 케이블](C36/README.md)

메인 1장 U1에서 8장 왼쪽 위 R71·R72를 거쳐 9장 J17으로 이어진다. 메인 J17과 별도 NMEA 보드 J18은 6핀 케이블로 같은 번호끼리 잇는다. U16·U17·U20과 J8은 NMEA 보드에 있다. R71·R72와 D13은 메인에 있다. 양쪽 2·5번에 N2K_GND를 연결하지 않는다. 경기정은 U5·R21·C17을 넣고 R71·R72·J17을 비운다. 코치보트는 R71·R72·J17을 넣고 U5·R21·C17을 비운다. 두 모델 모두 R121을 넣고 R73·R74를 비운다.

| 번호 | 신호 | 방향 |
|---|---|---|
| 1 | NMEA_ISO_5V | U20 → 메인 D13 |
| 2 | GND | 시스템 접지 |
| 3 | CAN_TX | U1.11 GPIO38 → R71 → J17.3 → J18.3 → U16.2 TXD |
| 4 | CAN_RX | U16.3 RXD → J18.4 → J17.4 → R72 → U1.26 GPIO1 |
| 5 | GND | 시스템 접지 |
| 6 | +3V3 | 메인 → U16.1 |

## 주요 IC

| 기호 | 품번 | 경기 I²C | 경기 UART | 코치 I²C | 코치 UART |
|---|---|---|---|---|---|
| U1 | RAK3112-9-SM-NI | 실장 | 실장 | 실장 | 실장 |
| U2 | BNO086 | 실장 | 실장 | 실장 | 실장 |
| U3 | PAM8904EGPR | 실장 | 실장 | 실장 | 실장 |
| U4 | USBLC6-2SC6 | 실장 | 실장 | 실장 | 실장 |
| U5 | MCP6042T-I/SN | 실장 | 실장 | 비움 | 비움 |
| U7 | TP4054 | 실장 | 실장 | 비움 | 비움 |
| U8 | TPS63070RNMR | 실장 | 실장 | 실장 | 실장 |
| U10 | SE868SYD160T001000 | 실장 | 실장 | 실장 | 실장 |
| U11 | TPS7A2018PDBVR | 실장 | 실장 | 실장 | 실장 |
| U12 | SN74AXC4T245PWR | 실장 | 실장 | 실장 | 실장 |
| U15 | TCA9535PWR | 실장 | 실장 | 실장 | 실장 |
| U16 | ISO1044BD | 비움 | 비움 | 실장 | 실장 |
| U17 | MCP1792T-5002H/DB | 비움 | 비움 | 실장 | 실장 |
| U20 | TMR 6-2411WI | 비움 | 비움 | 실장 | 실장 |
| U21 | USBLC6-2SC6 | 실장 | 실장 | 실장 | 실장 |
| U22 | TPS22948DCKR | 실장 | 실장 | 실장 | 실장 |
| U23 | SN74LVC1G34DBVR | 실장 | 실장 | 실장 | 실장 |
| U25 | USBLC6-2SC6 | 비움 | 비움 | 비움 | 비움 |
| U26 | TPL5010DDCR | 실장 | 실장 | 실장 | 실장 |
| U27 | TPS22918DBVR | 실장 | 실장 | 실장 | 실장 |
| U28 | SN74LVC1G34DBVR | 실장 | 실장 | 비움 | 비움 |
| U29 | INA190A2QDDFRQ1 | 실장 | 실장 | 실장 | 실장 |

## ESP32

| GPIO | RAK 패드 | 회로 net | 방향 | 현재 용도 | 제약 |
|---|---|---|---|---|---|
| 0 | 24 | MCU_BOOT_N | 입력 | BOOT 전용 | R2 10 kΩ 풀업 · J1.5 → R122 1 kΩ |
| 1 | 26 | ADC_CAN_RX | 입력 | 경기정 ADC1_CH0 또는 코치 CAN RX | 경기정 U5.1 → R21, C17 실장 · 코치 J17.4 → R72 |
| 2 | 27 | PANEL_BUTTON_N | 입력 | 버튼1 직접 인터럽트 / deep-sleep wake | R13 10k 풀업, R14 1k/C16 100nF · active-low |
| 3 | — | 모듈 내부 | 입력 | SX1262 SPI3 MISO | 외부 배정 금지 · JTAG 소스 스트랩 겸용 |
| 4 | 29 (NC) | 모듈 내부 | 출력 | SX1262 ANT_SW 전원 | 외부 배정 금지 · 외부29번 사용 금지 |
| 5 | — | 모듈 내부 | 출력 | SX1262 SPI3 SCK | 외부 배정 금지 |
| 6 | — | 모듈 내부 | 출력 | SX1262 SPI3 MOSI | 외부 배정 금지 |
| 7 | — | 모듈 내부 | 출력 | SX1262 SPI3 NSS | 외부 배정 금지 |
| 8 | — | 모듈 내부 | 출력 | SX1262 NRESET | 외부 배정 금지 |
| 9 | 28 | WDT_DONE | 출력 | TPL5010 DONE | 정상 실행 또는 절전 ULP에서 상승 에지 |
| 10 | 30 | CURRENT_ADC | 아날로그 입력 | ADC1_CH9 | U29 → R118·C87, 1V/A |
| 11 | 31 | SD_MOSI | 출력 | microSD SPI2 MOSI | 기존 펌웨어 핀 유지 · GPIO matrix |
| 12 | 32 | SD_CS_N | 출력 | microSD SPI2 CS | active-low · 기존 펌웨어 핀 유지 |
| 13 | 33 | SD_MISO | 입력 | microSD SPI2 MISO | DAT0 · R67 풀업 |
| 14 | 34 | BNO_INT_N | 입력 | BNO086 데이터 인터럽트 | active-low · RTC IO |
| 15 | — | — | — | RAK3112 외부 미노출 | 사용 가능한 여유 핀으로 계산하지 않음 |
| 16 | — | — | — | RAK3112 외부 미노출 | 사용 가능한 여유 핀으로 계산하지 않음 |
| 17 | 40 | BNO_SDA | 양방향 / RX | BNO SDA 또는 ESP RX | I²C R9 2.2kΩ · UART U2.20 TX → ESP RX17 |
| 18 | 39 | BNO_SCL | 양방향 / TX | BNO SCL 또는 ESP TX | I²C R8 2.2kΩ · UART ESP TX18 → U2.19 RX |
| 19 | 2 | MCU_DN | 양방향 | USB D− | R103 → USB_DN · U21 및 J2 |
| 20 | 3 | MCU_DP | 양방향 | USB D+ | R104 → USB_DP · U21 및 J2 |
| 21 | 41 | PANEL_BUTTON2_N | 입력 | 버튼2 직접 인터럽트 / deep-sleep wake | R17 10k 풀업, R18 1k/C18 100nF · active-low |
| 26 | — | 모듈 내부 | — | Flash/PSRAM SPI0/1 | SPICS1 · 외부 미노출 |
| 27 | — | 모듈 내부 | — | Flash/PSRAM SPI0/1 | SPIHD · 외부 미노출 |
| 28 | — | 모듈 내부 | — | Flash/PSRAM SPI0/1 | SPIWP · 외부 미노출 |
| 29 | — | 모듈 내부 | — | Flash/PSRAM SPI0/1 | SPICS0 · 외부 미노출 |
| 30 | — | 모듈 내부 | — | Flash/PSRAM SPI0/1 | SPICLK · 외부 미노출 |
| 31 | — | 모듈 내부 | — | Flash/PSRAM SPI0/1 | SPIQ · 외부 미노출 |
| 32 | — | 모듈 내부 | — | Flash/PSRAM SPI0/1 | SPID · 외부 미노출 |
| 33 | 4 (NC) | NC | — | 메모리 구성으로 사용 불가 | 패드에 GPIO 이름이 있어도 연결 금지 |
| 34 | 5 (NC) | NC | — | 메모리 구성으로 사용 불가 | 패드에 GPIO 이름이 있어도 연결 금지 |
| 35 | 8 (NC) | NC | — | 메모리 구성으로 사용 불가 | 패드에 GPIO 이름이 있어도 연결 금지 |
| 36 | 9 (NC) | NC | — | 메모리 구성으로 사용 불가 | 패드에 GPIO 이름이 있어도 연결 금지 |
| 37 | 10 (NC) | NC | — | 메모리 구성으로 사용 불가 | 패드에 GPIO 이름이 있어도 연결 금지 |
| 38 | 11 | MCU_CAN_TX | 출력 | CAN TX 또는 화면 MOSI | 코치 R71 → J17.3 CAN_TX · 화면 R73 → J12.4 · 경기정 기본 미사용 |
| 39 | 12 | UI_SDA | 양방향 OD | UI SDA | R48 · J13·U15·U30 공유 |
| 40 | 13 | UI_SCL | 양방향 OD | UI SCL | R49 · J13·U15·U30 공유 |
| 41 | 18 | HOST_PPS_3V3 | 입력 | GNSS PPS | U12.12 경유 · R75 미실장 |
| 42 | 19 | LED_GPIO42 | 출력 | 상태등 RMT 또는 시험용 CS | 공통 R121 → D1 · 시험 시 R121을 빼고 R74 → J12.5 |
| 43 | 7 | MCU_TX | 출력 | GNSS 또는 J1 TX | R105 → J1.3 · R108 경유 U12.11 |
| 44 | 6 | MCU_RX | 입력 | GNSS 또는 J1 RX | R110 → J1.4 · 외부 TX 전 R108·109 제거 |
| 45 | 23 | BUZZ_PWM | 출력 | 부저 PWM | 부팅 LOW 유지 · R10 100kΩ |
| 46 | 25 | SD_SCK | 출력 | microSD SPI2 SCK | 스트랩 · 풀업 금지 · 부팅 확인 |
| 47 | — | 모듈 내부 | 입력 | SX1262 DIO1 | 외부 배정 금지 |
| 48 | — | 모듈 내부 | 입력 | SX1262 BUSY | 외부 배정 금지 |

## RAK 패드

| 모듈 패드 | 제조사 신호 | 현재 연결 | 비고 |
|---|---|---|---|
| 1 | NC | NC | 연결 금지 |
| 2 | USB_D− | MCU_DN | R103 → USB_DN |
| 3 | USB_D+ | MCU_DP | R104 → USB_DP |
| 4 | GPIO33 / NC | NC | 16MB 메모리 구성에서 사용 불가 |
| 5 | GPIO34 / NC | NC | 16MB 메모리 구성에서 사용 불가 |
| 6 | GPIO44 | MCU_RX | R110 → J1.4 · 외부 TX 전 R108·109 제거 |
| 7 | GPIO43 | MCU_TX | R105 → J1.3 · R108 경유 U12.11 |
| 8 | GPIO35 / NC | NC | 16MB 메모리 구성에서 사용 불가 |
| 9 | GPIO36 / NC | NC | 16MB 메모리 구성에서 사용 불가 |
| 10 | GPIO37 / NC | NC | 16MB 메모리 구성에서 사용 불가 |
| 11 | GPIO38 | MCU_CAN_TX | R71 → J17.3 CAN_TX · 화면 선택 시 R73 → J12.4 MOSI |
| 12 | GPIO39 | UI_SDA | R48 · J13·U15·U30 공유 |
| 13 | GPIO40 | UI_SCL | R49 · J13·U15·U30 공유 |
| 14 | GND | GND | — |
| 15 | RF_WIFI | WIFI_RF | R70 → 내장 또는 R93 → J15 |
| 16 | GND | GND | — |
| 17 | RESET | MCU_RESET_N | MCU reset · J1 패드6 |
| 18 | GPIO41 | HOST_PPS_3V3 | U12.12 경유 · R75 미실장 |
| 19 | GPIO42 | LED_GPIO42 | R121 → D1~D4 · 시험용 R74 → J12.5 CS와 택일 |
| 20 | VDD | +3V3 | 3.3V 시스템 전원 |
| 21 | VDD | +3V3 | 3.3V 시스템 전원 |
| 22 | GND | GND | — |
| 23 | GPIO45 | BUZZ_PWM | 부팅 LOW 유지 · R10 100kΩ |
| 24 | GPIO0 | MCU_BOOT_N | 부트 전용 · J1.5 → R122, R2 풀업 |
| 25 | GPIO46 | SD_SCK | 스트랩 · 기본 LOW |
| 26 | GPIO1 | ADC_CAN_RX | 경기정 MCP6042 A → R21 → ADC1_CH0 (배터리 전압 ÷ 4.3) · 코치 J17.4 → R72 → CAN RX |
| 27 | GPIO2 | PANEL_BUTTON_N | 버튼1 RTC 입력 |
| 28 | GPIO9 | WDT_DONE | 정상 실행 또는 절전 ULP에서 상승 에지 |
| 29 | GPIO4 / NC | NC | 내부 ANT_SW · 외부 사용 금지 |
| 30 | GPIO10 | CURRENT_ADC | ADC1_CH9 |
| 31 | GPIO11 | SD_MOSI | — |
| 32 | GPIO12 | SD_CS_N | — |
| 33 | GPIO13 | SD_MISO | R67 풀업 |
| 34 | GPIO14 | BNO_INT_N | — |
| 35 | GND | GND | — |
| 36 | GND | GND | — |
| 37 | RF_LORA | LORA_RF | R69 → J16 선 또는 J10 U.FL 한 쪽만 |
| 38 | GND | GND | — |
| 39 | GPIO18 | BNO_SCL | I²C R8 2.2kΩ · UART ESP TX18 → U2.19 RX |
| 40 | GPIO17 | BNO_SDA | I²C R9 2.2kΩ · UART U2.20 TX → ESP RX17 |
| 41 | GPIO21 | PANEL_BUTTON2_N | 버튼2 RTC 입력 |
| 42 | GND | GND | — |
| 43 | NC | NC | 연결 금지 |
| 44 | NC | NC | 연결 금지 |

## 표시등

GPIO42 RMT → R121 100Ω → D1 → D2 → D3 → D4 순서다. 각 LED는 GRB 24비트를 쓴다. D20은 +3V3 표시이고, 배터리형 D12 충전등은 TP4054가 직접 제어한다. [송신 및 부팅 주의사항](C38/README.md)

## 확장 IO

| 포트 | IC 핀 | 회로 net | 방향 | 기능 | 동작 |
|---|---|---|---|---|---|
| P00 | 4 | UI_SPARE_P00 | 입력 | 예비 | R44 10kΩ 풀다운. 1번 패드에서 접근 |
| P01 | 5 | UI_SPARE_P01 | 입력 | 예비 | R45 10kΩ 풀다운. 1번 패드에서 접근 |
| P02 | 6 | UI_SPARE_P02 | 입력 | 예비 | R46 10kΩ 풀다운. 1번 패드에서 접근 |
| P03 | 7 | UI_SPARE_P03 | 입력 | 예비 | R47 10kΩ 풀다운. 1번 패드에서 접근 |
| P04 | 8 | CHRG_N | 입력 전용 | 경기정 P05 LOW일 때만 유효. 충전 중 LOW | 경기정 U28 출력 · 코치 R106 풀다운, 무시 |
| P05 | 9 | CHG_IN_N | 입력 전용 | 충전 입력 감지 LOW, 100 ms 디바운스 | Q8 · TP2 · R82 10 kΩ 풀업. 코치는 HIGH, 무시 |
| P06 | 10 | BUZZ_EN1 | 출력 | 부저 EN1 | 초기 0 · R11 10kΩ 풀다운 |
| P07 | 11 | BUZZ_EN2 | 출력 | 부저 EN2 | 초기 0 · R12 10kΩ 풀다운 |
| P10 | 13 | HOST_RESET_HIGH | 출력 | GNSS reset 제어 | 초기0 · 기존 풀다운 |
| P11 | 14 | BNO_RST_N | 출력 | BNO086 RESET_N | 초기1 · 기존10k 풀업 |
| P12 | 15 | DISP_DC | 출력 | 화면 DC | 10k 풀다운 · latch0 설정 후 출력 전환 |
| P13 | 16 | DISP_RST_N | 출력 | 화면 RESET_N | 10k 풀다운 · latch0 설정 후 출력 전환 |
| P14 | 17 | DISP_BUSY | 입력 | 화면 BUSY | 10k 풀다운 · BUSY 극성은 패널별 |
| P15 | 18 | UI_SPARE_P15 | 입력(예비) | 예비 포트 | R57 10k 풀다운 유지 · J12 연결 없음 |
| P16 | 19 | CURRENT_EN | 출력 | U29 ENABLE | R83 100kΩ 풀다운 · HIGH 기록, LOW 절전 |
| P17 | 20 | UI_SPARE_P17 | 입력 | 예비 | R84 10k 풀다운 |

## 커넥터

| 참조 | 핀 | 회로망 | 용도 |
|---|---|---|---|
| J1 | 1 | +3V3 | 3.3V 관측 전용 |
| J1 | 2 | GND | 공통 접지 |
| J1 | 3 | SVC_TX | 어댑터 RX · R105 |
| J1 | 4 | SVC_RX | 어댑터 TX · R108·109 제거 후 |
| J1 | 5 | /SVC_BOOT_N | R122 1kΩ을 거쳐 부트 선택. 정상 부팅 시 해제 |
| J1 | 6 | /MCU_RESET_N | 리셋 |
| J2 | A1 | GND | GCT USB4105-GF-A-120 · USB 2.0 |
| J2 | A4 | VBUS_5V | GCT USB4105-GF-A-120 · USB 2.0 |
| J2 | A5 | Net-(J2-CC1) | GCT USB4105-GF-A-120 · USB 2.0 |
| J2 | A6 | USB_DP | GCT USB4105-GF-A-120 · USB 2.0 |
| J2 | A7 | USB_DN | GCT USB4105-GF-A-120 · USB 2.0 |
| J2 | A8 | NC | GCT USB4105-GF-A-120 · USB 2.0 |
| J2 | A9 | VBUS_5V | GCT USB4105-GF-A-120 · USB 2.0 |
| J2 | B1 | GND | GCT USB4105-GF-A-120 · USB 2.0 |
| J2 | B4 | VBUS_5V | GCT USB4105-GF-A-120 · USB 2.0 |
| J2 | B5 | Net-(J2-CC2) | GCT USB4105-GF-A-120 · USB 2.0 |
| J2 | B6 | USB_DP | GCT USB4105-GF-A-120 · USB 2.0 |
| J2 | B7 | USB_DN | GCT USB4105-GF-A-120 · USB 2.0 |
| J2 | B8 | NC | GCT USB4105-GF-A-120 · USB 2.0 |
| J2 | B9 | VBUS_5V | GCT USB4105-GF-A-120 · USB 2.0 |
| J2 | SH | GND | GCT USB4105-GF-A-120 · USB 2.0 |
| J2 | A12 | GND | GCT USB4105-GF-A-120 · USB 2.0 |
| J2 | B12 | GND | GCT USB4105-GF-A-120 · USB 2.0 |
| J3 | 1 | BUTTON_CABLE | 버튼 1 · GPIO2 |
| J3 | 2 | GND | 버튼 1 · GPIO2 |
| J4 | 1 | BUTTON2_CABLE | 버튼 2 · GPIO21 |
| J4 | 2 | GND | 버튼 2 · GPIO21 |
| J5 | 1 | VBAT | 경기정 JST PH 2.0mm · 1번 VBAT |
| J5 | 2 | GND | 경기정 JST PH 2.0mm · 1번 VBAT |
| J6 | 1 | SOLAR_5V | 경기정 Qi / solar / 5V · 안정화 5V만 |
| J6 | 2 | GND | 경기정 Qi / solar / 5V · 안정화 5V만 |
| J8 | 1 | N2K_SHIELD | 코치 NMEA 2000 · 절연 경계 유지 |
| J8 | 2 | N2K_NET_S | 코치 NMEA 2000 · 절연 경계 유지 |
| J8 | 3 | N2K_GND | 코치 NMEA 2000 · 절연 경계 유지 |
| J8 | 4 | N2K_CANH | 코치 NMEA 2000 · 절연 경계 유지 |
| J8 | 5 | N2K_CANL | 코치 NMEA 2000 · 절연 경계 유지 |
| J9 | 1 | SD_DAT2 | microSD SPI2 |
| J9 | 2 | SD_CS_N | microSD SPI2 |
| J9 | 3 | SD_MOSI | microSD SPI2 |
| J9 | 4 | +3V3 | microSD SPI2 |
| J9 | 5 | SD_SCK | microSD SPI2 |
| J9 | 6 | GND | microSD SPI2 |
| J9 | 7 | SD_MISO | microSD SPI2 |
| J9 | 8 | SD_DAT1 | microSD SPI2 |
| J9 | 9 | NC | microSD SPI2 |
| J9 | 10 | NC | microSD SPI2 |
| J9 | SH | GND | microSD SPI2 |
| J10 | 1 | LORA_RF_ANT | LoRa U.FL · J16과 안테나 하나만 |
| J10 | 2 | GND | LoRa U.FL · J16과 안테나 하나만 |
| J12 | 1 | DISP_3V3 | 테스트 패드 · R73~76 기본 미실장 |
| J12 | 2 | GND | 테스트 패드 · R73~76 기본 미실장 |
| J12 | 3 | PPS_MON | 테스트 패드 · R73~76 기본 미실장 |
| J12 | 4 | DISP_MOSI | GPIO38 · 시험용 R73은 R71과 택일 |
| J12 | 5 | DISP_CS | GPIO42 · 시험용 R74는 R121과 택일 |
| J12 | 6 | DISP_DC | 테스트 패드 · R73~76 기본 미실장 |
| J12 | 7 | DISP_RST_N | 테스트 패드 · R73~76 기본 미실장 |
| J12 | 8 | DISP_BUSY | 테스트 패드 · R73~76 기본 미실장 |
| J13 | 1 | GND | J13 주 전원 공유 · 외부 급전 금지 |
| J13 | 2 | +3V3 | J13 주 전원 공유 · 외부 급전 금지 |
| J13 | 3 | UI_SDA | J13 주 전원 공유 · 외부 급전 금지 |
| J13 | 4 | UI_SCL | J13 주 전원 공유 · 외부 급전 금지 |
| J14 | 1 | GNSS_RF_EXTERNAL | 외장 GNSS · R43 제거 및 R81 실장 |
| J14 | 2 | GND | 외장 GNSS · R43 제거 및 R81 실장 |
| J15 | 1 | Net-(J15-RF) | 외장 Wi-Fi · R70 제거 및 R93 실장 |
| J15 | 2 | GND | 외장 Wi-Fi · R70 제거 및 R93 실장 |
| J16 | 1 | LORA_RF_ANT | LoRa 선 안테나 패드 |
