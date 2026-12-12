# C31 모듈과 핀맵

2026-12-12 · [실장 기준](C31/README.md) · [전체 BOM 및 핀맵](C31/C31.xlsx)

회로 기준이다. 보드는 C31과 다르다. GPIO 번호와 RAK 물리 패드 번호를 구분한다. BNO_SDA와 BNO_SCL은 UART 선택 시 각각 ESP RX와 TX로 사용한다. GPIO22~25는 ESP32-S3에 없다. 외부에 노출되지 않은 핀은 기존 모듈 가이드 기준이다.

## 주요 IC

| 기호 | 품번 | 경기 I²C | 경기 UART | 코치 I²C | 코치 UART |
|---|---|---|---|---|---|
| U1 | RAK3112-9-SM-NI | 실장 | 실장 | 실장 | 실장 |
| U2 | BNO086 | 실장 | 실장 | 실장 | 실장 |
| U3 | PAM8904EGPR | 비움 | 비움 | 비움 | 비움 |
| U4 | USBLC6-2SC6 | 실장 | 실장 | 실장 | 실장 |
| U5 | MCP6002T-I/SN | 실장 | 실장 | 비움 | 비움 |
| U7 | TP4054 | 실장 | 실장 | 비움 | 비움 |
| U8 | TPS63070RNMR | 실장 | 실장 | 실장 | 실장 |
| U10 | SE868SYD160T001000 | 실장 | 실장 | 실장 | 실장 |
| U11 | TPS7A2018PDBVR | 실장 | 실장 | 실장 | 실장 |
| U12 | SN74AXC4T245PWR | 실장 | 실장 | 실장 | 실장 |
| U15 | TCA9535PWR | 실장 | 실장 | 실장 | 실장 |
| U16 | ISO1044BD | 비움 | 비움 | 실장 | 실장 |
| U17 | MCP1792T-5002H/DB | 비움 | 비움 | 실장 | 실장 |
| U18 | TPS22919DCKR | 실장 | 실장 | 실장 | 실장 |
| U20 | TMR 6-2411WI | 비움 | 비움 | 실장 | 실장 |
| U21 | USBLC6-2SC6 | 실장 | 실장 | 실장 | 실장 |
| U22 | TPS22948DCKR | 실장 | 실장 | 실장 | 실장 |
| U23 | SN74LVC1G34DBVR | 실장 | 실장 | 실장 | 실장 |
| U24 | SN74LVC2G66DCTR | 실장 | 실장 | 실장 | 실장 |
| U25 | USBLC6-2SC6 | 비움 | 비움 | 비움 | 비움 |

## ESP32-S3 전체 GPIO

