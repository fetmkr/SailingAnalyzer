# 경기정·코치보트 모듈 목록과 ESP32 전체 핀맵

**2026-12-10 C23 최신:** U1=RAK3112-9-SM-NI 확정. 패드15→R70→Wi-Fi/BLE 칩 안테나, 패드37→R69→J10 LoRa U.FL. R93/J15는 외부 Wi-Fi 선택 DNP. MHF4 케이블 제거. 실제 회로·PCB·라이브러리·PDF·PL·핀맵·주문표 반영. 221개 회로부품/215개 PCB풋프린트, 11장 A4. 아래 MHF형/NC/재고 근거는 과거 이력이다. [C23 연결·검증·남은 배선](rak-ni-c23.md).


**2026-12-10 C22 현재:** J2=GCT USB4105-GF-A USB-C(실물), CC1/2 각5.1k. U5A 배터리 ADC 유지, U5B CHG_IN_OK→U15 P05(pin9), TP4054 CHRG_N→P04(pin8); P04 입력전용/R60 VEXT_CHG 풀업. VBAT_PROT→VBAT. GNSS LNA_EN→1.8V 버퍼→전류제한3.3V→RF초크→J14 바이어스티는 기본미실장. 100×62mm/4층,209풋프린트,223회로부품/11장A4. J2/J5/J1/U21 이동과치수추가,배선초안. 경기정35/코치5대. 자세한검증·구매·한계는 [C22 기록](usb-bias-sense-c22.md). 아래날짜별기록은이전이력이다.


**2026-12-09 C15 최신 — 버튼 ESP32 직결:** 사용자 승인으로 **버튼1 GPIO2(RAK27), 버튼2 GPIO21(RAK41), GNSS PPS GPIO41(RAK18)**로 변경했다. J3/J4의 기존 ESD·1k/100nF·10k 풀업은 유지하고 U15 INT는 NC로 분리했다. R60을 P04 풀다운으로 재사용, R82/R83/R84를 P05/P16/P17 10k 풀다운으로 추가했다. J12.3은 R75 기본DNP를 통한 PPS 관측용이며 GPIO41의 화면 SCK 예약은 해제했다. USB19/20 개발·GNSS UART43/44는 유지한다. 회로198개/PCB183개,100×62mm·4층·무배선,11장A4/C15. **배터리 온도 방식은 미정이며 TP4054 유지, Qwiic 추가 보호 확대는 보류, 기존 시험기 펌웨어와 엑셀·PL·FigJam·기존 연결도는 변경하지 않았다.** 상세: [변경·검증·미완료](review-c15.md). 아래 날짜별 기록은 이전 판본의 이력이다.

**2026-12-09 C14 최신 — 잔여 검토·내일 PCB 작업 준비:** 사용자 TMR6W 결정으로 **U20=TMR 6-2411WI 확정**. 내부 USB J2에 U21 USBLC6-2SC6와 C70 100nF/50V/0603을 추가했다. 기존193개 연결·PCB178개 위치/패드 보존, 현재 회로195개/PCB180개·100×62mm·4층·무배선·11장A4다. 제조사 랜드 내부에만0.15mm 간격 규칙을 적용해 기존DRC22건 해소; 기타DRC0/미배선418, ERC는 PAM EP13 미확인1건 유지. 핀맵의 옛 CAN전원/GPIO45/TCA4307 표기, LED 초기화 설명과 커넥터 좌표를 현 CAD로 정정했다. **오늘 배선하지 않으며12월10일 PCB 작업을 진행한다. 엑셀·PL·FigJam·기존 연결도 보류 유지**(86파일 동일). 안테나 정확한 품번/keepout·LED 패키지·부저 EP13·최종 열/서지/충전 헤드룸은 남아 있다. 아래 날짜별 기록은 해당 판본의 이력이다. [검토·변경·남은 항목](review-c14.md).

**2026-12-09 C10 · 전원 복구/절연 급전/배치:** TCA4307 U19·C65·R77–R79·R59·TP13 삭제. **GPIO45(RAK23) → TPS22919 ON**, R58 10k로 부팅 LOW. J13은 UI SDA9/SCL40 직결, R48/R49는 QWIIC_3V3 풀업. BNO17/18 전용 버스 유지. **U20 TMR 6-2411WI 절연5V + D13**을 추가해 D8 USB/D9 Qi와 VEXT_CHG에서 OR, TP4054 입력과 D10 시스템 경로로 분기했다. U17은 CAN측 전용. **현재는 명목12V 설계 초안이며 D5 강하 때문에 NMEA 커넥터9V 동작을 보장하지 않는다.** 기존 AXC1T45×3은 유지; TXS0102 교체는 사용자 우려로 검토 보류했다. 사용자 스케치에 맞춰 상단 BLE/IMU/GNSS, 하단 전원/CAN/SD/부저 순으로 100×62mm·4층·178개 풋프린트를 배치했다. 트랙/비아/구리 채움0. 회로193개 참조·PL80개 그룹. 펌웨어/실물/EMC/제조 검증 전. [상세·한계](review-c10.md).

