**2026-12-14 · C35 회로 및 PCB 배치 초안**　[실장표와 검증](C35/README.md) · [핀맵](module-pinmap.md)

C35 · A4 12장. 6장 U27 출력과 +3V3 사이에 7장 R117 20mΩ을 넣고 U29 INA190A2QDDFRQ1로 측정한다. GPIO10 ADC1_CH9, U15 P16 측정 활성화, SD SPI2 MISO13·MOSI11·CS12·SCK46이다. 기존 SD 설정으로 실행하지 않는다. GPIO9 DONE, GPIO39/40 UI, GPIO45 부저, GPIO2·21 기상은 유지한다. 펌웨어 적용 전 R114를 열어 둔다. J1 외부 UART 사용 전 R108·109를 분리한다. Q6와 D13은 동시에 실장하지 않는다.

**제작 보류.** ERC 0건, 회로도와 PCB 불일치 0건, 트랙·비아 0개, 미배선 499건, DRC 경고 3건. C34까지의 기록은 이력이다.

경기정 R33 330kΩ 및 R100 100kΩ와 C81 100nF, 코치 R33 10kΩ 및 R100·C81 미실장. 절전은 R101, 강제 PWM 대안은 R102만 넣는다. R103·104는 0Ω, R105는 499Ω이다.

---

## 이전 설계 기록

# 부품별 필수 주변회로 · 2026-12-06

**2026-12-10 C23 최신:** U1=RAK3112-9-SM-NI 확정. 패드15→R70→Wi-Fi/BLE 칩 안테나, 패드37→R69→J10 LoRa U.FL. R93/J15는 외부 Wi-Fi 선택 DNP. MHF4 케이블 제거. 실제 회로·PCB·라이브러리·PDF·PL·핀맵·주문표 반영. 221개 회로부품/215개 PCB풋프린트, 11장 A4. 아래 MHF형/NC/재고 근거는 과거 이력이다. [C23 연결·검증·남은 배선](rak-ni-c23.md).


**2026-12-10 C22 현재:** J2=GCT USB4105-GF-A USB-C(실물), CC1/2 각5.1k. U5A 배터리 ADC 유지, U5B CHG_IN_OK→U15 P05(pin9), TP4054 CHRG_N→P04(pin8); P04 입력전용/R60 VEXT_CHG 풀업. VBAT_PROT→VBAT. GNSS LNA_EN→1.8V 버퍼→전류제한3.3V→RF초크→J14 바이어스티는 기본미실장. 100×62mm/4층,209풋프린트,223회로부품/11장A4. J2/J5/J1/U21 이동과치수추가,배선초안. 경기정35/코치5대. 자세한검증·구매·한계는 [C22 기록](usb-bias-sense-c22.md). 아래날짜별기록은이전이력이다.


2026-12-10 C21: CAN은 ISO1050DUBR, 버스측 LDO TPS7B6950QDCYRQ1, 보호 SM712.TCT. [현재 구현·제조사 기준·남은 검증](can-iso1050-c21.md). 아래 과거 부품 선택은 해당 판본의 이력이다.


2026-12-10 후속: Q6는 사용자 승인으로 AOS AO3401A로 교체 완료. [현재 근거·구현](q6-c20.md). 아래 미교체 표기는 C16 당시 이력이다.


**2026-12-09 C15 최신 — 버튼 ESP32 직결:** 사용자 승인으로 **버튼1 GPIO2(RAK27), 버튼2 GPIO21(RAK41), GNSS PPS GPIO41(RAK18)**로 변경했다. J3/J4의 기존 ESD·1k/100nF·10k 풀업은 유지하고 U15 INT는 NC로 분리했다. R60을 P04 풀다운으로 재사용, R82/R83/R84를 P05/P16/P17 10k 풀다운으로 추가했다. J12.3은 R75 기본DNP를 통한 PPS 관측용이며 GPIO41의 화면 SCK 예약은 해제했다. USB19/20 개발·GNSS UART43/44는 유지한다. 회로198개/PCB183개,100×62mm·4층·무배선,11장A4/C15. **배터리 온도 방식은 미정이며 TP4054 유지, Qwiic 추가 보호 확대는 보류, 기존 시험기 펌웨어와 엑셀·PL·FigJam·기존 연결도는 변경하지 않았다.** 상세: [변경·검증·미완료](review-c15.md). 아래 날짜별 기록은 이전 판본의 이력이다.

**2026-12-09 C14 최신 — 잔여 검토·내일 PCB 작업 준비:** 사용자 TMR6W 결정으로 **U20=TMR 6-2411WI 확정**. 내부 USB J2에 U21 USBLC6-2SC6와 C70 100nF/50V/0603을 추가했다. 기존193개 연결·PCB178개 위치/패드 보존, 현재 회로195개/PCB180개·100×62mm·4층·무배선·11장A4다. 제조사 랜드 내부에만0.15mm 간격 규칙을 적용해 기존DRC22건 해소; 기타DRC0/미배선418, ERC는 PAM EP13 미확인1건 유지. 핀맵의 옛 CAN전원/GPIO45/TCA4307 표기, LED 초기화 설명과 커넥터 좌표를 현 CAD로 정정했다. **오늘 배선하지 않으며12월10일 PCB 작업을 진행한다. 엑셀·PL·FigJam·기존 연결도 보류 유지**(86파일 동일). 안테나 정확한 품번/keepout·LED 패키지·부저 EP13·최종 열/서지/충전 헤드룸은 남아 있다. 아래 날짜별 기록은 해당 판본의 이력이다. [검토·변경·남은 항목](review-c14.md).

**2026-12-09 C13 · CAN LDO 선정과 배터리 없는 NMEA 급전:** U17은 **MCP1792T-5002H/DB(55V 입력·5V/100mA·SOT-223)**로 회로/PCB에 교체하고 L2를 삭제했다. C53/C67=Murata GRM32ER71H106KA12L(10µF50V1210), C54=TDK C3216X7R1E106K160AB(10µF25V1206)로 구체화했다. F1 T1.6A·SMBJ26CA·STPS2H100A·본체용 TMR6-2411WI는 유지한다. 발열 설계 예산1.01W, **국부Ta≤60°C·유효θJA≤79°C/W가 방열 조건이며 아직 실측/배선 전**이다. 사용자는 **NMEA 유선형에서 배터리를 쓰지 않는다**고 재확인했다. 이에 **U20 절연5V→D13→SYS_RAW→TPS63070→3.3V**로 변경하고 NMEA를 VEXT_CHG/TP4054 입력에서 분리했다. 코치보트는 배터리·TP4054·Q6 전환FET·관련 충전부 미실장; USB는D8/D10으로 SYS_RAW에 OR한다. Q6를 장착한 혼합 배터리/NMEA 구성으로 사용하지 않는다. 경기정의 USB/Qi 충전 경로는 유지한다. 공개 제품 채택과 제조사 EVM 근거를 구분해 주요 부품을 리뷰했다. 회로193개/PCB178개,100×62mm4층·무배선,11장A4,독립604검사 통과·기존ERC1/DRC22 유지. **엑셀·PL·FigJam·기존 연결도는 보류**(로컬86파일 해시 동일). 구매 실장 BOM/완성 열·서지·RF 검증은 제조 완료 상태가 아니다. 아래 C12의 U17/L2와 충전 OR 기록은 과거 이력이다. [선정·계산·사례·남은 항목](review-c13.md).

**2026-12-09 C12 · NMEA 보호/CAN 전원 교체 완료:** 사용자 교체 지시에 따라 **D6=SMBJ26CA-E3/52(26V), U17=R-78HE5.0-0.3(6.5–72V→5V/300mA), D5=STPS2H100A(2A/100V)**를 실제 회로·PCB에 반영했다. **F1 UMT250 T1.6A(3403.0168.24), L2 RLS-126-R 12µH**를 추가하고 R63 최소부하 저항은 삭제했다. F1 뒤/D5 앞에 TVS를 연결하며, U17은 CAN측 전용이고 U20 TMR 6-2411WI 본체 절연5V와 USB/Qi/NMEA OR는 유지한다. NMEA12V 명목·10–18V 목표, 저온/저전압 기동·서지/EMC 실측은 미완료다. **100×62mm·4층·179개 풋프린트·무배선**, 왼쪽 NMEA 영역 유지. 새 라이브러리 심볼5개/풋프린트4개/단순 STEP4개, 기존 라이브러리 보존. A4 PDF11장·53개 정적 검사 통과, 기존 ERC1/DRC22만 남음. **엑셀·PL·FigJam·기존 로컬 연결도는 사용자 지시로 보류**했다. 아래 C11의 재선정 미완료 표기는 이전 이력이다. [적용 품번·제조사 근거·검증](review-c12.md).

**2026-12-09 C11 · 전원 가독성/왼쪽 NMEA 배치/TVS 재검토:** NMEA는 **12V 명목·커넥터10–18V 설계 목표**다. 이전9V 동작 우려를 필수 요구로 반복하지 않는다. 전원3입력 OR→시스템/충전 분기를 직접 연결하고 CAN 버스/시스템 절연 경계를 정리했다. J2는 전원 시트로 이동, 기존193개 참조·모든 핀 연결 유지. PCB100×62mm·4층·178개·무배선에서 **NMEA 입력/CAN 전원/절연 전원을 가장 왼쪽**으로 옮겼고 BNO/GNSS/부저 위치와 하단 접속은 유지했다. **D6 SMBJ16CA·U17 R-78E는 재선정 대상이며18V TVS로 바꾸지 않았다.** OBP60 V2.1의26V TVS와 SH-ESP32 v2.0.2의33V TVS+60V LDO 실제 회로를 비교했다. 값을 단독 복사하지 말고 퓨즈/역극성/필터/후단 내압과 함께 선정한다. U20 TMR은9–36V 정상·50V/1초 최대 서지다. **사용자 지시로 엑셀·PL·FigJam/기존 로컬 연결도 동기화는 보류**했고 라이브러리도 그대로다. A4 PDF11장, 기존ERC1/DRC22 외 새 위반 없음. [근거·수정 범위·잔여 항목](review-c11.md).

**2026-12-09 C10 · 전원 복구/절연 급전/배치:** TCA4307 U19·C65·R77–R79·R59·TP13 삭제. **GPIO45(RAK23) → TPS22919 ON**, R58 10k로 부팅 LOW. J13은 UI SDA9/SCL40 직결, R48/R49는 QWIIC_3V3 풀업. BNO17/18 전용 버스 유지. **U20 TMR 6-2411WI 절연5V + D13**을 추가해 D8 USB/D9 Qi와 VEXT_CHG에서 OR, TP4054 입력과 D10 시스템 경로로 분기했다. U17은 CAN측 전용. **현재는 명목12V 설계 초안이며 D5 강하 때문에 NMEA 커넥터9V 동작을 보장하지 않는다.** 기존 AXC1T45×3은 유지; TXS0102 교체는 사용자 우려로 검토 보류했다. 사용자 스케치에 맞춰 상단 BLE/IMU/GNSS, 하단 전원/CAN/SD/부저 순으로 100×62mm·4층·178개 풋프린트를 배치했다. 트랙/비아/구리 채움0. 회로193개 참조·PL80개 그룹. 펌웨어/실물/EMC/제조 검증 전. [상세·한계](review-c10.md).

