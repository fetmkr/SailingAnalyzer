**2026-12-12 · C31 회로 기준**　[실장표와 검증](C31/README.md) · [핀맵](module-pinmap.md)

기본 Race_I2C. BNO086은 GPIO17/18로 I²C를 쓰며 R97·R99·R8·R9 대신 R98을 넣으면 UART-SHTP를 선택할 수 있다. Qwiic은 GPIO45로 U18·U24를 제어하며 UI 풀업은 상시 3.3V다. GNSS U12는 SN74AXC4T245PWR 한 개, R39·40은 5.1kΩ이다. J2는 GCT USB4105-GF-A-120이다. 코치보트는 ISO1044BD와 MCP1792T-5002H/DB, TMR 6-2411WI 및 D13을 사용하며 Q6와 배터리·충전부를 제외한다.

**기존 PCB는 C31과 불일치한다.** 제작 전 동기화와 검증이 필요하다. U3 EP13 미확인으로 ERC 1건이 남아 U3·BZ1은 첫 실장에서 제외한다. C30 이전의 품번과 실장 지시는 이력으로만 본다.


---

## 이전 설계 기록

# 단일 PCB 통합·기능별 재배치

**2026-12-09 C10 · 전원 복구/절연 급전/배치:** TCA4307 U19·C65·R77–R79·R59·TP13 삭제. **GPIO45(RAK23) → TPS22919 ON**, R58 10k로 부팅 LOW. J13은 UI SDA9/SCL40 직결, R48/R49는 QWIIC_3V3 풀업. BNO17/18 전용 버스 유지. **U20 TMR 6-2411WI 절연5V + D13**을 추가해 D8 USB/D9 Qi와 VEXT_CHG에서 OR, TP4054 입력과 D10 시스템 경로로 분기했다. U17은 CAN측 전용. **현재는 명목12V 설계 초안이며 D5 강하 때문에 NMEA 커넥터9V 동작을 보장하지 않는다.** 기존 AXC1T45×3은 유지; TXS0102 교체는 사용자 우려로 검토 보류했다. 사용자 스케치에 맞춰 상단 BLE/IMU/GNSS, 하단 전원/CAN/SD/부저 순으로 100×62mm·4층·178개 풋프린트를 배치했다. 트랙/비아/구리 채움0. 회로193개 참조·PL80개 그룹. 펌웨어/실물/EMC/제조 검증 전. [상세·한계](review-c10.md).

**2026-12-09 C9 회로 리뷰 반영:** 버튼 J3/J4–U4–필터–U15를 직접 배선으로 정리했다. D1–D4는 **HIGH=ON / LOW=OFF**, R44–R47 각1kΩ 한 개만 사용하고 R50–R53 풀업을 삭제했다. 전원 투입 후 출력 latch를0으로 쓴 다음 LED 포트를 출력으로 전환해야 한다. **KC 인증·보호회로 내장18650 1S1P**를 사용하므로 U6 BQ29700·Q3/Q4·R23–R26·C22를 회로/PCB/현 PL에서 제거했다. J5.2와 BT1.2는 시스템GND이며 VBAT_PROT는 외장 팩의 보호된 양극이다. Q1/Q2·MCP6002 배터리 측정 회로는 유지했다. 100×50mm·4층·180개 풋프린트·무배선. **NMEA → 절연5V → USB/Qi와 쇼트키 OR → 충전 입력 및 시스템 전원 분기**는 최신 설계 요구이며 상세 부품/회로는 아직 미구현이다. NMEA12V를5V노드에 직접 붙이지 않는다. 기존 코치보트 배터리 미실장 원칙은 유지하며 공통 입력 구조가 이를 지원하도록 한다. Qwiic 복구·안테나·레벨 변환은 이번 변경 대상이 아니다. [검토·구현 범위](review-c9.md).

**2026-12-09 C8 · J12 표면 테스트 패드:** 사용자 “그냥 패드로 뽑자”에 따라 J12를 **2×4 표면 패드8개, 피치2.54mm, 패드1.5mm**로 변경했다. 구멍·페이스트·커넥터·상대 하우징·STEP 없이 앞(34.5,46)mm에 둔다. 기존8개 연결과 R73–R76 기본 미실장 선택은 유지한다. J12는 BOM/CPL 제외이며 구매 수량0이다. OLED는 J13 Qwiic을 사용한다. 100×50mm·4층·192개 풋프린트·무배선, 다른191개 부품은 그대로다. 아래 C7 GH8 표기는 이전 이력이다.

**C6 · 2026-12-08:** J1 GH6을 여섯 신호 그대로 내부 정비 패드로 교체했다. 패드1=3V3,2=GND,3=TX43,4=RX44,5=BOOT_N,6=RESET_N. J2 USB와 나머지 커넥터·GPIO는 동일하다. [치수·BOM 제외·프로젝트 예외](j1-service-pads.md).

