# 커넥터와 보드 내 위치 · C15 · 2026-12-09

**2026-12-10 C23 최신:** U1=RAK3112-9-SM-NI 확정. 패드15→R70→Wi-Fi/BLE 칩 안테나, 패드37→R69→J10 LoRa U.FL. R93/J15는 외부 Wi-Fi 선택 DNP. MHF4 케이블 제거. 실제 회로·PCB·라이브러리·PDF·PL·핀맵·주문표 반영. 221개 회로부품/215개 PCB풋프린트, 11장 A4. 아래 MHF형/NC/재고 근거는 과거 이력이다. [C23 연결·검증·남은 배선](rak-ni-c23.md).


**2026-12-10 C22 현재:** J2=GCT USB4105-GF-A USB-C(실물), CC1/2 각5.1k. U5A 배터리 ADC 유지, U5B CHG_IN_OK→U15 P05(pin9), TP4054 CHRG_N→P04(pin8); P04 입력전용/R60 VEXT_CHG 풀업. VBAT_PROT→VBAT. GNSS LNA_EN→1.8V 버퍼→전류제한3.3V→RF초크→J14 바이어스티는 기본미실장. 100×62mm/4층,209풋프린트,223회로부품/11장A4. J2/J5/J1/U21 이동과치수추가,배선초안. 경기정35/코치5대. 자세한검증·구매·한계는 [C22 기록](usb-bias-sense-c22.md). 아래날짜별기록은이전이력이다.


**2026-12-09 C15 최신 — 버튼 ESP32 직결:** 사용자 승인으로 **버튼1 GPIO2(RAK27), 버튼2 GPIO21(RAK41), GNSS PPS GPIO41(RAK18)**로 변경했다. J3/J4의 기존 ESD·1k/100nF·10k 풀업은 유지하고 U15 INT는 NC로 분리했다. R60을 P04 풀다운으로 재사용, R82/R83/R84를 P05/P16/P17 10k 풀다운으로 추가했다. J12.3은 R75 기본DNP를 통한 PPS 관측용이며 GPIO41의 화면 SCK 예약은 해제했다. USB19/20 개발·GNSS UART43/44는 유지한다. 회로198개/PCB183개,100×62mm·4층·무배선,11장A4/C15. **배터리 온도 방식은 미정이며 TP4054 유지, Qwiic 추가 보호 확대는 보류, 기존 시험기 펌웨어와 엑셀·PL·FigJam·기존 연결도는 변경하지 않았다.** 상세: [변경·검증·미완료](review-c15.md). 아래 날짜별 기록은 이전 판본의 이력이다.

**2026-12-09 C14 최신 — 잔여 검토·내일 PCB 작업 준비:** 사용자 TMR6W 결정으로 **U20=TMR 6-2411WI 확정**. 내부 USB J2에 U21 USBLC6-2SC6와 C70 100nF/50V/0603을 추가했다. 기존193개 연결·PCB178개 위치/패드 보존, 현재 회로195개/PCB180개·100×62mm·4층·무배선·11장A4다. 제조사 랜드 내부에만0.15mm 간격 규칙을 적용해 기존DRC22건 해소; 기타DRC0/미배선418, ERC는 PAM EP13 미확인1건 유지. 핀맵의 옛 CAN전원/GPIO45/TCA4307 표기, LED 초기화 설명과 커넥터 좌표를 현 CAD로 정정했다. **오늘 배선하지 않으며12월10일 PCB 작업을 진행한다. 엑셀·PL·FigJam·기존 연결도 보류 유지**(86파일 동일). 안테나 정확한 품번/keepout·LED 패키지·부저 EP13·최종 열/서지/충전 헤드룸은 남아 있다. 아래 날짜별 기록은 해당 판본의 이력이다. [검토·변경·남은 항목](review-c14.md).

