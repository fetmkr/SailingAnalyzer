# C35 · 운항 중 3.3V 부하 전류 측정

2026-12-14 · KiCad 10.0.8 · **배치 초안, 제작 보류**

[회로도 7장](../../preview/main-circuits.pdf#page=7) · [핀맵](../module-pinmap.md) · [앞면](top.png) · [뒷면](bottom.png) · [보드](../../../sailing_device_main.kicad_pcb)

## NMEA 2000 분리 탭 · C35 배치 변경

[앞면 배치](top.png) · [뒷면 배치](bottom.png) · [분리부 검사](breakaway.json)

앞면 기준 왼쪽 아래 금색 구역에 J8, TP12, F1, D5~D7, U16·U17·U20, R61·R62, C51~C54와 C67~C69가 있다. J2와 J6는 오른쪽으로 3mm, J5는 1.25mm 이동했다. 케이스 가공 전 하단 커넥터 위치를 다시 확인한다. 안테나·RAK·IMU·GNSS 모듈과 SD 소켓 위치는 유지했다.

- **경기정**은 W1을 연결하지 않는다. 분리가 필요하면 부품 실장 전에 양쪽을 지지한 상태로 MB1~MB3 탭을 절단 공구로 잘라 잔여 돌기를 다듬는다. 배터리형은 D13을 비운다.
- **코치보트**는 세 탭을 유지하고, 뒷면 W1의 같은 번호끼리 짧은 절연 점퍼선 5개로 연결한다. 5V와 GND에는 부하 전류를 감당하는 선을 쓴다. 케이스에서 NMEA 구역을 따로 지지해 케이블 장력과 진동을 받지 않게 한다. R71·R72와 D13은 메인 쪽이다. NMEA 급전 시 배터리·Q6·충전부는 제외한다. **Q6와 D13은 동시 실장 금지.**

| W1 위부터 | 신호 | 연결 방향 |
|---|---|---|
| 1 | NMEA_ISO_5V | U20 절연 출력 → D13 → SYS_RAW |
| 2 | GND | 시스템 공통 귀환. N2K_GND와 분리 |
| 3 | CAN_RX | U16 → R72 → GPIO42 |
| 4 | CAN_TX | GPIO38 → R71 → U16 |
| 5 | +3V3 | 메인 → U16 로직 전원 |

W1은 뒷면 2 × 1.45mm 패드 5쌍이다. 행 피치는 2.54mm, 쌍의 중심 간격은 5.5mm다. 같은 번호의 패드가 KiCad에서 점퍼로 처리되므로 DRC는 실제 선의 누락을 검출하지 못한다. 조립 후 전원 투입 전에 5쌍의 도통, 인접 패드 간 단락, 시스템과 N2K 접지의 분리를 확인한다. W1과 MB1~3은 보드 전용이며 BOM과 자동 배치 목록에 들어가지 않는다. 기존 실장표에는 수작업 점퍼선이 포함되지 않는다.

2mm 가공 홈과 폭 5.4mm 탭 3개를 배치했다. 탭마다 지름 0.60mm 비도금 홀 6개를 0.85mm 피치로 뚫는다. 네 동박층에서 절단선을 가로지르는 패턴·비아·구리 채움을 금지했다. 비도금 홀 때문에 해당 영역은 패드 배치를 자동 차단하지 않으므로 부품 이동 후에는 패드 간섭도 다시 확인한다. 실제 제작 전 가공 업체에 슬롯·탭 공차와 분리 가능 여부를 확인하고 코치보트의 진동 지지 구조를 검증한다.

## 1차 시제품 3대에 추가되는 부품

[추가 구매목록 열기](purchase.html)

경기정 2대와 코치보트 1대에 모두 측정 회로를 넣을 때의 순수 필요량이다. 여유분과 보유 수량은 차감하지 않았다. C34 주문표는 당시 이력으로 보존했다.

| 부품 | 품번 · 링크 | 사양 | 3대 | 40대 | C34 대비 |
|---|---|---|---:|---:|---|
| U29 | [INA190A2QDDFRQ1](https://www.digikey.kr/ko/products/detail/texas-instruments/INA190A2QDDFRQ1/18159281) | AEC-Q100 Grade 1 · DDF 8핀 · 50V/V · ENABLE | 3 | 40 | 확정 · 컷 테이프 296-INA190A2QDDFRQ1CT-ND |
| R117 | [ERJ-8CWFR020V](https://www.digikey.kr/ko/products/detail/panasonic-industry/ERJ-8CWFR020V/4927004) | 20mΩ 1% 1W 1206 | 3 | 40 | 새 품번. 전류가 흐르는 필수 직렬 경로 |
| R118 | [ERJ-3EKF4990V](https://www.digikey.kr/ko/products/detail/panasonic-industry/ERJ-3EKF4990V/196380) | 499Ω 1% 0603 | 3 | 40 | R105·R110과 같은 품번 |
| C86·C87 | [CC0603KRX7R9BB104](https://www.digikey.kr/ko/products/detail/yageo/CC0603KRX7R9BB104/2103082) | 100nF 50V X7R 0603 | 6 | 80 | C85와 같은 품번 |
| R83 | [ERJ-3EKF1003V](https://www.digikey.kr/ko/products/detail/panasonic-industry/ERJ-3EKF1003V/196075) | 100kΩ 1% 0603 | 3 | 40 | R112와 같은 품번. 기존 R83 10kΩ을 대체 |

U29는 [TI 차량용 Q1](https://www.ti.com/product/INA190-Q1/part-details/INA190A2QDDFRQ1)으로 확정했다. DDF 8핀의 핀 배열과 패드, 이득은 유지한다. ENABLE이 없는 DCK 6핀은 호환되지 않는다.

TP13은 필터 앞 측정용 무실장 패드다. R117 자리를 비우면 주 전원이 끊긴다. 4종 BOM은 실장 예시이며 선택은 조립 시 결정한다. **Q6와 D13은 동시 실장 금지**다. 펌웨어에서 DONE을 보내기 전에는 R114를 열어 둔다. J1 외부 UART 사용 전 R108과 R109를 모두 분리한다.

| 구성 | 실장표 | 검토용 PDF |
|---|---|---|
| 경기정 I²C | [CSV](Race_I2C.csv) | [전체 표시](Race_I2C.pdf) |
| 경기정 UART | [CSV](Race_UART.csv) | [전체 표시](Race_UART.pdf) |
| 코치보트 I²C | [CSV](Coach_I2C.csv) | [전체 표시](Coach_I2C.pdf) |
| 코치보트 UART | [CSV](Coach_UART.csv) | [전체 표시](Coach_UART.pdf) |

## 전류가 지나가는 경로

6장 U8 → 3V3_AON → U27 → 3V3_SW → 7장 R117 → +3V3. C84와 QOD용 R115는 U27 쪽에 둔다. U29도 3V3_SW에서 전원을 받는다. R117 뒤의 전원 플래그는 KiCad에서 수동 소자를 통과한 +3V3 전원 공급을 표시한다.

- U29 7번 IN+와 8번 IN−는 각각 R117의 1번과 2번 패드 안쪽에서 별도 선으로 뽑는다. 고전류 경로의 구리 저항을 측정에 포함하지 않도록 켈빈 배선한다. U29 3번 REF와 4번 GND는 시스템 GND, 6번은 NC다.
- MCU·무선·SD·센서 등 +3V3 부하를 측정한다. 충전 전류, 벅부스트 손실, 워치독, U29 자체 전원, 절연 CAN 버스 쪽은 포함되지 않는다. 배터리 잔량은 기존 U5A와 GPIO1로 따로 읽는다.
- 20mΩ × 50V/V로 이상적인 변환비는 1V/A다. 1A일 때 션트 강하 20mV, 손실 20mW다. 2A에서는 40mV, 80mW다. U27의 기동 전류, 접점 및 배선 강하를 포함한 부하단 최저전압을 확인한다.
- 5번 OUT과 TP13 뒤 R118·C87은 시정수 49.9µs, 차단주파수 약 3.19kHz의 1차 필터다. C87은 GPIO10 가까이 두며 출력에 직접 연결하지 않는다. 고속 피크는 TP13과 오실로스코프로 비교하고, 평균·영점·ADC 비선형성은 실측 보정한다. 이 경로는 µA 단위 절전 전류 측정용으로 검증되지 않았다.

## 펌웨어 적용과 시제품 검증

1. **기존 SD 핀 설정으로 실행하지 않는다.** GPIO10은 U29 아날로그 입력 경로다. SPI2는 MISO13, MOSI11, CS12, SCK46으로 설정한다. GPIO46은 부팅 스트랩이므로 SCK에 풀업을 두지 않는다. 빈 슬롯과 카드 삽입 상태에서 각각 일반 부팅, GPIO0 LOW 다운로드, 워치독 재기동을 시험한다. 저속 초기화 후 20MHz 연속 기록과 재읽기를 시험한다.
2. U15 출력 레지스터 1의 비트 6을 LOW로 설정하고 구성 레지스터 1의 비트 6을 출력으로 전환한다. 다른 비트는 보존한다. 기록할 때 P16을 HIGH로 하고 초기 1ms 데이터는 우선 제외한다. 절전 전 LOW로 끄고 이때의 ADC 표본은 사용하지 않는다. R83은 전원 투입 시 기본 OFF를 유지한다. HIGH일 때 저항 소모는 약 33µA다.
3. ADC1_CH9 전류와 경기정 ADC1_CH0 배터리를 연속 변환 패턴에 넣는다. ESP-IDF에서 같은 ADC의 단발 변환과 연속 변환을 동시에 실행하지 않는다. 채널별 20kS/s를 시험 시작값으로 하고 시간 기준을 IMU와 공유한다. 코치보트는 전류 채널만 사용한다. 실제 표본 간격과 누락을 기록한다.
4. 알려진 부하로 ADC 전압과 션트 양단 전압을 비교해 영점과 이득을 보정한다. SD 기록, LoRa 송신, Wi-Fi 전송, 부저를 따로 켠 다음 동시에 켜서 전류 평균·최댓값과 자력계 원시값을 같은 구간에서 비교한다. 같은 전류에서도 부하 위치에 따라 자계가 달라질 수 있으므로 시험 전에는 헤딩 보정 계수를 적용하지 않는다.

## 검증 상태

[분리부 검사](breakaway.json) · [분리부 적용 전 회로 핀 검사](checks.json) · [ERC](erc.json) · [DRC](drc.json) · [C34 전원과 워치독](../C34/README.md)

A4 12장, 회로도 257개 참조 중 외장 BT1을 뺀 PCB 256개 풋프린트, 전기 핀 765개를 대조했다. 분리부 반영 후 기존 256개 풋프린트의 패드 809개를 대조했다. 32개 부품의 위치 또는 방향을 바꾸고 보드 전용 4개를 추가해 총 260개다. 기존 치수선 27개 중 이동한 커넥터의 기준점을 갱신했다. 검사용 외곽 출력에서 폐곡선 3개, 드릴 출력에서 탭 구멍 18개를 확인했다. 100×62mm 4층이며 2층은 시스템과 NMEA의 분리된 GND, 3층은 전원과 GND다. 트랙과 비아는 0개다. ERC 및 회로도와 보드 불일치는 0건이다. KiCad가 미배선 499건과 3층 고립 구리 영역 3건을 보고했다. 배선, 펌웨어 적용, 부팅과 전류 측정 실험은 남아 있다.

[TI INA190-Q1 핀표와 DDF0008A 랜드](https://www.ti.com/lit/ds/symlink/ina190-q1.pdf) 기준 패드 1.05×0.45mm, 피치 0.65mm, 열 간격 2.60mm다. [Panasonic ERJ8CW](https://industrial.panasonic.com/sa/products/pt/current-sensing-chip-resistors/models/ERJ8CWFR020V)의 [18~50mΩ 권장 랜드](https://industrial.panasonic.com/cdbs/www-data/pdf/RDM0000/DMM0000COL17.pdf)에서 안쪽 간격 2.2mm, 바깥 폭 4.6mm, 패드 높이 1.6mm를 선택했다. 핀은 [RAK3112](https://docs.rakwireless.com/product-categories/wisduo/rak3112-module/datasheet/)와 [ESP32-S3](https://documentation.espressif.com/esp32-s3_datasheet_en.pdf)의 패드·ADC·스트랩 표를 기준으로 했다.
