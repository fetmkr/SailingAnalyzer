# 회로 검토 근거와 결정 기록

검토를 시작할 때 품번, 참조번호, 핀 이름, 넷 이름으로 이 문서부터 찾는다. [저장된 원문](../sources/)과 [현재 검토 기준 C36](C36/README.md)을 먼저 대조한다. 이전 자료의 설계 결론은 해당 리비전에만 적용한다.

- 이미 확인한 조건이 동일하면 원문 위치와 결론을 재사용한다. 검토가 빠진 부분, 변경된 부품·결선·문서, 시점에 따라 바뀌는 정보, 사용자가 재확인을 요청한 내용만 추가 조사한다.
- 새 근거를 찾으면 날짜, 회로 리비전, 부품과 신호, 원문 판본·페이지, 실제 적용 사례, 현 회로 연결, 결론 및 남은 의문을 이 문서에 추가한다. 새로 확인한 내용이 앞선 결론을 바꾸면 이전 판단의 철회 이유도 남긴다.
- 제조사 명시 사항, 적용 사례, 설계 판단, 사용자 결정을 구별한다. 근거가 없는 부분은 미확인으로 표시한다. 검토 후보만으로 회로도·실장표를 변경하지 않는다.

## 2026-12-14 · C36 메인 6장 · U8 TPS63070RNM · R36 100 kΩ · PG / DCDC_PG

**현재 상태 — 유지.** PG를 쓰지 않을 때 개방해도 된다는 명시적 근거를 찾지 못해 기존 100 kΩ 풀업을 유지한다. 앞서 제안한 삭제 권고는 철회했다.