**2026-12-09 C9 회로 리뷰 반영:** 버튼 J3/J4–U4–필터–U15를 직접 배선으로 정리했다. D1–D4는 **HIGH=ON / LOW=OFF**, R44–R47 각1kΩ 한 개만 사용하고 R50–R53 풀업을 삭제했다. 전원 투입 후 출력 latch를0으로 쓴 다음 LED 포트를 출력으로 전환해야 한다. **KC 인증·보호회로 내장18650 1S1P**를 사용하므로 U6 BQ29700·Q3/Q4·R23–R26·C22를 회로/PCB/현 PL에서 제거했다. J5.2와 BT1.2는 시스템GND이며 VBAT_PROT는 외장 팩의 보호된 양극이다. Q1/Q2·MCP6002 배터리 측정 회로는 유지했다. 100×50mm·4층·180개 풋프린트·무배선. **NMEA → 절연5V → USB/Qi와 쇼트키 OR → 충전 입력 및 시스템 전원 분기**는 최신 설계 요구이며 상세 부품/회로는 아직 미구현이다. NMEA12V를5V노드에 직접 붙이지 않는다. 기존 코치보트 배터리 미실장 원칙은 유지하며 공통 입력 구조가 이를 지원하도록 한다. Qwiic 복구·안테나·레벨 변환은 이번 변경 대상이 아니다. [검토·구현 범위](review-c9.md).

**2026-12-08 단일 PCB 통합 구현:** 사용자 승인에 따라 GNSS를 메인에 통합했다. 현재 진입점은 `sailing_device_main.kicad_pro/.kicad_sch/.kicad_pcb` 한 세트다. **100×85mm 임시 외곽·4층·192개 풋프린트 배치, 트랙/비아/구리 채움0**. U2 BNO086은 (50,42.5)mm 중앙, GNSS/RF/1.8V/레벨 변환은 상단, 충전·TPS63070은 하단이다. Qi 수신 회로·코일·18650은 PCB 밖 케이스 하부에 따로 둔다. J7/J15와 포고 U9/R37/R38/C34/TP3를 삭제했고 J2 GH4는 고정 극성 내부 USB 서비스(1=5V,2=D−,3=D+,4=GND)로 변경했다. J6는 기존 다이오드를 거치는 Qi 안정화5V 또는 솔라 한 소스 입력이다. GNSS 칩 안테나는 품번 미정이므로 AE1은 일반 RF 포트 심볼과 영역 예약만 유지하며 패치 풋프린트는 제거했다. TE/Taoglas 기존 라이브러리·GPIO·기타 연결은 보존했다. 모든 회로도는 가로 A4, 루트1+한 단계 하위10장이다. 코치보트 본체 전원/USB 선택·액티브 안테나 바이어스·부저 EP13 등은 후속이다. 상세는 [통합 배치 기록](unified-board.md), 검증은 `kicad/support/reports/unified-board/installed.json`을 따른다. **아래의 두 보드·포고 유지·패치 현재 선정·배치 미완료 기록은 이 변경 이전 이력이다.**


**2026-12-08 GNSS 핫 스타트 유지 요구:** 사용자가 “그래도 핫 스타트 할 수 있게 해야 하는 거 아니야? 그냥 18650으로 해?”라고 재확인했다. 경기정은 기존18650 1S1P를 이용해 사용자 OFF에서도 GNSS1.8V를 유지하고 SE868SY-D를 Deep Sleep에 두는 방향으로 설계한다. 별도 코인셀 추가는 기본안이 아니다. 현재 U8 EN은 R33을 통해 SYS_RAW에 연결되고 U11 IN/EN은+3V3이므로 전원 유지 경로는 존재한다. 기존 시험기 power.cpp는 센서 전원을 차단하므로 새 보드용 GNSS sleep/wake 절차와 전체 대기전류 검증이 필요하다. 이번에는 요구·검토 기록만 갱신했으며 CAD·기존 시험기 펌웨어는 변경하지 않았다. 코치보트의 배터리 미실장 원칙은 유지하며 전원 차단 후 복귀는 별도 설계다. 배터리 분리·저전압 보호 차단·오래된 위성정보에 대해 Hot start를 보장하지 않는다.

**2026-12-08 충전부 최종 변경:** 사용자 “TP4054 로 가고 파워패스도 19007 이랑 동일하게”에 따라 **U7 TP4054 + RAK19007의 USB/솔라 Schottky OR·배터리 P-MOSFET 전환**을 회로/라이브러리에 반영했다. TPS63070·18650 1S1P·셀 보호·ADC는 유지한다. J6는 NTC GH3 대신 **솔라 GH2(1=SOLAR_5V, 2=GND)**, R27=2.7kΩ(선택한 TopPower Rev2.1 계산 약298mA), Q6=NCE40P05Y다. NTC 충전 차단은 없고 솔라 최대5.5V는 Voc를 포함한다. 전체213컴포넌트/15장 A4. PCB174개 기존 배치는 미동기화다. FigJam 상세·미니멀·배치 개념도와 엑셀은 TP4054/솔라 구성으로 동기화하고 확인했다. 코치보트 배터리·충전부 미실장 원칙은 유지한다. 아래 BQ24074/NTC 기록은 이전 설계 이력이다. [회로·제조사 대조·검증 범위](tp4054-rak19007.md).

**2026-12-08 선택 회로 구현:** UI SDA를 기존 OLED의GPIO9로 복원했다(SCL40 유지). R71/R72=CAN38/42, R73/R74/R75=화면 소프트웨어SPI38/42/41, R76=화면3.3V 선택이며 기본DNP다. J12 GH12 화면, U18 TPS22919+U19 TCA4307+J13 3.3V Grove, R81/J14 외부GNSS RF 선택을 실제 회로/로컬 라이브러리에 추가했다. R43/R81 동시 실장 금지, 외부RF는DC 차단되어 능동안테나 별도바이어스가 필요하다. 회로14장/211컴포넌트이며 일반 여유GPIO는0개, P12–P17도 화면/Grove에 배정됐다. 기존PCB174개 위치/70×70mm/4층/무배선과 동작 펌웨어는 보존하므로 새회로의PCB 배치·동기화·실기는 아직이다. 아래 과거 “확장 제안/CAD 미변경”은 이전 검토 이력이다. [선택표와 제조사 근거](expansion-selection.md).

**2026-12-08 커넥터 정의·배치:** 배터리 J5은 JST-PH2 유지, 버튼2/NTC/포고/NMEA/서비스 내부 하네스7개는 JST-GH로 실물 부품과 핀 순서를 정의했다. microSD는 **Hirose DM3D-SF**를 추가했다. 현재 **70×70mm·4층·174개(앞67/뒤107)·미배선**. 외장 IP68 버튼·포고 헤드와 케이스 치수는 미확정이다. [부품·핀표·배치·제조사 근거](connectors.md).


**2026-12-08 J5 배터리 커넥터:** JST-PH S2B-PH-SM4-TB(LF)(SN), 케이블 PHR-2를 반영했다. 핀1=VBAT_PROT(셀+), 핀2=CELL_MINUS. 회로 연결·보호 구성은 유지한다. [제조사 랜드·배치·검증](jst-battery.md).