| GPIO | RAK 패드 | 회로 net | 방향 | 현재 용도 | 제약 |
|---|---|---|---|---|---|
| 0 | 24 | MCU_BOOT_N | 입력 | 부트/다운로드 선택 | 10k 풀업 · 일반 사용자 버튼과 별개 |
| 1 | 26 | VBAT_ADC | 입력 | 배터리 전압 측정 | MCP6002 A → ADC1_CH0 · 330k/100k, Vbat=4.3×Vadc · 경기정만 실장 |
| 2 | 27 | PANEL_BUTTON_N | 입력 | 버튼1 직접 인터럽트 / deep-sleep wake | R13 10k 풀업, R14 1k/C16 100nF · active-low |
| 3 | — | 모듈 내부 | 입력 | SX1262 SPI3 MISO | 외부 배정 금지 · JTAG 소스 스트랩 겸용 |
| 4 | 29 (NC) | 모듈 내부 | 출력 | SX1262 ANT_SW 전원 | 외부 배정 금지 · 외부29번 사용 금지 |
| 5 | — | 모듈 내부 | 출력 | SX1262 SPI3 SCK | 외부 배정 금지 |
| 6 | — | 모듈 내부 | 출력 | SX1262 SPI3 MOSI | 외부 배정 금지 |
| 7 | — | 모듈 내부 | 출력 | SX1262 SPI3 NSS | 외부 배정 금지 |
| 8 | — | 모듈 내부 | 출력 | SX1262 NRESET | 외부 배정 금지 |
| 9 | 28 | UI_SDA | 양방향 OD | UI SDA | R48 상시 풀업 · U24 경유 J13 |
| 10 | 30 | SD_MISO | 입력 | microSD SPI2 MISO | 기존 펌웨어 핀 유지 · GPIO matrix |
| 11 | 31 | SD_MOSI | 출력 | microSD SPI2 MOSI | 기존 펌웨어 핀 유지 · GPIO matrix |
| 12 | 32 | SD_CS_N | 출력 | microSD SPI2 CS | active-low · 기존 펌웨어 핀 유지 |
| 13 | 33 | SD_SCK | 출력 | microSD SPI2 SCK | 20MHz 초기값 · 기존 펌웨어 핀 유지 |
| 14 | 34 | BNO_INT_N | 입력 | BNO086 데이터 인터럽트 | active-low · RTC IO |
| 15 | — | — | — | RAK3112 외부 미노출 | 사용 가능한 여유 핀으로 계산하지 않음 |
| 16 | — | — | — | RAK3112 외부 미노출 | 사용 가능한 여유 핀으로 계산하지 않음 |
| 17 | 40 | BNO_SDA | 양방향 / RX | BNO SDA 또는 ESP RX | I²C R9 2.2kΩ · UART U2.20 TX → ESP RX17 |
| 18 | 39 | BNO_SCL | 양방향 / TX | BNO SCL 또는 ESP TX | I²C R8 2.2kΩ · UART ESP TX18 → U2.19 RX |
| 19 | 2 | MCU_DM | 양방향 | USB D− | R103 → USB_DM · U21 및 J2 |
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
| 38 | 11 | MCU_GPIO38 | 출력 | CAN TX 또는 화면 MOSI | R71=CAN / R73=화면. 둘 중 하나만 실장 |
| 39 | 12 | BUZZ_PWM | 출력 | 부저 PWM | U3·BZ1 최초 시험 미실장 |
| 40 | 13 | UI_SCL | 양방향 OD | UI SCL | R49 상시 풀업 · U24 경유 J13 |
| 41 | 18 | HOST_PPS_3V3 | 입력 | GNSS PPS | U12.12 경유 · R75 미실장 |
| 42 | 19 | MCU_GPIO42 | 선택 | CAN RX 입력 또는 화면 CS 출력 | R72=CAN / R74=화면. 둘 중 하나만 실장 |
| 43 | 7 | MCU_TX | 출력 | GNSS TX | R105 → HOST_TX_3V3 → U12.11 · ROM 로그 주의 |
| 44 | 6 | HOST_RX_3V3 | 입력 | GNSS RX | U12.13 → ESP RX44 · J1.4 외부 TX 금지 |
| 45 | 23 | QWIIC_PWR_EN | 출력 | Qwiic 동시 제어 | 부팅 LOW · HIGH에서 U18 전원과 U24 데이터 연결 |
| 46 | 25 | NC | 미사용 | 스트랩 핀 보존 | 부팅 조건 확인 없이 추가 배정 금지 |
| 47 | — | 모듈 내부 | 입력 | SX1262 DIO1 | 외부 배정 금지 |
| 48 | — | 모듈 내부 | 입력 | SX1262 BUSY | 외부 배정 금지 |

## RAK3112 물리 패드 1–44