**2026-12-09 C9 회로 리뷰 반영:** 버튼 J3/J4–U4–필터–U15를 직접 배선으로 정리했다. D1–D4는 **HIGH=ON / LOW=OFF**, R44–R47 각1kΩ 한 개만 사용하고 R50–R53 풀업을 삭제했다. 전원 투입 후 출력 latch를0으로 쓴 다음 LED 포트를 출력으로 전환해야 한다. **KC 인증·보호회로 내장18650 1S1P**를 사용하므로 U6 BQ29700·Q3/Q4·R23–R26·C22를 회로/PCB/현 PL에서 제거했다. J5.2와 BT1.2는 시스템GND이며 VBAT_PROT는 외장 팩의 보호된 양극이다. Q1/Q2·MCP6002 배터리 측정 회로는 유지했다. 100×50mm·4층·180개 풋프린트·무배선. **NMEA → 절연5V → USB/Qi와 쇼트키 OR → 충전 입력 및 시스템 전원 분기**는 최신 설계 요구이며 상세 부품/회로는 아직 미구현이다. NMEA12V를5V노드에 직접 붙이지 않는다. 기존 코치보트 배터리 미실장 원칙은 유지하며 공통 입력 구조가 이를 지원하도록 한다. Qwiic 복구·안테나·레벨 변환은 이번 변경 대상이 아니다. [검토·구현 범위](review-c9.md).

**2026-12-09 C8 · J12 표면 테스트 패드:** 사용자 “그냥 패드로 뽑자”에 따라 J12를 **2×4 표면 패드8개, 피치2.54mm, 패드1.5mm**로 변경했다. 구멍·페이스트·커넥터·상대 하우징·STEP 없이 앞(34.5,46)mm에 둔다. 기존8개 연결과 R73–R76 기본 미실장 선택은 유지한다. J12는 BOM/CPL 제외이며 구매 수량0이다. OLED는 J13 Qwiic을 사용한다. 100×50mm·4층·192개 풋프린트·무배선, 다른191개 부품은 그대로다. 아래 C7 GH8 표기는 이전 이력이다.