## C5 Qwiic · 2026-12-08

J13을 JST SH 1mm 옆꽂이 Qwiic으로 바꾸고 뒤(70,46)mm·180°에 배치했다. 핀은1=GND,2=3.3V,3=SDA,4=SCL이며 기존 전원·버스 복구 회로는 유지한다. R80만 뒤(67,41)mm로 이동했다. 옆꽂이9개+SD가 하단 방향이고 U.FL만 수직형이다. [상세·검증](qwiic-connector.md), [최신 위치표](../reports/qwiic/placement.csv). 아래 C4는 변경 전 이력이다.


2026-12-08 사용자 요청: GNSS 메인 통합, 포고 삭제, 배선 없이 재배치, FigJam/엑셀 동기화.

## 현재 파일

- `kicad/sailing_device_main.kicad_pro`, `.kicad_sch`, `.kicad_pcb` 한 세트.
- 루트 회로도 + 10개 기능 시트, 모두 실제 가로 A4. 하위 시트는 `sheets/` 한 단계다.
- 207개 회로 부품, 192개 PCB 풋프린트. LED5개와 미선정 칩 안테나 등은 확정된 실물 풋프린트가 아니다.
- 이전 두 프로젝트·라이브러리·엑셀·문서는 `support/reports/unified-before/`에 보존했다. 기존 패치 라이브러리도 유지했다.

## 현재 배치 C4 · 하단 접속 방향 통일

100×50mm 외곽과 상단 센서·부저·8mm 절연 예약을 유지하며 커넥터 접속 방향을 하단으로 통일했다. 앞면 하단은 USB J2·Qi J6·디버그 화면 J12, 뒷면 하단은 배터리 J5·SD J9·정비 J1·버튼 J3/J4·NMEA J8이다. 기존 수직형 Grove와U.FL은 예외이며 하향 케이블 정리 대상으로 둔다. SD 자리 확보를 위해 셀 보호 회로는 뒷면 왼쪽 위로, CAN 전원은 절연 섬 위쪽으로 이동했다.

[앞면](../reports/bottom-connectors/front.png) · [뒷면 거울상](../reports/bottom-connectors/back.png) · [배치 개요](../reports/bottom-connectors/layout-overview.png) · [커넥터 좌표·방향](connectors.md)

정적594개 검사 통과, 회로·프로젝트·라이브러리157개 파일 해시 보존, 기존 DRC 내부랜드 간격24건/미연결452개. 카드 인출과 케이블 접근 여유는 최종 케이스에서 확인한다. 검증은 `../reports/bottom-connectors/verification.json`과 `installed-drc.json`. 아래 C3는 이전 배치 기록이다.

## 현재 배치 C3 · 100×50mm

사용자가100×40mm 초안 후 부저와 절연 구역의 여유를 더 요청했다. 가로100mm는 유지하고 높이를50mm로 늘린 안을 실제 PCB에 적용했다. 부저 자체나 라이브러리 패드는 확대하지 않았다.

- 4층, 풋프린트192개(앞73/뒤119), 트랙·비아·구리 채움0.
- 상단 ② BLE/Wi-Fi — BNO086 U2(50,10) — ① GNSS. BNO 뒷면 x40–60/y0–22mm 비움.
- 부저 중심(58.4,37)mm, IMU 중심에서 약28.3mm. 부저 courtyard는23.05×23.05mm를 그대로 사용.
- CAN 절연 공간: x76–100/y22–30mm 위쪽 띠와 x76–84/y30–50mm 왼쪽 띠, 각각8mm. 절연된 회로 영역은 x84–100/y30–50mm. 이는 배치 예약이며 절연 등급 검증 완료가 아니다.
- LoRa는 왼쪽 케이스 측벽, 18650은 하단, Qi 코일/수신부는 PCB 아래 별도 공간. BLE/GNSS 안테나는 품번 미정이므로 표시 영역은 제조사 keepout 확정값이 아니다.
- RAK3112 MHF4형·RF 패드15/37 NC 유지. 자체 RF 급전 변경은 이 배치에 포함하지 않음.

[배치 개요](../reports/strip-100x50/layout-overview.png) · [앞면](../reports/strip-100x50/front.png) · [뒷면 거울상](../reports/strip-100x50/back.png) · [전체 위치표](../reports/strip-100x50/placement.csv) · [커넥터](connectors.md)