**2026-12-09 C10 · 전원 복구/절연 급전/배치:** TCA4307 U19·C65·R77–R79·R59·TP13 삭제. **GPIO45(RAK23) → TPS22919 ON**, R58 10k로 부팅 LOW. J13은 UI SDA9/SCL40 직결, R48/R49는 QWIIC_3V3 풀업. BNO17/18 전용 버스 유지. **U20 TMR 6-2411WI 절연5V + D13**을 추가해 D8 USB/D9 Qi와 VEXT_CHG에서 OR, TP4054 입력과 D10 시스템 경로로 분기했다. U17은 CAN측 전용. **현재는 명목12V 설계 초안이며 D5 강하 때문에 NMEA 커넥터9V 동작을 보장하지 않는다.** 기존 AXC1T45×3은 유지; TXS0102 교체는 사용자 우려로 검토 보류했다. 사용자 스케치에 맞춰 상단 BLE/IMU/GNSS, 하단 전원/CAN/SD/부저 순으로 100×62mm·4층·178개 풋프린트를 배치했다. 트랙/비아/구리 채움0. 회로193개 참조·PL80개 그룹. 펌웨어/실물/EMC/제조 검증 전. [상세·한계](review-c10.md).

GNSS 포함 단일 PCB100×62mm·4층·무배선 C15다. 좌표는 PCB 좌상단 기준 mm이며 뒷면도 앞에서 본 좌표계를 쓴다. 옆꽂이7개와SD의 물리 접속 방향을 하단(+Y)으로 맞췄다. U.FL만 수직형 예외다. 하우징·플러그 삽입/케이블 굽힘 공간은 기구 확정 후 검증한다. [현재 배치](unified-board.md).

| 참조 | 용도 | PCB 부품 | 상대 부품 | 면·좌표 mm | 위치 | 핀 순서 | 실장 계획 | 보드 |
|---|---|---|---|---|---|---|---|---|
| J1 | MCU 정비 패드 | PCB 동박 6개 / 2×3 | 없음 | 뒤 (51, 58) | 프로브·납땜 접근 | 1=+3V3; 2=GND; 3=HOST_TX_3V3; 4=HOST_RX_3V3; 5=MCU_BOOT_N; 6=MCU_RESET_N | 구매·실장 제외 | main |
| J2 | 내부 USB 정비 | SM04B-GHS-TB(LF)(SN) | GHR-04V-S | 앞 (38, 58) | 하단 ↓ | 1=VBUS_5V; 2=USB_DM; 3=USB_DP; 4=GND | 공통 | main |
| J3 | 버튼1 | SM02B-GHS-TB(LF)(SN) | GHR-02V-S | 뒤 (82.5, 58) | 하단 ↓ | 1=BUTTON_CABLE; 2=GND | 공통 | main |
| J4 | 버튼2 | SM02B-GHS-TB(LF)(SN) | GHR-02V-S | 뒤 (92.5, 58) | 하단 ↓ | 1=BUTTON2_CABLE; 2=GND | 공통 | main |
| J5 | 18650 배터리 | S2B-PH-SM4-TB(LF)(SN) | PHR-2 | 뒤 (42, 56.5) | 하단 ↓ | 1=VBAT_PROT; 2=GND | 경기정 | main |
| J6 | Qi / 솔라 입력 | SM02B-GHS-TB(LF)(SN) | GHR-02V-S | 앞 (48, 58) | 하단 ↓ | 1=SOLAR_5V; 2=GND | 경기정 | main |
| J8 | NMEA2000 | SM05B-GHS-TB(LF)(SN) | GHR-05V-S | 뒤 (7, 58) | 하단 ↓ | 1=N2K_SHIELD; 2=N2K_NET_S; 3=N2K_GND; 4=N2K_CANH; 5=N2K_CANL | 코치보트 | main |
| J9 | microSD | DM3D-SF | microSD card | 뒤 (63, 51.5) | 하단 ↓ | 1=SD_DAT2; 2=SD_CS_N; 3=SD_MOSI; 4=+3V3; 5=SD_SCK; 6=GND; 7=SD_MISO; 8=SD_DAT1; 9=NC; 10=NC; SH=GND | 공통 | main |
| J12 | 테스트 패드8개 | PCB 동박 / 2×4 / 피치2.54mm | 없음 | 앞 (57, 58) | 표면 프로브·납땜 접근 | 1=DISP_3V3; 2=GND; 3=PPS_MON; 4=DISP_MOSI; 5=DISP_CS; 6=DISP_DC; 7=DISP_RST_N; 8=DISP_BUSY | 구매·실장 제외 | main |
| J13 | Qwiic I²C | SM04B-SRSS-TB(LF)(SN) | SHR-04V-S / Qwiic 케이블 | 뒤 (74.5, 58) | 하단 ↓ | 1=GND; 2=QWIIC_3V3; 3=UI_SDA; 4=UI_SCL | 공통 | main |
| J14 | 외부 GNSS RF 선택 | U.FL-R-SMT-1(80) | U.FL 케이블 | 앞 (94, 8.7) | 수직 RF / GNSS 근처 | 1=GNSS_RF_EXTERNAL; 2=GND | 선택 | main |

