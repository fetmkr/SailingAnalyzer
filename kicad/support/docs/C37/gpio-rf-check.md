# C37 · GPIO0 대안과 RF·EMI 배선 재검토

2026-12-16 · [메인 PCB](../../../sailing_device_main.kicad_pcb) · [기존 검토](README.md) · [핀맵](../module-pinmap.md) · [경계 좌표 26곳](ref-splits.csv)

**제작 전 배선 개선과 실측이 필요하다.** 아래 GPIO 변경은 제안 단계다. 회로, PCB, 펌웨어와 실장표는 C37 상태다. 기존 배선과 같은 파일인지 바이트 단위로 대조했다. NMEA 보드는 트랙과 비아가 0개여서 배선 적합성을 판정할 수 없다.

## GPIO0을 부트 전용으로 되돌리는 방법

현재 U15 P00~03은 10 kΩ 풀다운이 있는 예비 핀이다. U1의 직접 연결 중 전원 감지, 리셋, 부저 모드처럼 느린 제어는 이미 대부분 U15에 있다. 상태등에 한 개의 **MCU** 출력이 필요하다. [TCA9535 400 kHz I²C](https://www.ti.com/product/TCA9535)로 [WS2812의 펄스](../../sources/worldsemi/WS2812B-2020-V6_V1.4_EN.pdf#page=4)를 만들 수 없다.

| 구성 | 데이터 출력 | 조건과 비용 |
|---|---|---|
| 경기정 전용, SPI 기록 유지 | GPIO38, U1.11 → R121 | 경기정 예시 두 개에서 R71·R73 모두 미실장. GPIO38을 LED로 재배선하면 된다. 코치는 CAN TX라 그대로 공용화할 수 없다. 선택 연결 없이 병렬로 묶으면 CAN 데이터가 LED로 간다 |
| 두 모델 공용 권고 | GPIO12, U1.32 → R121 | SD를 하드웨어 SDMMC 1비트로 변경. J9.2 DAT3에서 GPIO12를 분리하고 R65 10 kΩ은 +3V3에 그대로 둔다. SD 배선과 펌웨어 변경, 카드 장시간 시험이 필요하다 |
| SPI 유지, U15 P00으로 SD 카드 선택 | GPIO12를 LED로 사용 | 현재 R44 풀다운을 그대로 연결하면 R65와 분압된다. 풀다운을 없애고 R65 풀업을 유지해야 한다. CS 제어 코드를 바꾸고 외부 Qwiic 고착 시 SD 기록까지 멈출 위험을 감수해야 하므로 비추천 |

공용안에서는 GPIO0의 기존 R2 풀업과 J1.5 부트 경로를 유지하고 LED 분기만 분리한다. GPIO46은 기존 클록, GPIO11은 CMD, GPIO13은 DAT0으로 쓴다. GPIO46은 스트랩이므로 클록에 풀업을 추가하지 않는다. 버튼 GPIO2·21은 직접 기상, GPIO9는 절전 중 워치독 응답, GPIO14와 GPIO41은 IMU 인터럽트와 PPS 타이밍 때문에 유지한다. GPIO45는 부저 PWM이라 확장기로 옮기기 부적합하다.

**펌웨어 대조** 기존 시험기 `firmware-idf/main/sdcard_idf.cpp` 28~57행과 `main/power.cpp` 493~504행을 확인했다. 이전 RAK15002의 약한 풀업 때문에 SDMMC를 보류했던 이력이다. 이번 C37 실장 예시 4종은 R64~68 모두 10 kΩ이다. 기존 코드의 SPI2 초기화·종료와 절전 중 CS·CLK·MOSI 고정 처리를 그대로 사용할 수 없다. 카드 전원을 완전히 껐다 켠 상태에서 초기화하고, 저속으로 시작한 뒤 연속 기록·CRC·절전 복귀·무선 동시 송신을 시험한다.

[ESP-IDF SD SPI](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/sdspi_host.html) 드라이버는 소프트웨어로 칩 선택을 제어한다. [드라이버 소스](https://github.com/espressif/esp-idf/blob/v5.5.2/components/esp_driver_sdspi/src/sdspi_host.c#L115-L127)의 CS 출력은 MCU GPIO다. [ESP32-S3 SDMMC](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/sdmmc_host.html)는 GPIO 매트릭스와 1선 데이터 모드를 지원한다. [풀업 요구](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/sd_pullup_requirements.html)는 CMD와 DAT0~3 각각 10 kΩ이다.

## 배선에서 새로 확인한 점

![3층 전원면 경계와 LoRa 근접 배선](emi-crossings.png)

**우선순위 1 · SD와 LoRa** 4층 SD_SCK가 J16의 중심에서 가로 0.15 mm 차이로 1층 선 안테나 납땜 패드 바로 밑을 지난다. 2층 GND와 3층 +3V3은 이 지점에서 이어져 있다. LoRa 선 안테나를 연결하는 위치라 SD 클록 경로를 먼저 바꾸는 것을 권한다. J10 U.FL만 쓰면 3.25 mm의 개방 분기가 남는다. J9를 U1 쪽으로 당겨 SD 배선을 함께 단축할 수 있는지 검토한다.

| U1에서 J9까지 | 평면 중심선 길이 | 층 전환 |
|---|---:|---:|
| CLK | 84.03 mm | 5 |
| MOSI → CMD 후보 | 76.88 mm | 3 |
| MISO → DAT0 후보 | 72.26 mm | 3 |
| CS → DAT3 분리 후보 | 67.83 mm | 3 |

풀업 분기와 비아의 수직 길이는 뺐다. [Espressif SDIO 지침](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/pcb-layout-design.html#sdio)의 50.8 mm 이내 권장, CLK 대비 ±1.27 mm, 층 변경 회피를 참고 목표로 보면 현재 세 신호는 모두 길다. 이는 SDIO 지침을 이용한 보수적인 비교다. 현 SPI와 제안한 SDMMC에서 오동작한다는 판정으로 해석하지 않는다. 길이만 맞추려고 우회선을 더 늘리지 않는다.

**우선순위 2 · 4층 신호와 3층 전원면** 4층 각 넷의 연속 배선 중심선을 3층 채움 폴리곤에 투영했다. 같은 4층 경로가 서로 다른 3층 넷 영역으로 넘어가는 경우만 세었다. 신호·전원 포함 12개 넷 26곳이며 동일 전원면의 비아 공백은 제외했다. BNO_SDA 2곳, BNO_INT_N 2곳, BUZZ_PWM 2곳, HOST_PPS_3V3 1곳과 GNSS_TX_1V8 4곳부터 검토한다. LED_DATA·SD_SCK는 이 집계에 없다. 2층 GND는 유지하고 4층 신호를 한 기준면 안으로 옮기거나 구간별로 1층을 이용한다. [TI SBAA405B 25쪽](https://www.ti.com/lit/an/sbaa405b/sbaa405b.pdf#page=25)은 기준면 분할 회피 사례다. 전원면 경계가 실제 방사량에 미치는 영향은 주파수와 귀환 경로에 따라 달라진다.

**우선순위 3 · 임피던스와 안테나** [RAK3112 RF 지침](https://docs.rakwireless.com/product-categories/wisduo/rak3112-module/datasheet/)과 [ESP32-S3 배선 지침](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/pcb-layout-design.html)을 대조했다. RF 13개 넷은 앞면 0.20 mm, 비아 0개이며 안테나 공백 밖의 트랙 폭 아래 2층 GND가 이어진다. [Taoglas Rev.N §7.6~7.7](../../sources/antenna-c16/Taoglas_GGBLA.125.A_RevN.pdf#page=26)과 [Johanson Rev.5 3쪽](../../sources/antenna-c16/Johanson_2450AT18B0100001E_Rev5.pdf#page=3)의 구리 비움은 확보했지만, Johanson의 양옆 접지와 비아가 있는 GCPW 형상은 재현하지 않았다. WIFI_ONBOARD_RF에서 가장 가까운 GND 비아 중심까지 최소 4.31 mm다. GNSS 정합부 직각, Wi-Fi 선택부 분기, 급전선 아래 4층 교차도 남았다. 적층과 선폭·접지 간격을 같이 결정한 뒤 제조사 임피던스 계산과 쿠폰 측정으로 RF 50 Ω, USB 차동 90 Ω ±10%를 확인한다.

**USB와 전원** D+/D−는 U1에서 J2까지 1층으로 이어진다. 각 1개 비아는 후면 U21 ESD 보호 분기용이다. U1→J2 A6/A7까지 D+/D− 32.32/28.57 mm, B6/B7까지 29.47/29.07 mm다. 직렬저항 몸체와 패드 내부 전파, U21 분기는 제외한 트랙 중심선 길이다. 접점 방향별 차이에 유의하고 두 방향 모두 검사한다. U21.2에서 GND 비아까지 1.05 mm다. [ST USBLC6-2 DS4260 Rev.7 6쪽](../../sources/support-circuits-2026-12-06/USBLC6-2.pdf#page=6)의 짧은 방전 경로를 위해 U21 분기와 인접 귀환 경로를 함께 검토한다. [TI TPS63070 SLVSC58B §11.1](../../sources/support-circuits-2026-12-06/TPS63070.pdf#page=32)의 근접 0603 C26·C29는 확보했다. U8.10 PGND와 U8.4 제어 GND는 같은 앞면 구리로 연결되고 한 비아를 공유한다. PGND에서 가장 가까운 GND 비아 중심까지 2.57 mm다. 주변 구리를 포함해 전력 귀환이 제어 GND를 경유하는 부분을 먼저 줄인다. 비아 총수를 줄여도 여기는 보강 후보로 남긴다.

## 규격별 판정

| 근거 | 적용 범위와 판정 |
|---|---|
| [IPC-2221C](https://www.electronics.org/TOC/IPC-2221C-TOC.pdf), [IPC-2228](https://www.electronics.org/TOC/IPC-2228_TOC.pdf) | 일반 PCB와 RF 설계. IPC-2228 §3.2.4.1.2~3 배선과 디커플링, §6.2 접지 비아, 부록 A.3 마이크로스트립을 검토 항목으로 삼았다. 공개 범위와 목차만 확인해 정식 조항별 충족 판정은 유보한다. 위 수치는 CAD 측정과 부품사 권고다. |
| [IEC 60945:2002](https://webstore.iec.ch/en/publication/3959) 및 [시험 항목](https://webstore.ansi.org/preview-pages/iec/preview_iec60945%7Bed4.0%7Db.pdf#page=5) | 선박용 항해·무선 장비의 시험 후보. §9.3 방사 방출, §10.4 방사 RF 내성, §10.9 정전기 내성은 미시험. 유선 코치보트는 장비 분류와 포트에 따라 §9.2 전도 방출과 §10.3 전도 내성도 검토한다. §11.2는 주변 자기 컴퍼스와의 안전거리로, 내장 BNO086 헤딩 정확도 시험은 별도로 해야 한다. |
| [IEC 62742:2021](https://webstore.iec.ch/en/publication/32640) · [IEC 60533:2015](https://webstore.iec.ch/en/publication/23161) | 선박 설치 EMC 기준 후보. 비금속 선체와 금속 선체를 구분한다. 장비의 플라스틱·알루미늄 케이스만으로 적용 규격을 정할 수 없다. |

완제품에서 SD 연속 기록, LED 갱신, 부저, LoRa·Wi-Fi 송신을 개별 및 동시 동작시켜 위성별 C/N₀와 고정 헤딩을 비교한다. EMC 시험은 최종 함체, 실제 안테나, 포고 충전 및 코치보트 케이블 조건을 포함한다. 국가별 송신 출력·불요발사 적합성도 별도다. 이 검토는 인증 또는 생산 승인서가 아니다.