회로·프로젝트 설정·모든 하위 시트·라이브러리 해시 및 풋프린트/패드/넷 식별을 보존했고584개 정적 검사를 통과했다. 설치된 보드 DRC는 기존 제조사 랜드 내부 간격24건과 미배선452개가 남으며 새 courtyard 겹침은 없다. 부품 간격 검증은 배선 가능성·커넥터 삽입 공간·열·RF·자기장 검증을 대신하지 않는다. 고정홀, 최종 기구, 코치보트 본체 급전/USB 선택 등 기존 미완료 사항은 후속이다.

검증 파일: `../reports/strip-100x50/verification.json`, `installed-drc.json`, `workbook-preservation-verification.json`. 이전100×40은 같은 폴더 `before.kicad_pcb`, 이전100×85는 `../reports/strip-100x40/before.kicad_pcb`에 보존했다. 아래 조사·구현 기록의 옛 치수와 배치 미변경 문장은 당시 상태다.

## 배치 의도

<a id="imu-between-antennas"></a>
### 사용자 스케치와 IMU 위치 정정 · 2026-12-08

[사용자 스케치](../../../output/antenna-layout/user-antenna-battery-qi-sketch.jpg)와 후속 “Imu는 1과 2 사이에 놀라고”가 최신 배치 기준이다. **상단 메인 PCB는 왼쪽에서 ② BLE/Wi-Fi — BNO086 — ① GNSS 순서**로 구획한다. 이전 기기/조립체의 기하학적 중앙 배치 목표를 대체한다. ③ LoRa는 왼쪽 측벽에 세로, ④ 18650은 하단에 가로, ⑤ Qi 코일은 케이스 중앙에 둔다. IMU와 Qi가 앞뒤로 겹친다는 해석은 철회하며 Qi 오른쪽 이동을 사용자 결정으로 취급하지 않는다.

Atlas 2의 [분해사진 보존본](../../../output/antenna-layout/vakaros-research/atlas2-teardown-user.webp)도 상단 PCB 왼쪽 BLE와 오른쪽 GNSS 사이에 IC들이 보인다. 다만 해당 IC의 마킹으로 IMU를 확인하지 못했으므로 사용자의 유사 배치 추정을 제품의 확정 IMU 위치로 기록하지 않는다. 후속 C3에서 U2는 (50,10)mm로 이동했다. 조립 후 RF/헤딩 성능은 아직 실측하지 않았다.

<a id="lora-thin-spring"></a>
### 사진 형태의 가는 LoRa 스프링 안테나 · 2026-12-08

사용자는 구글 이미지 검색 사진으로 동선을 나선형으로 감은 가는 스프링 안테나 형상을 지정했다. 앞선 SMA 스터비/지름10mm급 코일만으로 대체하지 않는다. 인리치 형태의 고정 돌출부 안에 넣는 검토와 연결하되 정확한 안테나·케이스 치수는 미선정이다.

