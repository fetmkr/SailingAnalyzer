# C31 회로도와 시제품 실장 기준

2026-12-12 · 기준 회로 f5ef490(C30) · KiCad 10.0.8 · A4 11장

**이 회로를 기존 PCB에 실장하지 않는다.** PCB와 배선, 기구 도면은 C31에 맞추지 않았다. 시제품에서는 U3·BZ1을 비운다. ERC에서 U3 13번 패드 오류 1건을 숨기지 않았다.

[기본 회로도](../../preview/main-circuits.pdf) · [전체 핀맵](../module-pinmap.md) · [통합 PL 및 실장표](C31.xlsx) · [핀 비교 결과](checks.json) · [ERC](erc.json)

## 1. 한 가지 버전만 선택

KiCad 프로젝트의 회로도에서 실장 버전을 선택한다. 선택하지 않으면 Race_I2C와 같다. PDF의 빨간 X는 해당 버전에서 비워 두는 부품이다. BOM의 DNP 열이 비어 있으면 실장한다. 부품 개수는 참조번호 기준이며 경기정의 외장 보호팩 BT1도 한 개로 센다. 패드와 테스트포인트는 구매에서 제외했다.

| PDF | 실장표 | 전원 | IMU | 수량 |
|---|---|---|---|---:|
| [Race_I2C](Race_I2C.pdf) | [CSV](Race_I2C.csv) | 보호 18650 | 기본 I²C | 181 |
| [Race_UART](Race_UART.pdf) | [CSV](Race_UART.csv) | 보호 18650 | UART-SHTP | 178 |
| [Coach_I2C](Coach_I2C.pdf) | [CSV](Coach_I2C.csv) | NMEA 2000 | 기본 I²C | 171 |
| [Coach_UART](Coach_UART.pdf) | [CSV](Coach_UART.csv) | NMEA 2000 | UART-SHTP | 168 |

## 2. BNO086 인터페이스 변경

전원을 끄고 납땜으로 선택한다. PS1에 연결된 R97과 R98을 동시에 넣으면 3.3V가 GND로 단락된다. 전원을 넣기 전에 연속성과 저항을 확인한다. 변경 후 펌웨어 인터페이스도 일치시킨다.

| U2 핀 | I²C 기본 | UART-SHTP |
|---|---|---|
| 5 PS1 | R97 0Ω → GND, R98 비움 | R97 비움, R98 0Ω → VDDIO |
| 6 PS0 | R4 0Ω → GND | 동일 |
| 17 SA0 | R99 0Ω → GND, 주소 0x4A | R99 비움, 개방 |
| 18 H_CSN | GND | GND |
| 19 BNO_SCL | GPIO18 SCL, R8 2.2kΩ | ESP TX18 → U2 RX, R8 비움 |
| 20 BNO_SDA | GPIO17 SDA, R9 2.2kΩ | U2 TX → ESP RX17, R9 비움 |