- J7/J15 도터 연결과 포고 전단은 삭제했다. J2는 고정 극성 내부 서비스 포트다. USB 외부 패널 상시 설치를 확정한 것은 아니다.
- J1은 커넥터가 아닌 정비 패드다. [치수·번호·검증](j1-service-pads.md). J1 UART는 GNSS와 공유한다. J5 핀2는 보호 팩 음극이며 시스템GND에 연결돼 있다. N2K_GND와는 분리한다.
- J6는 Qi 수신부의 안정화5V 또는 솔라 한 소스를 연결한다. 최대5.5V(Voc 포함) 조건이며 코일/수신부/18650은 보드 밖이다.
- J8은 절연 NMEA 버스다. N2K_GND와 시스템GND는 별개이며 본체는 U20 TMR6 절연5V→D13→SYS_RAW에서 급전한다. USB는 D8/D10으로 OR한다.
- J12는 구멍 없는 표면 패드다. [패드 치수·핀표](j12-test-pads.md). 기존 화면/CAN 선택 GPIO·0Ω 구성은 [선택 회로](expansion-selection.md)를 따른다. J13은 GPIO45로 전원 재인가하는3.3V Qwiic이며 SDA9/SCL40은 UI와 직결이다. TCA4307은 제거했다. [JST 도면·라이브러리 대조](qwiic-connector.md).
- J14는 같은 메인 PCB의 외부 GNSS RF 선택 포트다. R81/R43 상호 선택, 액티브 안테나 DC 바이어스는 없다.
- GH/PH/SH는 내부용이며 방수 커넥터가 아니다. 제조사 도면·라이브러리 패드는 변경하지 않았다.