| 모듈 패드 | 제조사 신호 | 현재 연결 | 비고 |
|---|---|---|---|
| 1 | NC | NC | 연결 금지 |
| 2 | USB_D− | MCU_DM | R103 → USB_DM |
| 3 | USB_D+ | MCU_DP | R104 → USB_DP |
| 4 | GPIO33 / NC | NC | 16MB 메모리 구성에서 사용 불가 |
| 5 | GPIO34 / NC | NC | 16MB 메모리 구성에서 사용 불가 |
| 6 | GPIO44 | HOST_RX_3V3 | U12.13 → ESP RX44 · J1.4 외부 TX 금지 |
| 7 | GPIO43 | MCU_TX | R105 → HOST_TX_3V3 → U12.11 · ROM 로그 주의 |
| 8 | GPIO35 / NC | NC | 16MB 메모리 구성에서 사용 불가 |
| 9 | GPIO36 / NC | NC | 16MB 메모리 구성에서 사용 불가 |
| 10 | GPIO37 / NC | NC | 16MB 메모리 구성에서 사용 불가 |
| 11 | GPIO38 | MCU_GPIO38 | CAN 또는 화면 SPI 선택 · R71/R72와 R73/R74 동시 실장 금지 |
| 12 | GPIO39 | BUZZ_PWM | U3·BZ1 최초 시험 미실장 |
| 13 | GPIO40 | UI_SCL | R49 상시 풀업 · U24 경유 J13 |
| 14 | GND | GND |  |
| 15 | RF_WIFI | WIFI_RF | R70 → 내장 또는 R93 → J15 |
| 16 | GND | GND |  |
| 17 | RESET | MCU_RESET_N | MCU reset · J1 패드6 |
| 18 | GPIO41 | HOST_PPS_3V3 | U12.12 경유 · R75 미실장 |
| 19 | GPIO42 | MCU_GPIO42 | CAN 또는 화면 SPI 선택 · R71/R72와 R73/R74 동시 실장 금지 |
| 20 | VDD | +3V3 | 3.3V 시스템 전원 |
| 21 | VDD | +3V3 | 3.3V 시스템 전원 |
| 22 | GND | GND |  |
| 23 | GPIO45 | QWIIC_PWR_EN | 부팅 LOW · HIGH에서 U18 전원과 U24 데이터 연결 |
| 24 | GPIO0 | MCU_BOOT_N |  |
| 25 | GPIO46 | NC | 스트랩 · 현재 미사용 |
| 26 | GPIO1 | VBAT_ADC | MCP6002 A → GPIO1/ADC1_CH0 · 330k/100k, Vbat=4.3×Vadc · 경기정만 실장 |
| 27 | GPIO2 | PANEL_BUTTON_N | 버튼1 RTC 입력 |
| 28 | GPIO9 | UI_SDA | R48 상시 풀업 · U24 경유 J13 |
| 29 | GPIO4 / NC | NC | 내부 ANT_SW · 외부 사용 금지 |
| 30 | GPIO10 | SD_MISO |  |
| 31 | GPIO11 | SD_MOSI |  |
| 32 | GPIO12 | SD_CS_N |  |
| 33 | GPIO13 | SD_SCK |  |
| 34 | GPIO14 | BNO_INT_N |  |
| 35 | GND | GND |  |
| 36 | GND | GND |  |
| 37 | RF_LORA | LORA_RF | R69 → J16 선 또는 J10 U.FL 한 쪽만 |
| 38 | GND | GND |  |
| 39 | GPIO18 | BNO_SCL | I²C R8 2.2kΩ · UART ESP TX18 → U2.19 RX |
| 40 | GPIO17 | BNO_SDA | I²C R9 2.2kΩ · UART U2.20 TX → ESP RX17 |
| 41 | GPIO21 | PANEL_BUTTON2_N | 버튼2 RTC 입력 |
| 42 | GND | GND |  |
| 43 | NC | NC | 연결 금지 |
| 44 | NC | NC | 연결 금지 |

## TCA9535 확장 핀 전체

| 포트 | IC 핀 | 회로 net | 방향 | 기능 | 동작 |
|---|---|---|---|---|---|
| P00 | 4 | LED1_ON | 출력 | LED1 | 1=켜짐, 0=꺼짐 |
| P01 | 5 | LED2_ON | 출력 | LED2 | 1=켜짐, 0=꺼짐 |
| P02 | 6 | LED3_ON | 출력 | LED3 | 1=켜짐, 0=꺼짐 |
| P03 | 7 | LED4_ON | 출력 | LED4 | 1=켜짐, 0=꺼짐 |
| P04 | 8 | CHRG_N | 입력 전용 | TP4054 충전 중 LOW | 경기정 R60 · 코치 R106 풀다운, 무시 |
| P05 | 9 | CHG_IN_OK | 입력 | 충전 입력 유무 | 경기정 U5B · 코치 R82 풀다운, 무시 |
| P06 | 10 | BUZZ_EN1 | 출력 | 부저 EN1 | 초기0 · 기존 풀다운 |
| P07 | 11 | BUZZ_EN2 | 출력 | 부저 EN2 | 초기0 · 기존 풀다운 |
| P10 | 13 | HOST_RESET_HIGH | 출력 | GNSS reset 제어 | 초기0 · 기존 풀다운 |
| P11 | 14 | BNO_RST_N | 출력 | BNO086 RESET_N | 초기1 · 기존10k 풀업 |
| P12 | 15 | DISP_DC | 출력 | 화면 DC | 10k 풀다운 · latch0 설정 후 출력 전환 |
| P13 | 16 | DISP_RST_N | 출력 | 화면 RESET_N | 10k 풀다운 · latch0 설정 후 출력 전환 |
| P14 | 17 | DISP_BUSY | 입력 | 화면 BUSY | 10k 풀다운 · BUSY 극성은 패널별 |
| P15 | 18 | UI_SPARE_P15 | 입력(예비) | 예비 포트 | R57 10k 풀다운 유지 · J12 연결 없음 |
| P16 | 19 | UI_SPARE_P16 | 입력 | 예비 | R83 10k 풀다운 |
| P17 | 20 | UI_SPARE_P17 | 입력 | 예비 | R84 10k 풀다운 |