Y1·R6·R7과 INT GPIO14·U15 P11 리셋은 유지한다. I²C는 400kHz에서 INT 기반으로 읽고 길이 0 응답과 시간 초과를 구분한다. UART는 3 Mbaud, 8N1, 외부 수정, 호스트 송신 바이트 사이 최소 100µs가 필요하다. 일반 115200bps RVC 모드와 다르다. 기존 GNSS는 GPIO43/44 그대로다. UART 드라이버와 실제 타이밍은 시험 전이다. [CEVA v1.17 10·13~17쪽](https://www.ceva-ip.com/wp-content/uploads/BNO080_085-Datasheet.pdf#page=16)

## 3. 전원과 실장 충돌

**Q6와 D13을 함께 실장하지 않는다.** 보호팩이 있을 때 NMEA 전력이 충전기를 우회해 셀로 유입될 수 있다. 버전별 실장표는 이 조합을 배제한다. 수동 실장 시 물리적으로 막아 주지는 않는다.

| 구간 | 경기정 | 코치보트 |
|---|---|---|
| 주전원 | J5 보호 1S 팩, Q6 AO3401A | J8 → 보호 → U20 TMR 6-2411WI → D13 → SYS_RAW |
| 충전 | U7 UMW TP4054, R27 3.3kΩ, J6 안정화 5V 전용 | J5·팩·Q6·충전부·J6·U5 및 배터리 계측 제외 |
| U15 상태 | P04 CHRG_N 입력 전용, P05 CHG_IN_OK | R60 비움, R106·R82 각각 10kΩ 풀다운. 상태 무시 |
| U8 EN | R33 330kΩ 및 R100 100kΩ, 각 0.1% | R33 10kΩ, R100 비움 |
| CAN | 버스측 전원 및 CAN 미실장 | U16 ISO1044BD, U17 MCP1792T-5002H/DB, R71·72 실장. R62 종단 및 R73·74 비움 |

USB 서비스는 공통으로 D8·D10을 경유한다. 경기정의 U8 차단 3.01V, 재기동 3.44V는 SYS_RAW 기준 전형값이다. EN 임계만으로 차단이 2.88~3.14V까지 달라질 수 있고 저항 오차와 EN 누설, 팩 전압 강하도 있다. 먼저 SD 기록을 닫도록 부하 시험으로 펌웨어 문턱을 정한다. 보호팩은 계속 사용한다. TP4054 셀 온도 차단 추가는 보류 상태다. 팩 온도 및 입력 전류 확인 없이 밀봉 상태 충전을 승인하지 않는다.

PS/SYNC는 전 버전 R101 10kΩ으로 SYS_RAW에 올려 절전 허용, VSEL은 계속 GND다. 강제 PWM 비교 시험 시 R101을 제거하고 R102 0Ω을 넣는다. L1은 Würth 74438356015 1.5µH 유지. 코치보트는 D13 1A 정격을 포함해 전원 경로를 검증하고 18V 입력에서 U17 탭 발열을 확인한다. 70mA 가정 시 약 0.91W다.

[TI TPS63070](https://www.ti.com/lit/gpn/TPS63070) · [Würth 74438356015](https://www.we-online.com/components/products/datasheet/74438356015.pdf) · [AOS AO3401A](https://www.aosmd.com/sites/default/files/res/datasheets/AO3401A.pdf) · [UMW TP4054](https://www.umw-ic.com/static/pdf/eb3610588054f57e6e6a0d4a4c0d470b.pdf)

## 4. 외장 센서와 통신

- R48/R49 4.7kΩ은 상시 +3V3에 연결한다. R58이 GPIO45를 LOW로 유지하는 부팅 중에도 U15 초기화가 가능하다. U24 SN74LVC2G66DCTR과 C80 100nF를 추가했다. 외장 포트가 필요 없으면 U24·C80 없이 내부 UI만 시험할 수 있다. U25 USBLC6-2SC6는 J13 옆 선택 ESD 자리다.
- GPIO45 HIGH에서 U18 전원과 U24의 양방향 데이터 두 선이 함께 연결된다. 전원과 버스 순차 제어 기능은 없다. 외부 전원과 5V 센서는 쓰지 않는다. 외부 풀업 병렬값과 기동 중 역급전을 실측한다. 시간 초과 시 GPIO45를 LOW로 내려 외부 회로를 끊고 내부 통신부터 복구한 후 방전과 재기동을 확인한다. 붙어 있는 동안의 버스 고착은 여전히 가능하다.
- GNSS U12 SN74AXC4T245PWR 한 개를 유지한다. R39/R40은 5.1kΩ ERJ-3EKF5101V로 변경했다. R91·92와 같은 부품으로 세 대에 12개가 필요하다. 내부 71kΩ 전형 풀다운을 고려한 7kΩ 이하 권장값이다.
- GCT USB4105-GF-A-120은 회로 기준이다. HRO용 기존 PCB와 섞지 않는다. U1 가까이 R103·104 USB D−/D+, R105 TX43 직렬 자리를 잡고 모두 0Ω으로 시작한다. 모듈 내부 저항 확인 전 22~33Ω 또는 499Ω으로 바꾸지 않는다. J1.4에는 외부 TX를 연결하지 않는다. 프로그래밍과 콘솔은 J2로 한다.
- J14 외장 GNSS는 R43을 제거하고 R81을 넣는다. 보드 전원이 필요한 3.3V 액티브 안테나만 R94를 넣고 LNA_EN 동작과 100mA 이하 부하를 확인한다. 자체 급전 시 R94는 비운다. J15 외장 Wi-Fi는 R70을 빼고 R93을 넣는다. LoRa는 J16 선 또는 J10 U.FL 한 쪽만 연결한다. L2·3·4 제조사 Coilcraft 정정, L5는 Murata를 유지한다.

[TI U24 핀표와 DCT0008A 랜드](https://www.ti.com/lit/gpn/SN74LVC2G66) · [TI AXC §7.3.9](https://www.ti.com/lit/ds/symlink/sn74axc4t245.pdf#page=19) · [Espressif 권장 회로](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html)

## 5. 검증과 제작 전 남은 일

KiCad 10.0.8 넷리스트의 237개 참조번호와 719개 핀을 대조했다. 136개 연결망, 명시적 NC 50핀, 미해결 U3.13 한 핀이다. 변경 전 683핀 중 669핀은 같은 네트명이며 14핀의 변경과 새 36핀을 별도 대조했다. BT1 외 236개 부품의 심볼 핀과 프로젝트 풋프린트 패드 번호를 비교했다. 기계 고정 MP는 제외한다. 버전별 BOM에서 0Ω 경로와 충전·CAN·USB·UART 선택을 확인했다. 이 검사는 물리 패드 치수나 동작을 보증하지 않는다.

[PAM8904E 제조사 핀표](https://www.mouser.com/datasheet/2/115/PAM8904E-2998457.pdf#page=2)에 EP13의 전기적 지시가 없다. [Adafruit의 접지 사례](https://github.com/adafruit/Adafruit-STEMMA-Piezo-Driver-Amp-PCB/blob/main/Adafruit%20STEMMA%20Piezo%20Driver%20Amp.brd#L11224-L11374)는 참고만 한다. U3와 BZ1을 비우고 음향 시험은 보류한다.

PCB 작업 때는 기존 C30 차이(J2·L1·Q5·U12·U16·U17·LED 등)와 C31 신규 R97~106·U24·U25·C80, L5 라이브러리 전환을 함께 반영한다. 기존 배선을 보존한 채 변경분을 검토하고 USB 차동쌍, 절연 경계, 전원 루프와 발열, RF 정합을 검증한다. DRC와 실제 전원 투입 시험은 아직 하지 않았다.