제조사 근거: [JST GH 도면](https://www.jst.com/wp-content/uploads/2025/06/eGH.pdf), [DM3D-SF 도면](https://media.digikey.com/PDF/Data%20Sheets/Hirose%20PDFs/DM3D-SF.pdf), [배터리 PH 기록](jst-battery.md). [이전 분리/배치 문서](../reports/strip-100x50/connectors-before.md)는 이력이다.

C6 방향 대조: GH/PH/SH 앞면0°·뒷면180°는 접점보다 마운트/삽입구가 아래에 있다. J9 뒤180°는 Hirose DM3D-SF의 삽입 카드 외형이 하단으로 나오는 방향이다. 카드 삽입 상태에서 끝단은 PCB 하단보다 약3.1mm 나오는 도면상 배치이며, 완전 인출·손가락 접근 공간은 별도다. [Hirose 제조사 도면 p3](../sources/connectors-2026-12-08/Hirose_DM3D-SF.pdf), [JST GH p3](../sources/connectors-2026-12-08/JST_GH.pdf), [전체 위치표](../reports/j1-service-pads/placement.csv).


## 커넥터 축소 검토 · 2026-12-08

사용자 “먼가 줄일수 있는게 있다면?”에 대한 검토이며 **직후 J1만 사용자 승인으로 C6에 적용했다**. C6 당시 실제 소켓은10개였다. C8 현재는 J12까지 패드로 변경해9개다. 이후 C7에서 J12 화면 커넥터는8핀으로 축소했고 버튼 통합은 미적용이다.

- **적용 완료:** J1 GH6을 제거하고 기존 여섯 신호를 내부 정비 패드로 보존했다. J2 USB는 개발·복구용으로 유지한다. ESP32-S3의 USB Serial/JTAG 자동 다운로드를 사용하되 USB 비활성/핀 설정 오류 복구에 필요한 BOOT(GPIO0)/RESET/GND 접근은 남긴다. UART는 현재 GNSS와 공유하므로 독립 전용 디버그 UART로 부르지 않는다. [Espressif 공식 설명](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-guides/usb-serial-jtag-console.html).
- 우선안2: J3/J4의2핀 두 개를 GH4 하나로 통합(버튼1/GND/버튼2/GND). 버튼은 각각 독립 입력/인터럽트 동작을 유지하고, 하네스에서 두 버튼으로 분기한다. 공통 GND를 외부에서 묶는3핀도 전기적으로 가능하지만 기존 버튼별2선 하네스를 살리는4핀이 우선 제안이다.
- 위 두 가지로 실제 커넥터/소켓 수11→9개. C5 courtyard 폭 합계103.76mm에서 J1 12.01mm와 버튼 통합4.51mm를 빼면87.24mm다. 이는 소켓 폭 합계이며 절연·기구·케이블 여유나 배치 완료를 포함하지 않는다.
- 추가 선택안: 올해 디버그 화면을3.3V I²C OLED로 한정하면 J12 GH12을 없애고 J13 Qwiic으로 화면도 연결할 수 있다. 기존 `lora-range-test/firmware-idf/main/display.cpp`는 RAK1921/SSD1306 128×64·I²C0x3C를 이미 사용한다. 기존 모듈 재사용에는 Qwiic 핀 순서에 맞춘 어댑터 하네스와 새 보드의 전원/버스 EN 초기화가 필요하다. 센서와 동시 접속은 분기/연결형 Qwiic 보드, 주소·풀업·전류 예산을 확인한다. [실제 Qwiic OLED 사례](https://docs.sparkfun.com/SparkFun_Qwiic_OLED_1.3in/hardware_overview/). 특정 새 화면 선정은 아니다.
- OLED 선택안을 추가하면 총8개, 하단 소켓 폭 합계67.73mm가 된다. 차후 SPI e-paper/Sharp 확장을 위해 현재 신호를 내부 패드/미실장 소형 헤더 자리로 남기는 안은 별도 설계가 필요하다. Qwiic만으로 기존 SPI 화면 인터페이스가 대체되는 것은 아니다.
- J12를 유지한다면 I²C 두 선을 Qwiic으로 분리해12→10핀으로 줄이는 안도 있다. 이 경우 기존 GND 두 개와 DISP_EN을 보존할 수 있다. 아직 품번·CAD 변경은 없다.
- 배터리와 Qi는 각각셀전압/5V 입력이므로 별도 유지 권장. NMEA는 코치보트용 예약을 유지하고, GNSS U.FL은 외부 안테나 선택·RF 시험을 위해 유지 권장. 미실장은 소켓 개수/부품비를 줄여도 동일 PCB의 예약 공간을 없애지는 않는다.

**C7 추가:** J12는8핀 이잉크 드라이버 연결로 적용했다. 위 축소 비교 중10/12핀 유지안은 과거 이력이다. I²C OLED는 J13 Qwiic을 사용한다.