- **TI 원문** [SLVSC58B 3쪽 핀표](../sources/support-circuits-2026-12-06/TPS63070.pdf#page=3)에서 2번 PG는 오픈드레인 출력이다. [11쪽 §8.4.3](../sources/support-circuits-2026-12-06/TPS63070.pdf#page=11)에는 “The PG output needs an external pull-up resistor.”라고 명시되어 있다. [TI 온라인 원문](https://www.ti.com/lit/ds/symlink/tps63070.pdf#page=11)과 [로컬 검색용 텍스트](../sources/support-circuits-2026-12-06/TPS63070.txt#L712)를 참조한다.
- **혼동 주의** 3쪽의 미사용 시 개방 또는 GND 연결 안내는 6번 FB2에 해당한다. PG 개방 시 컨버터가 고장 난다는 설명도 확인되지 않았다.
- **평가보드 사례** [TI SLVUAO5A 6쪽](../sources/support-circuits-2026-12-06/TPS63070-EVM-SLVUAO5A.pdf#page=6)에서 PG에 R4 100 kΩ과 J5 측정 단자를 둔다. 이 사례는 PG를 측정할 때의 구성이다. 미사용 시 개방을 검증한 사례로 해석하지 않는다.
- **현 회로** [전원 시트](../../sheets/main_power_adc.kicad_sch)의 넷리스트에서 DCDC_PG에는 U8.2와 R36.2만 연결된다. R36.1은 3V3_AON이다. MCU·워치독과 연결되지 않는다. [경기정 I²C](C36/main-Race_I2C.csv)와 [UART](C36/main-Race_UART.csv), [코치보트 I²C](C36/main-Coach_I2C.csv)와 [UART](C36/main-Coach_UART.csv) 예시 모두 R36을 실장한다.

## 2026-12-14 · C36 메인 7장 · 전압 측정과 충전 감지

[실제 변경 내용 및 시험 항목](C36/README.md)과 [측정 회로도](../../sheets/main_monitor.kicad_sch)를 함께 본다.

| 부품과 신호 | 현 회로 및 결정 |
|---|---|
| VBAT, BAT_DIV, U5 MCP6042, R15·R16, C19 | 사용자 요청으로 Q1·Q2·R19·R20 제거. 330 kΩ / 100 kΩ 직결 분압과 C19 10 nF 유지. R21·C17은 ADC 출력 쪽 필터다. |
| VEXT_CHG, CHG_IN_N, Q8, R29, R82 | Q7·R116 제거. 경기정은 Q8로 충전 입력 유무를 감지한다. U15 P05는 LOW일 때 입력 있음. R29는 게이트 방전용이다. 코치보트는 Q8을 쓰지 않는다. |
| CHRG_RAW_N, CHRG_N, U28 SN74LVC1G34, U15 P04 | 경기정 충전 상태 신호다. P05와 용도가 다르다. [TI U28](https://www.ti.com/product/SN74LVC1G34)은 Ioff를 지원한다. [TCA9535](https://www.ti.com/lit/ds/symlink/tca9535.pdf)의 동작 중 5 V 입력 허용만으로 전원 차단 때의 직결 동작은 확인되지 않는다. U28 삭제는 미결이다. |

## 2026-12-14 · C36 간소화 검토 이력

**2026-12-14 적용** · [메인 회로도](../preview/main-circuits.pdf)와 PCB, [실장표 4종](C36/README.md)에 아래 변경을 반영했다. R36은 유지했다.

| 참조번호와 신호 | 근거와 검토 결과 |
|---|---|
| U2 BNO086 PS0, R4 | [CEVA v1.17 그림 1-11 및 1-18](../sources/selected-parts-2026-12-06/BNO08X-v1.17.pdf)에서 I²C와 UART-SHTP 모두 PS0은 LOW다. R4를 제거하고 U2.6을 GND에 직결했다. R97·R98의 모드 선택은 유지한다. |
| U12 SN74AXC4T245PWR 2B2, R96 | [TI Rev. B 6쪽 §5.3 주석 2](https://www.ti.com/lit/ds/symlink/sn74axc4t245.pdf#page=6)에서 미사용 입력을 VCC 또는 GND에 고정하도록 요구한다. 현재 2DIR은 GND이고 10번은 입력이다. [TI 표 7-1, 20쪽](https://www.ti.com/lit/ds/symlink/sn74axc4t245.pdf#page=20)과 넷리스트에서 1DIR=1, 2DIR=0, 두 OE=0을 확인했다. R96을 제거하고 U12.10을 GND에 직결했다. 두 뱅크의 실제 방향을 반영한 전용 심볼을 사용했다. 방향을 바꾸면 먼저 10번의 접지와 심볼을 재검토한다. |
| C61·C62, R76, J12.1 DISP_3V3 | J12 전원 사용 시 R76·C61·C62를 함께 실장한다. 네 실장 예시에서 세 자리를 모두 비웠고 공유 회로도에 세 부품과 주석을 유지했다. J13 Qwiic은 별도 +3V3이다. |
| U15 TCA9535, R57·R84 | [TI 핀표 주석](../sources/ui-can-2026-12-06/TCA9535.txt#L185)에서 미사용 포트에 약 10 kΩ 저항으로 전위를 고정하도록 안내한다. P15·P17 풀다운 유지 근거다. |

## 2026-12-14 · C36 메인 5·7장 · VEXT_CHG와 Q6·Q8 게이트 보호

- **현 결선** D8·D9 뒤 VEXT_CHG에 C23 10 µF, D11, R29 4.7 kΩ, Q6.1, Q8.1, U7.4가 연결된다. R29는 풀다운이다. 게이트 직렬저항은 없다. Q6의 VGS는 VEXT_CHG − SYS_RAW이고 Q8은 VEXT_CHG − GND다.
- **정격** [AOS AO3401A 1쪽](../sources/q6-c20/AO3401A.pdf#page=1)의 VGS 절대최대는 ±12 V, [Diodes 2N7002-7-F 2쪽](https://www.diodes.com/datasheet/download/2N7002.pdf#page=2)의 연속 VGS는 ±20 V다. [UMW TP4054 2025년 5월판 4쪽](https://www.umw-ic.com/static/pdf/eb3610588054f57e6e6a0d4a4c0d470b.pdf#page=4)의 VCC 절대최대는 GND 기준 +7 V다. 설계 동작 전압으로 사용하지 않는다.
- **입력 클램프** 현 D11은 [Good-Ark BZT52B5V6 2쪽](https://goodarksemi.com/docs/datasheets/zener_diodes/BZT52Bxxx.pdf#page=2)이다. 5.49~5.71 V는 시험 전류 5 mA에서의 제너 전압이다. 접촉 방전이나 핫플러그 시 최대 전압을 보장하는 수치가 아니다. D11은 Q6 게이트와 소스 사이에 직접 연결되어 있지 않다.
- **사례·판단** [RAK19007 비교 기록](tp4054-rak19007.md)의 전환 FET는 직결과 풀다운을 사용한다. 해당 사례로 노출 포고핀 내성을 판단할 수 없다. [Toshiba MOSFET 응용 자료 그림 4.7](https://toshiba.semicon-storage.com/info/TPN3300ANH_application_note_en_20180726_AKX00068.pdf?did=59460&prodName=TPN3300ANH#page=17)은 게이트 서지 보호 예시를, [TI SLVA680A](https://www.ti.com/lit/an/slva680a/slva680a.pdf)는 ESD 보호 배치를 설명한다. 정상 안정화 5 V 조건에서 게이트 직렬저항 추가는 보류한다. 노출 포고핀에는 입력 근처 ESD 보호를 우선 검토한다. 실제 도크·케이블 접속 시 U7 VCC와 각 VGS 피크 및 ESD 내성은 미검증이다. 회로 변경 없음.

### C36 · 2026-12-14 · Q6·Q8 게이트 전류와 J6 돌입전류

- [AO3401A 2쪽](../sources/q6-c20/AO3401A.pdf#page=2)와 [2N7002-7-F 2쪽](https://www.diodes.com/datasheet/download/2N7002.pdf#page=2)의 각 시험 조건에서 |VGS| 4.5 V의 전형 게이트 전하는 7 nC와 223 pC다. 게이트 누설 한도는 각 정격 시험에서 100 nA와 10 nA다. R29는 병렬 방전 경로이며 VEXT_CHG 4.7 V에서 1 mA가 흐른다.
- [TI SLVA670A 식 1](https://www.ti.com/lit/an/slva670a/slva670a.pdf#page=2)에 따라 예시로 100 µs에 0→4.7 V로 상승할 때 C23 명목 10 µF만으로 평균 0.47 A다. 같은 시간에 정격표의 게이트 전하가 이동한다고 가정한 전류는 Q6 약 70 µA, Q8 약 2.23 µA다. 실제 전압 파형과 Q6 소스 전압이 다르므로 규모 비교용이며 실측이나 피크 보증값이 아니다.
- 게이트 직렬저항은 게이트 펄스를 줄일 수 있으나 C23이나 D10 뒤 SYS_RAW의 돌입전류를 제한하지 않는다. Q6 턴오프가 늦어지면 배터리로 순간 역류할 수 있으므로 J6 입력전류, Q6 VGS와 배터리 전류를 실제 도크 연결·접점 튐 조건에서 측정한다. 회로 변경 없음.

### C36 · 2026-12-14 · 1차 시제품 전원 전환 권고

[Microchip AN1149 Rev. C 그림 5~7](https://www.microchip.com/content/dam/mchp/documents/OTH/ApplicationNotes/ApplicationNotes/01149c.pdf)도 입력으로 P채널 MOSFET 게이트를 구동하고 전원 제거 시 풀다운으로 켠다. 이 예시는 100 kΩ, RAK19007은 4.7 kΩ이다. 두 사례는 Q6의 전환 방식에 해당하며 Q8이나 노출 포고핀에 대한 검증은 아니다.

**시제품 권고** Q6·Q8 게이트 직결과 R29 4.7 kΩ을 유지한다. 포고핀 입력은 J6 가까이에 ESD 보호 자리를 검토하고, 실물 도크에서 전류와 전압을 동시에 측정한다. 전원 한도 초과나 접속 시 전원 강하가 확인되면 도크 5 V 출력의 돌입전류 제한을 우선한다. 게이트 직렬저항은 실제 게이트 파형에 문제가 있을 때 별도로 검토한다. 부품 추가 및 회로 변경은 하지 않았다.

### C36 · 2026-12-14 · J6 포고핀의 기존 ESD 소자 재사용 검토

- **현재 연결** J6.1 SOLAR_5V → D9 → VEXT_CHG, J6.2 GND. 메인 U4·U21과 선택 U25는 USBLC6-2SC6이다. U21은 J2 VBUS_5V에 연결되어 J6를 직접 보호하지 않는다.
- **제조사** [ST DS4260 Rev 7 1~2쪽](../sources/support-circuits-2026-12-06/USBLC6-2.pdf)에서 VBUS(5)와 GND(2) 사이 단방향 보호 경로가 있다. 항복전압은 1 mA에서 최소 6 V다. 표 2의 12 V와 17 V는 I/O 대 GND 펄스 조건으로 VBUS 클램프 정격에 대입하지 않는다. [TI의 단방향·양방향 비교](https://www.ti.com/lit/an/slyt492/slyt492.pdf#page=3)도 참조한다.
- **판단** 포고핀 역접촉 시 전류가 흐르지 않아야 한다. D9 전단에 USBLC6-2SC6의 VBUS와 GND를 물리면 역접촉 때 순방향 도통할 수 있다. D9 뒤라면 같은 품번의 추가 소자로 ESD 보강을 검토할 수 있으나 이미 D11이 있고 U7의 +7 V 이내 보호를 보장하지 않는다. D11 BZT52B5V6은 기존 제너다. NMEA D6 SMBJ26CA(26 V)와 D7 ESD2CANFD24DBZR(24 V)는 5 V 입력의 저전압 클램프로 부적합하다.
- **권고** 현재 BOM에 D9 전단용으로 추천할 부품은 없다. 노출 포고핀에 추가할 때는 최대 입력과 역접촉 전압을 견디는 양방향 TVS를 접점 가까이에 두고 ESD 및 U7 VCC 잔류 전압을 검증한다. 소자 선정 및 회로 변경 없음.

### C36 · 2026-12-14 · J6 양방향 TVS 전압 여유

- [Littelfuse SMF 시리즈 1~2쪽](https://www.littelfuse.com/assetdocs/tvs-diodes-smf-datasheet?assetguid=7eb8a5b6-bdd0-4561-8f19-0c3cc6f9b2af#page=2) 기준 양방향 SMF6.0CA(SOD-123FL)의 스탠드오프는 6 V, 10 mA 항복전압은 6.67~7.37 V, 10/1000 µs 19.4 A에서 최대 클램프는 10.3 V다. SMF7.0CA는 각각 7 V, 7.78~8.60 V, 16.7 A에서 12 V다.
- **후보** J6는 안정화 5 V 전용이다. 기존 외부 입력 검토 범위 상한 5.5 V를 설계 가정으로 쓰면 D9 전단 J6.1과 GND 사이에 SMF6.0CA를 우선 검토한다. 실제 도크 최대 전압은 미확인이다. 스탠드오프는 클램프 전압과 다르다. D9와 D11 뒤 U7 VCC가 절대최대 7 V 이내인지 실측해야 한다. 이 부품으로 지속 과전압이나 돌입전류를 제한할 수 없다. 미확정이며 회로 변경 없음.

### C36 · 2026-12-14 · 정전기 목적의 D7 재사용 판단

[TI ESD2CANFD24DBZR SLVSH12 5~6쪽](https://www.ti.com/lit/ds/symlink/esd2canfd24.pdf#page=5)의 ±24 V는 연속 동작 범위다. 양극성 항복전압은 10 mA에서 절댓값 25.5~35.5 V, 16 A TLP 클램프는 36 V다. TLP는 IEC 접촉 방전 파형과 다르며 이 수치는 U7 단자 전압이 아니다. 짧은 펄스에도 보호소자가 남기는 전압이 중요하다. D7은 1차 방전 경로가 될 수 있지만 현재 J6의 5 V 입력용으로는 권장하지 않는다. 앞서 비교한 SMF6.0CA의 10.3 V는 10/1000 µs 서지 조건이므로 ESD 클램프 수치로 비교하지 않는다. 노출 접점에는 정상·역접촉 최대 전압을 견디면서 유사한 ESD 펄스 조건에서 잔류전압이 낮은 양방향 소자를 우선한다. U7 쪽 잔류파형 및 완제품 ESD 시험 전이다.

### C36 · 2026-12-14 · J6 포고핀 ESD 후보 비교 및 추천

- [Littelfuse SMF6.0CA 1~2쪽](https://www.littelfuse.com/assetdocs/tvs-diodes-smf-datasheet?assetguid=7eb8a5b6-bdd0-4561-8f19-0c3cc6f9b2af)과 [Diodes DESD5V0S1BA-7 1~2쪽](https://www.diodes.com/datasheet/download/DESD5V0S1BA.pdf) 모두 양방향이고 제조사 IEC 61000-4-2 접촉·기중 30 kV 표기다. 전자는 SOD-123FL, VRWM 6 V이고 후자는 SOD-323, VRWM 5 V다. 도크 상한을 5.5 V로 가정하면 후자는 연속 동작 범위를 넘는다. 실제 도크 상한은 미확인이다.
- [SMF6.0CA 디지키 한국 컷테이프](https://www.digikey.kr/en/products/detail/littelfuse-inc/SMF6-0CA/11206233)를 추천한다. 손납땜과 역접촉 시 전압 여유를 고려했다. J6 바로 옆 D9 전단 J6.1과 J6.2 사이에 병렬로 넣고 접지 경로를 짧게 한다. D9와 D11을 유지한다. 소자의 ESD 등급만으로 U7 보호를 보장할 수 없으며 완제품과 U7 VCC의 잔류 파형을 검증한다. 사용자 확정 전이며 CAD와 구매목록은 변경하지 않았다.

### C36 · 2026-12-15 · J6 포고핀 ESD 등급 및 구매처 재검토

- [Diotec SMF6.0CA 2026-09-17 1~2쪽](https://diotec.com/request/datasheet/smf50a.pdf) 표의 IEC 61000-4-2 ±30 kV는 1쪽 각주 6에 따라 -AQ에만 적용한다. 사용자가 선택했던 [Diotec 일반형](https://www.digikey.kr/en/products/detail/diotec-semiconductor/SMF6-0CA/22189613)은 양방향 6 V, 10 mA에서 6.6~7.4 V 항복, 10/1000 µs 19.42 A에서 10.3 V다. 사용자가 ESD용 재고품을 다시 요청해 일반형 적용을 보류했다. [Littelfuse SMF6.0CA](https://www.digikey.kr/ko/products/detail/littelfuse-inc/SMF6-0CA/11206233)는 실제 판매 화면 재고 0개로 검색 결과보다 판매 화면을 우선했다.
- 직접 실장 후보 [Littelfuse SMAJ6.0CA](https://www.digikey.kr/ko/products/detail/littelfuse-inc/SMAJ6-0CA/762253) 컷테이프 SMAJ6.0CALFCT-ND. [SMAJ 12/02/25 V.1 1~2, 5쪽](https://www.littelfuse.com/assetdocs/tvs-diodes-smaj-datasheet?assetguid=13c2a823-03b8-4d1f-9ddc-9b44670aed9d) 양방향 6 V, IEC 61000-4-2 접촉 및 기중 30 kV, DO-214AC. 기존 SMF 후보와 패드가 다르다. 디지키 한국 63,889개, 1개 USD 0.51.
- 소형 ESD 전용 후보 [Littelfuse SP1007-01ETG](https://www.digikey.kr/ko/products/detail/littelfuse-inc/SP1007-01ETG/4251948) 컷테이프 F6187CT-ND. [SP1007 02/06/24 1~2쪽](https://www.littelfuse.com/assetdocs/tvs-diode-array-spa-sp1007-datasheet?assetguid=fcbdfc8e-b10b-4d90-ad90-b7da1dfffcb8) 양방향 6 V, 접촉 ±8 kV 및 기중 ±15 kV, SOD-882. 디지키 한국 60개, 1개 USD 0.47.
- 재고와 단가는 조회 시점 판매 화면 기준이다. 부품 등급은 U7 VCC의 잔류전압과 완제품 ESD 성능을 보증하지 않는다. J6 입력과 GND 사이 D9 전단에 병렬 배치 권고. D9와 D11 유지. 대체 품번 미확정으로 프로젝트 원본 및 구매표 변경 없음.

### C36 · 2026-12-15 · 함체용 접착식 벤트 구입처

[GORE VE70308 제조사 설치 가이드 2~3쪽](https://www.gore.com/sites/default/files/resources/pdf/2025-09/gore-ptv-adhesive-series-datasheet-en.pdf#page=2)은 외경 7.6 mm, 내경 3.3 mm이고 VE7은 내외부 부착 IP68 표기다. 완제품 방수 시험은 별도다. [RS Korea 425-411](https://kr.rs-online.com/web/p/enclosure-ventilation/0425411) 50개 단위, 표시 참고가 237,640원. 소량은 [고어코리아 문의](https://kr.gore.com/contact) 가능하며 샘플 제공은 미확인이다. 선정 전이다.

### C36 · 2026-12-15 · J6 보호소자 공개 보드 채택 사례

- [Infineon TRAVEO T2G Cluster 6M Lite Kit 가이드 71쪽](https://www.mouser.com/datasheet/2/196/Infineon_TRAVEO_T2G_Cluster_6M_Lite_Kit_user_guide-3575382.pdf#page=71)의 USB 5 V 전원부에 D404 SMAJ6.0CA-13-F가 기재되어 있다. [Diodes AL5887Q EV1 Rev.1 6쪽](https://www.diodes.com/assets/Evaluation-Boards/AL5887Q-EV1-User-Guide.pdf#page=6) BOM 19번에도 D19 SMAJ6.0CA가 있다. 두 사례는 같은 계열의 채택 근거다. Littelfuse 제조사 일치나 포고핀 역접촉 실증 사례까지 확인되지는 않았다.
- [Raspberry Pi 4 Model B 축약 회로도 1쪽](https://datasheets.raspberrypi.com/rpi4/raspberry-pi-4-reduced-schematics.pdf#page=1)에서 D1 SMBJ5.0A-TR이 USB-C 5V와 GND 사이에 있다. [ST SMBJ 시리즈](https://www.st.com/resource/en/datasheet/smbj5-0a.pdf)의 A는 단방향이다. J6 D9 전단에 그대로 적용하면 역접촉 시 순방향 도통하므로 제외한다.
- 6 V 여유와 역접촉을 고려해 Littelfuse SMAJ6.0CA 추천을 유지한다. 기존 J6 설계와 구매표 변경 없음.

### C36 · 2026-12-15 · J6 보호 D19 확정

- [Littelfuse SMAJ6.0CA](https://www.littelfuse.com/assetdocs/tvs-diodes-smaj-datasheet?assetguid=13c2a823-03b8-4d1f-9ddc-9b44670aed9d#page=5)를 선택했다. 앞선 SMF 후보는 적용하지 않는다. J6 안정화 5 V 접점과 GND 사이에 양방향 6 V 소자를 넣고 D9, D11을 유지한다. 부품의 10/1000 µs 38.8 A 조건 클램프 10.3 V와 IEC 정전기 시험은 조건이 다르다. 보드 배선 후 U7 VCC의 잔류 전압과 완제품 ESD 내성을 측정한다.
- [DigiKey 컷테이프](https://www.digikey.kr/ko/products/detail/littelfuse-inc/SMAJ6-0CA/762253) SMAJ6.0CALFCT-ND. 첫 경기정 2대에 2개, 예비 1개를 더해 구매표에 3개를 추가했다. 네 실장 예시의 기존 항목과 핀 연결은 그대로다.

### C36 · 2026-12-15 · U30 수급 검토

[Bosch BME280](https://www.bosch-sensortec.com/en/products/environmental-sensors/humidity-sensors-bme280)의 유통사 표에서 Mouser와 DigiKey 모두 0개였다. 아래는 같은 날 DigiKey 한국 판매 화면의 미화 1개 단가와 표시 재고다. 수급 검토만 진행했고 U30 설계와 구매표는 유지했다.

- [SparkFun SEN-15440](https://www.digikey.kr/ko/products/detail/sparkfun-electronics/SEN-15440/10440485) 413개, $16.95. U30을 비우고 J13으로 기능 시험할 수 있다. [기본 주소](https://learn.sparkfun.com/tutorials/qwiic-atmospheric-sensor-bme280-hookup-guide/hardware-overview)는 0x77이고 내장 U30은 0x76이다.
- [Sensirion SHT40-AD1B-R2](https://www.digikey.kr/ko/products/detail/sensirion-ag/SHT40-AD1B-R2/13532092) 37,848개, $1.94. [SHT40](https://sensirion.com/products/catalog/SHT40)은 온습도 전용으로 기압 측정에는 다른 소자가 필요하다.
- [Bosch BME690](https://www.digikey.kr/ko/products/detail/bosch-sensortec/BME690/25835543) 5,284개, $10.01. [제조사 데이터시트](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bme690-ds001.pdf) 기준 3 × 3 mm, 1 Hz 온습도·기압 측정 시 4.2 µA. 가스 측정 비활성화와 주소 0x76 사용 가능. 두 대체 칩 모두 풋프린트와 펌웨어 변경이 필요하다.

### C36 · 2026-12-15 · U30 대체 센서 추가 비교

- 한 패키지에 세 측정 항목을 유지하려면 [TE MS860702BA01-50](https://www.te.com/en/product-MS860702BA01-50.html)이 가능하다. [마우저 한국](https://www.mouser.kr/en/ProductDetail/TE-Connectivity/MS860702BA01-50?qs=lU3n7Z6pAZJebVoKdr5RAw%3D%3D)에서 즉시 출고 9,841개, 1개 약 14,050원이었다. 디지키 판매 화면에서는 MS8607과 BME688 모두 0개였다. [SparkFun Artemis Global Tracker U6](https://cdn.sparkfun.com/assets/1/5/e/f/4/SparkFun_Artemis_Global_Tracker.pdf)에 쓰였다. [기압·온도 0x76과 습도 0x40](https://cdn.sparkfun.com/assets/b/a/f/b/f/MS8607_Datasheet.pdf#page=6) 두 주소를 사용한다.
- [BMP581](https://www.digikey.kr/ko/products/detail/bosch-sensortec/BMP581/16036134) 231,455개, $3.35. SHT40-AD1B-R2와 조합하면 $5.29다. [BMP585](https://www.digikey.kr/ko/products/detail/bosch-sensortec/BMP585/19522593) 14,346개, $4.95. [보호 젤이 있는 기압 센서](https://www.bosch-sensortec.com/media/boschsensortec/downloads/product_flyer/bst-bmp585-fl000.pdf)로 SHT40과 합계 $6.89다. [BMP58x 0x46 또는 0x47](https://learn.adafruit.com/adafruit-bmp580-bmp581-and-bmp585-temperature-and-pressure-sensor?view=all), [SHT40-AD1B-R2 0x44](https://sensirion.com/media/documents/33FD6951/6555C40E/Sensirion_Datasheet_SHT4x.pdf#page=21). 기존 UI I²C에 연결 가능하다. 모두 판매 페이지 조회 당시 단품 가격이다.
- 세 안 모두 U30의 기존 2.5 mm 정사각형 랜드와 호환되지 않는다. 회로와 라이브러리, 드라이버 변경이 필요한 후보로만 기록했다.

### C36 · 2026-12-15 · BME280과 BMP581 비교

[BME280 표 3](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bme280-ds002.pdf)과 [BMP581 8~9쪽](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp581-ds004.pdf#page=8)의 절대 기압 정확도 전형값은 300~1100 hPa에서 각각 ±1.0 hPa(0~65 °C), ±0.30 hPa(−5~65 °C)다. 기압·온도 1 Hz 저전력 측정은 각각 2.8 µA, 1.3 µA이고 [BME280](https://www.bosch-sensortec.com/en/products/environmental-sensors/humidity-sensors-bme280)은 습도까지 포함하면 3.6 µA다. [BMP581](https://www.bosch-sensortec.com/en/products/environmental-sensors/pressure-sensors/bmp581)은 습도 측정 기능이 없다. 센서 전류이며 보드 전체 수치는 아니다.

### C36 · 2026-12-15 · 습도 센서의 용도 검토

[GORE 벤트 FAQ](https://www.gore.com/resources/faq-gorer-protective-vents)에 따르면 벤트는 수증기를 통과시킨다. 내부 상대습도만으로 누수를 확정할 수 없다. [Sensirion 설계 지침](https://sensirion.com/resource/user_guide/sht/design_in/#page=8)에 따라 온습도 센서는 발열원에서 떨어뜨린다. [Vaisala 결로 설명](https://www.vaisala.com/en/blog/2020-10/measuring-humidity-condensing-environments)에 따라 내부 공기의 이슬점과 창 안쪽 표면 온도를 비교한다. 케이스 시험 때 J13에 온습도 모듈을 임시 연결하는 방안을 권장한다. 양산 실장 미결정.

### C36 · 2026-12-15 · MS8607 원가 비교

경기정 35대와 코치 5대에 같은 센서를 쓰고 여분 없이 40개씩 사는 경우다. 마우저 한국 공개 가격 10~49개 구간을 적용했고 센서 외 부품·실장비·운송료·세금은 계산에서 제외했다.

- [BMP581](https://www.mouser.kr/en/ProductDetail/Bosch-Sensortec/BMP581?qs=Li%252BoUPsLEntPL9tlFmcgXg%3D%3D) 개당 3,804.8원, 총 152,192원. [SHT40-AD1B-R2](https://www.mouser.kr/en/ProductDetail/Sensirion/SHT40-AD1B-R2?qs=zW32dvEIR3scTT6A4VuzaQ%3D%3D) 개당 2,170.2원까지 합치면 총 239,000원이다.
- [MS860702BA01-50](https://www.mouser.kr/en/ProductDetail/TE-Connectivity/MS860702BA01-50?qs=lU3n7Z6pAZJebVoKdr5RAw%3D%3D) 개당 11,625.9원, 총 465,036원이다. 두 센서 조합 대비 대당 5,650.9원의 차액이 발생한다. 실장비는 견적 전이다.
- [TE 데이터시트 2~3, 5, 20쪽](https://www.te.com/commerce/DocumentDelivery/DDEController?Action=srchrtrv&DocFormat=pdf&DocLang=English&DocNm=MS8607-02BA01_&DocType=Data+Sheet&PartCntxt=MS860702BA01-50)을 확인했다. MS8607은 25 °C, 300~1100 hPa에서 절대 기압 오차 한계 ±2 hPa이다. I²C 주소 두 개를 사용하고 최소 220 nF 디커플링이 필요하다. 양산 부품 변경은 미정이다.

### C36 · 2026-12-15 · U30 BMP581 확정

가격과 센서 수를 고려해 메인에는 기압과 온도만 측정하는 BMP581을 사용한다. [Adafruit의 BMP581 보드 사례](https://learn.adafruit.com/adafruit-bmp580-bmp581-and-bmp585-temperature-and-pressure-sensor?view=all)는 I²C 사용 참고용이다. 회로와 랜드는 [Bosch BST-BMP581-DS004-13](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp581-ds004.pdf) 기준이다.

- 46~49쪽 표 28과 그림 26, 28 및 68~69쪽 패키지 도면을 대조했다. U30.5를 GND로 연결해 주소 0x46을 사용한다. U30.7은 GND로 연결했으므로 인터럽트를 활성화하지 않는다. 전원 차단 중 Qwiic에서 신호를 HIGH로 강제하지 않는다(15쪽).
- Bosch는 전원 상승이 10 µs 미만일 때 전원마다 10 Ω으로 돌입 전류를 제한하도록 안내한다. U27 TPS22918과 C83 1 nF 조합은 [TI SLVSD76C 6쪽](https://www.ti.com/lit/ds/symlink/tps22918.pdf#page=6)에서 3.3 V, 10 Ω 부하, 출력 0.1 µF 조건의 전형 상승 시간이 1.68 ms라 별도 저항은 넣지 않았다. 실제 부하에서 U30 전원 두 핀의 상승 시간과 재기동을 확인한다.
- [DigiKey 828-BMP581CT-ND](https://www.digikey.kr/ko/products/detail/bosch-sensortec/BMP581/16036134) 3개를 1차 주문표에 추가했다. 네 실장 예시와 NMEA 보드 기준 CC0603KRX7R9BB104는 경기정 27개씩 두 대, 코치보트 26개 한 대로 총 80개다. C88·C89 포함이며 주문표 100개를 유지한다. 실제 구매는 진행하지 않았다.
