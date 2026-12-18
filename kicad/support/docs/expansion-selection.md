> **이력 문서** · 현재 J12는 [C41의 U15 디지털 확장 패드](C41/README.md)다. 아래 표시기와 GPIO 겸용 연결은 폐기했다.

**2026-12-14 · C35 회로 및 PCB 배치 초안**　[실장표와 검증](C35/README.md) · [핀맵](module-pinmap.md)

C35 · A4 12장. 6장 U27 출력과 +3V3 사이에 7장 R117 20mΩ을 넣고 U29 INA190A2QDDFRQ1로 측정한다. GPIO10 ADC1_CH9, U15 P16 측정 활성화, SD SPI2 MISO13·MOSI11·CS12·SCK46이다. 기존 SD 설정으로 실행하지 않는다. GPIO9 DONE, GPIO39/40 UI, GPIO45 부저, GPIO2·21 기상은 유지한다. 펌웨어 적용 전 R114를 열어 둔다. J1 외부 UART 사용 전 R108·109를 분리한다. Q6와 D13은 동시에 실장하지 않는다.

**제작 보류.** ERC 0건, 회로도와 PCB 불일치 0건, 트랙·비아 0개, 미배선 499건, DRC 경고 3건. C34까지의 기록은 이력이다.

J12는 8개 패드다. R73~76은 네 버전 모두 미실장이다. 센서와 디버그 OLED는 J13을 사용한다.

---

## 이전 설계 기록

# 선택 가능한 디스플레이·Qwiic·GNSS 회로

**2026-12-09 C15 최신 — 버튼 ESP32 직결:** 사용자 승인으로 **버튼1 GPIO2(RAK27), 버튼2 GPIO21(RAK41), GNSS PPS GPIO41(RAK18)**로 변경했다. J3/J4의 기존 ESD·1k/100nF·10k 풀업은 유지하고 U15 INT는 NC로 분리했다. R60을 P04 풀다운으로 재사용, R82/R83/R84를 P05/P16/P17 10k 풀다운으로 추가했다. J12.3은 R75 기본DNP를 통한 PPS 관측용이며 GPIO41의 화면 SCK 예약은 해제했다. USB19/20 개발·GNSS UART43/44는 유지한다. 회로198개/PCB183개,100×62mm·4층·무배선,11장A4/C15. **배터리 온도 방식은 미정이며 TP4054 유지, Qwiic 추가 보호 확대는 보류, 기존 시험기 펌웨어와 엑셀·PL·FigJam·기존 연결도는 변경하지 않았다.** 상세: [변경·검증·미완료](review-c15.md). 아래 날짜별 기록은 이전 판본의 이력이다.

**2026-12-09 C10 · 전원 복구/절연 급전/배치:** TCA4307 U19·C65·R77–R79·R59·TP13 삭제. **GPIO45(RAK23) → TPS22919 ON**, R58 10k로 부팅 LOW. J13은 UI SDA9/SCL40 직결, R48/R49는 QWIIC_3V3 풀업. BNO17/18 전용 버스 유지. **U20 TMR 6-2411WI 절연5V + D13**을 추가해 D8 USB/D9 Qi와 VEXT_CHG에서 OR, TP4054 입력과 D10 시스템 경로로 분기했다. U17은 CAN측 전용. **현재는 명목12V 설계 초안이며 D5 강하 때문에 NMEA 커넥터9V 동작을 보장하지 않는다.** 기존 AXC1T45×3은 유지; TXS0102 교체는 사용자 우려로 검토 보류했다. 사용자 스케치에 맞춰 상단 BLE/IMU/GNSS, 하단 전원/CAN/SD/부저 순으로 100×62mm·4층·178개 풋프린트를 배치했다. 트랙/비아/구리 채움0. 회로193개 참조·PL80개 그룹. 펌웨어/실물/EMC/제조 검증 전. [상세·한계](review-c10.md).

**2026-12-09 C8 · J12 표면 테스트 패드:** 사용자 “그냥 패드로 뽑자”에 따라 J12를 **2×4 표면 패드8개, 피치2.54mm, 패드1.5mm**로 변경했다. 구멍·페이스트·커넥터·상대 하우징·STEP 없이 앞(34.5,46)mm에 둔다. 기존8개 연결과 R73–R76 기본 미실장 선택은 유지한다. J12는 BOM/CPL 제외이며 구매 수량0이다. OLED는 J13 Qwiic을 사용한다. 100×50mm·4층·192개 풋프린트·무배선, 다른191개 부품은 그대로다. 아래 C7 GH8 표기는 이전 이력이다.