| 후보 | 공개 치수 | 공개 주파수 범위 | 확인 범위 |
|---|---|---|---|
| [Fullantenna/Beyondoor BY-915-Spring](https://www.fullantenna.com/fa-915-spring915mhz-antenna.html) | Φ4×25mm | 902–928MHz | 제조사 상품 사양. 별도 기구 도면·공차·리드 포함 기준·시험 접지 조건은 이번에 확인하지 못함 |
| [MyAntenna M04-0101870R0A](https://www.myantenna.cn/chanpinzhongxin/339.html), [제조사 PDF](https://www.myantenna.cn/uploads/allimg/20230821/1-230R1163554331.pdf) | Φ5.6×37.12mm | 860–928MHz | PDF는100×28mm PCB 시험 조건과 기구 도면 제공. 전체 공시 길이37.12mm와 도면의 별도22.61mm 구간을 혼동하지 않음 |
| [NiceRF SW915-TH12](https://www.nicerf.com/rf-antenna/915mhz-spring-antenna-sw915-th12.html) | 공시 높이12.5±1mm, 코일 지름5.5mm | 915±5MHz | 소형 형상 참고.920MHz보다 높은 채널을 포함한 사용 범위 지원으로 확대하지 않으며 현재920MHz대 적합 부품으로 확정하지 않음 |

위 치수는 안테나 부품 사양이며 케이스 돌출 높이가 아니다. 사진의 AliExpress 제품과 동일 모델로 식별하지 않았으며, 공개 이득/VSWR를 우리 조립체의 수직 편파·해상3km·방수 성능으로 전용하지 않는다. RAK MHF4형·CAD·PL·FigJam·펌웨어는 유지했다.

<a id="lora-orientation-cases"></a>
### 세움·바닥 장착 LoRa 안테나 사례 — 후속 조사 · 2026-12-08

사용자는 현재 케이스를 **약120×120×30mm**로 설명하고, 세움/바닥 장착에 대응하는 LoRa 안테나2개의 배치와 실제 선례를 요청했다. 이는 케이스 검토 치수이며 PCB100×85mm 외곽 변경이나2안테나 최종 선정이 아니다. 앞선 그림은 왼쪽 A를 기판 면과 평행하게, 오른쪽 아래 B를 수직으로 배치하는 제안이다. A는25.4mm급 TE 코일, B는30mm 케이스 두께 때문에10.7mm급 짧은 코일의 형상을 참고했으며 해당 조합의 RF 검증·라이브러리 작성은 하지 않았다.

#### LoRa·다른 이동 장치

| 사례 | 확인 사실 | 적용 범위 |
|---|---|---|
| [RadioMaster BR3](https://radiomasterrc.com/products/bandit-br3-expresslrs-receiver) | SX1276, 915/868MHz T 안테나2개의 판매 제품 | 같은 sub-GHz LoRa 계열의2안테나 선례. 우리 짧은 코일 조합의 검증은 아님 |
| [RadioMaster RP3 V2](https://radiomasterrc.com/collections/newest-product/products/rp3-expresslrs-2-4ghz-nano-receiver), [ExpressLRS 공식 구분](https://www.expresslrs.org/hardware/hardware-selection/#diversity) | 안테나 선택과2무선칩 true diversity를 구분. RP3는 전자의2.4GHz 제품 | RAK 단일 LoRa RF 경로에는 안테나 선택 방식이 대응. RP3의2.4GHz FEM/정합값은 복사하지 않음 |
| [TBS Crossfire 공식 배치](https://www.team-blacksheep.com/new-support/kb/4000101963/) | Diversity RX 안테나를90° V자로 배치해 큰 뱅크각에 대응 | 자세 변화 대응의 제조사 선례. Crossfire를 LoRa 제품으로 단정하지 않음 |
| [FPV 실사용 가이드](https://oscarliang.com/antenna-positioning/#How-to-Mount-Diversity-Receiver-Antennas), 2026-10 갱신 | 자세가 바뀌는 비행은 수직1개+수평1개, 장거리 수평 순항은 떨어진 수직2개로 구분 | 실사용자 관찰이며 공인 성능 시험은 아님 |

#### A/B 선택 회로·펌웨어 추가 확인 · 2026-12-08

사용자 “A/b 선택구조 더 찾아”에 따라 **단일 무선칩의 공통 TX/RX 포트 → 외부 SPDT → 안테나 A/B**를 별도로 조사했다. 다음은 확인한 선례이며 우리 부품 선정이나 CAD 구현 완료가 아니다.

| 근거 | 추가로 확인한 내용 | 우리에게 가져올 부분 |
|---|---|---|
| [ExpressLRS BR3 공식 target](https://github.com/ExpressLRS/targets/blob/master/RX/Radiomaster%20BR3.json) | 단일 radio 제어 핀 묶음과 별도 `ant_ctrl: 9`가 있다. 제조사 SX1276·2안테나 설명과 함께 단일 무선 경로의 안테나 선택 구조를 뒷받침한다 | 실제 sub-GHz LoRa 제품의 별도 선택 GPIO 선례. **이 GPIO9는 BR3 내부 배정이며 우리 GPIO9에 복사하지 않는다.** BR3의 스위치 IC 품번은 확인하지 못했다 |
| [ExpressLRS rx_main.cpp](https://github.com/ExpressLRS/ExpressLRS/blob/master/src/src/rx_main.cpp) | `switchAntenna()`와 `updateDiversity()`가 A/B 고정 또는 자동 선택을 지원. 필터링한 RSSI 하락이나 패킷 누락으로 전환하고, 일정 갱신 횟수 후 이전 경로보다 나쁘면 복귀한다 | 패킷 사이의 경로 평가·복귀 로직. 코드의 RSSI 하락 기준5와 카운터5는 해당 구현값이며 우리 임계값·5ms로 전용하지 않는다 |
| [Silicon Labs BRD4188B 공식 회로 p2](https://www.silabs.com/documents/public/schematic-files/BRD4188B-A01-schematic.pdf#page=2), [UG527](https://www.silabs.com/documents/public/user-guides/ug527-brd4188b-user-guide.pdf) | EFR32xG24 한 개, **SW1=CEL CG2179M2**, RF 공통 포트와 SMA2개, `SW_VC1/2` 제어선. 2022년 공개된 2.4GHz 안테나 선택 보드 | 무선칩 뒤에 SPDT를 두는 실제 회로 선례. 2.4GHz 정합값을920MHz로 복사하지 않는다 |
| [TI SWRA523B p11–13](https://www.ti.com/lit/an/swra523b/swra523b.pdf#page=11) | 868MHz·50kbps·2-GFSK에서 안테나90°/급전점λ/4 이격과 선택 수신기 시험. 보드를90° 회전한 결과도 공개 | 자세 변화 시험 방법과 비교 기준. 2017년 자료이며 최신 출시 제품이나 LoRa 실측으로 표현하지 않는다 |

TI의 같은 환경 비교 결과는 다음과 같다. PER은 패킷 오류율이며 낮을수록 좋다.

| 시험 자세 | A 고정 PER | B 고정 PER | A/B 선택 PER |
|---|---:|---:|---:|
| Test1 원래 자세 | 11.8% | 30.7% | 10.9% |
| Test2 보드를90° 회전 | 78.9% | 10.1% | 8.3% |

TI는 패킷 프리앰블 중 품질을 평가하는 CC13xx 전용 기능을 사용한다. 해당 타이밍·패치를 SX1262에 그대로 이식하지 않는다. λ/4는920MHz 자유공간에서 약81mm지만 보편적인 최소 이격 규칙은 아니며, 우리 짧은 코일의 공통 접지·상호 결합을 대체하는 기준도 아니다.

**추가 스위치 후보:** [pSemi PE4259 제조사 자료](https://psemi.com/pdf/datasheets/pe4259ds.pdf)는10–3000MHz, SC-70-6, 단일 제어핀 모드와 평가 회로/레이아웃을 제공한다. 1GHz·3V 조건의 삽입손실은 전형0.35dB/최대0.45dB이며 우리 완성 경로의920MHz 측정값은 아니다. 단일 제어 모드는 pin6 전원, pin4 CTRL이고 High=RFC↔RF1/Low=RFC↔RF2다. 권장 전원 상한3.3V이므로 실제3.3V 레일 공차를 확인해야 한다. 제조사 Fig13의 튜닝 소자 조건까지 대조해야 하며 단순 IC 하나만 실장하는 회로로 확정하지 않는다. [MLAB RFSWITCH01](https://www.mlab.cz/module/RFSWITCH01/)은 PE4259를 사용한 공개 하드웨어 참고 사례이나 분리 TX/RX 포트용2스위치 구성이다. 그 페이지의 MIMO 표현을 단일 RAK의 동시2경로 수신 기능으로 확대하지 않는다.

**우리에게 적용할 제안:** RAK3112 LoRa MHF4 → 짧은 동축 → 메인 PCB의 RF 공통 입력/외부 SPDT → 각 경로별50Ω 선로·정합 → A/B. MHF4형과 RF패드15/37 NC는 유지한다. SX1262의 DIO2 TX/RX 스위치 제어와 외부 A/B 선택 제어는 별개다. GPIO 배정·확장칩 사용 여부는 아직 결정하지 않았다.

처음에는 앱의 세움/바닥 설정으로 A/B 초기 경로를 고르고, 시험용 A 고정/B 고정/자동 모드를 제공하는 안을 우선한다. 자동 모드는 상대의 주기적 응답과 패킷 누락·RSSI/SNR을 사용하고, 송신 성능을 평가하려면 코치보트에서 받은 패킷 번호·수신 품질 피드백이 필요하다. 각 경로의 정보는 순차 취득하므로 오래된 B 값과 현재 A 값을 그대로 비교하지 않는다. 전환은 패킷 사이의 무선 비활성 구간에서 하며, 운항 중 선체 좌표계 장착 모드는 바꾸지 않는다. 이 알고리즘은 제안이고 기존 일반 텔레메트리의 수신 확인 구현 완료를 뜻하지 않는다.

조사 기록만 추가했다. 스위치/안테나 품번, 제어 GPIO, CAD·PL·FigJam·펌웨어는 변경하지 않았다.

#### CubeSat

[2023년 Lacuna LS3 논문](https://www.mdpi.com/1424-8220/23/12/5361)은77×77×10mm의868/915/923MHz quadrifilar RHCP 안테나와3U 위성 탑재·궤도 통신 시험을 보고한다. Fig.9는 실물, Fig.14는 탑재 사진이다. 원형편파도 실제 LoRa 위성에서 사용되지만 특정 축 주위의 빔을 가진 구조이므로 우리 해상 수평360° 통신에 그대로 채택하지 않는다. 논문의 위성 통신거리를 우리 해상 링크 성능으로 전용하지 않는다.

#### 우리 배치안의 확인 범위

- 직교 안테나 선택의 선례는 확인했다. 다만 **공통 접지면의 짧은 코일2개를90° 놓는 것만으로90° 편파·상보적인 패턴을 보장하지 않는다.** 접지·급전·배터리·케이스를 포함한 각 포트의 패턴/정합/상호 결합을 확인해야 한다. 동일한120×120×30mm 밀봉 제품에서 이 코일 조합의3km를 검증한 선례는 확인하지 못했다.
- B는 바닥 장착에서 우선 평가할 후보라는 뜻이다. 앱의Upright/Prone 설정을 초기 RF 선택에 활용할 수 있지만, 선체 좌표계의 장착 모드를 운항 중 자동 전환하지 않는 기존 결정을 유지한다. 상대 응답/수신 품질에 따른 RF 경로 선택은 별도 펌웨어 작업이며 일반 LoRa 송신 성공을 상대 수신 확인으로 취급하지 않는다.
- RF 스위치는 패킷 사이의 무선 비활성 구간에서 전환하는 방향으로 검토한다. 단순 병렬 연결하지 않는다. 스위치 품번·제어핀·각 경로 정합은 미정이다. RAK MHF4형과외부RF패드15·37 NC는 유지한다.
- **조사 기록만 갱신했다. CAD·PL·FigJam·기존 시험기 펌웨어는 변경하지 않았다.**

### GNSS·2.4GHz 안테나의 같은 PCB 실장 재검토 · 2026-12-09

<a id="ble-horizontal-placement"></a>
**2026-12-08 후속 방향 확인:** 사용자는 LoRa 세로 방향에 동의하고, Atlas의 BLE처럼 기판 상단 가로 실장 가능성을 질문했다. 상단 왼쪽~중앙에 BLE/Wi-Fi, 상단 오른쪽에 GNSS를 두는 검토 방향을 유지한다. [Johanson 선정 가이드](https://www.johansontechnology.com/tech-notes/chip-antenna-selection-guide/)는2.4GHz 안테나를 코너형과 변 중앙형 등 실장 위치별로 구분하므로, 먼저 상단 위치와 가로 실장에 맞는 제품을 고르고 해당 접지/구리 금지 영역/정합 조건을 적용한다. 칩 외형의 긴 방향만으로 완성 PCB의 편파와 방사 패턴을 확정하지 않는다. [Antenova 배치 지침](https://www.antenova.com/how-to-use-the-new-intelligent-antenna-selection-placement-tool)은 PCB 접지면도 SMD 안테나의 일부이며 GNSS를 우선 배치하고 다른 무선 안테나의 영향을 고려하도록 설명한다. 최종 케이스에서 BLE 방향별 링크와 Wi-Fi 송신 중 GNSS 수신 품질을 확인한다. Atlas의 정확한 안테나 품번은 이번에 확인한 것이 아니며 현재 RAK MHF4 연결·CAD·PL은 유지한다.

사용자는 Atlas 2 사진의 배치를 **오른쪽 GNSS, 그보다 왼쪽 BLE, 둘 다 기판 위**라고 설명했다. 이는 사용자 제공 사진 해석으로 기록하며, 이번 조사에서 해당 Atlas 2 원본 사진·안테나 품번·거리·구리층 구조를 독립적으로 재확인한 것으로 확대하지 않는다.

직전 답변의 LoRa 왼쪽 케이스/2.4GHz 오른쪽 케이스 배치는 하나의 대안이지 필수 조건이 아니다. **GNSS와 Wi-Fi/BLE 안테나를 같은 메인 PCB의 상단 가장자리에 배치하는 안을 우선 비교**한다. 후보 배치는 상단 오른쪽 GNSS, 상단 왼쪽 또는 중앙 왼쪽 2.4GHz, BNO086 중앙 유지다. 정확한 안테나 품번과 요구 접지면·keepout에 따라 위치를 조정하며, 기존 상단 중앙 GNSS·왼쪽 SD 배치는 아직 실제로 옮기지 않았다. LoRa는 별도 방사부로 취급하고 이전 나이티놀 유연 휩/내장형 검토를 임의로 확정하지 않는다.

케이블형 FPC의 일반적인 금속·접지 이격 지침을 PCB 실장 칩/패턴 안테나의 보편적인 최소 간격으로 적용하지 않는다. PCB 안테나는 지정된 기판 접지면과 구리 금지 영역을 포함해 설계한다. 공존 가능성과 최적 간격·성능 검증은 별개이며, Wi-Fi 송신 중 GNSS C/N0·fix, LoRa 송신 중 GNSS와2.4GHz, 가로/세로 장착 및 젖은 케이스 조건으로 평가한다.

**RAK3112 MHF4형 연결은 유지:** 메인 PCB 실장2.4GHz 안테나를 쓰더라도 모듈의 Wi-Fi/BLE MHF4 → 짧은 동축 → 메인 PCB RF 급전 커넥터 → 50Ω 선로/안테나 정합 → 안테나 경로로 구성할 수 있다. MHF4형의RF패드15/37을 임의로 배선하지 않는다. RF패드형 변경은 별도 모듈 선택이며 현재 결정이 아니다. 모듈 내부의 RF 정합과 외부 안테나 정합을 구분한다. [RAK 데이터시트](https://docs.rakwireless.com/product-categories/wisduo/rak3112-module/datasheet/), [Espressif 안테나/정합 지침](https://documentation.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html).

이번 정정은 배치 검토 기록이며 CAD·핀맵·PL·FigJam 변경이나 안테나 선정 완료가 아니다.

### 사각 세일링 계기판 외형 비교 · 2026-12-08

사용자가 B&G·Raymarine·Garmin의 사각 디스플레이 패널 크기를 참고하자고 요청했다. 아래는 **완제품 케이스 전면 가로×세로**이며 내부 PCB 크기가 아니다. 현 PCB100×85mm는 계속 임시 치수다. 이번 작업은 비교 조사이며 CAD·FigJam·PL의 치수는 변경하지 않았다.

| 모델 | 전면 가로×세로 | 화면 | 제조사 근거 |
|---|---:|---|---|
| B&G Triton² | 118×115mm | 4.1인치 컬러 | [제품 사양](https://www.bandg.com/bg/type/instruments/triton2-digital-display/) |
| Raymarine i70s | 110×115mm | 4.1인치 컬러 | [2025-10 설치 지침 Rev2 p20](https://docs.raymarine.com/87420/en-US/latest/87420%20%28Rev%202%29%20%28en-US%29.pdf), [화면 사양](https://www.raymarine.com/en-us/our-products/marine-instruments/i70s-series/i70s-instrument) |
| Garmin GMI20 | 약110×115mm | 4.0인치 컬러 | [제품 사양](https://www.garmin.com.sg/products/onthewater/gmi-20-marine-instrument/) |
| Garmin GNX20 | 약110×115mm | 4.0인치 단색 LCD, 표시영역83×60mm | [제품 사양](https://www.garmin.com.sg/products/onthewater/gnx-20-marine-instrument/) |

Garmin 수치는 제품 사양의 명목 치수이며 카탈로그 도면에는 높이115.8mm가 표기된 예가 있다. 실제 호환 기구 설계에는 해당 모델의 설치 템플릿을 사용한다. B&G 제품 사양의 전체 깊이는37mm이고, 홍보상의8mm는 패널 위 돌출 높이이다. Raymarine 설치 지침의 C14.05/D29.80/E80/F90/G17mm는 서로 다른 도면 치수이므로 하나를 전체 두께로 전용하지 않는다.

장착 절개도 공통 규격이 아니다. [GMI20 설치 지침 p2](https://static.garmincdn.com/pumac/GMI_20_INST_EN-US.pdf)는 Ø90mm, i70s Rev2 p28은 Ø92mm 원형 절개를 지정하며, [Triton² 템플릿988-11230-004](https://www.hodgesmarine.com/amfile/file/download/file/35604/product/9150/)은 사각 절개 형상이다. 외형이 비슷하다고 나사·컷아웃 호환을 보장하지 않는다.

**검토 제안:** 전면120×120mm를 기구 검토의 시작 크기로 삼을 수 있다. 사용자 확정 치수는 아니다. 현재100×85mm PCB, 방수 실링·고정기둥·버튼, 향후 디스플레이와 PCB 밖 하부18650/Qi 공간을 함께 검토한 뒤 PCB 외곽과 케이스 깊이·높이를 정한다. BNO 중앙/자기 이격과 GNSS 제조사 keepout 조건은 유지하며, 정사각 접지면 자체로 GNSS 성능을 보장하지 않는다.

100×85mm는 부품 구획을 검토하는 **임시 외곽**이다. 케이스·안테나 선정에 따른 변경을 허용한다. L1 신호 / L2 연속 GND / L3 전원+국부RF GND / L4 신호로 계획하며, NMEA 절연 경계 이외의 시스템 GND를 기능마다 잘라 나누지 않는다. 실제 구리 채움은 아직 없다.

| 구역 | 배치 이유 |
|---|---|
| 중앙 U2 BNO086 (50,42.5)mm | 조립체 중앙 목표. 중앙 뒤쪽에도 타 회로를 넣지 않음. 크리스털과 바이패스는 같은 근처 |
| 상단 GNSS·정합·U11·U12–U14 | 안테나 영역과 수신기 RF 입력을 가까이, 1.8V와 변환도 같은 보드 안에 유지 |
| 왼쪽 RAK·SD·서비스 | MCU 가까이 SD 버스, 외곽으로 카드 인출·정비 케이블 접근 |
| 아래쪽 TP4054·셀 보호·TPS63070 | 배터리/Qi 입력 근처. 중앙 IMU에서 스위칭 전류·인덕터를 이격 |
| 오른쪽 UI·Grove·화면 | 외장 버튼·확장 케이블을 보드 가장자리로 연결 |
| 오른쪽 아래 NMEA | 8mm 폭 절연 계획 영역. CAN 로직 GND와 버스측 GND는 분리 |
| 하부 별도 공간 | Qi 코일·페라이트/수신 회로·18650은 메인 PCB에 실장하지 않음. BNO 바로 아래 겹침도 실측 없이 허용하지 않음 |

상단 30×7.6mm 예약 도형은 **선정된 안테나 크기나 구리 keepout이 아니다**. 품번 선정 후 제조사 요구로 다시 정한다. R43/C47/C48 등 기존 정합 회로와 J14/R81 외부 선택을 유지했으며, 6–8개 정합 랜드를 검증 없이 추가하지 않았다. 코치보트 액티브 안테나 바이어스도 아직 없다.

## 제거와 연결 변경

- J7/J15 보드 간 GH6 두 개와 6선 하네스 삭제. UART43/44·PPS21·RESET·전원은 같은 PCB 내부 연결.
- 포고 U9 OCVPB21, R37, R38, C34, TP3 삭제. 보드 연결점이었던 J2의 실제 JST GH4는 내부 서비스 USB로 재사용했다.
- J2: 1 VBUS_5V, 2 USB_DM, 3 USB_DP, 4 GND. 고정 극성. 기존 OCVPB21의 ESD/OVP/OCP 보호는 남아 있다고 간주하지 않는다. 외부 방수 USB-C 패널 포트를 구현한 것이 아니다.
- J2 5V→D8, J6의 외부 안정화5V→D9→VEXT_CHG→기존 TP4054/RAK19007 전원 경로. J6는 Qi 또는 솔라 **한 소스씩** 연결한다. 두 수신부 출력을 직접 병렬 연결하지 않는다.
- 18650은 J5의 VBAT_PROT/CELL_MINUS에 연결. CELL_MINUS와 시스템 GND는 보호 MOSFET을 사이에 두고 구분한다.
- 기존 GPIO·IC·RLC값·실물 풋프린트 패드 치수·3D 모델은 변경하지 않았다. 참조번호는 제거한 번호를 비워 기존 부품의 추적성을 유지했다.

## 검증과 남은 과제

KiCad 10.0.8 파싱·netlist/PDF 내보내기, 변경 전후 모든 잔존 핀 연결 대조를 통과했다. J2의 네 핀 변경과 RF_PATCH→RF_CHIP 이름 변경 이외의 핀 배정은 보존했다. 동일 면 courtyard 충돌0, 외곽 밖 부품0, PCB와 netlist 대응 검증. **트랙0, 비아0, 구리 채움0**이며 미배선 항목452개는 예상된 상태다.

ERC는 기존 U3 EP13 미연결1건. DRC는 기존 U3/U6/U8 제조사 랜드 내부 간격24건. 신규 부품간 단락·배치 충돌은 없다. 제조/발주 승인이 아니며 RF 정합·EMC·열·헤딩·Qi 동작·케이스 치수는 실물 검증이 필요하다. 코치보트 본체급전/USB 전원선택, 액티브 안테나 바이어스, LED 패키지와 Qi/안테나 정확한 품번도 후속이다.

## 커넥터 임시 위치

좌표는 PCB 좌상단 기준 mm, 부품 기준점이며 커넥터 입구/케이스 컷아웃 좌표가 아니다.

| 참조 | 용도 | 면 | X | Y |
|---|---|---|---:|---:|
| J1 | MCU 서비스 | 뒤 | 4.0 | 43.0 |
| J12 | 화면 | 앞 | 96.0 | 42.0 |
| J13 | Grove3.3V | 뒤 | 94.0 | 28.0 |
| J14 | 외부 GNSS RF | 앞 | 62.0 | 8.0 |
| J2 | 내부 USB | 앞 | 4.0 | 54.0 |
| J3 | 버튼1 | 앞 | 96.0 | 14.0 |
| J4 | 버튼2 | 앞 | 96.0 | 23.0 |
| J5 | 18650 | 뒤 | 7.0 | 79.0 |
| J6 | Qi / 솔라5V | 앞 | 39.0 | 81.0 |
| J8 | 절연 NMEA | 뒤 | 96.0 | 64.0 |
| J9 | microSD | 앞 | 10.0 | 16.0 |

## 동기화 확인 · 2026-12-08

기존 FigJam의 상세·미니멀 연결도를 수정하고 통합 배치도로 교체한 뒤 새로 열어 저장을 확인했다. [통합 PL](../../../../outputs/01a24af4-7313-7d73-ad4b-991217d8d4cc/경기정_통합보드_PL.xlsx)과 전체 핀맵 엑셀도 갱신했다. PL 84행·8열, 회로207개 참조번호 대조, 기존 GPIO 변경0건. JLC 수량은 기존2026-12-08 17:43–17:49KST 조회값이며 이번에 새로 조회하지 않았다.
