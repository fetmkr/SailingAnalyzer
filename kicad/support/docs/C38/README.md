# C38 공용 메인보드 실장 가이드

2026-12-17 · [메인 PCB](../../../sailing_device_main.kicad_pcb) · [회로도](../../preview/main-circuits.pdf) · [핀맵](../module-pinmap.md) · [NMEA 2000 보드](../../../sailing_device_nmea.kicad_sch)

경기정과 코치보트는 같은 메인 PCB를 쓴다. 전원을 분리한 상태에서 모델별로 실장 부품을 선택한다. 펌웨어에서도 같은 모델을 선택해야 한다. 코치보트에만 별도 C36 NMEA 2000 보드를 연결한다.

| 구분 | 경기정 | 코치보트 |
|---|---|---|
| GPIO1 · U1.26 | ADC1_CH0로 배터리 측정 | TWAI CAN 수신 |
| U5 · R21 1 kΩ · C17 100 nF · C20 100 nF | 실장 | 비움 |
| C21 1 µF · SD 클록 귀환 경로 | 실장 | 실장 |
| R72 0 Ω · J17.4 수신 | 비움 | 실장 |
| GPIO38 · U1.11 | R71 비움 | R71 0 Ω 실장 후 J17.3 송신 |
| J17 및 전원 | Q6 실장, D13과 J17 비움 | D13과 J17 실장, Q6·배터리·충전부 비움 |
| GPIO42 · U1.19 | R121 100 Ω → D1~D4, D1 입력에 R123 100 kΩ 풀다운 | 동일 |
| GPIO0 · U1.24 | R2 풀업과 R122 → J1.5 부트 입력 | 동일 |

**동시 실장 금지** Q6와 D13을 함께 넣으면 배터리로 우회 전류가 흐를 수 있다. R72를 쓸 때는 U5와 R21을 빼서 두 출력이 연결되지 않게 하고 C17도 빼서 수신 신호에 100 nF가 걸리지 않게 한다. 위 표는 선택부 요약이다. 전체 조립은 아래 모델별 목록을 기준으로 한다.

### 조립 후 모델 표시

전원을 넣기 전에 위 표와 실장 상태를 대조한다. FETM 로고 왼쪽의 흰색 칸(2.5 × 2.5 mm) 중 **한 칸에만** 검은 점을 찍는다. 코팅 전에는 잉크와 코팅제의 호환성을 확인한다.

- **RACE** 경기정. Q6 실장, D13과 J17 비움.
- **COACH** 코치보트. D13과 J17 실장, Q6 비움.

실크는 육안 식별용이다. 실장 구성과 펌웨어의 모델 설정은 별도로 맞춘다.

### 상태등 D1~D4 · 최종 선정 보류