**2026-12-09 디버그 OLED 선정:** 사용자 링크의 **SparkFun Qwiic OLED 1.3인치 128×64, LCD-23453 (SSD1306)**을 개발용 외장 화면으로 선정했다. J13에 표준 Qwiic 케이블로 직결하며 3.3V, SDA9/SCL40, 기본 7비트 주소0x3D를 사용한다. BNO086 전용17/18은 유지한다. 기존 시험기 코드의0x3C 및 `imu::bus()` 의존성, 새 보드 Qwiic 전원/버스 EN 초기화는 후속 포팅 항목이다. 선정·엑셀 기록이며 구매·펌웨어 적용·실기 구동 완료가 아니다. 올해 제품의 디스플레이 없는 운용과 이잉크 보류/J12 보존은 유지한다. [제조사 제품](https://www.sparkfun.com/sparkfun-qwiic-oled-1-3in-128x64.html), [연결 가이드](https://docs.sparkfun.com/SparkFun_Qwiic_OLED_1.3in/hardware_overview/).

**2026-12-09 이잉크 후속 개발로 보류:** 사용자 “24pin이 기본이고 중간에 보드가 있는거네. 이잉크는 나중에 하는게 나을듯” 결정에 따라 이잉크 패널·외부 구동 보드의 선정/구매와 구동 펌웨어 구현은 후속으로 미룬다. DESPI-C02와 GDEY029T94/GDEY042T81은 조사 후보이며 확정 BOM으로 추가하지 않는다. 기존 J12 GH8 확장 회로·PCB 배치·핀 배정은 보존한다. 이번 결정은 이잉크 개발 순서의 변경이며 J12 삭제·GPIO 재배정·선택저항의 실장 상태 변경 지시로 확대하지 않는다. 올해 실제 경기정 모듈은 디스플레이 없이 LED·부저 및 BLE/LoRa로 상태를 확인하는 방향을 유지한다.

## 선정한 디버그 OLED 연결 · 2026-12-09

**LCD-23453은 메인 PCB에 실장하는 패널이 아니라, 필요할 때 J13에 연결하는 완성 보드다.** PL의 ‘외장과 하네스’에 개발 세트당1개 기준으로 기록했다. 표준 Qwiic 케이블의 길이는 미선정이며, 올해 경기정 제품의 기본 표시 장치는 기존 LED와 부저다.

| 항목 | 적용 기준 |
|---|---|
| 화면 | 1.3인치, 흰색 단색128×64, SSD1306 |
| 화면 치수 | 발광 영역29.42×14.7mm; 패널34.5×23.0×1.4mm. 전체 모듈 PCB 외곽과 구분 |
| 전원 및 연결 | J13.1 GND, .2 스위칭3.3V, .3 SDA9, .4 SCL40. 변환 보드/추가 reset 선 불필요 |
| 주소 | 공장 기본7비트0x3D 유지.0x3C는 OLED 뒤쪽 주소 점퍼를 바꾸는 대안 |
| 펌웨어 후속 | OLED에 UI9/40 버스를 전달하고0x3D로 설정. 기존 `imu::bus()`와 분리. GPIO45 전원 재인가 적용; TCA4307 제거, UI/Qwiic 공유 상태 |
| 풀업 | OLED2.2kΩ + 현재 Qwiic 출력측4.7kΩ 병렬은 약1.50kΩ. 추가 센서/케이블 포함해 파형 확인 후 한 쌍만 유지하는 구성을 검토 |

전원에는 레귤레이터가 없으므로5V를 공급하지 않는다. 기존 SSD1306 128×64 화면 구성은 재사용 기반이며, 버스/주소/전원 초기화가 달라 현재 코드의 무수정 동작을 보장하지 않는다. 이번에는 문서와 엑셀만 갱신했고 회로·PCB·펌웨어는 변경하지 않았다. 실기 검증은 후속이다. 제조사 근거는 위 제품/가이드와 [공개 회로도](https://cdn.sparkfun.com/assets/9/6/d/8/c/SparkFun_Qwiic_OLED_1.3in_Schematic.pdf)다.

## 이잉크 드라이버 연결 확정 · C7 · 2026-12-09

사용자 “eink driver 보드에 연결하는 핀구성으로 해줘” 승인으로 **J12 GH8을 실제 회로·PCB·라이브러리에 반영**했다. 드라이버용 전원2선과 신호6선이며, 생패널 FPC에 직접 연결하지 않는다. 기존1–8번 기능과 MCU GPIO를 유지한다. [이전12핀 구성 보존본](../reports/eink-8pin/before/kicad/support/docs/expansion-selection.md).

| 핀 | 신호 | 연결 |
|---|---|---|
| 1 | DISP_3V3 | R76을 거친3.3V, C61=1µF/C62=100nF |
| 2 | GND | 시스템 접지 |
| 3 | DISP_SCK | GPIO41 → R75=33Ω |
| 4 | DISP_MOSI | GPIO38 → R73=0Ω |
| 5 | DISP_CS | GPIO42 → R74=0Ω |
| 6 | DISP_DC | TCA9535 P12 / 물리핀15 |
| 7 | DISP_RST_N | TCA9535 P13 / 물리핀16 |
| 8 | DISP_BUSY | TCA9535 P14 / 물리핀17, 입력 |

커넥터는 **JST SM08B-GHS-TB(LF)(SN)**, 상대 **GHR-08V-S**, 압착단자 **SSHL-002T-P0.2**다. 앞(34.5,46)mm·0°에서 아래로 접속한다. 핀 순서는 프로젝트 규격이므로 [Seeed ePaper Breakout](https://wiki.seeedstudio.com/XIAO-eInk-Expansion-Board/) 등 드라이버의 신호명에 맞춰 변환 케이블을 만든다. 3.3V 전원/논리 드라이버를 사용하고 전원 전류·BUSY 극성·reset 시간은 실제 보드 선정 후 대조한다. 별도5V 전원이나 부가 SD/터치의 MISO는 이8핀에 없다.

**이잉크 사용 시:** R73/R74/R76=0Ω, R75=33Ω을 실장하고 R71/R72는 미실장한다. 현재 기본 CAD의 선택저항 DNP 표시는 유지했다. 화면 없는 경기정과 CAN 코치보트 구성을 보존하기 위한 조립 선택이며, 커넥터만 꽂아 기본 DNP 경로로 동작한다고 설명하지 않는다. 펌웨어는 소프트웨어 SPI와 확장칩의 DC/RESET/BUSY 접근을 구현해야 하며 실물 구동 검증 전이다. SD 전용SPI2와 LoRa SPI3는 그대로다.

이전9번 EN·10번 추가GND·11/12번 I²C는 삭제했다. U15 P15/핀18은 **UI_SPARE_P15**, R57 10k 풀다운을 유지한 예비 입력으로 남겼다. BUSY 변화로 TCA9535 공통 INT가 발생할 수 있으므로 버튼과 구분해 읽는다. R76은 선택저항이며 전자식 전원 차단기가 아니다. I²C OLED는 **J13 Qwiic:1=GND,2=3.3V,3=SDA9,4=SCL40**을 사용한다. BNO086 전용17/18과 분리는 유지한다. 코치보트 CAN과 SPI 화면은38/42를 공유해 동시에 연결하지 않는다.

**제조사/라이브러리 대조:** [JST 공식 GH 도면](https://www.jst.com/wp-content/uploads/2025/06/eGH.pdf) p2–3의 피치1.25mm·8극A8.75mm·몸체B13.25mm·깊이4.05mm·높이4.25mm를 대조했다. 공식 KiCad10.0.8의 normal 풋프린트/STEP를 프로젝트 안으로 복사하고 모델 상대경로만 바꿨다. 신호 패드는 **0.6×1.7mm**, 고정부는 **1×2.7mm**다. JST 참조 랜드의0.6×1.35mm와 다른 추가 toe 길이는 KiCad 라이브러리 선택이며 제조사 수치로 혼동하지 않는다. 기존 GH12 라이브러리는 보존했다.

검증은 [C7 보고서](../reports/eink-8pin/verification.json)를 따른다. 기존641개 핀 연결에서 삭제한 J12.9–12만 제외한637개 연결과 나머지191개 풋프린트를 대조했다. 외곽·4층·절연 예약 영역·배선0 유지,11장 A4 PDF를 확인했다. 기존 PAM EP13 ERC1건과 내부랜드 간격 DRC24건은 그대로이며 추가 오류는 없다. [JLC C265111](https://jlcpcb.com/partdetail/SM08B-GHS-TB%28LF%29%28SN%29/C265111)은2026-12-09 확인 기준 **재고0개·선주문 최소23개**다. 이전 GH12 재고는 이월하지 않았다.

PL·핀맵 엑셀과 로컬 연결도·배치도를 갱신했다. **FigJam 웹 원본은 이번 C7 미반영**이다. 기존 탭에서 디버거 연결 실패와 시간 초과가 발생해 수정하지 못했으며 로컬 자료의 갱신과 구분한다.

**GitHub 확인 보완:** 화면 갱신 때문에 IMU 읽기가 밀렸던 이력은 실제로 있다. 원격 최신main은 버스를 공유한 채 MPU-9250 FIFO100Hz + 기록 중OLED1Hz로 처리한다. 신규 BNO 전용버스와 기존 코드의 처리 방법을 구분하며, [원격 확인 기록](module-pinmap.md#기존-동작-코드의-i²c-공유-확인--2026-12-08)을 따른다.

**기존 코드 대조:** OLED는 `imu::bus()`에 직접 붙어 기존 MPU-9250과 GPIO9/40을 공유한다. 새 PCB의 BNO17/18·OLED/UI9/40 분리를 적용하려면 화면 드라이버의 버스 의존성도 바꿔야 하며, 기존 펌웨어는 그대로다. 공유 버스 초기화 실패 이력과 근거는 [핀맵의 기존 코드 확인](module-pinmap.md#기존-동작-코드의-i²c-공유-확인--2026-12-08)을 따른다.

## 디스플레이 모듈 실제 인터페이스 비교 · 2026-12-08

사용자 “확장핀이12핀인데 … OLED, LCD, e ink … 인터페이스 살펴”에 따른 조사다. 아래는 C7 적용 전 비교 이력이며 현재 구현은 위8핀 표를 따른다. 아래 수는 호스트와 드라이버 보드 사이의 실제 연결 가닥 수이며 전원/GND를 포함한다. 생패널 FPC 접점 수 또는 MCU 개발보드 전체 GPIO 수와 다르다.

| 제조사 사례 | 호스트 연결 | 전원 포함 수 |
|---|---|---|
| [SparkFun Qwiic OLED 1.3in SSD1306](https://docs.sparkfun.com/SparkFun_Qwiic_OLED_1.3in/hardware_overview/) | 3.3V, GND, SDA, SCL | 4 |
| [Adafruit SSD1306 SPI 배선 예](https://learn.adafruit.com/monochrome-oled-breakouts/wiring-128x64-oleds) | VIN, GND, DATA, CLK, CS, DC, RST | 7; 자동 리셋형은 RST 생략 가능 |
| [Waveshare ST7789 1.54in LCD](https://www.waveshare.com/product/displays/lcd-oled/1.54inch-lcd-module.htm) | VCC, GND, DIN, CLK, CS, DC, RST, BL | 8 |
| [Seeed ePaper Breakout](https://wiki.seeedstudio.com/XIAO-eInk-Expansion-Board/) | 전원, GND + SCK, MOSI, CS, DC, RST, BUSY | 8; 공식 표의 신호6개와 전원2개 합산 |
| [Adafruit Sharp Memory LCD](https://learn.adafruit.com/adafruit-sharp-memory-display-breakout/wiring) | VIN, GND, CLK, DI, CS | 기본5; 추가 노출 핀 전체를 모두 연결하지 않음 |

[Good Display DESPI-C02](https://www.good-display.com/blank7.html?productId=516)는3.3V SPI 어댑터이며 패널측24핀 FPC를 제공한다. ‘24핀 패널’이 ‘ESP32 GPIO24개 필요’라는 뜻은 아니다. 필요한 패널 전원·승압·FPC 처리는 해당 드라이버 보드에서 맡고, 호스트측 전압/핀 순서는 보드별로 대조한다. Sharp Memory LCD의 COM 반전은 SPI 명령 또는 외부 신호로 규정 주기에 맞춰 유지해야 하며 생패널의 DISP/EXTCOMIN 등을 무조건 생략한다는 뜻은 아니다.

C7 이전 netlist에서 J12는 **e-paper 기본8핀 + DISP_EN1핀 + 추가GND1핀 + I²C2핀 =12핀**이다. 이12핀은 특정 제조사 표준 커넥터가 아니라 여러 표시 방식을 담은 프로젝트 인터페이스다. 기존 `lora-range-test/firmware-idf/main/display.cpp`는 SSD1306·128×64·I²C0x3C이며 별도 CS/DC/BUSY를 사용하지 않는다. 새 PCB에서는 J13 Qwiic3.3V와 GPIO9/40·전원/버스 EN 초기화를 맞춰 개발용 OLED를 연결하는 방향이 가장 단순하다. 위 SparkFun 사례의 기본 주소는0x3D이고0x3C로 변경할 수 있어 무조건 기존 코드와 무수정 호환이라고 하지 않는다.

아래는 C7 이전에 비교한 선택안이다. 현재는8핀 SPI + 별도 Qwiic으로 확정했다.

- I²C OLED는 기존 Qwiic J13을 사용하면 별도 화면 커넥터가 필요 없다. 센서와 함께 연결할 때 주소/분기/풀업은 확인한다.
- SPI 확장을 남기면서 현재 개별 제어 기능을 유지하려면 I²C2핀과 추가GND1핀을 빼 **9핀**으로 정리할 수 있다. 추가GND 제거 여부는 실제 케이블 길이·리턴 경로와 함께 판단한다.
- **8핀**으로 만들려면 EN을 드라이버측에서 처리하거나, 마지막 제어핀을 e-paper의 BUSY 입력 / LCD의 BL 출력으로 선택 사용한다. 이는 어댑터·펌웨어를 표시기별로 맞추는 설계안이며 모든 제품의8핀 순서가 같다는 뜻은 아니다.
- 현재 DC/RST/BUSY/EN은 TCA9535에 있으므로 일반 라이브러리의 MCU GPIO 호출을 그대로 적용할 수 없다. BL ON/OFF는 GPIO 방향 변경으로 가능하지만 TCA9535에 하드웨어 PWM은 없다. SCK/MOSI/CS는 소프트웨어 SPI 계획이고, 빠른 컬러 TFT 전체 화면 갱신 성능은 검증 전이다. 이 한계는 커넥터 핀 수와 별개다.

현재 J13은 C5 Qwiic으로 전환했고 PCB 배치도 반영했다. 아래 최초 확장 구현의 부품 수·페이지 수·미배치 표기는 당시 이력이며 현재 전체 보드는 [통합 보드](unified-board.md)를 따른다.


2026-12-08 사용자 “선택할 수 있도록 회로를 구성” 승인 반영. 메인 회로에 **선택 회로와 Qwiic 회로 2페이지**를 추가했다. 기존 188개 컴포넌트에 23개를 추가해 211개다. 회로도·로컬 라이브러리·핀맵·검토 PDF 기준이며 **새 부품의 PCB 배치/배선과 펌웨어 적용은 아직 아니다.** 기존 70×70mm/4층/무배선 PCB는 이전 배치를 유지한다. 아래 회로 선택을 전체 전원 설계 또는 제조 완료로 해석하지 않는다.

## 조립 선택표

| 구성 | 실장 | 미실장 | 조건 |
|---|---|---|---|
| 기본, 화면/CAN 없음 | 선택 저항 없음 | R71–R76 | 기본 저장 상태. 원치 않는 핀 공유를 막음 |
| 기존 I²C OLED | J13 Qwiic | 화면용 R73–R76 불필요 | SDA9/SCL40, Qwiic 전원·버스 EN 초기화. 주소/풀업 확인 |
| SPI e-paper / Sharp Memory LCD | 후속 재설계 | 기존 GPIO41 SCK 예약 해제 | C15부터 GPIO41은 GNSS PPS 입력. 현재 J12는 완성된 SPI 화면 인터페이스가 아님 |
| 코치보트 CAN | R71/R72=0Ω, 해당 NMEA부 | R73–R75 | GPIO38 TX/42 RX, ESP32 TWAI. I²C OLED는 J13 Qwiic으로 별도 가능 |
| 기본 GNSS 패치 | R43 및 기존 AE1 경로 | R81/J14 | 기존 ANT-GNCP-TH258L15 정합 경로 유지 |
| 외부 GNSS 안테나 | R81=0Ω, J14 | R43 | 기존 C49 DC 차단/수신기 유지. AE1은 불필요 시 미실장 |

**R71과 R73, R72와 R74를 함께 실장하지 않는다. R43과 R81도 동시에 실장하지 않는다.** R71–R76/R81/J14는 실제 KiCad DNP 표시다. 전원 전체 실장 변형은 별도 계획이며 자동 완성된 제조 BOM이 아니다. R75=33Ω은 초기 감쇠값으로 파형 확인 후 조정한다. 핀별 점퍼로 제품 동작 중 바꾸는 방식이 아니라 전원을 끄고 부품 실장으로 선택한다.

## J12 이잉크 드라이버 커넥터

현재8핀 순서·품번·드라이버 연결·선택 실장 조건은 위 C7 표를 따른다. 별도 EN과I²C는 J12에 없다.3.3V 전원/논리이며 표시기측 FPC·승압·리셋/BUSY 타이밍은 드라이버 보드에 맞춘다. 일반 MCU GPIO API만 사용하는 화면 라이브러리는 DC/RESET/BUSY를 TCA9535로 접근하도록 수정해야 한다. 빠른 컬러 TFT 전체화면 갱신은 검증하지 않았다.

## J13 Qwiic와 센서 전원 복구

JST **SM04B-SRSS-TB(LF)(SN)** 옆꽂이1.0mm 4핀 SMT. **1=GND, 2=QWIIC_3V3, 3=QWIIC_SDA, 4=QWIIC_SCL**. 뒤(70,46)mm, 하단 접속. **3.3V 전원·논리만 허용**한다. 5V 센서나 외부 전원 센서를 그대로 연결하지 않는다. 4핀에는 전용 인터럽트/리셋 선이 없다.

- U18 **TPS22919DCKR**: +3V3 → QWIIC_3V3. P16/핀19가 ON 제어. 입력/출력1µF, QOD–출력에 R80=1kΩ. 자동 복구형 과전류 보호가 있는 부하 스위치이며 사용자 설정100mA 제한기나 역전류 차단기는 아니다.
- U19 **TCA4307DGKR**: UI40/9 → 분리된 Qwiic SCL/SDA. P17/핀20이 EN 제어, 전원은 상시3.3V. 바이패스100nF, 출력측4.7kΩ 풀업은 QWIIC_3V3에 연결했다. READY는10kΩ 풀업과 TP13으로 확인한다.
- 기존 R58/R59 10kΩ 풀다운으로 전원/버스 EN은 리셋 시 LOW다. UI/버튼 전원과 BNO 전용 I²C는 그대로 유지한다.
- 복구 순서: **BUS_EN=0 → PWR_EN=0 → 센서 전압 방전 확인/대기 → PWR_EN=1 → 센서 기동 대기 → BUS_EN=1.** EN LOW에서 TCA4307은 양쪽 버스를 분리하고 precharge도 끈다. 센서 전원 OFF 상태에서 BUS_EN을 HIGH로 유지하지 않는다. 자동 고장 검출 자체가 모든 전원 순서 오류를 막아 주는 것은 아니다.
- TCA4307은 최대400kHz, 약40ms stuck-low 감지 후 최대16클록 복구를 제공한다. 보드/케이블 부하와 풀업 합성값에 따라 속도를 정하며 처음에는100kHz로 검증한다. 초기 센서 전류 예산100mA는 설계 배분값이고 실제 사용 부하 및 전체 전원 여유를 확인해야 한다.

일반 여유 MCU GPIO는 이번 배정에서 없다. 화면 미실장 시41, CAN/화면 모두 미선택 시38/42는 추후 재배정 가능하다. GPIO45/46은 부트 스트랩 제약으로 보존한다. TCA9535 P15는 풀다운을 유지한 예비포트이며 MCU 직접 GPIO와 다르므로 추가 직접 INT 요구는 별도 핀 계획이 필요하다.

## GNSS RF 선택과 제조사 대조

J14는 **Hirose U.FL-R-SMT-1(80)** 시험/외부 안테나 선택 포트다. RAK LoRa·Wi-Fi/BLE의 MHF4 결정을 바꾸지 않는다. J14는 C49를 거쳐 **DC 차단**되므로 능동 안테나에 전원을 공급하지 않는다. 수동 안테나 또는 외부 바이어스 어댑터를 사용한다. 바이어스 전압·전류·LNA 이득·보호는 선택할 안테나에 맞춰 별도 설계해야 한다.

R43/R81 선택점은 RF 배치 시 짧게 모으고 미사용 가지의 긴 스텁을 만들지 않는다. 50Ω 전송선·층별 구리 금지·정합·ESD와 케이블 고정을 검토한다. PCB 외곽/안테나 품번 변경이나 외부 안테나의 수신 우위는 확정하지 않았다. 기존 패치의70×70mm 권장 조건은 그대로 유효하다.

| 신규 라이브러리 | 제조사 대조 / 구현 |
|---|---|
| TPS22919DCK | TI Rev.B p3:1IN/2GND/3ON/4NC/5QOD/6OUT. p25 DCK0006A:0.9×0.4mm, pitch0.65, 열 간격2.2mm. 기존 프로젝트 제조사 랜드 재사용 |
| TCA4307DGK | TI Rev.B p3:1EN/2SCLOUT/3SCLIN/4GND/5READY/6SDAIN/7SDAOUT/8VCC. p23 DGK0008A:1.4×0.45mm, pitch0.65, 열 간격4.4mm, R0.05. 마스크+0.05mm, paste1:1 |
| JST GH8 | 현재 C7: 공식 KiCad 신호0.6×1.7mm/pitch1.25, 고정부1.0×2.7mm. JST 참조랜드와의 차이는 위 대조 기록 참조 |
| Qwiic | JST SH 권장 랜드: 신호0.6×1.55mm, 고정1.2×1.8mm, 피치1.0mm. 공식 KiCad normal 풋프린트 그대로 사용. [도면·근거](qwiic-connector.md) |
| U.FL | Hirose Aug2025 p12 권장 동박과 대조. 공식 KiCad 동박 유지, 제조사 paste 별도 적용:신호0.85×0.80mm/접지2.00×0.90mm(도면 대비90° 회전). stencil0.10/0.12mm |

부품 제조사 권장 랜드를 우선하므로 IPC normal이라고 일괄 이름 붙이지 않는다. 수동 부품은 기존0603 normal 풋프린트를 유지한다. 모든 심볼은 물리 핀 번호가 보이고 NC도 표시한다. 전체 KLC 인증/완전 통과나 제조 승인을 뜻하지 않는다.

근거: [TI TPS22919](https://www.ti.com/lit/ds/symlink/tps22919.pdf), [TI TCA4307](https://www.ti.com/lit/ds/symlink/tca4307.pdf), [JST GH](https://www.jst.com/wp-content/uploads/2025/06/eGH.pdf), [JST SH 도면](https://www.jst-mfg.com/product/pdf/eng/eSH.pdf), [SparkFun Qwiic 핀 순서](https://www.sparkfun.com/qwiic), [Hirose 원본 카탈로그](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/8850/PdfFile_828479.pdf). 원본은 `support/sources/expansion-selection-20261208/`에 보관했다.

## 최초 확장 구현 당시 검증 및 남은 작업 · C7 이전 이력

ERC는 기존 PAM8904E U3 EP13 미확인1건만 남고 신규 오류·경고는 없다. 선택별 실제 연결, 기존 무관한 회로 보존, 핀/패드 번호와 제조사 치수는 `support/reports/expansion-verification.json`으로 확인한다. 검토 PDF14페이지는 모두 A4다. 새 PCB 배치/배선/DRC, 소프트웨어 SPI 속도, Qwiic 전원 순서와 정지 복구, 최종 안테나/패널 어댑터 실물 시험은 남아 있다. 코치보트 본체 전원·USB 입력 선택, 기존 포고에서 USB-C로의 CAD 전환 등 과거 미완료 항목을 이번 확장으로 완료 처리하지 않는다.

핀맵 엑셀과 로컬 상세/미니멀 연결도를 갱신했다. [FigJam 경기정 단말기 배치안](https://www.figma.com/board/L1UA6BUivirEkTdgzNfmHh/?node-id=27-222)에는 J12/J13, 화면·CAN 선택, GNSS RF 선택과 PCB 미반영 상태를 표시했고, 기존 상세도 UI SDA를9로 수정했다. 과거 전원 구성·ADC의 FigJam 전체 동기화 완료를 의미하지 않는다.
