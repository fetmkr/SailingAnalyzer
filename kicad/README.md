# C42 · 경기정과 코치보트 공용 직사각형 PCB

[메인 프로젝트](sailing_device_main.kicad_pro) · [회로도 13장](support/preview/main-circuits.pdf) · [모델별 실장표와 검증](support/docs/C42/README.md) · [핀맵](support/docs/module-pinmap.md) · [NMEA 2000 통합](support/preview/main-circuits.pdf#page=9)

[LoRa 급전부](support/docs/C41/lora.png) · [4층 배선](support/docs/C42/layers.png) · [앞면](support/docs/C42/top.png) · [뒷면](support/docs/C42/bottom.png) · [상태등 위치](support/docs/C40/led-placement.png) · [상태등 제어 예제](support/docs/C41/c41_leds.h) · [메인 검토용 거버와 드릴](support/docs/C42/CAM-main-review-only.zip)

**100 × 78 mm · 4층 · 2026-12-18**  두 모델 모두 한 장이다. [M2.5 고정홀 4개](support/docs/C42/mounting.csv)는 Ø2.9 mm 비도금이며 양면 Ø7 mm 체결 공간을 둔다. J17·J18 케이블을 없앴다. [J8](support/docs/C42/isolation.png)은 전선 직납과 3.50 mm 터미널 블록을 검토할 수 있는 공용 도금홀이다. 외부 접속 방식은 미정이다. 기존 독립 NMEA 프로젝트는 이력으로만 보존한다. [BMP581의 회색 표시](support/docs/C42/U30-mask.png)와 [실물 확인 항목](support/docs/production-checklist.md)을 확인한다.

D1 REC와 D2 GPS는 왼쪽, D3 LoRa와 D4 BLE는 오른쪽이다. GPIO42는 D1, U15 P00~02는 D2~4를 구동한다. 각 등은 470 Ω을 통해 HIGH에서 켜진다. P17은 J12.5에 연결된다. 딥슬립 전 네 등을 LOW로 끈다.

J12는 1번부터 +3V3, GND, P03, P15, P17, P12, P13, P14다. GPIO45가 부저 PWM을 맡고, 전압 배율은 [뒷면 저항 두 개](support/docs/C41/README.md)로 정한다. 예시 실장값은 1배(R127·R130)다. P06·P07은 예비 입력이다.

두 모델 모두 GPIO42로 REC를 구동하고 GPIO0은 부트 전용으로 쓴다. 경기정은 GPIO1에 배터리 측정 회로를 연결하고 코치보트는 R72를 통해 CAN RX를 연결한다. CAN TX는 GPIO38이다. Q6와 D13은 함께 실장하지 않는다. C42부터 NMEA 회로를 메인에 통합했다.

## 이전 리비전 이력

[양산 전 체크리스트](support/docs/production-checklist.md) · [C38 회로와 두 보드 변경 검증](support/docs/C38/routing-17/README.md) · [C38 당시 거버와 드릴](support/docs/C38/routing-17/CAM-review-only.zip)

[이전 메인 SD 클록 귀환 경로](support/docs/C38/routing-16/README.md) · [C21 전후 비교](support/docs/C38/routing-16/C21.png) · [C21 검토 당시 거버와 드릴](support/docs/C38/routing-16/main-SD-return-review.zip)

[이전 SD 클록 50 Ω 설계](support/docs/C38/routing-15/README.md) · [SD 배선 전후 비교](support/docs/C38/routing-15/SD.png)

[이전 USB 배선 검증](support/docs/C38/routing-14/README.md) · [USB 거버 비교](support/docs/C38/routing-14/USB.png)

[이전 J2 장공 변경](support/docs/C38/routing-13/README.md) · [J2 확대](support/docs/C38/routing-13/J2.png) · [메인 검토용 거버·드릴](support/docs/C38/routing-13/main-J2-070-review.zip)

[이전 메인과 당시 NMEA 검토](support/docs/C38/routing-12/README.md) · [리턴패스](support/docs/C38/routing-12/return.png) · 일반 관통 비아만 사용했다. USB 평행 구간의 차동 임피던스 추정값은 90.3 Ω이며 실측은 남아 있다.

[이전 제조 규칙과 비아 수정](support/docs/C38/routing-11/README.md) · [거버 전후 비교](support/docs/C38/routing-11/changes.png) · 최소 0.10 mm 마스크 댐 조건은 유지한다.

[직전 메인 RF 배선과 검증](support/docs/C38/routing-10/README.md) · [RF 확대](support/docs/C38/routing-10/rf-gcpw.png) · [메인 4층](support/docs/C38/routing-10/main-all.png)

[이전 메인 배선과 당시 NMEA 배선](support/docs/C38/routing-09/README.md) · [전후 그림](support/docs/C38/routing-09/routing.png) · [134개 넷 증감](support/docs/C38/routing-09/main-delta.csv)

메인과 NMEA 모두 4층이다. KiCad 10.0.8에서 두 보드의 DRC 오류·경고, 미연결, 회로도 불일치와 ERC 오류는 모두 0건이다. 모든 검사를 켠 뒤 ERC 경고는 메인 10건, NMEA 1건이다. 경기정과 코치보트 모두 SCK 비아 옆 C21을 실장한다. 메인에 관통 비아 328개, NMEA에 34개가 있다. 한샘디지텍 4층 1.6T 기본 적층으로 RF 급전선을 계산했다. 실제 적층과 50 Ω 임피던스 확인, 기구 및 실물 RF·EMC 시험 전이므로 제작은 보류한다.

## C37 이력 · 메인 표시등과 배선 검토

[이전 검토와 배선도](support/docs/C37/README.md). 이 버전의 GPIO0 상태등과 GPIO42 CAN 수신 배정은 C38에서 변경했다.

## C36 이력 · 메인과 NMEA 2000 독립 PCB

[공통 메인](sailing_device_main.kicad_pro) · [코치보트 NMEA 2000](sailing_device_nmea.kicad_pro) · [6핀 케이블, 회로도, 배치와 검증](support/docs/C36/README.md)

[메인 선폭](support/docs/C36/main-net-widths.csv) · [NMEA 선폭](support/docs/C36/nmea-net-widths.csv) · [메인 앞면](support/docs/C36/main-top.png) · [메인 뒷면](support/docs/C36/main-bottom.png)

2026-12-15 배선 전 배치에서는 GNSS를 상단 중앙, BNO086을 우상단으로 이동했다. 중앙 정합의 초기값과 USB 차동쌍 이름을 갱신했다. 두 프로젝트에 0.15 / 0.30 / 0.80 mm 규칙을 적용했다. RF와 USB는 적층 확정 후 선폭을 정한다. 최신 배치의 DRC는 보류했다.

[NMEA 회로도](sailing_device_nmea.kicad_sch) · [NMEA PCB](sailing_device_nmea.kicad_pcb)

경기정은 메인 한 장, 코치보트는 메인과 NMEA 두 장이다. 기존 W1과 마우스바이트를 없애고 J17과 J18을 JST GH 6핀으로 1대1 연결한다. Q6와 D13을 같이 장착하지 않는다. 두 보드 모두 배선 전이며 제작은 보류한다.

경기정 [메인 5쪽](support/preview/main-circuits.pdf#page=5) J6에는 D9 앞에 양방향 TVS D19(Littelfuse SMAJ6.0CA)를 추가했다. 안정화된 5 V만 연결한다.

경기정 [메인 7쪽](support/preview/main-circuits.pdf#page=7)은 VBAT을 R15·R16으로 상시 분압한다. C19는 10 nF이며 U5A(MCP6042T-I/SN)로 버퍼링한다. 전원 차단 시 입력과 재기동 동작은 실측 전이다.

충전 입력 감지는 [7쪽 Q8·R82](support/preview/main-circuits.pdf#page=7)로 변경했다. 경기정은 U15 P05(CHG_IN_N)가 100 ms 동안 LOW일 때만 P04(CHRG_N)를 읽는다. 코치보트는 두 입력을 무시한다.

[M2.5 고정홀 도면](support/docs/C36/mounting.pdf) · [중심 좌표 CSV](support/docs/C36/mounting.csv) · Ø2.9 mm 비도금, 메인 3곳과 NMEA 2곳.

메인 8쪽 [U30 BMP581](support/docs/C36/README.md) · 온도와 기압, UI I²C GPIO39/40, 주소 0x46.

[C36 간소화 근거](support/docs/circuit-evidence.md) · R4·R96 제거 후 U2.6과 U12.10은 GND에 직결한다. J12 전원을 쓸 때만 R76·C61·C62를 함께 실장한다.

## C35 이하 이력

**C35 공유 회로도 원칙**　선택 부품은 기본 회로도와 공유 PDF에 모두 표시하고 적용 조건을 주석으로 설명한다. 실장 여부는 사용자가 결정한다. 기존 네 가지 실장 구성은 비교용으로 보존한다. 기본 전체 목록을 그대로 실장하지 않는다. Q6와 D13은 동시 실장 금지다.

**2026-12-14 · C35 회로 및 PCB 배치 초안**　[실장표와 검증](support/docs/C35/README.md) · [핀맵](support/docs/module-pinmap.md)

C35 · A4 12장. 6장 U27 출력과 +3V3 사이에 7장 R117 20mΩ을 넣고 U29 INA190A2QDDFRQ1로 측정한다. GPIO10 ADC1_CH9, U15 P16 측정 활성화, SD SPI2 MISO13·MOSI11·CS12·SCK46이다. 기존 SD 설정으로 실행하지 않는다. GPIO9 DONE, GPIO39/40 UI, GPIO45 부저, GPIO2·21 기상은 유지한다. 펌웨어 적용 전 R114를 열어 둔다. J1 외부 UART 사용 전 R108·109를 분리한다. Q6와 D13은 동시에 실장하지 않는다.

**제작 보류.** ERC 0건, 회로도와 PCB 불일치 0건, 트랙·비아 0개, 미배선 499건, DRC 경고 3건. C34까지의 기록은 이력이다.

[앞면 배치](support/docs/C35/top.png) · [뒷면 배치](support/docs/C35/bottom.png) · 기존 배선은 커밋 `022f621`에서 확인할 수 있다.



---

## 이전 설계 기록

**2026-12-10 C27 최신:** J2=HRO TYPE-C-31-M-12 / C165948 사용자 교체 확정. 전용 프로젝트 심볼·제조사2020-12-08 랜드·단순 외형STEP·회로 캐시·PCB·PDF·회로BOM 및 기존 웹 구매목록 반영. JLC 즉시 실장188338개 확인,40대 재고 실장으로 프리오더/직접구매 대상에서 제외. USB 전기 연결·위치·1mm 돌출 유지, 새DRC오류0(기존미배선258/ERC1). 구GCT품번은 과거이력이며 현재 구매하지 않는다. [상세](support/docs/usb-hro-c27.md).

**2026-12-10 C26 최신:** 수동 RF 튜닝/선택18개를0603으로 통일(LoRa C57/R69/C58 포함). GQM High-Q C0G·Coilcraft0603DC와 제조사 랜드 적용. 회로 연결/명목값/기본 OPEN 선택 유지. 실제 CAD·PDF·구매HTML/JSON·기존5 XLSX·2 CSV 동기화. 새 RF9품번 JLC 재조회, L2/C74는 프리오더 또는 직접 실장 미선택. DRC오류0·경고32·기존미배선258·기존ERC1. 최종 RF 정합은 실측 전이다. 아래 C25 및 이전0402 기록은 이력이다. [상세](support/docs/rf0603-c26.md).

# 경기정 단말기 KiCad

**2026-12-10 C25 최신:** LoRa는 J16 선 납땜 패드 기본, J10 U.FL은 실장된 대안. 두 안테나 동시 연결 금지. C57/R69/C58 π 정합 자리 유지(값 미검증·0402). 프리오더 품목의 JLC 실장/직접 납땜은 사용자 선택 전이며 조달 HTML에서 선택 가능. 224회로/218PCB·11장A4, DRC오류0·기존ERC1·배선초안. [상세](support/docs/lora-wire-c25.md).

**2026-12-10 C24 최신:** U.FL J14/J15 및 U22/U23/L5/C76–C79는40대 전부 실장. 경기정 기본은 칩 GNSS R43·WiFi R70 실장, 외부 R81/R93 OPEN. R94 OPEN+R95 100k로 바이어스 기본OFF. 외부 사용 시 선택 링크 변경. 값 미정 RF shunt 패드는 임의 실장하지 않음. 회로223/PCB217·A4 11장, DRC오류0·미배선258·기존ERC EP13 1건. [구현·구매·검증](support/docs/rf-population-c24.md).

**2026-12-10 C23 최신:** U1=RAK3112-9-SM-NI 확정. 패드15→R70→Wi-Fi/BLE 칩 안테나, 패드37→R69→J10 LoRa U.FL. R93/J15는 외부 Wi-Fi 선택 DNP. MHF4 케이블 제거. 실제 회로·PCB·라이브러리·PDF·PL·핀맵·주문표 반영. 221개 회로부품/215개 PCB풋프린트, 11장 A4. 아래 MHF형/NC/재고 근거는 과거 이력이다. [C23 연결·검증·남은 배선](support/docs/rak-ni-c23.md).


**2026-12-10 C22 현재:** J2=GCT USB4105-GF-A USB-C(실물), CC1/2 각5.1k. U5A 배터리 ADC 유지, U5B CHG_IN_OK→U15 P05(pin9), TP4054 CHRG_N→P04(pin8); P04 입력전용/R60 VEXT_CHG 풀업. VBAT_PROT→VBAT. GNSS LNA_EN→1.8V 버퍼→전류제한3.3V→RF초크→J14 바이어스티는 기본미실장. 100×62mm/4층,209풋프린트,223회로부품/11장A4. J2/J5/J1/U21 이동과치수추가,배선초안. 경기정35/코치5대. 자세한검증·구매·한계는 [C22 기록](support/docs/usb-bias-sense-c22.md). 아래날짜별기록은이전이력이다.


**2026-12-10 C21a 필드 위치 수정:** U16 부품 번호·모델명을 심볼 바로 위로 옮기고 ISO1050 라이브러리 기본 위치와 회로 내 캐시를 함께 수정했다. 1.27mm 글꼴·그리드 유지. 미러된 심볼은 라이브러리 좌표뿐 아니라 실제 인스턴스의 Reference/Value 위치도 최종 PDF 확대 화면으로 검토한다. 170개 연결망과 PCB는 유지, 11장 A4 PDF 재출력. 검증: `support/reports/can-fields-c21a/verification.json`.


**2026-12-10 C21 CAN 교체:** 사용자 승인으로 U16=**ISO1050DUBR(C16428)** 확정. 핀2 RXD/핀3 TXD, 제조사 DUB8 normal land를 적용했다. 호환 전원·보호를 위해 U17=TPS7B6950QDCYRQ1(C108469), D7=Semtech SM712.TCT(C12067)로 설계 선정했다. TMR 6-2411WI 6W/경기정·코치보트 선택실장/MCU GPIO는 유지한다. 세 부품 JLC 즉시실장 재고를 확인해 DigiKey 별도 구매 대상에서 제외했다. 회로·PCB·프로젝트 라이브러리·BOM·엑셀3종·11장 A4 PDF·로컬 연결도를 갱신했다. 보드는 배선 초안이며 교체 주변 재배선, 열·서지 시험은 남아 있다. 과거 부품 라이브러리는 보존한다. [선정 근거·정격·검증](support/docs/can-iso1050-c21.md).

**2026-12-10 C20 Q6 확정:** 사용자 교체 승인으로 Q6는 Alpha & Omega Semiconductor **AO3401A**, LCSC/JLC **C15127**이다. 기존 NCE40P05Y 라이브러리는 보존한다. 전용 심볼·AOS PO-00001 N 제조사 권장 랜드(0.8×0.8mm)·단순 STEP를 추가했고 회로/PCB/엑셀2종/검토 BOM/PDF에 반영했다. G1/S2/D3 및 모든 네트, 기존 배선·비아·부품 위치 유지. 배터리형만 실장, NMEA형 제외 유지. JLC Basic 등록 확인, 현재 재고 수량은 공개 페이지에서 미확인. [변경 근거와 검증](support/docs/q6-c20.md).

**2026-12-10 C19 전체 도면 재정리:** U1 라벨이 핀 이름을 덮던 오류를 수정하고, IMU·UI·전원부를 재배치했다. 75개 라이브러리의 핀/필드 50mil, 회로 연결 50mil 그리드, 주석60mil·제목80mil. 11장A4. 출력 획 기준 글자 충돌/배선 관통0건 및 확대 검토, 기존209부품·632핀·170연결망과 이름 완전 동일. PCB/부품 선정은 유지하며 ERC 기존EP13 1건. 전체 KLC 통과 선언은 아니다. [범위·한계·검증](support/docs/schematic-c19.md), [현재 PDF](support/preview/main-circuits.pdf). 아래 C17/C18의 시각 확인 완료 표현을 무결함 보증으로 사용하지 않는다.

**2026-12-10 C18 글자·필드 가독성 정리:** 프로젝트 라이브러리 75개 중 부품 심볼73개의 기본 Reference/Value 위치를 몸체 가까이 정리하고, 전체11장의 배치된 심볼211개에도 적용했다. 필드1.27mm·일반 주석1.524mm·페이지 제목2.032mm, KiCad 기본 획 글꼴. 전원 심볼2개는 기존1.27mm 유지. **209개 부품·632핀·170개 연결망/이름 및 부품 위치·배선은 C17과 동일**하다. A4 PDF11장 재출력. [적용 기준·검증](support/docs/schematic-c18.md), [현재 PDF](support/preview/main-circuits.pdf).

**2026-12-10 C17 회로도 전체 정리:** 11장 전체의 부품·라벨 정렬과 불필요한 배선 꺾임을 정리하고 A4 PDF를 다시 출력했다. **209개 부품·632핀·170개 연결망과 신호 이름이 원본과 동일**하며 부품 선정/값/풋프린트/DNP 및 PCB는 그대로다. ERC는 기존 PAM EP13 1건만 유지. 엑셀·FigJam·펌웨어는 변경하지 않았다. [정리·검증 기록](support/docs/schematic-c17.md), [현재 PDF](support/preview/main-circuits.pdf).

**2026-12-10 C16 안테나 확정·배치:** GNSS **Taoglas GGBLA.125.A**, Wi-Fi/BLE **Johanson 2450AT18B0100001E**를 사용자 승인으로 프로젝트 라이브러리/회로/PCB/두 엑셀에 반영했다. 100×62mm·4층, 왼쪽 위 BLE/상단 중앙BNO(50,10) 유지/오른쪽 위GNSS. Taoglas RevN §11 모서리용 정합을 사용하며 BNO 아래GND 유지. RAK는현MHF4형, J15 U.FL 케이블입력 추가·패드15/37 NC 유지. 기존패치 라이브러리 보존. **회로209개/PCB195개/11장A4**, 새RF는무배선, 국부재배치로 기존배선 일부해제(트랙1183/비아165/미연결185), DRC오류0·경고3, ERC기존EP13 1건. 최종정합/조립/제조완료아님. 리뷰2–7은 의견만, U20/C54 옛설명만정정. FigJam·펌웨어·GitHub push 미변경. 상세: [안테나](support/docs/antenna-c16.md), [리뷰](support/docs/review-c16.md).

**2026-12-09 R1 실제 PCB 배선 시작:** 사용자 “2층 GND,3층 파워랑 GND…선도 연결…이슈” 승인으로 이전 무배선 지시를 종료했다. **100×62mm·4층·183개, IMU(50,10)mm 유지. L2는 연속 시스템GND/절연NMEA GND, L3는 전원+GND 및 절연5V/SYS_RAW 인입**이다. 로컬 전원·크리스털·MCU 바이패스 등23개 위치/방향 조정, 트랙1378·비아208·구리영역8을 저장했다. **DRC 간격/단락 등0, 미연결423→113**으로 아직 제조/전원투입용 완성본이 아니다. 전원/접지 미연결, SD 경로·버튼ESD 근접 배치, USB/RF/CAN·열/SI 후속이 남는다. 회로·핀맵·부품 선정 C15 및 충전 온도 보류 유지. 엑셀/기능 연결은 동일하며 FigJam R1 배선 이미지 갱신은 하지 않았다. 상세: `kicad/support/docs/routing-r1.md`, 층별 그림: `kicad/support/preview/routing-r1/layers-overview.png`. 이후 수동 배선을 생성기로 덮어쓰지 않는다.

**2026-12-09 C15 문서 동기화 완료:** 사용자 요청으로 충전 온도 추가는 보류하고 **TP4054를 유지**했다. 현재 두 엑셀(통합 PL, 부품목록·전체핀맵)과 기존 FigJam 상세·미니멀·배치도를 C15에 맞췄다. 선정된 부품은 **확정**, 상세 품번이 남은 안테나·버튼·LED·배터리는 해당 미정 범위를 유지했다. PL82개 그룹에 현재 회로198개 참조가 중복·누락 없이 포함된다. 버튼 GPIO2/21 직결·PPS41, TMR6 절연5V→D13→SYS_RAW, MCP1792 CAN 전원·새 보호 부품, Qwiic·USB 보호·표면 패드를 반영했다. 기존 JLC 재고는12월8일 조회값이며 새 품번은 미조회다. FigJam 재열기/저장 확인 완료. CAD·라이브러리·기존 시험기 펌웨어는 변경하지 않았다. 아래 보류 표기는 각 과거 작업 시점의 이력이다.

**2026-12-09 C15 최신 — 버튼 ESP32 직결:** 사용자 승인으로 **버튼1 GPIO2(RAK27), 버튼2 GPIO21(RAK41), GNSS PPS GPIO41(RAK18)**로 변경했다. J3/J4의 기존 ESD·1k/100nF·10k 풀업은 유지하고 U15 INT는 NC로 분리했다. R60을 P04 풀다운으로 재사용, R82/R83/R84를 P05/P16/P17 10k 풀다운으로 추가했다. J12.3은 R75 기본DNP를 통한 PPS 관측용이며 GPIO41의 화면 SCK 예약은 해제했다. USB19/20 개발·GNSS UART43/44는 유지한다. 회로198개/PCB183개,100×62mm·4층·무배선,11장A4/C15. **배터리 온도 방식은 미정이며 TP4054 유지, Qwiic 추가 보호 확대는 보류, 기존 시험기 펌웨어와 엑셀·PL·FigJam·기존 연결도는 변경하지 않았다.** 상세: [변경·검증·미완료](support/docs/review-c15.md). 아래 날짜별 기록은 이전 판본의 이력이다.

**2026-12-09 C14 최신 — 잔여 검토·내일 PCB 작업 준비:** 사용자 TMR6W 결정으로 **U20=TMR 6-2411WI 확정**. 내부 USB J2에 U21 USBLC6-2SC6와 C70 100nF/50V/0603을 추가했다. 기존193개 연결·PCB178개 위치/패드 보존, 현재 회로195개/PCB180개·100×62mm·4층·무배선·11장A4다. 제조사 랜드 내부에만0.15mm 간격 규칙을 적용해 기존DRC22건 해소; 기타DRC0/미배선418, ERC는 PAM EP13 미확인1건 유지. 핀맵의 옛 CAN전원/GPIO45/TCA4307 표기, LED 초기화 설명과 커넥터 좌표를 현 CAD로 정정했다. **오늘 배선하지 않으며12월10일 PCB 작업을 진행한다. 엑셀·PL·FigJam·기존 연결도 보류 유지**(86파일 동일). 안테나 정확한 품번/keepout·LED 패키지·부저 EP13·최종 열/서지/충전 헤드룸은 남아 있다. 아래 날짜별 기록은 해당 판본의 이력이다. [검토·변경·남은 항목](support/docs/review-c14.md).

**2026-12-09 C13 · CAN LDO 선정과 배터리 없는 NMEA 급전:** U17은 **MCP1792T-5002H/DB(55V 입력·5V/100mA·SOT-223)**로 회로/PCB에 교체하고 L2를 삭제했다. C53/C67=Murata GRM32ER71H106KA12L(10µF50V1210), C54=TDK C3216X7R1E106K160AB(10µF25V1206)로 구체화했다. F1 T1.6A·SMBJ26CA·STPS2H100A·본체용 TMR6-2411WI는 유지한다. 발열 설계 예산1.01W, **국부Ta≤60°C·유효θJA≤79°C/W가 방열 조건이며 아직 실측/배선 전**이다. 사용자는 **NMEA 유선형에서 배터리를 쓰지 않는다**고 재확인했다. 이에 **U20 절연5V→D13→SYS_RAW→TPS63070→3.3V**로 변경하고 NMEA를 VEXT_CHG/TP4054 입력에서 분리했다. 코치보트는 배터리·TP4054·Q6 전환FET·관련 충전부 미실장; USB는D8/D10으로 SYS_RAW에 OR한다. Q6를 장착한 혼합 배터리/NMEA 구성으로 사용하지 않는다. 경기정의 USB/Qi 충전 경로는 유지한다. 공개 제품 채택과 제조사 EVM 근거를 구분해 주요 부품을 리뷰했다. 회로193개/PCB178개,100×62mm4층·무배선,11장A4,독립604검사 통과·기존ERC1/DRC22 유지. **엑셀·PL·FigJam·기존 연결도는 보류**(로컬86파일 해시 동일). 구매 실장 BOM/완성 열·서지·RF 검증은 제조 완료 상태가 아니다. 아래 C12의 U17/L2와 충전 OR 기록은 과거 이력이다. [선정·계산·사례·남은 항목](support/docs/review-c13.md).

**2026-12-09 C12 · NMEA 보호/CAN 전원 교체 완료:** 사용자 교체 지시에 따라 **D6=SMBJ26CA-E3/52(26V), U17=R-78HE5.0-0.3(6.5–72V→5V/300mA), D5=STPS2H100A(2A/100V)**를 실제 회로·PCB에 반영했다. **F1 UMT250 T1.6A(3403.0168.24), L2 RLS-126-R 12µH**를 추가하고 R63 최소부하 저항은 삭제했다. F1 뒤/D5 앞에 TVS를 연결하며, U17은 CAN측 전용이고 U20 TMR 6-2411WI 본체 절연5V와 USB/Qi/NMEA OR는 유지한다. NMEA12V 명목·10–18V 목표, 저온/저전압 기동·서지/EMC 실측은 미완료다. **100×62mm·4층·179개 풋프린트·무배선**, 왼쪽 NMEA 영역 유지. 새 라이브러리 심볼5개/풋프린트4개/단순 STEP4개, 기존 라이브러리 보존. A4 PDF11장·53개 정적 검사 통과, 기존 ERC1/DRC22만 남음. **엑셀·PL·FigJam·기존 로컬 연결도는 사용자 지시로 보류**했다. 아래 C11의 재선정 미완료 표기는 이전 이력이다. [적용 품번·제조사 근거·검증](support/docs/review-c12.md).

**2026-12-09 C11 · 전원 가독성/왼쪽 NMEA 배치/TVS 재검토:** NMEA는 **12V 명목·커넥터10–18V 설계 목표**다. 이전9V 동작 우려를 필수 요구로 반복하지 않는다. 전원3입력 OR→시스템/충전 분기를 직접 연결하고 CAN 버스/시스템 절연 경계를 정리했다. J2는 전원 시트로 이동, 기존193개 참조·모든 핀 연결 유지. PCB100×62mm·4층·178개·무배선에서 **NMEA 입력/CAN 전원/절연 전원을 가장 왼쪽**으로 옮겼고 BNO/GNSS/부저 위치와 하단 접속은 유지했다. **D6 SMBJ16CA·U17 R-78E는 재선정 대상이며18V TVS로 바꾸지 않았다.** OBP60 V2.1의26V TVS와 SH-ESP32 v2.0.2의33V TVS+60V LDO 실제 회로를 비교했다. 값을 단독 복사하지 말고 퓨즈/역극성/필터/후단 내압과 함께 선정한다. U20 TMR은9–36V 정상·50V/1초 최대 서지다. **사용자 지시로 엑셀·PL·FigJam/기존 로컬 연결도 동기화는 보류**했고 라이브러리도 그대로다. A4 PDF11장, 기존ERC1/DRC22 외 새 위반 없음. [근거·수정 범위·잔여 항목](support/docs/review-c11.md).

**2026-12-09 C10 · 전원 복구/절연 급전/배치:** TCA4307 U19·C65·R77–R79·R59·TP13 삭제. **GPIO45(RAK23) → TPS22919 ON**, R58 10k로 부팅 LOW. J13은 UI SDA9/SCL40 직결, R48/R49는 QWIIC_3V3 풀업. BNO17/18 전용 버스 유지. **U20 TMR 6-2411WI 절연5V + D13**을 추가해 D8 USB/D9 Qi와 VEXT_CHG에서 OR, TP4054 입력과 D10 시스템 경로로 분기했다. U17은 CAN측 전용. **현재는 명목12V 설계 초안이며 D5 강하 때문에 NMEA 커넥터9V 동작을 보장하지 않는다.** 기존 AXC1T45×3은 유지; TXS0102 교체는 사용자 우려로 검토 보류했다. 사용자 스케치에 맞춰 상단 BLE/IMU/GNSS, 하단 전원/CAN/SD/부저 순으로 100×62mm·4층·178개 풋프린트를 배치했다. 트랙/비아/구리 채움0. 회로193개 참조·PL80개 그룹. 펌웨어/실물/EMC/제조 검증 전. [상세·한계](support/docs/review-c10.md).

**2026-12-09 C9 회로 리뷰 반영:** 버튼 J3/J4–U4–필터–U15를 직접 배선으로 정리했다. D1–D4는 **HIGH=ON / LOW=OFF**, R44–R47 각1kΩ 한 개만 사용하고 R50–R53 풀업을 삭제했다. 전원 투입 후 출력 latch를0으로 쓴 다음 LED 포트를 출력으로 전환해야 한다. **KC 인증·보호회로 내장18650 1S1P**를 사용하므로 U6 BQ29700·Q3/Q4·R23–R26·C22를 회로/PCB/현 PL에서 제거했다. J5.2와 BT1.2는 시스템GND이며 VBAT_PROT는 외장 팩의 보호된 양극이다. Q1/Q2·MCP6002 배터리 측정 회로는 유지했다. 100×50mm·4층·180개 풋프린트·무배선. **NMEA → 절연5V → USB/Qi와 쇼트키 OR → 충전 입력 및 시스템 전원 분기**는 최신 설계 요구이며 상세 부품/회로는 아직 미구현이다. NMEA12V를5V노드에 직접 붙이지 않는다. 기존 코치보트 배터리 미실장 원칙은 유지하며 공통 입력 구조가 이를 지원하도록 한다. Qwiic 복구·안테나·레벨 변환은 이번 변경 대상이 아니다. [검토·구현 범위](support/docs/review-c9.md).

**2026-12-09 C8 · J12 표면 테스트 패드:** 사용자 “그냥 패드로 뽑자”에 따라 J12를 **2×4 표면 패드8개, 피치2.54mm, 패드1.5mm**로 변경했다. 구멍·페이스트·커넥터·상대 하우징·STEP 없이 앞(34.5,46)mm에 둔다. 기존8개 연결과 R73–R76 기본 미실장 선택은 유지한다. J12는 BOM/CPL 제외이며 구매 수량0이다. OLED는 J13 Qwiic을 사용한다. 100×50mm·4층·192개 풋프린트·무배선, 다른191개 부품은 그대로다. 아래 C7 GH8 표기는 이전 이력이다.

**2026-12-09 디버그 OLED 선정:** SparkFun **LCD-23453**,1.3인치128×64 SSD1306을 J13 Qwiic에 연결하는 외장 개발용 화면으로 선정했다.3.3V/SDA9/SCL40/기본 주소0x3D. PL의 외장 부품란과 핀맵 엑셀에 반영했다. 회로·PCB·펌웨어 변경 없이 선정 기록만 갱신했으며, 주소·UI 버스·전원/버스 EN 적용은 후속이다. [연결 상세](support/docs/expansion-selection.md#선정한-디버그-oled-연결--2026-12-09).

**2026-12-09 이잉크 후속 개발로 보류:** 사용자 “24pin이 기본이고 중간에 보드가 있는거네. 이잉크는 나중에 하는게 나을듯” 결정에 따라 이잉크 패널·외부 구동 보드의 선정/구매와 구동 펌웨어 구현은 후속으로 미룬다. DESPI-C02와 GDEY029T94/GDEY042T81은 조사 후보이며 확정 BOM으로 추가하지 않는다. 기존 J12 GH8 확장 회로·PCB 배치·핀 배정은 보존한다. 이번 결정은 이잉크 개발 순서의 변경이며 J12 삭제·GPIO 재배정·선택저항의 실장 상태 변경 지시로 확대하지 않는다. 올해 실제 경기정 모듈은 디스플레이 없이 LED·부저 및 BLE/LoRa로 상태를 확인하는 방향을 유지한다.

**2026-12-09 C7 · 이잉크 드라이버8핀:** 사용자 승인으로 J12를 **JST SM08B-GHS-TB(LF)(SN) / GHR-08V-S**로 변경했다. 1=3.3V,2=GND,3=SCK41,4=MOSI38,5=CS42,6=DC(P12),7=RESET(P13),8=BUSY(P14). 별도 EN·추가GND·I²C 두 핀을 제거했고 U15 P15는 R57 10k 풀다운을 유지한 예비포트다. I²C OLED/센서는 J13 Qwiic9/40, BNO는17/18 전용을 유지한다. J12 앞(34.5,46)mm·하단 접속,100×50mm·4층·192개·무배선. SPI 화면과 CAN38/42는 선택 실장한다. 드라이버/패널 품번과 변환 케이블의 상대측 순서는 미확정이며 생패널 FPC 직결이 아니다. 회로·PCB·프로젝트 라이브러리·PL·핀맵·A4 PDF·로컬 연결도를 동기화했다. FigJam 웹 원본은 접속 오류로 이번 C7 변경이 미반영이다. 상세는 `kicad/support/docs/expansion-selection.md`와 `kicad/support/reports/eink-8pin/`를 따른다.

**GNSS까지 한 PCB에 통합했다.** 열 파일은 [sailing_device_main.kicad_pro](sailing_device_main.kicad_pro) 하나다.

| 파일 | 내용 |
|---|---|
| [회로도](sailing_device_main.kicad_sch) | C18,209개 부품, 가로 A4 11장, 한 단계 하위 시트 |
| [PCB](sailing_device_main.kicad_pcb) | C15,100×62mm 임시 외곽,4층,183개,무배선 |
| [배치 개요](support/preview/unified-placement.png) | 갱신 보류된 과거 배치 이미지 / [앞면 PDF](support/preview/unified-F.pdf) · [뒷면 PDF](support/preview/unified-B.pdf)(거울상) |
| [PDF](support/preview/main-circuits.pdf) | C18 통합 회로도 11장 A4 |
| [통합 PL](../outputs/01a24af4-7313-7d73-ad4b-991217d8d4cc/경기정_통합보드_PL.xlsx) | 갱신 보류: 최신 C15 CAD와 불일치, 기존 조회 재고 |
| [부품·전체 핀맵](../outputs/01a24af4-7313-7d73-ad4b-991217d8d4cc/경기정_부품목록_ESP32_전체핀맵.xlsx) | 엑셀은 갱신 보류. 최신 연결은 아래 Markdown 핀맵/CAD 참고 |

```text
kicad/
├── sailing_device_main.kicad_pro / .kicad_sch / .kicad_pcb
├── libs/       # sailing_device_reference 심볼·풋프린트·3D
├── sheets/     # 실제 하위 회로도
├── support/    # 문서·보고서·PDF·제조사 원본·과거 시험
├── sym-lib-table
└── fp-lib-table
```

BNO086은 상단 BLE/Wi-Fi와 GNSS 사이 (50,10)mm, 부저는 아래쪽에 배치했다. 부저와 절연 전원 공간을 위해 높이를62mm로 늘렸다. 하단은 전원/CAN/SD/부저 순서다. CAN 경계8mm·TMR 국부 약3mm를 예약했다. 옆꽂이 커넥터7개와 SD의 접속 방향은 하단으로 통일했다. J13은 Qwiic 옆꽂이형이고 U.FL만 수직형 예외다. Qi 수신부·코일·18650은 기판 밖 하부에 별도 설치한다. 포고 전단과 J7/J15 하네스는 제거했다. 내부 서비스 USB J2는 고정 극성 GH4다. J1은 GH6 대신6개 정비 패드이며 BOM/실장 제외다. [J1 변경·검증](support/docs/j1-service-pads.md).

칩 안테나는 품번 미정으로 영역만 예약했다. 기존 TE/Taoglas 라이브러리는 보존한다. C13에서 코치보트의 NMEA 절연5V를 충전 입력에서 분리해 D13→SYS_RAW로 연결했다. 경기정은 USB/Qi 충전을 유지한다. 열·EMC·기동 실측은 남았다. 외부 액티브 안테나 바이어스·부저 EP13 등은 미완료다. 배선·제조 승인 상태가 아니다.

[배치 이유·변경·검증](support/docs/unified-board.md) · [핀맵](support/docs/module-pinmap.md) · [FigJam](https://www.figma.com/board/L1UA6BUivirEkTdgzNfmHh/) · [검증 명령](support/README.md)

이전 두 보드 파일은 `support/reports/unified-before/`에 보존했다. 오래된 생성기로 현재 파일을 덮어쓰지 않는다.