**4층 PCB 배치 반영 · 2026-12-07:** 현재 제품 PCB는 사용자 축소 요청을 반영한70×70mm 임시 외곽·173개(앞66/뒤107) 미배선 P2 초안이다. 이전100×100mm보다 면적51% 축소했으며 패드·회로는 유지했다. 회로도·핀맵·부품 값·라이브러리는 유지했다. 배선·제조 검증과 코치보트 본체 급전/USB 선택은 후속 작업이다. [배치 위치·검증·미선정 부품](project-overview.md#4층-pcb-배치-초안--2026-12-07). 아래 미배치 표기는 과거 기록이다.

## MCP6002 듀얼 ADC 버퍼 선정 · 2026-12-07

사용자 “6002 해서 다른 것도 쓰던가”, 이어 “파일들 업데이트 해라”에 따라 **U5 MCP6002**를 실제 통합 회로4번 시트와 프로젝트 라이브러리에 추가했다. **MCP6002T-I/SN, SOIC8**은 이번 CAD의 설계 선택이다. 사용자 확정은 MCP6002 듀얼까지이며 주문/구매 확정으로 확대하지 않는다. B채널의 추가 측정 대상은 미정이다.

[Microchip DS20001733L](https://ww1.microchip.com/downloads/aemDocuments/documents/MSLD/ProductDocuments/DataSheets/MCP6001-1R-1U-2-4-1-MHz-Low-Power-Op-Amp-DS20001733L.pdf) p3·11·13–15·31–33과 대조했다. RRIO, 전원1.8–6V, 전형1MHz이며 unity gain에 사용할 수 있다. 입력 오프셋±4.5mV는 표의 시험 조건 기준으로 배터리 환산 약±19mV에 해당한다. ADC·저항 오차나 셀 특성 오차까지 제거하는 부품은 아니다.

| 기능 | 실제 CAD 연결/값 | 근거·조건 |
|---|---|---|
| A채널 | 3=IN+, 2=IN−, 1=OUTA. 분압→3, 1→2 피드백, 1→R21 1kΩ→GPIO1 | §4.3 Fig4-3, 피드백은 RISO 전단. 1kΩ은 프로젝트 초기값이며 제조사 지정값 아님; 실기 안정성 확인 |
| 배터리 분압 | R403330kΩ / R404100kΩ, 각0.1%, C40410nF | 배터리×100/430, 입력RC 약0.767ms. 시스템GND=PACK−; CELL_MINUS에 연결하지 않음 |
| ADC측 필터 | R4091kΩ 뒤 C402100nF→GND | 출력RC 0.1ms. 100nF를 op amp 출력에 직결하지 않음 |
| 전원OFF 입력 차단 | Q1 BSS84 S=VBAT_PROT, D=분압 상단. R4071MΩ gate-source. Q4022N7002 G=3.3V/S=GND/D=P-gate, R4081MΩ control pulldown | 전원OFF에서 지속적인 배터리→입력 역급전 경로를 차단하도록 구성. 단일P-MOS로 역극성 보호를 보장하지 않으며 누설/기동·차단 파형은 실물 확인 |
| B채널 예비 | 5=IN+는 R4110Ω으로 BAT_DIV, 7=OUTB→6=IN−, 출력TP2 | §4.5의 유효 기준 입력 팔로어 처리. GPIO9는 NC. 다른 아날로그 입력 사용 시 R22 입력을 재구성 |
| 전원/바이패스 | 8=3.3V, 4=GND, C405100nF+C4061µF | §4.4:100nF는 실제PCB에서 VDD2mm 이내, bulk1µF는 주변 배치. 현재 C20 전원패드 중심→U5 VDD8 중심1.925mm; 배선은 미실시 |

[Nexperia BSS84](https://assets.nexperia.com/documents/data-sheet/BSS84.pdf), [2N7002](https://assets.nexperia.com/documents/data-sheet/2N7002.pdf)의 **G1/S2/D3** 및 SOT23 핀을 확인했다. Q1/Q2와 R/L/C의 상세 구매 MPN·온도/누설 예산은 BOM 릴리스 전에 재확인한다. BSS84,215/2N7002,215는 설계 기준이다.

MCP6002 두 채널 IQ는 전형 합계200µA이며 채널당 최대170µA 표는 VDD5.5V·무부하 등의 시험 조건이다. 3.3V에서의 정확한 소비는 실측한다. B도 전류를 소비하며 개별 shutdown은 없다. 4.2V에서 분압 약9.77µA, 켜진 PMOS 게이트 풀업 약4.2µA,3.3V pulldown3.3µA가 추가된다. deep sleep에서도3.3V가 유지되면 이 회로는 계속 켜진다.

**라이브러리:** `MCP6002-I_SN` A/B/전원3유닛과 `BSS84`, 전용풋프린트2종, STEP2개를 프로젝트 안에 추가했다. Microchip p33 C04-2057-SN 권장랜드: **구리1.55×0.60mm, 열간 중심5.40mm, pitch1.27mm**. 제조사가 권장한 랜드를 우선하며 이를 IPC density Normal로 추정하지 않는다. SOT23은 Nexperia reflow 구리0.7×0.6mm/paste0.6×0.5mm. mask +0.05mm는 프로젝트 값이다. STEP는 설치된 공식 KiCad의 명목 패키지 모델과 원본을 복사했으며 제조사 인증 모델이 아니다.

**KLC:** 공식 검사에서 심볼 핀·중심·필터를 점검했다. 프로젝트 BOM용 `Manufacturer`/`MPN` 필드(S6.2), 사용자 요구 `${KIPRJMOD}` 모델경로(F9.3), 제조사 직사각형 SOT23 랜드(F6.3)만 예외로 기록한다. 전체 프로젝트 KLC 인증/제조 적합성 완료로 확대하지 않는다. [현재 독립 검증](../reports/mcp6002-verification.json), [KLC 원시 결과](../reports/mcp6002-klc.json).

통합회로 **188컴포넌트 / 검토 BOM169행 / 12장 가로A4 PDF**를 재내보냈다. MCP6002 이전177컴포넌트의 허용된 분압3접점 외 기존 연결·다른CAD는 보존했다. 과거 버스 검사는 ADC 독립 검증이 확인한 이전 스냅샷을 통해 연결해 검사하며 기존 증거 해시는 수정하지 않는다. **ERC는 기존 U3 PAM8904E EP13 미확인1건만 유지**한다. PCB 배치·배선, 코치보트 새 급전/USB 입력 선택·실제 변형DNP, 실물 검증은 완료되지 않았다. FigJam 웹 원본은 아직 전원/ADC 변경을 반영하지 않았고 로컬 Mermaid만 갱신했다.

## 배터리 ADC 배정 및 기동 조건 재검토 · 2026-12-07

**GPIO1=ADC1_CH0 / RAK3112 패드26**의 `VBAT_ADC` 배정은 유지한다. 배터리 보호측 `VBAT_PROT`를 측정하며 TPS63070 출력이나 충전 IC의 시스템 출력 전압을 측정하지 않는다. 경기정에만 측정부를 실장하고 코치보트에서는 미실장한다. 모델별 실제DNP 속성은 아직 구현 전이다.

[Espressif ESP32-S3 ADC 하드웨어 지침](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html#adc)은 CHIP_PU가0.75×VDD를 지난 뒤 첫5ms 동안 ADC 핀을1.4V 이하 또는2V 초과로 요구한다. 기존100k/100k는 배터리3.6V에서1.8V여서 수정했다. **현재330k/100k는4.2V에서0.977V**이며 저항0.1%·오프셋을 포함한4.3V 정적 입력 검산은 약1.006V다. 기동 중 출력 overshoot/전원 ramp 적합성은 별도 실기 확인한다.

새 PCB 펌웨어는 ADC1_CH0, **2.5dB 감쇠(명목1.1V 범위)**, ADC 보정·평균화를 적용하고 측정 전원 정착 후 최소10ms 기다린다. 환산은 `Vbat = calibrated_Vadc × 4.3`. 입력 RC/출력 RC의 정적 정착 계산과 실제 op amp startup/ADC kickback 검증은 구분한다. 입력 바이어스·온도 누설·회로 오차와3.3V OFF 과도전류를 실측한다.

**기존 코드에도 배터리 측정이 있다.** `lora-range-test/firmware-idf/main/app_main.cpp`의 `batteryInit()`/`readBatteryVolts()`는 ADC 보정·16회 평균, `batteryPercent()`는 전압-잔량 표 보간을 수행한다. Arduino판에도 같은 기능이 있다. `firmware-rak/include/board_rak.h`의 GPIO1·기존 개발보드 분압계수0.6은 이번 작업에서 변경하지 않았다. 새 PCB 전용 설정에서는 **100/430**을 사용해야 하며0.6을 그대로 쓰면 잘못 환산한다. 새PCB 드라이버 배포까지 완료한 상태는 아니다.

전압 기반 잔량 %는 셀 모델·방전곡선·부하·온도에 따라 달라진다. 최종18650 실물 보정이 필요하며 fuel gauge를 새로 추가하지 않았다.

**공개 NMEA2000 회로·레벨 변환 대조 · 2026-12-07:** [Open Boat/Hat Labs의 실제 CAN 부품과 현재 UART/I²C 전압 확인](ui-can.md#공개-nmea2000-보드의-can-ic-확인--2026-12-07)을 추가했다. SN65HVD230 비절연형·별도 절연칩 조합·ISO1050 통합형과 현재 ISO1042를 구분한다. NMEA 본체 급전+PC USB 연결에는 CAN 신호 절연과 전원/접지 경로를 함께 설계한다. BNO086/UI의3.3V I²C에는 레벨 변환이 없고, AXC 3개는1.8V GNSS UART/PPS용이다. 새 netlist로 방향을 확인했으며 CAD 변경은 없다.

**전원 문서 업데이트 이력 — MCP6002 구현 이전 · 2026-12-07:** 후속 요청에 따라 선정/기능/구현 문서, [모델별 실장표·핀맵](module-pinmap.md), [엑셀](../../../outputs/01a24af4-7313-7d73-ad4b-991217d8d4cc/경기정_부품목록_ESP32_전체핀맵.xlsx), [전원 연결도](diagrams/power-flow.mmd), 상세/미니멀 연결도를 동기화했다. 45개GPIO·44개모듈패드와 기존 전기 연결은 보존한다. CAD·라이브러리·회로PDF·실제 CAD BOM은 변경하지 않았으며 신규 급전/입력 선택과 실장 변형이 구현된 것으로 표시하지 않는다. FigJam 웹 원본은 로컬 연결도와 별도로 갱신해야 한다.

## TPS63070 유지 확정과 두 실장 구성 · 2026-12-07

**사용자 확정:** “TPS63070 유지.” 메인3.3V 변환IC는 현재TPS63070을 유지한다. “nmea2000을 쓰면 배터리쪽은 아예 안쓸거야. 배터리도. 충전 모듈도 안쓰고”, “배터리를 쓰면 경기정 모듈이고 이때는 nmea2000 부품들을 실장하지 않을꺼야”에 따라 두 구성을 상호 배타적으로 구분한다. **공용PCB 또는 별도PCB는 아직 논의 중**이다. “일단 이야기 해보자”에 따라 이번에는 결정 기록과 구조 비교만 하고 CAD·라이브러리·BOM·엑셀·FigJam을 바꾸지 않았다.

**Q1 확인:** [TI TPS63070 제품 페이지](https://www.ti.com/product/TPS63070)는Rating=Catalog이며 [공식 데이터시트와 주문 부록](https://www.ti.com/lit/ds/symlink/tps63070.pdf)에는TPS63070RNMR/RNMT 등이 있다. 2026-12-07 조사에서 **TPS63070-Q1 공식 제품/주문 품번은 확인되지 않았다.** 포장 도면의Pin1 Quadrant `Q1`은 테이프 방향 표기로자동차등급이 아니다. [TPS63020-Q1](https://www.ti.com/product/TPS63020-Q1)은 실제AEC-Q100 Automotive 제품이지만14핀4×3mm·입력1.8–5.5V로, TPS63070의15핀3×2.5mm·입력2–16V와 다르다. 그대로 끼워 바꾸는Q1판이 아니며 유지 결정을 변경하지 않는다.

| 기능 블록 | 경기정형 | 코치보트형 |
|---|---|---|
| RAK3112·GNSS·BNO086·SD·UI/부저 | 공통 실장 | 공통 실장 |
| TPS63070 → 3.3V, GNSS LDO → 1.8V | 공통 실장 | 공통 실장 |
| 18650·셀 접속·충전IC·보호IC/MOSFET·NTC·배터리 전압 측정 | 실장. BQ24074/BQ29700 세부회로는 기존 초안 | **전부 미실장** |
| NMEA 커넥터·CAN트랜시버·CAN보호·버스측 전원·NMEA 본체 급전 | **전부 미실장** | 실장 |
| USB/포고 입력·데이터 | 기존 충전/PC 연결용 | **ESP32 펌웨어 업로드·SD데이터 다운로드용PC 연결**. NMEA5V와USB5V의 역급전을 차단하며 외부기기 급전USB출력은 요구하지 않음 |
| 전원 연결 옵션 | 충전PowerPath OUT을 공통변환부에 연결 | NMEA/USB 입력선택 OUT을 공통변환부에 연결. 충전부를 거치지 않음 |

**논의용 전원 경로:**

- 경기정: `18650 → 셀 보호 → BQ24074 PowerPath → TPS63070 → 3.3V`; USB/포고는BQ24074 IN으로 들어가며GNSS는3.3V에서기존LDO로1.8V를 만든다.
- 코치보트: `NMEA2000 12V계통 → 입력 보호/필터 → 절연 DC/DC 5V → USB와 입력 선택/역류 차단 → TPS63070 → 3.3V → GNSS LDO 1.8V`. 배터리·충전부는 경유하지 않는다. 5V는 시스템측 레일이며PC USB VBUS로 출력하지 않는다.
- CAN 버스측5V는NMEA측에 따로 둔다. 비절연RECOM 출력/접지를 시스템측으로 합치면 현재ISO1042의 절연을 우회한다. PC USB까지 연결하는 조건에서 전력도 절연하는 이유는 [Hat Labs의NMEA급전·외부연결 안내](https://docs.hatlabs.fi/nmea2000/powering_devices/)를 참고한다. 이는 이 프로젝트의 구조 제안이며 최종DC/DC품번·공식NMEA인증 판정이 아니다.
- 경기정 배터리와NMEA를 함께 연결하는 제품이 아니므로 **배터리↔NMEA 자동전환 회로는 불필요**하다. 코치보트의NMEA↔PC USB 입력 선택은 별개다. 그 우선순위는 기존NMEA우선 제안을 유지하며 최종품번은 미선정이다.

**USB 후속 확인:** 사용자는 ESP32 USB로 펌웨어를 올리거나 SD 데이터를 내려받을 때 NMEA 전원과 USB 전원이 충돌하는 문제를 지적했다. 따라서 PC측 USB/포고의 보호된 5V와 NMEA 절연 DC/DC의 5V를 전원 선택 IC의 별도 입력으로 받고, 선택된 출력만 TPS63070 입력으로 보낸다. PC VBUS와 NMEA 출력을 직접 묶지 않는다. NMEA 우선이면 본체 급전은 NMEA가 담당하고 D+/D−는 기존 OCVPB21을 거쳐 ESP32 GPIO19/20으로 통신한다. NMEA가 없으면 USB로 정비하는 안을 유지한다. USB 연결 감지와 셀프파워 상태는 선택된 공통 5V가 아닌 실제 PC VBUS 기준으로 처리한다. SD 데이터 전송 방식/펌웨어 구현과 전원 전환 중 무중단 성능은 아직 확정·시험한 것이 아니다. USB 500mA 입력 제한과 본체 최악 부하 예산도 계속 확인한다.

**PCB 선택 비교 — 아직 사용자 확정 아님:**

| 방식 | 장점 | 비용/제약 |
|---|---|---|
| **공용PCB 한 종류 + 경기정/코치보트 실장BOM 두 종류** | 공통 MCU/RF/센서 배치·검증을 공유. 이번 제작에서 두 구성을 같이 시험하기 좋음 | 미실장 부품 자리도기판 면적은 차지함. 모델별0Ω 연결옵션·실장표·전원/펌웨어 설정을 분리해야 함 |
| **완성PCB 두 종류를 같은 시기에 제작** | 경기정은NMEA자리 없이 더 작게, 코치보트는전원/커넥터 배치를 별도로 최적화 가능 | PCB레이아웃/배선·제조파일·변경 관리와 검증 두 벌. 같은 제작 시점이어도 한 종류와 같은 작업량은 아님 |
| **공통 메인보드 + 코치보트용 NMEA 전원/CAN 보조보드** | 경기정 메인 면적과NMEA부를 분리하면서 핵심 설계를 공유 가능 | 보드간커넥터·고정·높이·방수케이스 공간이 추가됨. 진동과조립 조건을 함께 검토 |

**현재 추천:** 케이스에 두 전원영역의 면적이 들어간다면 첫 시제품은 **공용PCB+두 실장BOM**이 합리적이다. 전원출력을 단순히 병렬로 묶지 말고 배타적 연결옵션을 둔다. 경기정 크기를 줄이는 것이 우선이고NMEA절연전원/커넥터가 면적을 크게 늘리면 별도PCB 또는보조보드가 유리하다. 실제PCB외곽·부품배치가 미정이므로 크기/단가 절감치를 단정하지 않는다. 무배터리 코치보트의 전원차단 감지·SD기록 마무리·유지커패시터 검토는 계속 필요하며 이를 배터리 추가로 해결한다고 바꾸지 않는다.

아래 “TPS63070은 추천 단계”, “코치보트 충전부 유지도 가능” 등의 문장은 **직전 검토 이력**이다. 현재 적용은 위 사용자 확정을 따른다.

## CubeSat·공개 보드의 전원 IC 채택 사례 · 2026-12-07

**사용자 기준:** “자주 쓰고 많은 포폴있는걸로. cubesat 쪽도 쭉 살펴봐.” 제조사 응용 분야 표기보다 실제 공개 회로·제품·운용 보고를 우선한다. CubeSat, PocketQube, PyCubed 계열과 메이커 보드를 조사했다. 아래는 확인한 채택 사례이며 세계 판매량/시장점유율 순위가 아니다. 동일 플랫폼의 여러 위성을 독립 설계 여러 건으로 세지 않는다.

**아래 조사 후 사용자가 TPS63070 유지를 확정했다.** Quetzal-1의 실제 궤도 운용과 SparkFun 공개 제품에서 같은 IC를 확인했고, Quetzal-1의 배터리 전압·3.3V 출력은 우리18650 시스템과 가깝다. TPS63020 계열·TPS63802는 비교 이력이다. 선정과PCB/RF 성능 검증 완료는 구분한다.

| 확인한 설계 | 실제 부품·역할 | 근거 수준과 우리 설계에 주는 의미 |
|---|---|---|
| **Quetzal-1, UVG** | **TPS63070**, 3.2–4.2V 배터리 버스 → 3.3V. 논문상 모든 3.3V 부하의 피크 합계 약1.3A | **2020년4–11월 궤도 운용**, 2023년 논문. 1S2P Li-ion으로 셀 병렬 개수는 우리1S1P와 다르지만 전압 조건은 가깝다. [논문 §2.3.1·Table1, 인쇄p1206 / FigureB6 p1223](https://jossonline.com/storage/2023/05/Final-Aguilar-Nadalini-Design-and-On-Orbit-Performance-of-the-Electrical-Power-System-for-the-Quetzal-1-CubeSat.pdf). PDF23쪽의 U11 회로도까지 육안 확인했다. |
| **SparkFun COM-15208** | **TPS63070**, 선택 가능한3.3V/5V 등 승강압 보드 | 판매 보드와 [공식 공개 회로 U1](https://cdn.sparkfun.com/assets/4/b/1/e/9/SparkFun_Buck-Boost_Schematic.pdf)이 일치한다. [제품 안내](https://www.sparkfun.com/sparkfun-buck-boost-converter.html). 우리 회로/라이브러리를 유지하면서 참고할 수 있는 메이커 사례다. |
| **Sierra Lobo / Foras Promineo용 PyCubed v5 파생 설계** | **TPS63070**, 공개 `revB-em/5V_regulator.kicad_sch`의 실제 인스턴스U210. README는 RF용LDO를5V스위칭 전원으로 교체하고 payload/ADCS용도 복제했다고 설명 | [원본 회로](https://github.com/Sierra-Lobo/mainboard-hardware/blob/main/revB-em/5V_regulator.kicad_sch), [README](https://github.com/Sierra-Lobo/mainboard-hardware/blob/main/revB-em/README.md). **설계 진행 중·제작 금지 표시가 있는 리비전**이다. 공개 설계 채택 사례로만 세며 비행/양산 검증 사례로 세지 않는다. 원래 PyCubed 전체가 TPS63070을 쓴다는 뜻도 아니다. |
| **BIRDS 공통 버스 — NEPALISAT·RAAVANA·UGUISU·TSURU** | **TPS63020-Q1**, 3.3V 두 레일과5V 레일 | [2022년 궤도 데이터 논문 §2.1](https://pmc.ncbi.nlm.nih.gov/articles/PMC9679683/). **실제 위성 운용 근거**가 있으나 공통 설계 하나다. 배터리는NiMH3S2P로 우리Li-ion1S와 다르다. COM 송신기는 비조정 배터리 레일을 사용하므로 TPS63020이 RF PA까지 직접 급전했다고 확대하지 않는다. `-Q1` 채택을 일반형의 동일 비행 이력으로 표현하지 않는다. |
| **UPC CubeSat SuperCaps EPS 연구** | **TPS63802**, 슈퍼커패시터에서3.3V/5V 생성 | [학위논문 §3.2.2.2, PDF18쪽](https://upcommons.upc.edu/server/api/core/bitstreams/974e476f-96e8-44aa-99b0-e243055e2b97/content). **연구 설계 사례**이며 비행 근거는 확인하지 못했다. 결론은 두 번째 설계의 미제작과 후속 시험 필요를 명시한다. 표지의January2020과 본문의2021자료·코로나 언급이 맞지 않아 이를 확정 개발연도로 쓰지 않는다. |
| **Akizuki AE-TPS63802** | **TPS63802**, 승강압 모듈 | [공식 판매·설명 자료](https://akizukidenshi.com/catalog/g/g115557/). 실제 메이커 제품 사례지만 위성 비행 사례는 아니다. |

**다른 플랫폼 확인:** 원래 [PyCubed v05 공개 회로](https://pycubed.org/mainboard-v05%203.pdf)는 메인3.3V에 **TPS54226 강압**, RF5V에 **TPS7A4501 LDO**를 쓰는2S계 구성이다. 웹 검색 색인에서 품번을 확인했으나 이번 원본 파일 다운로드는 실패해 로컬 사본/육안 대조는 없다. 우리1S용 승강압과 직접 대체 관계로 세지 않는다. [NanoSatLab PoCat EPS](https://wiki.nanosatlab.space/books/cat-structure-subsystems-dmc/page/hardware-design-hEI)는1S3.7V와 **ISL9120IRTNZ**를 명시한다. PocketQube가 모두 TPS를 쓰는 것도 아니다.

**적용 판단:** TPS63070은 현재 설계와 연결되는 공개 참고 자료와 비행 사례가 있어, 사용자 기준으로 우선 유지할 근거가 충분하다. 우주 운용 이력은 우리 GNSS 잡음·RF 수신감도나 SD 동시 기록 시 전압 안정성을 보장하지 않는다. 해당 조건은 우리 보드에서 확인한다. 현재 `PS/SYNC=0` 강제PWM을 유지한 상태에서 데이터시트의 절전모드IQ50µA를 실제 대기 소비로 계산하지 않는다. GNSS1.8V용 TPS7A2018은 유지하고, NMEA2000 입력 절연·USB 선택 문제는 아래 별도 전원 구조를 따른다. 더 높은 입력 정격을 이유로 NMEA12V를 바로 본체에 넣지 않는다.

**기록 범위:** 채택 근거와 추천 순위를 갱신했다. CAD·라이브러리·BOM·엑셀·FigJam의 전기 구성은 변경하지 않았다. 확인한 논문·회로 원본은 [근거 폴더](../sources/power-heritage-2026-12-07/)와 [URL·파일 해시 기록](../sources/power-heritage-2026-12-07/manifest.json)에 보관한다.

## USB와 NMEA2000 급전 · 2026-12-07 최신 정정

**사용자 결정:** “강압은 더 좋은거 있어도 돼. 노이즈 적다면 벅부스트도 괜찮아”에 따라 메인 전원을 강압만으로 고정하지 않는다. RAK와 같은 IC를 고르는 것도 요구사항이 아니다. “코치보트에 쓴다면 nmea2000연결해서 상시전원으로 쓸거야. 배터리 없애버리고”에 따라 **경기정은 18650 1S1P 유지 / 코치보트용은 배터리 미장착·NMEA2000 본체 급전**으로 구분한다. 코치보트의 상시 운전은 백본에 전원이 있는 동안이며 기존 키 OFF 시 백본 차단 결정을 취소하지 않는다.

**현재 파일에서 확인한 것:** `support/reports/support-netlist.xml`을 대조했다. USB 포고의 U9 OCVPB21 OUT(B2)은 `VBUS_5V`를 거쳐 U7 BQ24074 IN(13)으로 들어간다. U7 OUT(10/11)은 `SYS_RAW`로 U8 TPS63070 VIN(12/13)에 연결된다. 반면 U17 RECOM의 출력 `N2K_5V`는 ISO1042 VCC2(8), 출력 커패시터와 최소부하 저항에만 연결된다. **현재 NMEA2000 케이블로 MCU·GNSS·SD 본체에 전원을 공급할 수 없다.** N2K_GND와 시스템 GND는 분리돼 있다.

USB/배터리 전환은 이미 [BQ24074 PowerPath](https://www.ti.com/product/BQ24074)가 담당한다. TI SLUS810N은 외부 입력으로 시스템을 구동하면서 충전하고, 배터리가 없어도 시스템을 구동할 수 있다고 명시한다. 그러나 이 IC에는 USB와 NMEA 두 외부 전원을 선택하는 입력 두 개가 없다. USB 5V와 NMEA에서 만든 5V를 IN에 직접 병렬 연결하면 안 된다. 현재 기본 USB100mA strap도 배터리 없는 본체의 최대 부하를 보장하지 않는다. NMEA2000 12V를 BQ24074 IN에 직접 연결하는 구조도 채택하지 않는다.

**권장 구조 — 신규 IC 선정·CAD 구현 전의 설계 제안:**

| 사용 형태 | 전원 경로 | 배터리·충전 |
|---|---|---|
| 경기정 | USB 포고 → OCVPB21 → PowerPath 충전부 → 공통 3.3V 변환부. 18650은 보호회로를 통해 PowerPath BAT에 연결 | 18650 1S1P·충전·보호 유지 |
| 코치보트 | NMEA2000 NET_S/NET_C → 입력 보호·필터 → **절연 DC/DC로 시스템측 5V** → USB와 전원 선택/역류 차단 → 공통 3.3V 변환부 | 배터리 미장착. 같은 PCB에서 충전/셀 보호를 미실장하고 전용 우회 경로로 연결하는 안을 우선 검토 |
| 코치보트 USB 정비 | USB 포고 → OCVPB21 → 위 전원 선택부 → 공통 3.3V | USB만으로 설정·다운로드 가능하게 설계. NMEA 백본 또는 CAN 버스측을 USB에서 역급전하지 않음 |

코치보트의 입력 우선순위는 **NMEA 우선, 없으면 USB**를 제안한다. 양쪽이 연결되면 NMEA로 본체를 구동하면서 USB 데이터 통신을 유지한다. USB만 있으면 본체는 운전하되 네트워크 전원이 없는 CAN 버스측은 꺼진 상태다. 양쪽이 없으면 꺼진다. 이는 권장 동작이며 사용자가 입력 우선순위나 무중단 성능을 확정한 것은 아니다. 실제 전환 중 전압 강하·출력 커패시터·입력 전류 제한을 함께 검증해야 한다. **최신 사용자 확정에 따라 코치보트에는 충전부도 미실장**하며 충전부를 남기는 대안은 폐기했다. 연결 옵션은 충전부 OUT과 다른 출력이 병렬로 붙지 않도록 배타적으로 구성한다.

**절연 경계:** 현재 R-78E5.0-0.5는 비절연 강압이므로 그 출력을 본체로 직접 가져오고 접지를 합치면 ISO1042의 절연 경계를 우회한다. 기존 CAN 데이터 절연을 유지하면서 USB/PC도 연결하려면 NMEA에서 본체로 넘어오는 전력 경로도 절연하는 안이 적절하다. CAN 버스측 5V는 기존처럼 NMEA측에 남긴다. USB 신호까지 절연하는 다른 구조도 가능하나 현재 직접 연결된 ESP32 USB를 유지하는 위 안과 구분한다. [NMEA2000 라이브러리의 절연 급전 예제](https://ttlappalainen.github.io/NMEA2000/page_h_w_set_up.html), [Hat Labs의 버스 급전·외부 USB 연결 설명](https://docs.hatlabs.fi/nmea2000/powering_devices/), [상용 Actisense NGT-1의 USB/NMEA 절연 사례](https://actisense.com/products/ngt-1-nmea-2000-to-pc-interface/)를 참고했다. 이 자료를 공식 NMEA2000 인증 판정으로 표현하지 않는다.

**강압·승강압 비교 후보 — 최종 품번 선정 아님:**

**최신 선정 수준 · 2026-12-07:** 사용자 “tps 도 rf에 쓰이는거 많았던거 같은데. 너무 고급으로 가지 말고”에 따라 실용적인 TI TPS 계열을 우선한다. 후속 CubeSat·공개 보드 조사에 따라 **현재 TPS63070 유지 우선**으로 권장 순위를 정리했다. TPS63802는 대기 소비·모드 전환 리플을 비교할 대안이며 TPS63020 계열도 비행 이력 근거를 확보했다. 아래 ADI 제품은 조사 이력이다. 사용자 최종 품번 선정이나 회로 교체를 뜻하지 않는다.

TI의 무선 적용 근거도 확인했다. [TPS63020/21 데이터시트 SLVS916I p1](https://www.ti.com/lit/ds/symlink/tps63020.pdf)은 land mobile radios와 wireless communication을 응용 분야로 명시한다(3.3V·2A 조건 Vin>2.5V, 강제2.4MHz PWM/외부 동기화). [TPS63900 공식 설명](https://www.ti.com/product/TPS63900)은 sub-1GHz·BLE·LoRa·wM-Bus·NB-IoT를 명시한다. 다만 TPS63900의 공표 출력 조건은 Vin≥2V·Vout3.3V에서400mA 초과이며, 최대 전류를 무조건400mA로 고정하거나 MCU·SD 전체 전원에 충분하다고 단정하지 않는다. 이는 TPS 계열의 RF 적용 근거이고 TPS63900을 새 메인 후보로 추가한 것은 아니다. TPS63802는 앞선 제조사 모드 전환 리플 자료를 근거로 비교하며 “RF 인증 전원”이라고 부르지 않는다. 실제 잡음 성능과 동일 수량의 전체 BOM 단가는 아직 비교 측정/견적 전이다.

| 후보 | 제조사 확인 기능 | 이번 구성에서의 검토점 |
|---|---|---|
| [TPS628502 강압](https://www.ti.com/product/TPS628502) | 2.7–6V 입력, 2A 연속 출력, 100% 듀티, 강제 PWM/PFM 선택, 1.8–4MHz 주파수 조정/동기화, 전형 IQ17µA | SGM6036보다 출력 전류 여유를 확보하는 후보. 저전압 배터리에서 3.3V 유지 불가. 실제 잡음/열/효율 비교 필요 |
| [TPS63802 승강압](https://www.ti.com/product/TPS63802) | 1.3–5.5V 입력(기동 >1.8V), Vin≥2.3V·Vout3.3V에서 2A 출력, 전형 IQ11µA, 강제 PWM/절전 모드 | 경기정의 낮은 배터리 전압에서도 3.3V를 유지할 수 있는 후보. 코치보트 5V 입력에서는 강압 동작. 입력 상한·과도전압·배터리 종료 기준과 실제 잡음 검토 필요 |
| [현재 TPS63070 승강압](https://www.ti.com/product/TPS63070) | 2–16V 입력, 강제 2.4MHz PWM/동기화 지원, 명목 IQ50µA | 기존 회로/라이브러리와 공개 SparkFun 보드 참고 가능. 현재 PS/SYNC=0은 **강제 PWM**이며 절전 모드가 아니다. IQ 수치를 이 모드의 무부하 실소비로 사용하지 않음 |

승강압이라는 이유만으로 고잡음이라고 판정하지 않는다. 출력 리플, 저부하 PFM 동작, 강제 PWM의 소비 증가, 배선 루프·접지·인덕터·입출력 필터를 함께 평가한다. GNSS는 기존 TPS7A2018 LDO와 필터/배치를 유지하되 LDO 하나가 모든 스위칭 잡음을 제거한다고 가정하지 않는다. 공통 3.3V 변환부로 승강압 하나를 두고 코치보트에서 강압 모드로 사용하는 것도 허용된 안이다.

**RF용 저잡음 승강압 후보 추가 · 2026-12-07:** 사용자 “rf 용 벅부스트가 많이 있던데”에 따라 일반 전원용 후보에 RF·정밀측정용 저잡음 제품과 저 EMI 제품을 추가 대조했다. 이는 비교 범위 확대이며 최종 선정·CAD 교체가 아니다. 아래 두 LTC 제품의 현재 ADI 제품 페이지는 신규 설계 권장 상태를 표시한다. 데이터시트는 오래된 제품이지만 검색 결과의 최근 수집 날짜를 신제품 출시일로 해석하지 않는다.

| 추가 후보 | 제조사 자료에서 확인한 내용 | 우리 설계에서의 판단 |
|---|---|---|
| **ADI LTC3536** | [제조사 데이터시트 Rev.A p1](https://www.analog.com/media/en/technical-documentation/data-sheets/3536fa.pdf): RF·정밀측정용 저잡음 구조를 명시. 입출력1.8–5.5V, Vin≥3V·Vout3.3V에서1A 연속, 300kHz–2MHz 조정/외부 동기화, Burst 모드 IQ32µA. DFN3×3mm 또는 MSOP | 18650·시스템측5V 공용3.3V의 유효 비교 후보. 낮은 입력에서 공급 가능한 전류·PWM 모드 소비·SD 과도부하·리플을 확인. Burst IQ를 저잡음 PWM 실소비로 사용하지 않음 |
| **ADI LTC3113** | [제조사 데이터시트 p1](https://www.analog.com/media/en/technical-documentation/data-sheets/3113f.pdf): RF·정밀측정용 저잡음 구조를 명시. 입출력1.8–5.5V. Vin≥1.8V·Vout3.3V에서1.5A 연속; 표제3A 조건은 Vin>3V·Vout3.8V. 300kHz–2MHz, PWM/Burst 선택, DFN4×5mm 또는 TSSOP | 전류 여유를 비교할 후보. 3A를 모든 입력/출력 조건의 보장값으로 쓰지 않는다. 크기·주변소자·실부하 효율·대기 소비와 잡음을 TPS63802/현재 TPS63070와 비교 |
| **ADI LT8350S** | [제조사 데이터시트 Rev.C p1](https://www.analog.com/media/en/technical-documentation/data-sheets/lt8350s.pdf): Silent Switcher 2 **승강압**, 입력3–40V, 출력1–18V, 200kHz–2MHz/동기화/스펙트럼 확산, MOSFET refresh 잡음 억제. LQFN4×6mm | 저 EMI 승강압의 실제 사례. 1S·5V용 설계에는 입력 하한3V·크기·동작 소비를 고려해야 하므로 자동 우선 선정하지 않음. CAN 절연 전원을 대신하는 부품도 아님 |

“RF용”의 의미를 구분한다. [TI LM3269](https://www.ti.com/lit/ds/symlink/lm3269.pdf)는 RF PA용이지만 VCON으로 PA 전압을 빠르게 바꾸는 용도이므로 전체 MCU·SD용 고정3.3V 전원에 자동으로 더 적합한 것은 아니다. 또 Silent Switcher 3의 초저잡음 RF용 제품 상당수는 강압이며, 그 저주파 잡음 성능을 LT8350S Silent Switcher 2 승강압에 그대로 적용하지 않는다. 전원선의 잡음/리플과 전도·방사 EMI는 별도 지표다. 기존 [TPS638xx의 모드 전환 잡음 억제 설명](https://www.ti.com/document-viewer/lit/html/SSZT405/GUID-65E25033-654E-43CA-829F-394B65851694)도 비교 근거에 포함한다. 동일 입력·출력·부하·대역폭·필터 조건의 자료/측정이 없으므로 아직 잡음 순위나 GNSS 감도 개선을 확정하지 않았다.

**외부 전원 선택 참고:** [TPS2116](https://www.ti.com/lit/ds/symlink/tps2116.pdf)은 우선순위/수동 선택·역류 차단을 지원하는 제조사 예시다(1.6–5.5V, 2.5A, 전형 IQ1.32µA). OCVPB21 출력의 허용 최대 전압/보호 공차와 절연 DC/DC 과도응답을 포함해 입력 5.5V 범위 안인지 대조한 뒤 채택해야 한다. 아직 이 IC를 선정하거나 풋프린트를 추가하지 않았다. 전원 MUX 자체가 USB 입력500mA 제한·서지 보호·USB 데이터 절연을 모두 대신하지 않는다. USB 연결 감지는 선택된 시스템 전원이 아니라 실제 USB VBUS를 기준으로 구성해야 한다.

**무배터리 전원 차단:** 코치보트 키 OFF 시 SD 쓰기가 진행 중일 수 있다. 전원 상실 감지와 저장 종료에 필요한 유지 시간/커패시터, 펌웨어 기록 방식을 함께 정한다. 커패시터 용량과 최악 SD 쓰기 시간은 미확인이며 배터리 추가를 요구한 것으로 바꾸지 않는다. 본체 전체가 NMEA 부하에 추가되므로 기존 CAN측 소모만으로 계산한 LEN/급전 예산도 재산정해야 한다.

**이번 반영 범위:** 사용자 결정·현재 연결 감사·권장 구조·비교 후보를 기록했다. 기존 CAD·BOM·엑셀·FigJam에는 아직 새 NMEA 본체 급전/입력 선택/선택 실장을 구현하지 않았다. 이하의 RAK 강압 우선 검토는 이전 대화 이력이며 위 최신 정정을 따른다.

## 전원 방향과 LDO 비교 · 2026-12-07

**직전 검토 이력:** 사용자 “딱히 나쁘지 않으면 우리도 얘들이랑 비슷하게 가자”를 받아 RAK19007의 강압 구조를 우선 검토했다. 이후 사용자가 저노이즈 승강압도 허용했으므로 강압 전용 확정으로 취급하지 않는다. 기존 시험기는 RAK3312 코어(RAK3112 모듈) + RAK19007 베이스다([시험기 기록](../../../lora-range-test/firmware-rak/README.md)). SGM6036·TP4054 품번 확정이나 충전부 전체 복제를 뜻하지 않는다. GNSS 1.8V용 TPS7A2018 LDO와 경기정 셀 보호 기능은 별도로 유지하는 방향이다.

**구현 상태:** 현재 CAD·BOM·엑셀·연결도는 기존 `BQ24074 → TPS63070 → 3.3V` 초안이다. TPS63070 유지와 다른 강압·승강압을 비교하며 현재 부품/연결 표를 최신 최종 선정으로 취급하지 않는다. 충전·보호 IC도 기존 설계 제안 상태다.

- **RAK에서 확인한 회로:** [공식 전원 회로](https://images.docs.rakwireless.com/wisblock/rak19007/datasheet/power-schematic.png)의 U3는 SGM6036-ADJ 강압, U2는 TP4054 충전기다. [RAK 문서](https://docs.rakwireless.com/product-categories/wisblock/rak19007/datasheet/)의 “LDO 750mA” 문구보다 실제 회로와 부품 데이터시트를 기준으로 한다. [SGM6036 제조사 데이터시트 사본, March 2019 Rev.A pp1,4,8](https://visvie.com/static/upload/file/20220927/1664246590135434.pdf)은 최대 출력 600mA, 무부하·비스위칭 시 정지 전류 전형값 450nA, 100% 듀티 pass mode를 명시한다.
- **LDO 비교:** 정지 전류를 무시하고 3.3V를 정상 유지할 때 효율은 약 `3.3V / 입력 전압`이다. 레귤레이터 입력이 4.2V면 78.6%, 3.7V면 89.2%다. 입력 4.2V·출력 3.3V·부하 200mA라는 예에서는 열 손실이 0.18W이며 실제 장치 소비 전류 측정값이 아니다. LDO는 부품 수와 스위칭 잡음 측면에서 유리하지만, 연속 기록 중 전력 손실을 줄이는 목적에는 저정지전류 강압을 우선 검토한다. 강압의 실제 효율은 부하·입력 전압·인덕터·회로에 따라 달라 고정 수치나 사용 시간 개선율을 보장하지 않는다. 대기 모드에서는 레귤레이터 정지 전류도 함께 비교한다.
- **저전압 동작:** 강압과 LDO 모두 승압하지 않는다. SGM6036은 낮은 입력에서 100% 듀티로 동작하며 출력이 입력에서 FET·인덕터 등 전압 강하를 뺀 값으로 내려간다. LDO도 dropout에서 입력을 따라 출력이 내려간다([TI 설명](https://www.ti.com/document-viewer/lit/html/SSZTAC2/GUID-B5877167-E0FE-4366-8E86-6CFCE28E0DA8)). “배터리 3.4V에서 즉시 정지”로 단정하지 않는다. [RAK3112 권장 전원 3.0–3.6V](https://docs.rakwireless.com/product-categories/wisduo/rak3112-module/datasheet/)와 순간 전압 강하를 고려해 저전압 저장 종료/정지 기준을 정해야 한다.
- **정확한 IC 선정에 남은 확인:** [Espressif는 ESP32-S3 전원에 3.3V·500mA 이상 공급 능력을 권장](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html)한다. 이는 MCU의 상시 소비 전류가 500mA라는 뜻이 아니다. RAK의 600mA IC를 그대로 쓰기 전에 SD 쓰기·무선 송신·GNSS·IMU·부저가 겹치는 부하와 과도응답을 검토해야 한다. SD 카드 품번/최대 전류와 실측이 없어 현재 충분하다고 확정하지 않았다. 포고 5V 입력 500mA 제한은 배터리 운전 중 3.3V 출력 부하 예산과 구분한다.

**MHF4 작업 기준 · 2026-12-07:** U1은 MHF4형으로 변경했다. 외부 RF 패드15·37은 NC이며 안테나는 모듈 커넥터에 연결한다. RF 패드용 R69/R70·C57/C58/C59/C60·J10/J11은 미실장 대안으로 표시하고 현재 PCB/BOM에서 제외했다. 기존 GPIO·전원·GNSS·IMU·SD 배정은 유지한다.

**2026-12-07 라이브러리 통합:** 현재 선택/참조 이름은 `sailing_device_reference`다. 아래 `Sailing_*` 이름은 통합 전 출처·검사 그룹이며 부품·핀·패드 사양은 유지했다. [현재 라이브러리](../../libs/README.md).

**최신 변경 · 2026-12-07:** 현재12장/177컴포넌트다. **BNO086 전용 I²C0: SDA17/SCL18, INT14, 400kHz·0x4A / SD 전용 SPI2: MISO10/MOSI11/CS12/SCK13, 20MHz 초기값 / 내부 LoRa SPI3 / UI 전용 I²C1: SCL40/SDA41, INT2**을 반영했다. [전체 GPIO](module-pinmap.md), [변경·근거·검증](ui-can.md)을 따른다. 아래 가독성·KLC 검사의 이전 수치는 작업 이력이다.

[통합 KiCad 프로젝트](../../sailing_device_reference.kicad_pro)를 연다. **12장 계층 회로도**에 기존 GNSS와 BNO086 칩, RAK3112 모듈, 부저, 배터리 충전·보호·3.3V 전원 및 외부 접점과 OCVPB21 양방향 포고 입력을 연결했다. [회로 PDF](../preview/support-circuits.pdf), [부품별 BOM](../reports/support-bom-review.csv), [연결 검사](../reports/support-verification.json), [ERC 원문](../reports/support-erc.rpt)을 함께 보관한다. 기존 GNSS 단독 회로/PCB와 `Sailing_Device` 라이브러리는 이 작업에서 덮어쓰지 않았다.

사용자가 **“18650 한 개 (1S1P)”**로 확정한 셀 구성을 반영했다. 셀 제조사·용량은 미선정이다. BQ24074/BQ29700/TPS63070, 크리스털, NTC, ESD 부품은 **이번 주변회로 설계 제안**이다. 사용자 기선정 부품이나 구매 완료로 기록하지 않는다. 전원부는 일반적인 **4.2V 충전형 리튬이온 셀**을 전제로 하므로 실제 셀 데이터시트의 충전 전압·전류·온도 조건과 맞춰야 한다.

## 미사용 핀 표시

사용자가 NC도 번호·이름을 모두 표시하고 미연결 ×를 붙이는 방식을 지시했다. 통합 회로에서 숨겨졌던 **BNO086 9핀(1·7·8·12·13·21·22·23·24), RAK3112 RF 9핀(1·4·5·8·9·10·29·43·44), BQ29700 1핀(1)**을 심볼 외곽으로 꺼내 표시했다. 라이브러리의 RAK IPEX 옵션11핀과 독립 부품 검토 시트도 함께 반영했다. BNO 심볼은 공간을 넓히고 전원/접지 연결을 함께 이동했으며 RAK 리셋 배선은 새 NC와 겹치지 않도록 옮겼다.

핀 번호·이름·전기 타입과 모든 전기 연결을 보존했다. MOSFET 공통 연결 핀의 기존 스택은 미사용 핀이 아니므로 NC 표시 대상으로 바꾸지 않았다. PAM EP13은 연결이 미확인인 핀이므로 미사용 확정 ×를 붙여 ERC 오류를 숨기지 않았다.

[KLC S4.6](https://klc.kicad.org/symbol/s4/s4.6/)은 연결하지 않는 핀을 숨기도록 요구하므로 이번 변경은 **명시적 사용자 요청에 따른 프로젝트 예외**다. 해당4개 심볼의 정확한 NC 핀 집합만 검사 예외로 분류하며 핀을 일반 passive 타입으로 바꿔 경고를 회피하지 않는다. [Device 예외](../reports/klc/README.md), [Support 예외](../reports/support-klc/README.md).

독립 검사에서 NC19개의 표시/×/배선 비접촉, 라이브러리와 회로도 캐시 일치, 부품126개·전기 연결망124개·부품 값/풋프린트/DNP 동일성을 확인했다. 연결·치수502검사 통과, ERC는 기존 PAM EP13 1건/경고0건이다. [검증 결과](../reports/nc-visibility-verification.json), [변경 내역](../reports/nc-visibility-change.json), [편집 스크립트](../scripts/show_unused_pins.py), [독립 검증기](../scripts/verify_nc_visibility.py). 원본은 `reports/nc-visibility-before/`에 보관한다. 이전 가독성 정비 기록은 이 변경을 적용하기 전 이력이며 생성기 해시는 새 파일로 갱신하지 않는다.

## 회로도 가독성 정비

사용자 “Rlc 들을 부품에 연결할 수 있는 건 직접 연결하고 근처에 잘 배치해” 지침을 반영했다. 목차1장은 유지하고 하위8장을 정리했다. 부저의 플라잉 커패시터, BNO 크리스털/부하 커패시터, 전원부 인덕터/피드백 저항, 버튼 RC·분압·RF 정합 등 기능상 가까운 부품을 직접 배선했다. 직접 연결91개이며 전역 라벨은339개에서102개로 줄였다.

- 관련 IC와 R/L/C를 한 기능 블록으로 배치한다. 같은 시트의 짧은 연결은 선으로 그린다.
- 신호 흐름은 가능한 한 좌→우, 전원은 위쪽, 접지는 아래쪽으로 읽히게 한다. 제조사 심볼 핀 배치와 신호 방향에 따라 예외가 있다.
- 직각 배선과 명확한 접속점을 사용한다. 긴 연결·시트 간 연결에는 라벨을 사용하고, 시트 내부 신호에는 로컬 라벨을 사용한다.
- 바이패스 커패시터는 회로도에서 관련 전원별로 묶어 표시한다. 회로도상 간격은 PCB 배치 거리가 아니다. 실제 PCB에서는 제조사 지침에 따라 전원 핀 가까이 놓고 전원/접지 루프를 짧게 한다.

회로도 문서의 표현은 [IEC 61082-1](https://webstore.iec.ch/en/publication/4469), 전기 기호는 [IEC 60617](https://webstore.iec.ch/en/publication/2723)이 다루며, [KLC](https://klc.kicad.org/)는 KiCad 라이브러리 작성 규칙이다. 이번 작업은 공개된 표준의 적용 범위와 일반적인 가독성 관례를 참고했으며 IEC 조항 전체 준수나 CERN 인증을 선언하지 않는다. 배선·라벨 동작은 [KiCad 회로도 매뉴얼](https://docs.kicad.org/10.0/en/eeschema/eeschema.html)을 따른다.

**검증:** 전후 netlist를 독립 비교해 실제 부품126개, 전기 연결망124개, 값·풋프린트·DNP·부품 메타데이터의 동일성을 확인했다. 기존 연결·치수502검사도 통과했다. PCB·풋프린트·STEP 등 보호 대상56개 파일은 동일하다. ERC는 기존 U3 PAM EP13 미연결1건/경고0건이다. 새로 추가한 로컬 GND 심볼까지 Support KLC 심볼13개/풋프린트13개를 검사했고 설명 없는 진단은0건이다. [독립 보존 검사](../reports/schematic-layout-verification.json), [배치 변경 내역](../reports/schematic-layout.json), [최종 이미지 검토](../reports/support-preview-review.json), [KLC 예외](../reports/support-klc/README.md).

작업 스크립트는 [relayout_support_schematics.py](../scripts/relayout_support_schematics.py), 독립 비교기는 [verify_schematic_layout.py](../scripts/verify_schematic_layout.py)다. 전후 비교용 원본은 `reports/schematic-layout-before/`에 보관한다. 기존 생성기의 `support-generated-files.json`은 의도적으로 갱신하지 않아 새 배치를 자동으로 덮어쓰지 못하게 했다. 재배치 스크립트도 이후 수동 편집을 감지하면 중단한다. 단순 미리보기 갱신에는 `scripts/export_support_review.py`만 사용한다.

## 들어간 회로

| 시트 | 구성·적용 값 | 제조사 근거 |
|---|---|---|
| RAK3112 | 사용자 2026-12-07 결정에 따라 MHF4형 16MB Flash/8MB PSRAM을 작업 기준으로 연결. 안테나는 모듈 커넥터, 외부15·37번은 NC. 4.7µF+100nF×2, RESET 10kΩ/1µF, BOOT 풀업, USB 콘솔, J1 GNSS UART/부트/리셋 서비스 접점. USB는 OCVPB21 출력에 연결 | [RAK3112 datasheet/minimal schematic](https://docs.rakwireless.com/product-categories/wisduo/rak3112-module/datasheet/), RAK3312 개발보드 회로 |
| BNO086 | 전용 I²C0 400kHz, VDD/VDDIO 각각 100nF+10µF, CAP 100nF, ENV_SCL/SDA 2.2kΩ 풀업, BOOT/RESET 풀업, PS1/SA0/H_CSN GND 및 PS0=0Ω GND, 호스트SCL/SDA 2.2kΩ 풀업, 32.768kHz 크리스털/부하 C | [CEVA BNO08X v1.17](https://www.ceva-ip.com/wp-content/uploads/BNO080_085-Datasheet.pdf), [BNO086 EVB 1000-4675 Rev1](https://www.ceva-ip.com/wp-content/uploads/BNO080-Evaluation-Board.pdf) |
| microSD | SPI2 MISO10/MOSI11/CS12/SCK13, CMD·DAT0–3 각각10kΩ,100nF+10µF. J9은 논리 카드 접점이며 소켓 풋프린트 미선정 | [Espressif SD 풀업](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/sd_pullup_requirements.html). 전원 차단·역급전 방지·카드 감지는 후속 설계 |
| BNO 클록 | ABS07-32.768KHZ-T, CL12.5pF, 20ppm; 양쪽 22pF C0G는 데이터시트 초기값 | [Abracon ABS07 rev2022-08-10 pp1,4](https://abracon.com/Resonators/ABS07.pdf). PCB 기생 용량·발진 기동·온도·구동 전력 측정 후 부하 값 조정 |
| GNSS | 기존 SE868SY-D 표준 1.8V + ANT-GNCP-TH258L15 회로, TPS7A2018, UART/PPS 전압변환, 리셋·RF·디커플링 유지 | [기존 제조사 대조 기록](manufacturer-audit-2026-12-06.md). Telit 최신 HW guide r17 및 최신 EVK 회로도 대조는 아직 미완료 |
| 부저 | PAM8904EGPR + PT-2040PQ. 입력 2.2µF/16V, 플라잉 C 1µF/25V×2, VOUT 2.2µF/25V. DIN/EN1/EN2 기본 저상태 풀다운. 차동 출력 | [PAM8904E DS41667 Rev4-2](https://www.diodes.com/_files/datasheets/PAM8904E.pdf), [EVB guide March2025](https://www.diodes.com/assets/Evaluation-Boards/PAM8904E_EVB-User-Guide.pdf), [Mallory revF](https://mspindy.com/spec-sheets/PT-2040PQ.pdf) |
| 1S 충전 | BQ24074RGTR PowerPath, IN/BAT/OUT 각각 10µF. ISET 1.78kΩ(명목500mA), ILIM3.24kΩ, CE=0, EN2=0. 셀 부착 103AT-2 NTC. TMR/ITERM 개방으로 내부 기본값 사용 | [BQ24074 SLUS810N pp7–9,33–35](https://www.ti.com/lit/ds/symlink/bq24074.pdf), [EVM SLVU274E p8](https://www.ti.com/lit/ug/slvu274e/slvu274e.pdf), [Semitec AT](https://www.semitec-global.com/uploads/2022/01/P12-13-AT-Thermistor.pdf) |
| 1S 보호 | BQ29700DSER + CSD16301Q2×2, 드레인 공통 연결. 330Ω/100nF BAT 필터, V− 2.2kΩ, 게이트-소스 5.1MΩ×2 | [BQ2970 SLUSBU9I](https://www.ti.com/lit/ds/symlink/bq2970.pdf), [BQ29700 EVM SLUUAZ3 p2](https://www.ti.com/lit/ug/sluuaz3/sluuaz3.pdf), [CSD16301Q2 SLPS235E](https://www.ti.com/lit/ds/symlink/csd16301q2.pdf) |
| 3.3V | TPS63070RNMR, XFL4020-152MEC 1.5µH, 입력10µF×3, 출력10µF+22µF×3, VAUX100nF, FB470kΩ/150kΩ(명목3.3067V), EN10kΩ, VSEL=0, FB2개방, PS/SYNC=0 | [TPS63070 SLVSC58B pp16–19](https://www.ti.com/lit/ds/symlink/tps63070.pdf), [EVM SLVUAO5A pp6–7](https://www.ti.com/lit/ug/slvuao5a/slvuao5a.pdf), [Coilcraft745 rev2026-03-10 사본](https://www.mouser.com/datasheet/3/995/1/xfl4020.pdf) |
| 외부 인터페이스 | 4접점 VBUS/GND/D−/D+, USBLC6-2SC6 ESD, 버튼 10kΩ 풀업/1kΩ 직렬/100nF, 버튼 ESD, 배터리330kΩ/100kΩ 0.1% 분압·MCP6002·측정차단·1kΩ/100nF. LoRa/Wi-Fi RF0Ω 및 DNP정합 자리 | [ST USBLC6-2 DS4260 Rev7](https://www.st.com/resource/en/datasheet/usblc6-2.pdf). RC·분압·시험 접점은 명시적인 프로젝트 설계값 |

전원 경로는 `18650 → 보호 MOSFET → BQ24074 BAT/OUT → TPS63070 → +3V3`다. 충전 헤드 5V는 BQ24074 IN으로 들어간다. **CELL_MINUS와 GND(PACK−)를 직접 연결하면 보호회로를 우회하므로 분리**했다. NTC의 귀환도 PACK− 기준이다. 18650의 최대 충전 전압을 RAK3112에 직접 인가하지 않는다.

**충전 입력 기본값은 USB100mA(R29 장착/R30 DNP)**다. 승인된 500mA 공급원/충전 헤드에는 R29을 제거하고 R30을 장착한다. 두 0Ω을 동시에 장착하면 SYS_RAW와 GND가 단락된다. ISET500mA는 상한 설정으로, 입력100mA·시스템 부하·열 제한에서는 실제 충전 전류가 더 낮다. 현재 회로는 USB 공급 능력 자동 판별/협상을 구현하지 않는다. USB-C CC 처리는 외장 헤드 설계에 속한다.

패널 버튼은 **IP68 필수**이며 최종 스위치 품번은 아직 없다. J3은 전기 연결용 솔더 패드다. 버튼 입력 회로는 MCU가 읽는 순간 버튼이며 배터리 전원을 직접 끊는 래치 회로가 아니다. 포고 접점의 물 감지 전환 회로도 이번에 완성한 것으로 표시하지 않는다. 배터리 측정 분압은 4.2V에서 약21µA를 상시 소모하며 ADC 보정·감쇠 설정이 필요하다.

## OCVPB21 양방향 포고 회로 구현 · 2026-12-06

사용자는 OCVPB21 추천 후 “이것도 kcl 기준 라이브러리 만들고 주변회로도 구성”을 요청했다. **OCVPB21-13F6를 이번 회로 구현 부품으로 채택**하고 [9번 시트](../../sheets/support_pogo_usb.kicad_sch)에 추가했다. KLC가 실무 기준이며 CERN 인증을 의미하지 않는다.

| 부품 | 구현 | 근거·남은 조건 |
|---|---|---|
| U9 | ST OCVPB21-13F6. 전원 브리지·극성 검출·USB MUX·ESD/OVP/OCP 통합 | DS13107 Rev3 pp2–4. `OUT_5V`→BQ24074 IN, USB_DP/DM→RAK3112 pin3/2 |
| J2 | 정상 방향 논리 핀1=5V·2=D−·3=D+·4=GND. 역방향은4핀 전체 반전 | 실제 포고 형상/품번이 아닌 와이어 접점. 과거1=VBUS·2=GND·3=D−·4=D+ 순서는 폐기 |
| R37 | 56Ω 1%, RLIM–GND | 제조사500mA급 설정 예. 실제 OCP524/586/637mA(min/typ/max), 정확한500mA 차단기가 아님 |
| C34 | 명목22µF/16V, OUT_5V–GND, U9 바로 옆 | 제조사 최소 유효10µF low-ESR. 명목22µF는 설계 여유값이며 최종 MPN의5.55V DC-bias/공차/온도 후10µF 이상 확인 필요. C23는 충전 IC 옆에 유지 |
| R38 / TP3 | FLAG100kΩ 풀업·시험점 | 저항은 제조사 값. 풀업 전원은 프로젝트에서 보호된VBUS_5V로 선택해 분리 시 배터리측 바이어스를 피함. 최대5.55V 상태 신호로 MCU GPIO에 직접 연결하지 않음. 전원 차단 중에는 별도 진단 불가 |
| C2 RECTIF | 외부 연결 없이 NC 표기 | 내부 브리지 출력이며 GND가 아니다. 제조사 p2 응용도에는 외부 사용 없음. OUT_5V에 묶으면 보호 경로를 우회하므로 금지 |

**원문:** [ST DS13107 Rev3](https://www.st.com/resource/en/datasheet/ocvpb21-13f6.pdf), [프로젝트 PDF 사본](../sources/reversible-pogo-2026-12-06/OCVPB21-13F6_DS13107_Rev3.pdf). p2의 방향 표는 IN_A=VCC일 때 USB_INC=D+, USB_IND=D−다. 따라서 J2 pin2(D−)→A2(USB_IND), pin3(D+)→B3(USB_INC)로 연결했다. 반대로 꽂으면 전원과 데이터가 함께 반전되어 내부에서 정정된다. 이 두 경우를 내보낸 netlist와 제조사 표로 대조했다. 실물 통신 시험 또는 회로 시뮬레이션 결과는 아니다.

기존 RAK 시트의 J2를 옮기고 U102 USBLC6를 제거했다. OCVPB21의 케이블측 ESD를 사용하며 브리지 앞의 두 전원 접점은 시스템 GND에서 분리한다. USB-C CC 처리는 헤드에 두며 실드나 다른 전선을 통해 호스트 GND를 브리지 전단에서 시스템 GND로 우회 연결하지 않는다. USB90Ω 차동 배선과 ESD 귀환·RLIM/COUT 배치는 DS13107 p14를 따른다.

**라이브러리:** [Sailing_Support 심볼](../../libs/sailing_device_reference.kicad_sym)의 `OCVPB21-13F6`, [전용 풋프린트](../../libs/sailing_device_reference.pretty/ST_WLCSP-13_2.1x1.322mm_P0.4mm_OCVPB21.kicad_mod), [로컬 STEP](../../libs/3dmodels/sailing_device_reference.3dshapes/ST_WLCSP-13_2.1x1.322mm_P0.4mm_OCVPB21.step), [모델 생성 원본](../../libs/3dmodels/source/build_support_models.py). 13개 범프는 p3 밑면도에서 X 반전한 PCB 윗면 좌표다. A1 좌상단, C1/D2 없음. p13의 원형 구리0.200mm·마스크0.275mm·스텐실0.250mm·권장 스텐실 두께80µm를 반영했다. 일반 AN2348 Rev6보다 부품 전용 랜드를 우선한다. STEP는 명목 몸체2.1×1.322mm와 최대높이0.660mm의 외형이며 범프·마크 형상을 추정하지 않았다.

**OCVPB21 추가 당시 검증:** 통합126컴포넌트, 독립 연결·치수502검사 통과, 당시 KLC 심볼12개/풋프린트13개에서 설명 없는 진단0건, 검토용 PCB DRC0건. 기존PAM EP13 미확인 ERC1건은 유지했다. 당시 기존 GNSS 회로/PCB·Sailing_Device와 추가 작업에 무관한5개 통합 시트는 해시가 동일했다. 이후 회로도 배치 변경과 GND 추가는 위 최신 가독성 정비 기록을 따른다.

**구현 범위:** 양방향 전원/USB 회로도와 라이브러리다. 실제 포고 부품의 기구 호환·부분 접촉·해수 접점·물 감지 회로·제품PCB 배치/배선·실물 정역방향 다운로드/충전 시험은 남아 있다. FLAG를 물 감지 신호로 사용하지 않는다. 입력500mA급 요구와 배터리 단독 충전500mA는 다르며, 기존 BQ24074의 USB100mA 기본 strap/500mA 옵션은 유지했다. 전원 공급원의 허용 전류 판별 및 USB 협상은 이 회로에 추가하지 않았다.

## RAK 참고 회로와 4핀 양방향 포고 검토 · 2026-12-06

사용자가 기본 회로에 RAK 개발 모듈을 참고해도 된다고 허용한 기준을 유지한다. [RAK3112 최소 회로](https://docs.rakwireless.com/product-categories/wisduo/rak3112-module/datasheet/#schematic-diagram-minimal), [RAK3312 공식 회로](https://docs.rakwireless.com/product-categories/wisblock/rak3312/datasheet/#schematic-diagram)가 참고 자료다. 과거 개별 MOSFET·USB MUX 개념안과 통합 IC 검색 이력은 [조사 문서](../../../specs/pogo-usb-connector-search-2026-12-06.md)에 보존하며 현재 회로는 위 OCVPB21 구현을 따른다.

## GPIO 작업안 · 2026-12-07

| 신호 | ESP32-S3 GPIO | RAK 패드 | 연결 |
|---|---:|---:|---|
| 버튼 wake INT | 2 | 27 | TCA9535 INT, 외부10k 풀업 |
| CAN TX / RX | 38 / 42 | 11 / 19 | ISO1042 TXD / RXD |
| UI I²C1 SCL / SDA | 40 / 41 | 13 / 18 | TCA9535,4.7k 풀업 |
| GNSS MCU TX / RX / PPS | 43 / 44 / 21 | 7 / 6 / 41 | 1.8V↔3.3V UART/PPS |
| BNO I²C0 SDA / SCL | 17 / 18 | 40 / 39 | 400kHz,0x4A,2.2k 풀업 |
| BNO INT | 14 | 34 | MCU 직결, active LOW |
| SD SPI2 MISO / MOSI / CS / SCK | 10 / 11 / 12 / 13 | 30 / 31 / 32 / 33 | J9 논리 카드 접점,20MHz 초기값 |
| 부저 PWM | 39 | 12 | PAM8904E DIN |
| 배터리 ADC | 1 | 26 | MCP6002 A, 330k/100k 분압; B예비/ GPIO9 NC |
| USB D− / D+ | 19 / 20 | 2 / 3 | OCVPB21 이후USB,Serial/JTAG 콘솔 |
| 일반 여유 | 9 | 28 | 미연결 × 표시 |
| 조건부 미사용 | 45 / 46 | 23 / 25 | 부트 스트랩 조건 확인 필요 |

BNO reset은 TCA9535 P11, GNSS reset은 P10, 부저 EN1/EN2는 P06/P07이다. P12–P17은 느린 제어용 여유 포트6개다. BNO는 PS1/PS0=0/0, SA0=0으로0x4A를 선택한다. BOOTN 시험 접점은 유지한다. [핀45개·RAK44패드 전체표](module-pinmap.md). 새 PCB용 펌웨어 적용과 실물 검증은 별도다.

## 매뉴얼 차이를 처리한 방식

- CEVA EVB의 크리스털 부하10pF를 무조건 복사하지 않았다. 선정한 CL12.5pF 크리스털에 데이터시트 예시22pF를 초기값으로 사용하고 실측 조정 조건을 남겼다.
- TPS63070 EVM C8 표기는0.1pF이나 데이터시트는100nF이고 EVM BOM의 설명/품번도0.1µF다. **100nF**로 구성했다. L1의 EVM 표기1.5uF 역시 실제1.5µH로 정정했다.
- PAM EVB BOM의 C/제조사/전압/품번이 일치하지 않는 행은 그대로 복사하지 않았다. 회로도 용량과 필요한 전압 정격을 기록하고 수동소자 상세 MPN은 미선정으로 남겼다. **EP13은 자료에 전기 연결이 없으므로 개방한 채 오류를 보존**했다.
- BQ29700 EVM FET 그림의8핀 번호를 최신 CSD16301Q2의6개 외부 단자에 적용하지 않았다. 공식 KiCad DQK의 추가번호7=source exposed pad,8=drain exposed pad는 외부7·8번 단자가 아닌 CAD상 번호이며 최신 TI 기구도와 대조했다.
- Coilcraft 최신 문서의 포장 suffix B→C 변경을 반영해 작업 MPN을XFL4020-152MEC로 기록했다. 랜드0.98×3.4mm/중심간2.37mm를 제조사 그림으로 확인했다.
- GNSS 통합 사본은 참조번호에800을 더해 새 부품과의 중복을 없앴다. [번호 대응](../reports/support-gnss-reference-map.json). 기존 GNSS 전기적 연결 묶음은 독립 검사로 대조했다.

## 라이브러리·검증·남은 범위

`Sailing_Support`의 심볼12개·풋프린트13개와 STEP10개를 프로젝트 내부에 추가했다. STEP7개는 문서의 몸체 치수만 표현한 단순 외형이며 [생성 원본](../../libs/3dmodels/source/build_support_models.py)이 있다. 나머지3개는 KiCad 원본 STEP다. 제조사 CAD나 정밀 조립 간섭 모델로 표현하지 않는다. [가져온 파일의 출처/해시](../../libs/support-import-provenance.json), [제조사 PDF·EVM 원문 목록/해시](../sources/support-circuits-2026-12-06/download-manifest.json), [랜드 수치](../scripts/support-footprint-data.json)를 보관했다.

TI RGT/DSE/RNM, Abracon ABS07, ST SOT23-6L은 제조사 랜드를 직접 구현했다. **SMD(마스크 정의) 패드는 노출 면적과 밑의 구리 크기를 구분**했다. DSE 왼쪽3개와 RNM 전력 패드는 제조사 요구에 따라 구리를 마스크 아래로0.05mm 확장한다. RNM 전력 핀쌍7/8·12/13은 제조사 공통 랜드에 각각 연결한다. 스텐실 분할·마스크와 KLC 일반 규칙이 다른 부분은 [KLC 검사 기록](../reports/support-klc/README.md)에 기록한다. 이는 CERN 인증 또는 제조 승인 표시가 아니다.

KiCad 내보낸 netlist를 기준으로 핵심 핀·전원·보호 FET 방향·GNSS 연결 보존·심볼/패드 번호·제조사 주요 랜드 치수·상대경로를 검사했다. 통합 ERC는 **PAM EP13 미연결 오류1건, 경고0건**이다. 부품 검토용 [PCB](../tests/support_footprint_review.kicad_pcb)는 풋프린트 로딩/형상 검사용이며 제품 배치도가 아니다.

**최초 주변회로 산출물에는 제품 PCB 배치·배선이 포함되지 않았다. 2026-12-07 배치 초안을 추가했으며 배선은 여전히 미완료다.** 기존 GNSS PCB는 미배선 상태를 유지한다. 조립 발행 전에는 PAM EP 연결, Telit r17/EVK, 최종 RAK/Seeed 및 RF 안테나, IP68 버튼·포고·셀/단자, 수동소자 실제 MPN과 DC-bias, 전원 과도응답·방열·충전/보호 동작·RF/크리스털 실측을 닫아야 한다. 보호 IC 임계전압은 보호 장치의 설정이며 셀의 정상 운용 범위를 정해주는 값은 아니다.

검토 파일 갱신: `export_support_review.py` → `verify_gnss_compatible.py` → `verify_bno_i2c_sd.py` → `verify_ui_can.py` → `verify_support_circuits.py` → `export_module_pinmap.py` (모두 `kicad/support/scripts/` 안). 새 생성기는 해시가 달라진 편집 파일을 덮어쓰지 않는다. 현재 회로를 직접 수정한 뒤에는 생성기를 무조건 재실행하지 않는다.