**2026-12-09 디버그 OLED 선정:** 사용자 링크의 **SparkFun Qwiic OLED 1.3인치 128×64, LCD-23453 (SSD1306)**을 개발용 외장 화면으로 선정했다. J13에 표준 Qwiic 케이블로 직결하며 3.3V, SDA9/SCL40, 기본 7비트 주소0x3D를 사용한다. BNO086 전용17/18은 유지한다. 기존 시험기 코드의0x3C 및 `imu::bus()` 의존성, 새 보드 Qwiic 전원/버스 EN 초기화는 후속 포팅 항목이다. 선정·엑셀 기록이며 구매·펌웨어 적용·실기 구동 완료가 아니다. 올해 제품의 디스플레이 없는 운용과 이잉크 보류/J12 보존은 유지한다. [제조사 제품](https://www.sparkfun.com/sparkfun-qwiic-oled-1-3in-128x64.html), [연결 가이드](https://docs.sparkfun.com/SparkFun_Qwiic_OLED_1.3in/hardware_overview/).

**2026-12-09 C7 · 이잉크 드라이버8핀:** 사용자 승인으로 J12를 **JST SM08B-GHS-TB(LF)(SN) / GHR-08V-S**로 변경했다. 1=3.3V,2=GND,3=SCK41,4=MOSI38,5=CS42,6=DC(P12),7=RESET(P13),8=BUSY(P14). 별도 EN·추가GND·I²C 두 핀을 제거했고 U15 P15는 R57 10k 풀다운을 유지한 예비포트다. I²C OLED/센서는 J13 Qwiic9/40, BNO는17/18 전용을 유지한다. J12 앞(34.5,46)mm·하단 접속,100×50mm·4층·192개·무배선. SPI 화면과 CAN38/42는 선택 실장한다. 드라이버/패널 품번과 변환 케이블의 상대측 순서는 미확정이며 생패널 FPC 직결이 아니다. 회로·PCB·프로젝트 라이브러리·PL·핀맵·A4 PDF·로컬 연결도를 동기화했다. FigJam 웹 원본은 별도 확인 상태다. 상세는 `kicad/support/docs/expansion-selection.md`와 `kicad/support/reports/eink-8pin/`를 따른다.

## 기존 동작 코드의 I²C 공유 확인 · 2026-12-08

**후속 GitHub 직접 확인:** 원본 `fetmkr/SailingBLEWatchMonitor`의 최신 main=`eaa5f7a`, 별도 `strongestweapon/lora-range-test`의 최신 main=`e69f519`를 인증된 GitHub API로 확인했다. 두 저장소의 조회된 브랜치는 각각main뿐이다. 원본 원격 `display.cpp:130`은 여전히 `imu::bus()`를 사용한다. 원격 `app_main.cpp:2607–2610`은 화면 전송33.6ms·기존 IMU78Hz 병목을 기록하고, 기록 중 OLED를1Hz/평상시4Hz로 제한한다. 사용자가 기억한 화면 갱신 병목은 실제 이력이다.

[해결 커밋 dec7a3f](https://github.com/fetmkr/SailingBLEWatchMonitor/commit/dec7a3f9094ef11524139b4addab255eebbab374)과 [원격 SDLOG.md](https://github.com/fetmkr/SailingBLEWatchMonitor/blob/eaa5f7ae74bdf6c1d150c2a4b77b2079f9d0c7ed/SDLOG.md)는 MPU-9250 자체100Hz FIFO 샘플링, OLED1Hz 제한, SD writer 별도코어/버퍼를 설명한다. **해당 해결을 OLED·IMU의 물리적 I²C 분리로 기록하지 않는다.** 확인한 최신 원격 코드에서는 버스 공유가 유지된다. 짧은 당시52초 시험의100Hz 기록을 모든 상태의 장시간 실측 보장으로 확대하지 않는다. [원격 확인 증거](../reports/display-i2c-github/verification.json).

새 PCB의 BNO17/18·OLED/UI9/40 버스 분리와 기존 펌웨어는 구분한다. 새 보드 포팅 때 버스 핸들뿐 아니라 표시 작업의 블로킹이 수집 태스크를 지연시키지 않는 실행 구조도 검증해야 한다. 이번 조회로 CAD·펌웨어는 변경하지 않았다.


사용자 “이전 코드 봐”에 따라 `firmware-rak`과 `firmware-idf` 실제 구현을 대조했다. 기존 OLED와 IMU가 독립 버스였다고 설명하지 않는다.

- `lora-range-test/firmware-rak/include/board_rak.h:154–162`: 보드 명칭 I2C1은 SDA9/SCL40, I2C2는 SDA17/SCL18. 센서 슬롯으로 나가는 것은9/40 한 버스다.
- `lora-range-test/firmware-idf/main/imu.cpp:430–455`: IMU가9/40 버스를 만들고400kHz로 장치를 추가한다.
- `lora-range-test/firmware-idf/main/display.cpp:120–138`: OLED 주소0x3C를 `imu::bus()`에 직접 추가한다. 기존 IMU는 RAK1905/MPU-9250 주소0x68이다.
- `lora-range-test/firmware-rak/src/display_rak.cpp:15–33`: U8g2에 핀을 전달해 초기화하면서 공유 버스/IMU까지 멈췄던 이력과, Wire를 먼저 초기화하고 U8g2에 핀을 전달하지 않는 처리 방법이 기록돼 있다. I²C 공유 자체가 항상 고장 난다는 뜻은 아니다.
- `lora-range-test/firmware-idf/main/app_main.cpp:1142–1158`:17/18은 진단 스캔 시 임시 버스를 생성하고 삭제한다. OLED 전용 버스로 사용한 코드가 아니다.

**현재 새 PCB와 구분:** BNO086은17/18 전용, OLED·TCA9535·Qwiic 호스트는9/40 공유다. 기존 펌웨어의 `display.cpp`는 여전히 `imu::bus()`에 의존하므로, 새 PCB용 포팅 때 OLED에 UI 버스를 명시적으로 전달하도록 분리해야 한다. 현재 동작 코드는 변경하지 않았다. TCA4307은 Qwiic 분기 분리/복구 부품이며 독립 I²C 컨트롤러가 아니다.

기존 코드의 I2C1/2는 보드 핀 그룹 명칭이고 IDF의 `i2c_port=-1`은 컨트롤러 자동 할당이다. 새 PCB 문서의 I²C0/1 계획을 기존 펌웨어의 고정 하드웨어 포트 번호로 해석하지 않는다. 이 대조는 조사 기록이며 CAD·핀맵 배정·펌웨어 수정이 아니다.


**C6 · 2026-12-08:** J1 GH6을 여섯 신호 그대로 내부 정비 패드로 교체했다. 패드1=3V3,2=GND,3=TX43,4=RX44,5=BOOT_N,6=RESET_N. J2 USB와 나머지 커넥터·GPIO는 동일하다. [치수·BOM 제외·프로젝트 예외](j1-service-pads.md).

**단일 PCB:** GNSS/RF/1.8V/변환 포함 메인 한 프로젝트. J7 삭제. 옛 도터 커넥터 J15는 삭제했고 현재 J15 번호는 외부 Wi-Fi U.FL로 재사용한다. C3 PCB100×50mm, BNO086은 상단 BLE/GNSS 사이 (50,10)mm. GPIO·전기 연결 유지. [통합 배치 기록](unified-board.md).

**2026-12-08 전원:** TP4054 + RAK19007 전환 회로 반영. [제조사 대조·한계](tp4054-rak19007.md). J6=Qi 안정화5V 또는 솔라 GH2, NTC 제거; 통합 PCB에 배치, Qi 수신부/코일/배터리는 외부 하부. GPIO 배정은 유지.

**2026-12-08 선택 회로 반영:** UI SDA9 복원, CAN/화면 0Ω 선택, Qwiic 전원·버스 분리, 외부 GNSS RF 옵션이 실제 회로에 추가됐다. PCB 배치는 반영했고 펌웨어 적용·실물 검증은 후속이다. [실장 선택표·커넥터](expansion-selection.md).

2026-12-10 C23 통합 회로 기준. **RAK3112-9-SM-NI / ESP32-S3 / 16MB Flash / 8MB PSRAM** 확정이다. 아래 방향은 ESP32 기준이다. **GPIO 번호와 RAK 모듈 물리 패드 번호는 서로 다르다.**

**현재 연결:** GNSS UART1은 기존 시험기의 TX43/RX44를 유지한다. BNO086은 전용 I²C0 SDA17/SCL18와 INT14, SD는 기존 SPI2 MISO10/MOSI11/CS12/SCK13, LoRa는 내부 SPI3다. UI는 별도 I²C1 SCL40/SDA9, 콘솔은 USB19/20이다. GPIO1/ADC1_CH0은 MCP6002 A 배터리 버퍼 입력이며 330k/100k 분압으로 Vbat=4.3×Vadc다. B채널은 충전 입력 감지 CHG_IN_OK→U15 P05/TP2이며 GPIO9는 UI SDA다. SD 논리 카드 접점과10k 풀업을 회로에 추가했으며 물리 소켓은 Hirose DM3D-SF로 반영했으며 전원 차단부는 후속 설계다. 버스 번호는 새 PCB 펌웨어 적용 계약이며 실제 보드에 배포한 상태는 아니다.

## 모델별 실장 구성

**C15 현재 실장 구분:** 경기정은 보호18650·TP4054·Q6·배터리 측정을 사용하고 NMEA 전원/CAN부를 미실장한다. 코치보트는 NMEA 전원/CAN부를 사용하고 배터리·U7·Q6·충전부를 미실장한다. 한 PCB의 두 구성이다. 구매용 실장 BOM/엑셀은 C23 기준이다.

| 기능 블록 | 경기정형 | 코치보트형 | 상태/조건 |
|---|---|---|---|
| MCU/GNSS/IMU/SD/UI/부저 | 실장 | 실장 | 기존 핀 유지 |
| TPS63070 / GNSS LDO | 실장 | 실장 | 공통3.3V / GNSS1.8V |
| 보호18650 / TP4054 / Q6 / Qi / 배터리 측정 | 실장 | 미실장 | 보드 BQ29700 제거, 보호는 팩 내부 |
| NMEA 커넥터 / CAN / 입력 보호 / TPS7B6950 | 미실장 | 실장 | CAN GPIO38/42, 버스측 N2K_GND |
| TMR6-2411WI / D13 | 미실장 | 실장 | 절연5V→SYS_RAW→TPS63070, 충전 입력과 분리 |
| 내부 USB J2 / U21 ESD | 공통 | 공통 | 개발·복구용. D8/D10으로 시스템 공급 |

NMEA와 USB는 쇼트키 OR이며 NMEA 우선순위를 지정하지 않는다. 두 입력을 직접 단락하지 않고, N2K_GND와 시스템GND도 분리한다. [현재 회로 검토](review-c14.md), [전원 계산·실장 조건](review-c13.md).

## 모듈과 주요 부품

현재 회로 원본은 [netlist](../reports/main-netlist.xml)와 [11장 A4 PDF](../preview/main-circuits.pdf)다. CSV BOM/엑셀/PL은 C23으로 동기화했다. 아래 수량은 해당 모델에 실장할 때의 수량이며, “확정”과 “회로 제안”은 별개다.

| 역할 | 부품/모듈 | 수량 | 참조번호 | 선정 상태 |
|---|---|---|---|---|
| MCU·LoRa·Wi-Fi·BLE | RAK3112-9-SM-NI | 1 | U1 | 사용자 확정. No MHF, RF 패드15/37 연결 |
| GNSS | Telit SE868SY-D / SE868SYD160T001000 | 1 | U10 | 기본 수신기 확정; 표준1.8V형, 기존 UART1 TX43/RX44 유지 |
| GNSS 안테나 | L1/L5 칩 안테나 · 품번 미정 | 1 | AE1 | 방식 확정; PCB에는 영역만 예약, 제조사 정합/keepout 후속; 기존 패치 라이브러리 보존 |
| IMU | BNO086 칩 | 1 | U2 | 직접 실장; 전용 I²C0 SDA17/SCL18,400kHz/0x4A,INT14 |
| IMU 크리스털 | ABS07-32.768KHZ-T | 1 | Y1 | 주변회로 제안 |
| 부저 | Mallory PT-2040PQ | 1 | BZ1 | 확정 |
| 부저 드라이버 | PAM8904EGPR | 1 | U3 | 확정; EP13 연결 미확인 |
| GPIO 확장 | TCA9535PWR | 1 | U15 | 현재 회로 제안; I²C1 0x20 |
| 버튼 | IP68 외장 패널형, 순간동작 NO | 2 | J3 / J4 | 개수·형태·인터럽트 요구 확정; 상세 MPN 미선정 |
| LED | 단색 독립 on/off | 4 | D1–D4 | 방식·개수 확정; 색상·패키지·MPN 미선정 |
| NMEA2000 CAN | ISO1050DUBR | 1 | U16 | 코치보트형만 실장; 사용자 확정 C21; ESP32 내장 TWAI |
| CAN 버스측5V | TPS7B6950QDCYRQ1 | 1 | U17 | 40V입력/5V150mA LDO, 코치보트 CAN측 전용; ±3% 전체조건, 방열 조건 C21 참고 |
| NMEA 본체 절연5V | TMR 6-2411WI | 1 | U20 | 사용자6W확정.9–36V→5V/1.2A; D13→SYS_RAW |
| 배터리 | 18650 리튬이온 1S1P | 1 | BT1 / J5 | PCB 밖 하부, 경기정만; J5 JST-PH S2B-PH-SM4-TB(LF)(SN), 케이블 PHR-2; 셀 모델·용량 미선정 |
| 충전 / 배터리 전환 | TP4054-42-SOT235 + RAK19007 방식 | 1세트 | U7 / D9·D11·D12 / Q6 | 경기정용.2.7kΩ 약298mA. D8/D10 USB 경로는 코치보트도 유지 |
| 배터리 내장 보호 | 보호18650 내장 PCM | 별도0 | BT1에 포함 | 보드의 BQ29700 보호부 삭제 |
| 시스템3.3V | TPS63070RNMR | 1 | U8 | 두 모델 공통; TPS63070 유지 확정; Q1 공식 품번 미확인 |
| GNSS1.8V | TPS7A2018PDBVR | 1 | U11 | 기존 GNSS 주변회로 |
| GNSS 레벨 변환 | SN74AXC1T45DCKR | 3 | U12–U14 | UART TX/RX와 PPS; 고정 방향 |
| 내부 USB 서비스 | JST GH4 고정 극성 | 1 | J2 | 1=5V,2=D-,3=D+,4=GND; U21 ESD 추가, 내부용 비방수 커넥터 |
| 버튼/USB ESD | USBLC6-2SC6 | 2 | U4 / U21 | U4=버튼2개, U21=USB D+/D−; C70 VBUS 디커플링 |
| CAN 보호 | STPS2H100A + SMBJ26CA-E3/52 + SM712.TCT | 각1 | D5–D7 / F1 | F1=3403.0168.24 T1.6A.10–18V 정상 목표, 서지 시험 별도 |
| 로컬 기록 저장 | microSD 카드 + 소켓 | 1세트 | J9 | SPI2 전용 연결 및 풀업 반영; Hirose DM3D-SF 소켓/풋프린트 반영; 전원 차단부 미정 |
| 배터리 ADC 버퍼 | MCP6002T-I/SN | 1 | U5 | MCP6002 사용자 선정; SOIC8은 설계 선택. A→GPIO1, B예비→TP2; 3.3V, 경기정만 실장 |
| 테스트 확장 | PCB 표면 패드2×4 / 2.54mm | 구매0 | J12 | 기존8개 연결 보존; R73–R76 기본 미실장 |
| Qwiic 전원·버스 | TPS22919DCKR | 1 | U18 / J13 | GPIO45 전원 리셋, SDA9/SCL40 직결. TCA4307 제거 |
| GNSS 외부 RF 선택 | Hirose U.FL-R-SMT-1(80) | 1 | J14 / R81 | 기본 DNP; R43 제거 후 선택. 능동 안테나 바이어스 미포함 |

LoRa SX1262와 Wi-Fi/BLE는 RAK3112 내부 기능이다. 별도 LoRa 모듈이나 ESP32 칩을 중복 추가하는 구성이 아니다. LoRa는 케이스 옆면 FPC/선형 안테나 배치 검토이며 상세 사양/품번은 아직 없다.

## ESP32-S3 전체 GPIO

칩의 GPIO는 **0–21과26–48, 총45개**다. GPIO22–25는 존재하지 않는다. RTC IO는0–21이며, 실제 모듈 외부 접근 가능성과 현재 사용 여부는 아래를 따른다. SPI/UART/I²C/TWAI는 표시된 대체 기능 또는 GPIO matrix 설정을 사용한다. [Espressif GPIO 문서](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/gpio.html), [ESP32-S3 데이터시트 v2.2, IO MUX와 스트랩](https://documentation.espressif.com/esp32-s3_datasheet_en.pdf).

| GPIO | RAK 패드 | 회로 net | 방향 | 현재 용도 | 제약 |
|---|---|---|---|---|---|
| 0 | 24 | MCU_BOOT_N | 입력 | 부트/다운로드 선택 | 10k 풀업; 일반 사용자 버튼과 별개 |
| 1 | 26 | VBAT_ADC | 입력 | 배터리 전압 측정 | MCP6002 A → ADC1_CH0; 330k/100k, Vbat=4.3×Vadc; 경기정만 실장 |
| 2 | 27 | PANEL_BUTTON_N | 입력 | 버튼1 직접 인터럽트 / deep-sleep wake | R13 10k 풀업, R14 1k/C16 100nF; active-low |
| 3 | — | 모듈 내부 | 입력 | SX1262 SPI3 MISO | 외부 배정 금지; JTAG 소스 스트랩 겸용 |
| 4 | 29 (NC) | 모듈 내부 | 출력 | SX1262 ANT_SW 전원 | 외부 배정 금지; 외부29번 사용 금지 |
| 5 | — | 모듈 내부 | 출력 | SX1262 SPI3 SCK | 외부 배정 금지 |
| 6 | — | 모듈 내부 | 출력 | SX1262 SPI3 MOSI | 외부 배정 금지 |
| 7 | — | 모듈 내부 | 출력 | SX1262 SPI3 NSS | 외부 배정 금지 |
| 8 | — | 모듈 내부 | 출력 | SX1262 NRESET | 외부 배정 금지 |
| 9 | 28 | UI_SDA | 양방향 OD | UI I²C1 SDA / 기존 OLED / Qwiic 입력 | 기존 화면 SDA9 복원; RAK28. Qwiic/UI 직결 |
| 10 | 30 | SD_MISO | 입력 | microSD SPI2 MISO | 기존 펌웨어 핀 유지; GPIO matrix |
| 11 | 31 | SD_MOSI | 출력 | microSD SPI2 MOSI | 기존 펌웨어 핀 유지; GPIO matrix |
| 12 | 32 | SD_CS_N | 출력 | microSD SPI2 CS | active-low; 기존 펌웨어 핀 유지 |
| 13 | 33 | SD_SCK | 출력 | microSD SPI2 SCK | 20MHz 초기값; 기존 펌웨어 핀 유지 |
| 14 | 34 | BNO_INT_N | 입력 | BNO086 데이터 인터럽트 | active-low; RTC IO |
| 15 | — | — | — | RAK3112 외부 미노출 | 사용 가능한 여유 핀으로 계산하지 않음 |
| 16 | — | — | — | RAK3112 외부 미노출 | 사용 가능한 여유 핀으로 계산하지 않음 |
| 17 | 40 | BNO_SDA | 양방향 OD | BNO086 전용 I²C SDA | I²C0 400kHz / 0x4A; 2.2k 풀업 |
| 18 | 39 | BNO_SCL | 출력 OD | BNO086 전용 I²C SCL | I²C0; clock stretching; 2.2k 풀업 |
| 19 | 2 | USB_DM | 양방향 | USB D− | J2→U21 ESD→USB_DM; 개발·복구용 |
| 20 | 3 | USB_DP | 양방향 | USB D+ | J2→U21 ESD→USB_DP; 전원 OR과 별도 |
| 21 | 41 | PANEL_BUTTON2_N | 입력 | 버튼2 직접 인터럽트 / deep-sleep wake | R17 10k 풀업, R18 1k/C18 100nF; active-low |
| 26 | — | 모듈 내부 | — | Flash/PSRAM SPI0/1 | SPICS1; 외부 미노출 |
| 27 | — | 모듈 내부 | — | Flash/PSRAM SPI0/1 | SPIHD; 외부 미노출 |
| 28 | — | 모듈 내부 | — | Flash/PSRAM SPI0/1 | SPIWP; 외부 미노출 |
| 29 | — | 모듈 내부 | — | Flash/PSRAM SPI0/1 | SPICS0; 외부 미노출 |
| 30 | — | 모듈 내부 | — | Flash/PSRAM SPI0/1 | SPICLK; 외부 미노출 |
| 31 | — | 모듈 내부 | — | Flash/PSRAM SPI0/1 | SPIQ; 외부 미노출 |
| 32 | — | 모듈 내부 | — | Flash/PSRAM SPI0/1 | SPID; 외부 미노출 |
| 33 | 4 (NC) | NC | — | 메모리 구성으로 사용 불가 | 패드에 GPIO 이름이 있어도 연결 금지 |
| 34 | 5 (NC) | NC | — | 메모리 구성으로 사용 불가 | 패드에 GPIO 이름이 있어도 연결 금지 |
| 35 | 8 (NC) | NC | — | 메모리 구성으로 사용 불가 | 패드에 GPIO 이름이 있어도 연결 금지 |
| 36 | 9 (NC) | NC | — | 메모리 구성으로 사용 불가 | 패드에 GPIO 이름이 있어도 연결 금지 |
| 37 | 10 (NC) | NC | — | 메모리 구성으로 사용 불가 | 패드에 GPIO 이름이 있어도 연결 금지 |
| 38 | 11 | MCU_GPIO38 | 출력 | CAN TX 또는 화면 MOSI | R71=CAN / R73=화면. 둘 중 하나만 실장 |
| 39 | 12 | BUZZ_PWM | 출력 | PAM8904E DIN / 부저 PWM | LEDC 등 PWM; 기본 JTAG MTCK 재설정 |
| 40 | 13 | UI_SCL | 출력 OD | TCA9535 I²C1 SCL | 4.7k 풀업; 기본 JTAG MTDO 재설정 |
| 41 | 18 | HOST_PPS_3V3 | 입력 | GNSS PPS | U14 레벨 변환 출력; R75 DNP로 J12.3 관측 선택. 화면 SCK 해제 |
| 42 | 19 | MCU_GPIO42 | 선택 | CAN RX 입력 또는 화면 CS 출력 | R72=CAN / R74=화면. 둘 중 하나만 실장 |
| 43 | 7 | HOST_TX_3V3 | 출력 | MCU UART1 TX → GNSS RX | 기존 시험기 TX43 유지; 1.8V 레벨 변환; J1 패드3 |
| 44 | 6 | HOST_RX_3V3 | 입력 | GNSS TX → MCU UART1 RX | 기존 시험기 RX44 유지; 1.8V 레벨 변환; J1 패드4 |
| 45 | 23 | QWIIC_PWR_EN | 출력 | TPS22919 ON 직접 제어 | 부팅 LOW / R58 10k 풀다운, HIGH=전원ON |
| 46 | 25 | NC | 미사용 | 스트랩 핀 보존 | 부팅 조건 확인 없이 추가 배정 금지 |
| 47 | — | 모듈 내부 | 입력 | SX1262 DIO1 | 외부 배정 금지 |
| 48 | — | 모듈 내부 | 입력 | SX1262 BUSY | 외부 배정 금지 |

내부 LoRa 연결과 모듈 노출/NC 구분은 [RAK3112 제조사 표](https://docs.rakwireless.com/product-categories/wisduo/rak3112-module/datasheet/)와 대조했다. GPIO15/16은 외부 노출이 없다는 사실만 확인했으며, 내부 미사용이라고 추정하지 않는다. GPIO26–32의 상세 메모리 칩 배선은 임의로 추가하지 않고 메모리 예약 영역으로 표시했다.

## RAK3112 물리 패드 1–44

전원·접지·RF·RESET·NC를 포함한다. NI형 패드15는 WIFI_RF, 패드37은 LORA_RF에 연결한다. CAD 풋프린트가 회전돼 있어도 패드 번호는 유지한다. 임의의 좌우 배치도 대신 번호와 신호 대응을 사용한다.

| 모듈 패드 | 제조사 신호 | 현재 연결 | 비고 |
|---|---|---|---|
| 1 | NC | 미연결 | 연결 금지 |
| 2 | USB_D− | USB_DM |  |
| 3 | USB_D+ | USB_DP |  |
| 4 | GPIO33 / NC | 미연결 | 16MB 메모리 구성에서 사용 불가 |
| 5 | GPIO34 / NC | 미연결 | 16MB 메모리 구성에서 사용 불가 |
| 6 | GPIO44 | HOST_RX_3V3 |  |
| 7 | GPIO43 | HOST_TX_3V3 |  |
| 8 | GPIO35 / NC | 미연결 | 16MB 메모리 구성에서 사용 불가 |
| 9 | GPIO36 / NC | 미연결 | 16MB 메모리 구성에서 사용 불가 |
| 10 | GPIO37 / NC | 미연결 | 16MB 메모리 구성에서 사용 불가 |
| 11 | GPIO38 | MCU_GPIO38 | CAN 또는 화면 SPI 선택; R71/R72와 R73/R74 동시 실장 금지 |
| 12 | GPIO39 | BUZZ_PWM |  |
| 13 | GPIO40 | UI_SCL |  |
| 14 | GND | GND |  |
| 15 | RF_WIFI | WIFI_RF | R70→내장 칩 / R93→J15 외부 옵션(DNP) |
| 16 | GND | GND |  |
| 17 | RESET | MCU_RESET_N | MCU reset; J1 패드6 |
| 18 | GPIO41 | HOST_PPS_3V3 | GNSS PPS 입력 |
| 19 | GPIO42 | MCU_GPIO42 | CAN 또는 화면 SPI 선택; R71/R72와 R73/R74 동시 실장 금지 |
| 20 | VDD | +3V3 | 3.3V 시스템 전원 |
| 21 | VDD | +3V3 | 3.3V 시스템 전원 |
| 22 | GND | GND |  |
| 23 | GPIO45 | QWIIC_PWR_EN | TPS22919 ON.10k 풀다운/부팅LOW, 초기화 후HIGH |
| 24 | GPIO0 | MCU_BOOT_N |  |
| 25 | GPIO46 | 미연결 | 스트랩; 현재 미사용 |
| 26 | GPIO1 | VBAT_ADC | MCP6002 A → GPIO1/ADC1_CH0; 330k/100k, Vbat=4.3×Vadc; 경기정만 실장 |
| 27 | GPIO2 | PANEL_BUTTON_N | 버튼1 RTC 입력 |
| 28 | GPIO9 | UI_SDA | 기존 OLED SDA9 복원; UI I²C1 / Qwiic 호스트 SDA |
| 29 | GPIO4 / NC | 미연결 | 내부 ANT_SW; 외부 사용 금지 |
| 30 | GPIO10 | SD_MISO |  |
| 31 | GPIO11 | SD_MOSI |  |
| 32 | GPIO12 | SD_CS_N |  |
| 33 | GPIO13 | SD_SCK |  |
| 34 | GPIO14 | BNO_INT_N |  |
| 35 | GND | GND |  |
| 36 | GND | GND |  |
| 37 | RF_LORA | LORA_RF | R69→J10 LoRa U.FL |
| 38 | GND | GND |  |
| 39 | GPIO18 | BNO_SCL |  |
| 40 | GPIO17 | BNO_SDA |  |
| 41 | GPIO21 | PANEL_BUTTON2_N | 버튼2 RTC 입력 |
| 42 | GND | GND |  |
| 43 | NC | 미연결 | 연결 금지 |
| 44 | NC | 미연결 | 연결 금지 |

## TCA9535 확장 핀 전체

주소는 **0x20**이다. LED/리셋/부저 설정은 아래 표를 따른다. **버튼1/2는 ESP32 GPIO2/21에 직결**하며 U15 INT는 NC다. 버튼 읽기·깨우기에 I²C가 필요하지 않다.

| 포트 | IC 핀 | 회로 net | 방향 | 기능 | 동작 |
|---|---|---|---|---|---|
| P00 | 4 | LED1_ON | 출력 | LED1 | 1=켜짐, 0=꺼짐 |
| P01 | 5 | LED2_ON | 출력 | LED2 | 1=켜짐, 0=꺼짐 |
| P02 | 6 | LED3_ON | 출력 | LED3 | 1=켜짐, 0=꺼짐 |
| P03 | 7 | LED4_ON | 출력 | LED4 | 1=켜짐, 0=꺼짐 |
| P04 | 8 | UI_SPARE_P04 | 입력 | 예비 | R60 10k 풀다운 |
| P05 | 9 | UI_SPARE_P05 | 입력 | 예비 | R82 10k 풀다운 |
| P06 | 10 | BUZZ_EN1 | 출력 | 부저 EN1 | 초기0; 기존 풀다운 |
| P07 | 11 | BUZZ_EN2 | 출력 | 부저 EN2 | 초기0; 기존 풀다운 |
| P10 | 13 | HOST_RESET_HIGH | 출력 | GNSS reset 제어 | 초기0; 기존 풀다운 |
| P11 | 14 | BNO_RST_N | 출력 | BNO086 RESET_N | 초기1; 기존10k 풀업 |
| P12 | 15 | DISP_DC | 출력 | 화면 DC | 10k 풀다운; latch0 설정 후 출력 전환 |
| P13 | 16 | DISP_RST_N | 출력 | 화면 RESET_N | 10k 풀다운; latch0 설정 후 출력 전환 |
| P14 | 17 | DISP_BUSY | 입력 | 화면 BUSY | 10k 풀다운; BUSY 극성은 패널별 |
| P15 | 18 | UI_SPARE_P15 | 입력(예비) | 예비 포트 | R57 10k 풀다운 유지; J12 연결 없음 |
| P16 | 19 | UI_SPARE_P16 | 입력 | 예비 | R83 10k 풀다운 |
| P17 | 20 | UI_SPARE_P17 | 입력 | 예비 | R84 10k 풀다운 |

제어·전원 핀:1=INT,2=A1,3=A2,12=GND,21=A0,22=SCL,23=SDA,24=VCC. 주소핀 A0/A1/A2는 모두GND, VCC=3.3V다. [TCA9535 제조사 데이터시트](https://www.ti.com/lit/ds/symlink/tca9535.pdf).

## 사용 시 필요한 조건

- 배터리 ADC: MCP6002 A, 330k/100k 0.1%·10nF 입력, 1kΩ 출력 분리·100nF ADC 필터. 2.5dB 감쇠/보정·평균화를 새 PCB 펌웨어에 적용하고 전원 정착 후 10ms 이상 기다린다. 기존 개발보드의 분압계수0.6은 그대로 보존했으며 새 PCB는100/430을 별도 설정해야 한다. 3.3V가 꺼지면 Q1/Q2로 배터리 측정 입력을 차단한다. 실물 기동·차단·정확도 검증은 남아 있다.

- microSD: SPI2와 GPIO10–13은 기존 코드 기준으로 복구했다. J9은 Hirose DM3D-SF 소켓이다. 카드 감지 접점9/10은 표시하고 NC로 유지했다. 감지 GPIO 배정, 전원 차단·역급전 방지와 순간 쓰기 전류 검증은 남아 있다.
- 버튼 wake: 슬립 중 확장칩3.3V 유지, INT10k 풀업, EXT1 낮은 레벨 깨우기 설정. 설정 순서와 latch 초기값은 [UI/CAN 문서](ui-can.md#버튼-인터럽트와-저전력-깨우기)를 따른다.
- GPS는 현재UART+PPS다. UI I²C 버스 공유로 두 GPIO를 줄일 수 있으나 Telit 펌웨어/프로토콜과 양방향1.8V 변환 검증이 선행돼야 한다.
- GPIO39는 부저,40은 UI SCL,41은 화면 SCK,38/42는 CAN 또는 화면 선택이다. UART0 디버그는 해제하고 기존 USB Serial/JTAG 콘솔을 유지한다. J1의3/4번은 GNSS UART1 TX43/RX44 시험 접점이다.
- 이번 확장 배정에서 일반 여유 GPIO는0개다. GPIO41은 PPS로 사용한다. CAN/화면 모두 미선택 시38/42는 재사용 검토 가능하다. GPIO45는 Qwiic전원에 사용하며 부팅LOW가 필요하고, GPIO46만 스트랩 조건부 미사용이다. P12–P14는 화면용, P04/P05/P15/P16/P17은 예비다. 추가 MCU 직결 INT가 필요한 센서는 별도 재배정이 필요하다.
- BNO I²C0는 clock stretching과 SHTP 패킷 처리가 필요하다. H_INTN에 따라 태스크가 읽으며 기존 MPU-9250 레지스터 드라이버를 그대로 쓰지 않는다. UI I²C1과 컨트롤러를 분리한다.
- 기존 펌웨어의 코어1 수집, 최대1MiB PSRAM 링버퍼, 코어0 SD writer를 재사용한다. 이 문서는 새 PCB 회로 배정이며 드라이버 이식·목표 보고율·절전 동작 실기 검증 완료를 뜻하지 않는다. CAN 논리측 대기전류와 PAM EP13 미확인은 유지한다.


## 보드별 회로 부품

| 보드 | 참조번호 |
|---|---|
| main | C1, C2, C3, C4, C55, C56, J1, J9, R1, R2, R64, R65, R66, R67, R68, U1, C5, C6, C7, C8, C9, C10, C11, R3, R4, R5, R6, R7, R8, R9, TP1, U2, Y1, C16, C18, C50, D1, D2, D3, D4, J3, J4, R13, R14, R17, R18, R44, R45, R46, R47, R48, R49, R54, R55, R56, R57, R60, R82, R83, R84, U4, U15, BZ1, C12, C13, C14, C15, R10, R11, R12, U3, BT1, C23, C24, C25, C70, D8, D9, D10, D11, D12, D13, J2, J5, J6, Q6, R27, R28, R29, U7, U21, C17, C19, C20, C21, C26, C27, C28, C29, C30, C31, C32, C33, L1, Q1, Q2, R15, R16, R19, R20, R21, R22, R33, R34, R35, R36, TP2, U5, U8, C61, C62, C63, C64, C66, J12, J13, R58, R71, R72, R73, R74, R75, R76, R80, U18, C51, C52, C53, C54, C67, C68, C69, D5, D6, D7, F1, J8, R61, R62, TP12, U16, U17, U20, C57, C58, C59, C60, J10, J11, R69, R70, AE1, C35, C36, C37, C38, C39, C40, C47, C48, C49, J14, Q5, R42, R43, R81, TP4, TP5, TP6, U10, U11, C41, C42, C43, C44, C45, C46, R39, R40, R41, TP7, TP8, TP9, TP10, TP11, U12, U13, U14 |

C15 Qwiic 복구: UI와 Qwiic 풀업은 QWIIC_3V3이므로 GPIO45 OFF 동안 UI 읽기를 하지 않는다. SDA/SCL 내부 풀업을 끄고 High-Z로 둔 후 전원을 재인가하고 버스/센서를 다시 초기화한다. 이 동작은 BNO 전용 전원을 끄는 기능이 아니다.