네 실장표의 WS2812B-2020-V6는 시제품 검증용이다. [제조사 V1.4 3~4쪽](../../sources/worldsemi/WS2812B-2020-V6_V1.4_EN.pdf#page=3)의 5 V 광학 시험 조건으로 환산하면 네 개 단색은 48 mA, 백색은 144 mA다. 실제 3.3 V 소비전류와 최대치는 실측 전이다. D20 전원등과 D12 충전등은 별도다.

시제품에서는 단색 저밝기로 시작한다. 배터리 하한 부근과 코치보트 유선 전원에서 무선 송신·SD 쓰기와 함께 네 개를 점등해 D1·D4의 전원 핀과 각 GND 사이 최저 전압, 기동과 깜빡임, 색 변화를 확인한다. 밝기 제한은 평균 소비전류를 낮추지만 동작 전압 여유를 보장하지 않는다. [전압 계산과 판정 근거](../circuit-evidence.md#c38-variant-led)

## 회로도에서 경로 확인

- [1장](../../preview/main-circuits.pdf#page=1)에서 상단의 두 실장 조건과 U1 핀을 확인한다. GPIO0은 부트 전용이다.
- [7장](../../preview/main-circuits.pdf#page=7)에서 경기정 U5.1 → R21 → ADC_CAN_RX → GPIO1로 이어진다. C17은 GPIO1에서 접지로 연결한다. 배터리 전압은 ADC 전압의 약 4.3배다.
- [8장](../../preview/main-circuits.pdf#page=8)과 [9장](../../preview/main-circuits.pdf#page=9)에서 코치보트는 GPIO38 → R71 → J17.3 → J18.3 → U16.2로 송신하고 U16.3 → J18.4 → J17.4 → R72 → GPIO1로 수신한다. 두 보드 사이에는 1번부터 6번까지 같은 번호로 연결하는 케이블을 쓴다.
- [13장](../../preview/main-circuits.pdf#page=13)에서 두 모델 모두 GPIO42 RMT → R121 → D1 → D2 → D3 → D4다. D20은 전원등, 경기정 D12는 TP4054 충전등이다.
- R73과 R74는 두 모델 모두 비운다. J12.4 MOSI 시험 시 R71을 빼고 R73을 넣는다. J12.5 CS 시험 시 R121을 빼고 R74를 넣어 상태등을 분리한다. J12에는 SPI 클록이 없다.

## 실장표

| BNO086 통신 | 경기정 | 코치보트 |
|---|---|---|
| I²C | [경기정 I²C](main-Race_I2C.csv) | [코치보트 I²C](main-Coach_I2C.csv) |
| UART | [경기정 UART](main-Race_UART.csv) | [코치보트 UART](main-Coach_UART.csv) |

DNP가 적힌 행은 해당 예시에서 비운다. 기본 공유 회로도는 선택 부품을 모두 표시한다. 네 예시에서 C72는 기존 RF 정합 계획대로 초기 개방이다. GPIO9 DONE 펌웨어를 검증하기 전에는 예시와 달리 R114를 비운다.

## 배선과 검증

- [C38 회로와 두 보드 변경 검증](routing-17/README.md) · [실크 갱신 전 거버와 드릴](routing-17/CAM-review-only.zip)

- [이전 메인 SD 클록 귀환 경로](routing-16/README.md) · [C21 전후 비교](routing-16/C21.png) · [C21 검토 당시 거버와 드릴](routing-16/main-SD-return-review.zip)
- [이전 SD 클록 50 Ω 설계](routing-15/README.md) · [SD 배선 전후 비교](routing-15/SD.png)
- [이전 USB 배선 검증](routing-14/README.md) · [USB 거버 비교](routing-14/USB.png)
- [이전 J2 장공 변경](routing-13/README.md) · [J2 확대](routing-13/J2.png) · [검토용 거버·드릴](routing-13/main-J2-070-review.zip)
- [이전 메인과 현재 NMEA 검토](routing-12/README.md) · [기준면 그림](routing-12/return.png) · 두 보드의 모든 비아는 일반 관통형이다. USB 평행 구간의 차동 임피던스 추정값은 90.3 Ω이며 실측은 남아 있다.
- R72는 뒷면 (112.15, 120.50) mm로 옮겨 GPIO1 비아에서 선택 패드까지 1.775 mm만 분기했다. R74는 뒷면 (115.75, 125.00) mm로 옮겨 상태등 신호에 연결되는 미사용 분기를 줄였다. KiCad 절대 좌표 기준이다.
- [두 프로젝트의 제조 규칙과 비아 수정](routing-11/README.md) · [거버 전후 비교](routing-11/changes.png) · 최소 0.10 mm 마스크 댐 조건은 유지한다.
- [직전 메인 RF 배선과 검증](routing-10/README.md) · [전후 비교](routing-10/compare.png) · [메인 4층](routing-10/main-all.png) · [선폭과 길이](routing-10/main-lengths.csv)
- [이전 메인 배선과 현재 NMEA 배선](routing-09/README.md) · [전후 그림](routing-09/routing.png) · [메인 134개 넷의 증감](routing-09/main-delta.csv) · [09 전원면 경계](routing-09/ref-splits.csv)
- KiCad 10.0.8에서 메인과 NMEA 모두 ERC 오류, DRC 오류·경고, 미연결, 회로도 불일치 각 0건이다. [ERC 경고](routing-12/erc-review.csv)는 메인 10건, NMEA 1건이다. 메인은 부품 자리 237개, 트랙 1,541개, 비아 328개다. NMEA는 4층으로 전환했고 부품 자리 21개, 트랙 76개, 비아 34개다. 네 실장표 모두 D1 입력 풀다운 R123 100 kΩ을 추가했다. D20과 R120은 기존 실장 상태를 유지했다. 핀맵은 유지했다.
- 펌웨어와 실물 검증이 남아 있다. 전원 투입 시 GPIO1과 U16 RXD 파형, 배터리 ADC, CAN 수신을 확인한다. 상태등과 SD 기록, IMU 동시 동작을 시험한다. GPIO42를 쓰는 외부 JTAG는 상태등 구동과 병행하지 않는다.
- 변경 전 자료는 [실크 경고 27건](silk-before.drc.json), [초기 배선 검토](routing-review.md), [IPC·IEC 검토와 시험 계획](standards-review.md)에 남겼다.
