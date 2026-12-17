# C37 메인 보드 검토

2026-12-16 · KiCad 10.0.8 · **제작 보류**

[메인 PCB](../../../sailing_device_main.kicad_pcb) · [상태등 회로 13쪽](../../preview/main-circuits.pdf#page=13) · [핀맵](../module-pinmap.md) · [4층 배선](layers.png) · [핀별 변경](pin-changes.txt) · [넷별 선폭](main-net-widths.csv)

## 상태등과 전원

| 기능 | 회로 | 동작 |
|---|---|---|
| 상태등 네 개 | U1.24 GPIO0 → R121 100 Ω → D1 → D2 → D3 → D4 | [WS2812B-2020-V6](https://www.lcsc.com/product-detail/C52917434.html) 네 개. 각 VDD에 C91~C94 100 nF. D4 DO는 종단 개방 |
| 전원등 | +3V3 → R120 10 kΩ → D20 적색 0603 → GND | R117 뒤 전압이 있으면 점등. 딥슬립 포함. 순방향 전압 1.8 V 가정 시 약 0.15 mA. 실외 시인성과 대기전류를 확인한다 |
| 경기정 충전등 | VEXT_CHG → D12 적색 0603 → R28 1 kΩ → U7.1 CHRG_RAW_N | 기존 TP4054가 직접 구동한다. MCU 정지 중에도 충전 중이면 켜진다. U28과 U15 P04는 상태를 읽는다 |
| 확장 포트 | U15 P00~P03, 핀 4~7 | R44~R47 10 kΩ 풀다운. 기본 입력, 각 저항 1번 패드에서 접근한다. 전용 커넥터는 없다 |

기존 0603 단색 D1~D4 및 병렬 3 mm D14~D17 자리를 RGB 네 개로 통합했다. D1~D4의 중심은 유지했다. R44~R47을 U15 쪽으로 옮겼다. 상태등 사이 세 선은 앞면에만 있다. R121에서 첫 LED까지 95.93 mm, 비아 3개다. 앞면 GNSS 정합부를 피하려고 UI_SCL의 뒷면 한 구간을 옮겼다. RF·USB·SD의 기존 신호 트랙은 유지했다.

### 펌웨어와 첫 시험

1. [RAK3112 핀표](https://docs.rakwireless.com/product-categories/wisduo/rak3112-module/datasheet/)상 16 MB형은 GPIO33~37을 쓸 수 없고 GPIO4는 모듈 내부에서 사용한다. 기존 기능을 유지하려고 GPIO0을 부팅 후 공유했다. R2 10 kΩ 풀업을 유지하고 J1.5는 R122 1 kΩ을 통해 연결했다. 다운로드할 때만 J1.5를 LOW로 하고 RMT 송신 전에 해제한다. [스트랩 유지 시간](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html)은 CHIP_PU 상승 후 3 ms다. 일반 부팅, 강제 다운로드, 워치독 재시작, 딥슬립 복귀를 모두 시험한다. 문제가 생기면 R121을 열어 데이터선을 분리해 비교한다.
2. [TCA9535](https://www.ti.com/product/TCA9535)는 400 kHz I²C로 레지스터를 쓰므로 WS2812에 필요한 수백 ns 펄스를 생성할 수 없다. [ESP32-S3 RMT](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/rmt.html)로 송신하는 펌웨어를 별도로 구현한다. [Worldsemi V1.4 3~5쪽](../../sources/worldsemi/WS2812B-2020-V6_V1.4_EN.pdf#page=3) 기준 예시로 20 MHz 분해능에서 0은 HIGH 6틱·LOW 19틱, 1은 HIGH 13틱·LOW 12틱이다. 1비트 1.25 µs, 한 번에 GRB 96비트, 전송 전후 LOW 300 µs 이상을 둔다. 절전 전 전체 소등 프레임을 보내고 스트랩 LOW 유지로 인한 R2 전류와 부팅 영향을 피한다.
3. 3.3 V에는 하한 여유가 없다. 저전압 배터리, LoRa·Wi-Fi 송신과 SD 기록을 겹쳐 D1·D4의 전원 최저값, DI 파형, 오색 표시를 확인한다. 초기 밝기를 제한하고 이후 백색까지 올린다. 5 V 백색 광학 시험 조건을 합산하면 네 개가 144 mA다. 3.3 V에서의 최대 전류는 측정해야 한다.

## RAK3112와 RF

![모듈과 GNSS 급전부](rf-review.png)

좌표는 보드 왼쪽 위를 원점으로 한 mm다. 그림은 실제 배선과 패드의 투시도다. 내부 기준면은 그림에서 생략했다.

- **U1 하부** [RAK의 RF 및 배치 지침](https://docs.rakwireless.com/product-categories/wisduo/rak3112-module/datasheet/)과 [랜드 그림](https://images.docs.rakwireless.com/wisduo/rak4630-module/datasheet/pcb_footprint.png)에 모듈 하부 전체 배선 금지는 표시되지 않는다. 그림은 공용 랜드 자료로 보이며 모든 하부 배선에 대한 제조사 보증은 없다. NI형의 안테나는 모듈 밖에 있다. 15 × 23 mm 아래 비아 28개, 앞뒤 마스크 텐팅 설정, 다른 앞면 부품 패드 0개. 2층 GND는 면적 330.81/345 mm²로 한 영역이다. 비아 마스크 처리와 모듈 밑면 간섭을 제작사에 확인한다.
- **확인한 항목** U1.15와 37 옆 접지 14·16·36·38은 약 0.9 mm 트랙으로 GND 비아에 각각 연결된다. 2층은 써멀릴리프 없이 직접 연결한다. RF 급전·정합 13개 넷의 트랙은 1층 0.20 mm, 신호 비아 0개다. 안테나 의도적 공백 외부에서 트랙 폭까지 투영해 2층 GND 공백 0 mm²를 확인했다. AE1 상단 중앙 15 × 10.3 mm, AE2 좌상단 6.6 × 6.5 mm 영역에 타 신호, 비아, 구리 채움이 없다. 안테나 자체 패드와 급전·튜닝 연결은 유지한다.
- **부분 충족** [Espressif RF·USB 권고](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/pcb-layout-design.html)의 급전선 아래 타 신호 회피, 분기 최소화, 접지 비아 밀집은 완전히 충족하지 않는다. GNSS AE1 급전선 x=50 아래로 4층 BNO_SCL, UI_SCL, LED_DATA가 각각 y=11.75, 12.10, 13.00에서 지나간다. 외부 GNSS 경로도 LED_DATA와 교차한다. LoRa J10~J16 아래에 SD_SCK가 지난다. 이 교차점들은 2층 GND와 3층 +3V3을 사이에 둔다. 평면상 교차 자체가 전기적 접속이나 실제 잡음을 뜻하지는 않는다.
- **수정 우선순위** ① 기판사 4층 적층과 완성 동박 두께로 RF 50 Ω, USB 차동 90 Ω ±10%를 계산한다. ② Wi-Fi R70/R93 분기와 LoRa J10~J16 3.25 mm 공용 구간을 검토한다. U.FL만 쓰면 선 안테나 패드까지 개방 스텁이 남는다. GNSS_ANT_MATCHED의 (49.05,18.90) 직각 굴곡과 RF 양옆 GND·비아 간격도 조정 대상이다. ③ USB 두 선의 층 전환 비아에 근접한 리턴 경로를 보강한다. 각 선 비아 1개, 가까운 GND 비아까지 중심 간 2.18/2.20 mm이며 뒷면 인접층은 3.3 V다. SD_SCK 84.03 mm, 비아 5개는 카드 고속 기록 파형을 확인한다.
- **실물 확인** 최종 함체와 실제 안테나 조립 상태로 임피던스와 정합을 확인한다. LED 소등·백색 고정·연속 갱신, SD 기록, Wi-Fi·BLE·LoRa 송신을 하나씩 바꿔 동일 위성의 L1/L5 C/N₀와 고정 상태의 IMU 헤딩 변화를 비교한다. USB는 케이블 양방향과 전송 중 파형을 확인한다.

## 국제 표준의 적용 범위

[IPC-2221C](https://www.electronics.org/TOC/IPC-2221C-TOC.pdf)와 [IPC-2228](https://www.electronics.org/TOC/IPC-2228_TOC.pdf)은 일반 PCB와 RF 설계 검토에 참고했다. 공개 목차·범위만 확인했다. 정식 조항별 적합 판정은 하지 않았다. 제조사 배선 권장 사항과 국제 표준의 요구사항을 구분한다.

선박 전자장비의 시험 후보는 [IEC 60945:2002 및 정오표](https://webstore.iec.ch/en/publication/3959)다. [IEC 61000-4-2](https://webstore.iec.ch/en/publication/68954)는 정전기 내성, [IEC 61000-4-3](https://webstore.iec.ch/en/publication/59849)은 방사 RF 내성 시험 방법이다. 실제 적용 규격·판본은 용도와 판매 지역에 맞춰 정한다. 방출·내성 및 무선 송신 적합성은 완제품 시험 전 미판정이다.

## 검사와 실장 예시

메인 100 × 78 mm, A4 13장. 236개 풋프린트, 트랙 1,601개, 비아 270 → 279개. 신호 3개와 전원·GND 6개가 늘고 3 mm LED 홀 8개가 빠져 전체 드릴 수는 289 → 290개다. [드릴 집계](drill.txt) · [ERC](main.erc.json) · [DRC](main.drc.json). 오류, 미연결, 회로도와 PCB 불일치 각 0건. 기존 실크 경고 27건은 문자 높이·두께 26건과 J12 IO41/IO42 간격 1건이다.

[경기정 I²C](main-Race_I2C.csv) · [경기정 UART](main-Race_UART.csv) · [코치보트 I²C](main-Coach_I2C.csv) · [코치보트 UART](main-Coach_UART.csv). C36의 비표시부 실장 조건과 예외를 보존한 비교용 표다. 행마다 보드 한 대 기준으로 부품을 한 번씩 기록했다. 빈 DNP는 해당 예시의 실장 항목이다. 실제 실장 여부는 사용자가 정한다. Q6와 D13은 동시에 실장하지 않는다. NMEA 보드 실장표와 기존 구매 이력은 변경하지 않았다.

[GPIO0 대안과 RF·EMI 재검토](gpio-rf-check.md) · [3층 전원면 경계와 LoRa 배선](emi-crossings.png) · [교차 위치 26곳](ref-splits.csv)
