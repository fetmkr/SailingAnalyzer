# 회로 검토 근거와 결정 기록

검토를 시작할 때 품번, 참조번호, 핀 이름, 넷 이름으로 이 문서부터 찾는다. [저장된 원문](../sources/)과 [최신 메인 J2와 거버](C38/routing-13/README.md), [직전 메인과 현재 NMEA의 DRC·거버·리턴패스](C38/routing-12/README.md), [이전 제조 DRC](C38/routing-11/README.md), [메인 C38 RF 배선](C38/routing-10/README.md)과 [NMEA C36 및 직전 메인 배선](C38/routing-09/README.md)을 먼저 대조한다. 이전 자료의 설계 결론은 해당 리비전에만 적용한다.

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

### C36 · 2026-12-15 · 경기정 J6 충전 접점 기구안 검토

- **확정 범위** 경기정은 충전 전용 2접점, 안정화 5 V. 2eedc6c 메인 넷리스트와 Race_I2C 실장표에서 J6.1 SOLAR_5V에 D19.1과 D9.2, J6.2 GND에 D19.2가 연결된다. D9.1은 VEXT_CHG다. 내부 J6은 SM02B-GHS-TB(LF)(SN)이다. 외장 부품과 가공 치수는 미확정이며 회로·주문표 변경은 없다.
- **제조사 도면** Mill-Max [202-246_3, 2020-01 배포본, 인쇄 223.1쪽](https://www.mill-max.com/sites/default/files/external/catalog/2020-01/202-246_3.pdf#page=28) 1946-0-00-15-00-00-03-0 평면 접점의 머리는 Ø0.125″(3.175 mm), 아래 플랜지는 Ø0.100″(2.54 mm), 납땜 꼬리는 Ø0.030″(0.762 mm)다. 니켈 위 금 10 µin이며 해수용 방수 관통 단자로 검증된 제품은 아니다. [023-028, 2021-02 배포본, 인쇄 25쪽](https://www.mill-max.com/sites/default/files/external/catalog/2021-02/023-028.pdf#page=5) 0906-4-15-20-75-14-11-0은 자유 높이 0.236″, 중간 스트로크 0.0275″, 최대 0.055″, 중간 하중 60 gf, 연속 2 A다. [본체 구매 후보](https://www.digikey.kr/en/products/detail/mill-max-manufacturing-corp/1946-0-00-15-00-00-03-0/5176096) · [도크 구매 후보](https://www.digikey.kr/en/products/detail/mill-max-manufacturing-corp/0906-4-15-20-75-14-11-0/1147052).
- **사례** [Yokowo 방수 구조](https://www.yokowoconnector.com/technology/waterproof/)는 포팅, O링, 고무 시트 및 공기 누설 시험을 소개한다. [Garmin vívoactive 5 관리 지침](https://static.garmin.com/pumac/vivoactive5_OM_EN-SG.pdf#page=41)은 해수 노출 후 담수 세척과 충전 전 완전 건조를 안내한다.
- **검토안** 본체 하단에 피치 8 mm 고정 접점 둘을 절연 인서트에 매립한다. 접점 허리와 후면은 소재에 맞는 절연 포팅으로 밀봉하고 인서트 플랜지와 케이스는 연속 가스켓 및 내부 고정구로 압착한다. 도크는 기계식 가이드와 스토퍼로 중간 눌림 약 0.70 mm를 목표로 한다. 도크의 노출 5 V 단락은 장치 D9·D19 보호 범위 밖이다. 실물 공차·가스켓 압축·수지 접착성, 무전원 누설·목표 수심과 시간의 침수·염수 노출 후 접촉 저항과 부식을 검증하기 전에는 IP68을 주장하지 않는다.

### C36 · 2026-12-15 · J6 일체형 고정 접점 직접 접착 검토

- **사용자 제안** 접점이 매립된 기성품을 케이스에 직접 접착해 별도 인서트와 가스켓을 줄인다. 외장 부품, 접착제 및 치수는 미확정이다.
- **제조사 근거** [Yokowo 영문 카탈로그 Ver.8.1 49쪽](https://www.yokowoconnector.com/e-book/connector_catalog/en/) 및 [S-J-2200X-2-25-0000](https://www.yokowoconnector.com/products/detail.php?id=29PFE1E)은 2극 고정 패드, 피치 2.5 mm, 2 A, 관통형 단자다. [방수 제품군](https://www.yokowoconnector.com/technology/waterproof/)은 이 모델을 IPX7으로 분류한다. [제조사 FAQ](https://www.yokowoconnector.com/faq/detail.php?category=B-04)는 단자와 하우징 사이 방수만 보증하고 기기 외함과의 밀봉은 별도 설계로 구분한다. 젖은 상태에서 통전하지 않는다.
- **설계 판단** 본체 바깥에서 삽입해 단턱이 안쪽으로 미는 힘을 받게 하고 두 소재에 접착되는 내수성 에폭시로 접합면 전체를 연속 밀봉하는 시제품안이다. 제조사 인증 접착 공법은 아니다. 해수 노출과 온도 변화 및 반복 도킹 후 누수와 부식을 확인한다. 이 후보로 완제품 IP68은 보장되지 않는다. 회로·구매표 변경 없음.

### C36 · 2026-12-15 · J6 매립 방향 정정 및 배선 검토

- **원문** [Yokowo S-J-2200X-2-25-0000 제품의 2D 자료](https://www.yokowoconnector.com/products/detail.php?id=29PFE1E), Mating Pad_Through Hole_Water Proof Series, PDF 생성일 2021-11-23, 판번호 미표기. 1쪽은 몸체 6 × 2.9 mm, 플랜지 8.4 × 5.3 × 1 mm, 접점 높이 3.415 mm, 꼬리 Ø0.5 × 돌출 0.55 mm, 피치 2.5 mm, 권장 홀 Ø0.9 mm와 랜드 Ø1.3 mm다. 2~3쪽은 1 m 30분 IPX7 시험과 Fig.3의 밀봉 지그다. 제조사 시험은 접착 시공이나 IP68을 인증하지 않는다.
- **정정** 이 모델은 안에서 밖으로 삽입한다. 이전 개별 접점안의 외부 삽입 방향을 적용하지 않는다. 외벽 두께 2.0 mm, 접착층 0.20 mm 가정 시 돌출은 3.415−1−2.0−0.20 = 0.215 mm다. 6.3 × 3.2 mm 관통창, 모서리 형상, 접착층은 시험편 제안이며 제조사 가공도는 아니다. 접착은 플랜지와 벽 사이 전 둘레에 적용한다. 도크 누름을 받는 뒤쪽에 케이스 리브로 지지하는 방안을 검토한다.
- **접착 후보** [3M DP420 Black, 2024년 9월 TDS 2쪽](https://multimedia.3m.com/mws/media/2522969O/3m-scotch-weld-epoxy-adhesive-dp420-black.pdf#page=2)에 폴리카보네이트 시험값이 있다. 접점 하우징 재질과 해수 노출 후 접착성은 미확인이다. 부품의 실제 수지, 접착 허용면과 조립 공차를 확인하고 시험편으로 누수·반복 하중을 검증한다.
- **실장 제안** 기존 JST_GH.pdf 2~3쪽의 SSHL-002T-P0.2와 GHR-02V-S를 사용한다. [AGHGH28K152](https://www.digikey.kr/en/products/detail/jst-sales-america-inc/AGHGH28K152/6009449) 양끝 압착선을 잘라 사용할 수 있다. J6.1은 안정화 5 V, J6.2는 GND다. 사용자가 보는 도크와 뒷면 좌우가 바뀌므로 도통 검사한다. 후면 꼬리 직접 납땜은 시험용이다. 반복 조립에는 얇은 0.4 mm 관통홀 기판으로 전선 패드를 분리하는 방안을 제안한다. 전선 고정은 피복에 한다.
- **조달 상태** [샘플 요청](https://www.yokowoconnector.com/sample/?part_number=S-J-2200X-2-25-0000), [국내 대리점 GFC](https://www.yokowoconnector.com/e-commerce/) 031-423-2812. 2핀 즉시 구매 재고 미확인. 사용자 확정이나 발주 없이 검토만 진행했다.

### C36 · 2026-12-15 · 경기정 35대 충전 방식 원가 비교

- **기존 근거** [Qi 수신부 검토](qi-receiver-reference.md)와 C36 메인 5쪽, Race_I2C 실장표를 대조했다. 기존 J6에 안정화 5 V 수신기 한 개를 연결하는 경우 D9 뒤 VEXT_CHG에서 U7 TP4054(R27 3.3 kΩ 시험값)와 D10을 거친 시스템 부하가 전류를 공유한다. 코치보트 5대는 계산에서 제외했다.
- **판매 페이지와 사례** [Adafruit 1901 제품 설명 및 Technical Details](https://www.adafruit.com/product/1901)는 삼성 충전 패드 적용 예시와 4.8~5.2 V, 500 mA를 명시한다. [DigiKey 한국](https://www.digikey.kr/en/products/detail/adafruit-industries-llc/1901/5629432) 검색 표시 20,834원과 [IKEA LIVBOJ 104.470.57](https://www.ikea.com/kr/ko/p/livboj-wireless-charger-black-10447057/) 5 W 6,500원 기준이다. [Mill-Max 0906-4](https://www.digikey.kr/en/products/detail/mill-max-manufacturing-corp/0906-4-15-20-75-14-11-0/1147052) 50개 구간 가격은 978.84원이다. 웹 자료는 판번호·쪽수 없음. 35세트 납기와 실구매 단가는 미확정이다.
- **계산** 수신기와 패드를 각 35개 적용하면 956,690원이다. 도크 35개에 스프링 핀 70개를 적용하면 약 68,519원이다. 따라서 포고 방식의 나머지 비용이 Qi 부착·검사비보다 대당 약 25,376원 더 들면 두 방식 총액이 같다. 어댑터·케이블·배송·세금 차이 제외. 일체형 접점과 도크 가공·조립 견적은 없다.
- **판단** 기성 Qi 패드와 수신기를 한 세트로 먼저 시험하는 방안을 제안한다. 저부하 충전 종료·재시작, 동시 부하, 최종 충전면 간격, 밀폐 시 셀 온도 및 수신기 장착 후 도크에서 분리한 상태의 BNO086 헤딩 편차를 확인한다. 실제 조합은 미검증이며 충전 방식 변경은 미확정이다. 회로 및 발주 목록은 유지한다.

### C36 · 2026-12-15 · Qi 사용과 U2의 충전 후 방위 오차

- **제조사 근거** [CEVA BNO08X v1.17](../sources/selected-parts-2026-12-06/BNO08X-v1.17.pdf) 31, 37~39쪽과 [센서 보정 절차 1000-4044 v1.6](https://www.ceva-ip.com/wp-content/uploads/2019/09/BNO080-BNO085-Sesnor-Calibration-Procedure.pdf) 2~4쪽에 따르면 주변 자성 재료가 지자기 측정을 왜곡할 수 있고 움직임에 따라 동적 보정이 이뤄진다. 동적 보정 데이터는 RAM에서 갱신되며 저장 명령과 특정 리셋 경로로 비휘발성 저장이 가능하다. 이 자료들은 Qi 충전으로 BNO086이 영구 손상된다고 보고하지 않는다.
- **휴대폰 사례** [NXP AN4247 Rev.4.0](https://www.nxp.com/docs/en/application-note/AN4247.pdf) §3은 휴대폰 내부의 자성체와 전류에 의한 오차를 구분한다. [Apple iPhone 나침반 사용 안내](https://support.apple.com/en-ie/guide/iphone/iph1ac0b663/27/ios/27)도 자기 간섭에 의한 정확도 저하를 설명한다. 특정 Qi 조합을 시험한 결과로 해석하지 않는다.
- **판단** 충전 중에만 나타나는 간섭과 수신부 부착에 따른 고정 오차, 간섭 환경에서 갱신된 보정값의 영향을 구분한다. 최종 조립 상태에서 충전기와 떨어져 보정한 다음 같은 장소와 방향에서 충전 전후를 재보정 없이 비교한다. 반복 충전 후에도 차이가 남는지 여러 방위에서 확인한다. 충전 중 헤딩을 쓰지 않는 운용을 전제로 검토하며 실측 및 방식 확정 전이다.

### C36 · 2026-12-15 · 무선충전과 자기 나침반의 공존 사례 및 시험안

- **실제 제품** [Vakaros Atlas 2 공식 사양](https://www.vakaros.com/products/atlas2)은 3축 자력계와 Qi 수신 기능을 함께 명시한다. 웹 문서로 판본·쪽수는 없다. 0.1°는 구별 가능한 방위 변화량이다. 충전 후 절대 정확도, 센서 품번, 배치와 보정 로직은 이 사양으로 확인되지 않는다. [Apple 기기 액세서리 설계 지침](https://developer-rno.apple.com/accessories/Accessory-Design-Guidelines.pdf#page=26) 2026-10-30판 26쪽 §4.8은 자석·금속 사용을 피하도록 권하고 나침반의 반복 재보정 유발을 금한다.
- **충전 중 측정** [Loveridge 외, ACS Energy Letters 4, 1086–1091 (2019)](https://doi.org/10.1021/acsenergylett.9b00663) [저자 원고 그림 4·5](https://wrap.warwick.ac.uk/id/eprint/116512/3/WRAP-temperature-considerations-charging-li-ion-batteries-Loveridge-2013.pdf#page=6). iPhone 8 Plus를 충전이 유지되는 한계까지 한쪽으로 밀었을 때 휴대폰 표면 위 자기장 프로브 유도전압이 정렬 시보다 약 한 자릿수 차수(약 10배) 컸다. 평균 온도 약 30.5°C 유지 시간은 55분에서 125분으로 증가했다. [Esaki 외, URSI GASS 2023, 1508](https://www.ursi.org/proceedings/procGA23/papers/1508.pdf) 1쪽 그림 1·2. Qi 충전기 11종에서 111~176 kHz 교류 자기장을 측정했다. 대기 중에도 간헐적으로 송신했다. 두 연구 모두 충전 후 BNO086의 잔류 방위 오차나 손상을 측정하지 않았다. 프로브 전압비를 나침반 오차비로 환산하지 않는다.
- **설계 가이드** [Würth ANP016, 2013-10-15](https://www.we-online.com/components/media/o109045v410%20ANP016c%20EN.pdf#page=4) 3~5쪽 그림 5~8은 수신 코일의 기기 안쪽 페라이트로 자속을 유도한다. [NXP AN4247 Rev.4.0](https://www.nxp.com/docs/en/application-note/AN4247.pdf#page=6) 6~9쪽은 코일·자성체·전류 경로 이격과 자력계 자체의 강철 차폐 금지를 권한다. 고주파 누설장, 직류 충전 전류와 부하 변화, 기기에 남는 자성체의 효과를 구별한다. [TI BQ51013C SLUSFU9A](../sources/qi-reference-20261208/bq51013c-datasheet.txt) 30·36쪽은 외장과 배터리를 포함한 코일 측정 및 AC 경로와 센서 신호 분리를 설명한다. 3.4 mm는 인덕턴스 측정 지그 조건이다. U2의 안전 이격값으로 쓰지 않는다.
- **적용 제안** 아래 12월 14일 배치안의 우상단 U2를 기준으로 케이스 하부 후면에 자석 없는 수신부를 검토한다. 충전면부터 플라스틱, 수신 코일, 모듈의 페라이트 순이다. 수신 회로를 코일 가까이에 두고 5 V와 GND만 나란히 J6까지 짧게 연결한다. 패드 정렬에는 비자성 가이드를 쓴다. 18650과 고정 나사까지 최종 조립 후 도크에서 떨어져 보정한다.
- **검증 제안** 비자성 지그로 동일한 방위·기울기를 재현한다. 조립 전후에 수신부 자체의 영향을 측정한다. 완성품은 한 번 보정하고 추가 수동 보정 없이 패드 없음, 무전원 패드, 충전 중, 패드 완전 제거 직후, 온도 회복 후를 비교한다. USB 유선 충전도 대조한다. 8방위와 경사에서 3축 자기장, Rotation Vector 방위·정확도 상태, 온도, P05 CHG_IN_N 및 P04 CHRG_N을 기록한다. P05는 USB와 J6 공통 입력 감지이며 패드 분리 여부를 알 수 없다. 충전 중 명시적인 DCD 저장을 피한다. CEVA v1.17 38~39쪽상 자동 보정과 리셋 시 저장 경로는 별개다. 충전 전후 같은 방위의 추가 편차 최대 1° 이내를 시제품 검토 목표로 제안한다. 절대 정확도나 제조사 보증치가 아니다.
- **결정 상태** 사용자 요청은 조사다. Qi 채택, 수신기 형번, 허용 편차는 미확정이며 실측 전이다. CAD와 펌웨어는 유지한다.

### 2026-12-14 안테나·IMU 배치안 복원 · 12월 15일 사용자 재확인

- **사용자 결정** 안테나를 먼저 배치하고 IMU를 그다음으로 둔다. 전날 대화의 배치 변경 방향을 후속 검토 기준으로 사용한다. C36 저장본 좌표를 변경안으로 잘못 인용한 위의 초기 Qi 검토를 정정했다.
- **제조사 근거** [Taoglas GGBLA.125.A Rev N](../sources/antenna-c16/Taoglas_GGBLA.125.A_RevN.pdf#page=4) 4쪽 및 §7·§11, [Johanson 2450AT18B0100001E Rev 5](../sources/antenna-c16/Johanson_2450AT18B0100001E_Rev5.pdf#page=3) 3쪽. GNSS는 긴 변 중앙 권장, BLE는 좌상단 모서리 평가기판 패턴을 기준으로 한다.
- **전날 제안 좌표** 100×62 mm PCB 좌상단 원점, 단위 mm. AE2 Wi-Fi/BLE (2.6,1.7) 유지, AE1 GNSS (50,약 2), U2 BNO086 (78,10), U1 RAK3112 (18,23)에서 기존 대비 180° 회전, U10 SE868SY-D (53.5,25) 부근. [H2 (96,26)](C36/mounting.csv)와 U2 중심 간 약 24 mm. 좌표는 배치 검토용이며 확정 치수가 아니다.
- **적용 상태** 2eedc6c의 PCB와 [Race_I2C 실장표](C36/main-Race_I2C.csv)는 변경 전이다. AE1은 아직 모서리용 풋프린트다. 중앙용 랜드·구리 제거 영역과 정합 회로를 먼저 대조하고 실제 배치 때 적용한다. 이번 정정은 검토 기록에만 반영했다.

### C36 · 2026-12-15 · 4층 메인보드 공통 DRC 설정

**범위** 100×62 mm 메인, FR-4 1.6 mm, 외층 완성 동박 1 oz급, 내층 0.5 oz급, 녹색 솔더마스크, 라우터 외형, 일반 관통 비아 양면 텐팅을 제안한다. 40×30 mm NMEA는 별도 2층 보드다. 사용자 승인으로 [설정 변경안](C36/main-4L-proposal.patch)을 메인 [프로젝트](../../sailing_device_main.kicad_pro)와 [사용자 규칙](../../sailing_device_main.kicad_dru)에 저장했다. 사용자 요청으로 적용 후 DRC 검사는 보류했다. 아래 수치는 적용 전 복사본 시험 결과다. 보드 형상·배치·J2 패드 및 NMEA 프로젝트는 변경하지 않았다.

**공식 제조 기준** 2026-12-15 열람. 웹페이지는 판본·쪽수가 없어 항목명으로 기록한다. 수치는 mm다.

| 항목 | [JLCPCB · Capabilities](https://jlcpcb.com/capabilities/Capabilities?type=1) | [한샘디지텍 · 작업사양정보 §1~3, 5, 13](https://hsdgt.com/order/information.html) |
|---|---|---|
| 선폭과 간격 | 다층 1 oz 0.09 / 0.09, 이종 넷 SMD 패드 간 0.15 | 일반 도금 전 원동박 0.5 oz일 때 0.10 / 0.10, 1 oz일 때 0.125 / 0.125 |
| 비아와 부품 홀 | 다층 1.6T 최소 비아 드릴 0.15, 0.20 이상 선호. 부품 PTH 링 0.20 권장 | 1.6T 최소 비아 0.20, 링 0.15 권장, 부품 홀 링 0.20 |
| 홀 가장자리에서 동박까지 | 내층 비아 0.20, 내층 부품 홀 0.30, NPTH와 트랙 0.20 | 내층 비기능 랜드 제거 후 홀과 도체 0.30 |
| 구리와 라우터 외형 간격 | 0.20 | 0.30 |
| 녹색 마스크 댐 | 0.10 | 0.10, 표면처리와 원동박 조건 확인 |
| 실크 높이 / 획 / 패드 이격 | 1.0 / 0.15 / 0.15 | 0.8 / 0.125 / 0.10 |

**현재 설정** 기본 신호 폭 0.15, 간격 0.20, 국부 허용 하한 0.15. U3·U8 패드 간 0.15와 U3 패드에서 인접 트랙까지 0.175는 기존 국부 규칙 유지. 기본 비아 외경 0.60 / 드릴 0.30, 최소 링 0.15. 홀과 다른 넷 동박은 0.30, 홀 가장자리 사이는 보수적으로 0.45 공통 적용(JLC 비아 간 0.20, 패드 홀 간 0.45). 라우터 외형 0.50. 실크 1.0 / 0.15 / 0.15. 마스크 개구와 이웃 동박 0.09, 전역 마스크 확장 0 유지. 개별 랜드 마스크 확장과 실제 댐 폭은 Gerber에서 별도 확인하고 CAM 중복 확장을 피한다. 후속 결정으로 기본 선폭 프리셋은 0.15·0.30·0.80만 남겼다. 초기 패치는 이 변경 전 이력이다.

**복사본 검사** KiCad 10.0.8 pcb drc, 구리 재채움, 전체 트랙 오류 검사. 원본은 미배선 499건 외 오류 0, 고립 구리 경고 3. 제안 설정은 미배선 499건 외 J2 홀 간격 오류 4, 경고 31(글자 높이 13, 획 13, 실크 이격 2, 기존 고립 구리 3). J2 내부 모든 홀에 0.30을 일괄 적용하면 8건이다. [GCT USB4105 도면 1쪽](../sources/usb-bias-sense-c22/usb4105.pdf)과 대조했다. 위치결정용 Ø0.65 NPTH 양쪽과 GND 패드 A1/B12·A12/B1의 실제 간격은 0.1944다. 4개 패드 번호가 두 위치에 겹친다. JLC의 NPTH 대 트랙 기준을 전면 패드에도 0.20으로 적용한 자체 검사이며 업체의 제조 거절을 뜻하지 않는다. J2 전면 내부 패드 한정 규칙을 기존 0.19에서 0.20으로 올렸다. 고정용 0.60×1.4 및 0.60×1.7 도금 슬롯은 한샘 일반 0.70보다 작아 특수 가공 여부를 확인한다.

**대안 실험** J2의 위 4개 패드 크기·위치와 홀은 고정하고 모서리 비율만 0.25에서 0.30 / 0.35로 바꾼 복사본은 각각 0.2010 / 0.2083으로 통과했다. 제조사 승인 형상이 아니며 원본 패드·라이브러리는 유지했다. 실제 적용 전 마스크·페이스트와 업체 CAM을 확인한다.

**적층과 임피던스** L1 부품·RF·신호, L2 연속 GND, L3 전원과 GND, L4 부품·신호. 안테나 제조사 구리 제거 영역을 지킨다. [Espressif ESP32-S3 PCB 가이드](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/pcb-layout-design.html) 기준 USB 차동 90 Ω ±10%, RF 급전 50 Ω 목표. [JLCPCB 적층표](https://jlcpcb.com/impedance) JLC04161H-2116의 L1~L2 유전체 0.1164, 7628은 0.2104다. 2116을 우선 후보로 검토한다. 한샘은 주문 적층과 유전율, 제어선 폭·간격 회신이 필요하다. 동일 거버의 양사 임피던스 호환은 미검증이며 RF·USB 선폭은 고정하지 않았다.


### C36 · 2026-12-15 · 메인 넷별 선폭과 배치 지침

**사용자 결정 및 적용** [메인 프로젝트](../../sailing_device_main.kicad_pro)에 기본 신호 0.15 mm, 분기 0.30 mm, 주 전원 0.80 mm를 저장했다. 비아 외경 0.60 / 드릴 0.30 mm 한 종류를 쓰고 필요한 곳에 병렬 비아와 국부 구리면을 쓴다. [넷별 목록](C36/main-net-widths.csv)은 실제 KiCad 클래스 배정 기준이다. KiCad 10.0.8에서 회로도 넷리스트와 PCB 클래스의 이름 및 폭을 대조했다. 일반 신호 92, 개별 전원과 GND 11, 주 전원과 스위칭 10, RF 15, USB 4로 총 132개다. 미사용 핀 48개를 제외했다. 배치·배선·구리면 변경 및 DRC 실행은 하지 않았다.

**적용 한계** [KiCad 10 PCB Editor, Net classes](https://docs.kicad.org/10.0/en/pcbnew/pcbnew.html)에서 넷클래스 선폭은 라우터 기본값이다. 필요한 구간은 수동으로 폭을 변경한다. RF와 USB는 TBD 클래스로 분리했으며 기존 0.20 mm, 차동 간격 0.25 mm는 임시값이다. 표에는 미확정 폭을 비워 두었다. 정합 회로 변경 후 자동 생성된 Net-(...) 이름을 재대조한다.

- **주 전원** [TI TPS63070 SLVSC58B 32쪽 §11](../sources/support-circuits-2026-12-06/TPS63070.pdf#page=32)과 [TPS22918 SLVSD76C 20~21쪽](https://www.ti.com/lit/gpn/tps22918#page=20)을 적용한다. U8 옆에 0603 입력 C26과 출력 C29, L1을 먼저 붙인다. R34·R35는 FB 핀 가까이 두고 제어 GND와 전력 리턴은 IC 접지 근처에서 합친다. L2 기준면을 자르지 않는다. SYS_RAW와 3V3_AON, U27 입출력은 짧고 넓게 한다. 인덕터 양쪽 스위칭 노드는 큰 면으로 퍼뜨리지 않는다. 0.80 mm가 패드보다 넓으면 핀에서 짧게 줄이고 주 경로를 넓힌다.
- **전류 측정** [TI INA190-Q1 SBOS871A 3, 27~28쪽 그림 10-2](https://www.ti.com/lit/ds/symlink/ina190-q1.pdf#page=27). 3V3_SW에서 R117을 거쳐 +3V3 면으로 전류가 흐른다. R117.1 → U29.7(IN+), R117.2 → U29.8(IN−) 측정선은 각 패드에서 별도로 0.15 mm로 짧게 인출한다. 전원면이나 리턴 전류가 두 측정선을 지름길로 쓰지 않도록 한다. C86은 U29 전원에 붙인다.
- **센서** [CEVA BNO08X v1.17 54·58쪽](../sources/selected-parts-2026-12-06/BNO08X-v1.17.pdf#page=54)이 참조하는 [Bosch HS000 Rev 1.0 §3.4](https://www.bosch-sensortec.com/media/boschsensortec/downloads/handling_soldering_mounting_instructions/bst-bno055-hs000.pdf#page=15)를 참고한다. 우상단 U2에서 변동 전류 경로·인덕터·자성 나사를 멀리 둔다. C5·C7과 C9, Y1을 가깝게 배치한다. [BMP581 DS004-13 69쪽 §8.2](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp581-ds004.pdf#page=69) 기준 U30 하부의 배선·비아와 센서 몸체에 닿는 마스크를 피한다. 압력 포트는 개방한다.
- **RF** [Taoglas Rev N 26~27쪽](../sources/antenna-c16/Taoglas_GGBLA.125.A_RevN.pdf#page=26) 중앙 배치 AE1은 15×9.8 mm 전층 금지 영역에서 지정 패턴만 허용한다. [Johanson Rev 5 3쪽](../sources/antenna-c16/Johanson_2450AT18B0100001E_Rev5.pdf#page=3) AE2는 좌상단 6.5×6.5 mm 영역과 주변 접지 비아를 기준으로 한다. [RAK3112 RF 지침](https://docs.rakwireless.com/product-categories/wisduo/rak3112-module/datasheet/)에 따라 급전은 50 Ω, 접지 리턴은 열완화 없이 직결하고 스위칭 노드를 피한다. [TI TPS7A20 SBVS338H 31쪽 §7.4](../sources/TI_TPS7A20.pdf#page=31) 기준 U11 입력 C35와 출력 C36을 가까이 둔다. AE1 중앙용 랜드 전환, 기존 모서리 금지 영역 이동과 L3 GNSS 전원면 조정은 다음 배치 때 함께 진행한다.

### C36 · 2026-12-15 · 배선 전 재검토

**검토 범위** 2eedc6c와 작업 중인 메인 규칙 적용본. 사용자 요청에 따라 DRC는 실행하지 않았다. 원본 CAD와 실장표는 그대로다. 아래 권고는 적용 전이다.

- **연결 대조** KiCad 10.0.8 복사본에서 두 회로도의 XML 넷리스트를 새로 내보내 PCB의 참조번호·핀 번호별 넷과 대조했다. 메인 704핀, NMEA 58핀 일치. 외장 BT1의 두 핀과 전기 연결 없는 MP 고정 패드는 제외하고 NC 이름의 슬래시 이스케이프를 정규화했다. 선택 실장 전 NC 이외 한 핀짜리 넷은 없었다. J17/J18의 1~6번은 NMEA_ISO_5V, GND, CAN_TX, CAN_RX, GND, +3V3으로 일치한다. 실제 배선 완료를 뜻하지 않는다.
- **선폭 적용** 메인 유효 넷 132개의 클래스와 라우터 기본 폭이 [목록](C36/main-net-widths.csv)과 일치한다. 별도 2층 NMEA는 최소·기본 폭 0.20 mm, 개별 클래스 배정 없음. U8 스위칭 핀 9·11과 10번 PGND의 중심 간격은 0.50 mm, 패드 폭은 0.35 mm다. 패드 중심에서 평행하게 출발하는 경우 0.20 mm 이격을 두면 최대 폭은 2×(0.50−0.175−0.20) = 0.25 mm다. 0.80 mm를 중앙부터 적용하지 말고 패드 밖에서 즉시 넓힌다. U3은 0.40 mm 피치, 패드 폭 0.25 mm, 국부 패드-배선 간격 0.175 mm이므로 같은 계산으로 최대 0.20 mm다. 0.15 mm로 짧게 빼고 넓힌다. 이는 실제 랜드 치수에 따른 기하 계산이다.
- **USB** J2 A7/B7·U21 1/6 → R103 → U1.2, J2 A6/B6·U21 3/4 → R104 → U1.3의 극성이 맞다. [KiCad 10 PCB Editor, Routing differential pairs](https://docs.kicad.org/10.0/en/pcbnew/pcbnew.html)에서는 P/N 또는 +/- 접미사를 쓴다. 10.0.8의 DpCoupledNet에서 USB_DM/DP와 MCU_DM/DP 모두 상대 넷이 없었다. 임시 PCB에서 USB_DM→USB_DN, MCU_DM→MCU_DN으로만 변경하니 두 쌍 모두 양방향 인식됐다. 적용 시 회로도·보드와 프로젝트 패턴 및 넷 목록을 동기화한다. J2의 0.1944 mm 간격은 앞선 복사본 결과다.
- **GNSS** [Taoglas SPE-19-8-045-N §7.2](../sources/antenna-c16/Taoglas_GGBLA.125.A_RevN.pdf#page=23)와 [§11.12](../sources/antenna-c16/Taoglas_GGBLA.125.A_RevN.pdf#page=56), PDF 23·56쪽. 현 모서리 예제의 안테나 병렬 L2 3.9 nH, 직렬 C71 10 pF, 병렬 C72 4.3 pF, 직렬 C73 47 pF는 중앙 예제에서 각각 1.2 pF, 3.9 pF, 개방, 0 Ω에 대응한다. R85·R86은 양쪽 모두 0 Ω이다. 중앙 전환 시 부품 종류·참조번호와 기존 R43 선택 자리를 함께 검토한다. 제조사 0402 예시이며 프로젝트의 0603 실측 정합값은 미확정이다. 전층 15×9.8 mm 영역과 L3 1.8 V 면을 재배치하고 +3V3 면보다 우선하도록 명시한다. 현재 두 면의 숫자 우선순위는 2로 같고 현 KiCad 판정은 1.8 V가 우선이다.
- **배치** AE1 중앙 후보에 U2와 Y1 등이 있다. U2 우상단 후보 (78,10)에는 앞면 R47, 뒷면 U12가 있다. U1 (18,23) 180° 후보에는 USB·UART 저항, U10 (53.5,25) 후보에는 Q8이 있다. 모두 다음 배치 시 이동 대상이다. U30은 [Bosch DS004-13 69쪽](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp581-ds004.pdf#page=69) 기준 하부 배선을 피한다. 현 금지 영역은 앞면 비아와 구리 채움만 막고 트랙은 허용한다. U1의 PCB 설명에 옛 IPEX 문구가 남았다. 실제 품번은 [RAK3112-9-SM-NI, 핀 표](https://docs.rakwireless.com/product-categories/wisduo/rak3112-module/datasheet/) 기준이며 RF 15·37은 각각 Wi-Fi와 LoRa로 연결되어 있다.
- **실장** C36 메인 네 예시의 Q6/D13, R33/R100/C81 및 BNO 모드별 저항 조합이 의도와 맞는다. 코치 예시도 R43 연결, R81·R94 개방으로 내장 GNSS가 기본이다. 3.3 V 급전 외장 안테나 사용 시 R43 개방, R81·R94 연결과 U10 LNA_EN 동작을 확인한다. C57·C58은 튜닝 전 개방으로 BOM 제외다. R114는 네 예시 모두 실장 상태다. [TI TPL5010 SNAS651A 4·10·14쪽](https://www.ti.com/lit/ds/symlink/tpl5010.pdf#page=14) 기준 R111 22 kΩ은 약 1분이다. [초기 시동 절차](C34/README.md)에 따라 GPIO9 DONE 펌웨어 검증 전에는 R114를 비운다. 실제 실장은 사용자가 결정한다.

### C36 · 2026-12-15 · 재검토 후 두 프로젝트에 반영

**사용자 결정** 앞 절의 수정안과 선폭 기준을 두 프로젝트에 적용한다. 회로 공유본에는 선택 부품을 모두 표시한다. 실제 실장 여부는 사용자가 정한다. DRC는 보류한다.

**원문과 적용** [Taoglas SPE-19-8-045-N §7.2~7.7, PDF 23~27쪽](../sources/antenna-c16/Taoglas_GGBLA.125.A_RevN.pdf#page=23)의 중앙 참조 기판을 기준으로 AE1 전용 Centre 풋프린트를 추가했다. 구리 중앙 6.10×2.90 mm, 급전 1.30 mm 폭, 양쪽 FTE는 대칭이다. 페이스트는 본체 아래 세 곳, 마스크 확장은 0.10 mm다. 전면 동박 시작을 외곽에서 0.50 mm로 잡고 폭 15 mm, 깊이 9.8 mm에 상단 여백 0.50 mm를 더해 하단 10.30 mm까지 금지 구역으로 설정했다. 전면은 패드와 지정 연결만 허용하는 설계 의도이며 트랙 자동 차단은 내층과 뒷면에 적용된다. 기존 Corner 라이브러리는 보존했다. 제조사 예제는 0402, 현재는 수동 조정을 위한 0603이다.

- L2 → C90 1.2 pF는 C74와 같은 품번이다. C71은 [Murata GQM1875C2E3R9BB12D, 3.9 pF C0G 0603](https://www.digikey.kr/en/products/detail/murata-electronics/GQM1875C2E3R9BB12D/5333099)이다. C72는 첫 정합 시 개방하고 C73 → R119는 R85·R86과 같은 Panasonic 0 Ω이다. R43/R81의 내장·외장 선택 기능 및 C49는 유지한다. 구매 이력은 변경하지 않았다.
- **배치 판단** 보드 좌상단 기준 mm. AE2 (2.6,1.7), AE1 (50,1.95), U2 (78,10), U1 (18,23) 180°. U10은 0603 정합 및 J14 선택 회로 공간에 맞춰 (47.1,30.8) −90°에 두었다. U2 뒤 20×22 mm는 부품을 비우고 L2 접지면은 유지했다. LED 네 쌍은 우측 세로, J10·J16은 좌측 하단, 배터리 측정부는 ADC 근처 뒷면이다. L3 우선순위는 GNSS 1.8 V 4, SYS_RAW 3, 주 3.3 V 2, 잔여 GND 0이다. 기존 구리 채움 캐시는 제거했다. 배선 후 다시 채운다.
- **국부 조정** 앞 절의 [GCT 도면](../sources/usb-bias-sense-c22/usb4105.pdf) 대조와 복사본 결과에 따라 J2 A1/B12·A12/B1 둥근 모서리 비율을 0.35로 바꿨다. 패드 중심·외형 치수·홀은 그대로다. 기존 시험의 예상 0.2083 mm는 이번 제작 검증값이 아니다. U30은 [Bosch DS004-13 69쪽](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp581-ds004.pdf#page=69)에 따라 패드 사이 중앙 1.14×1.14 mm에 F.Cu 트랙 금지 영역을 추가했다. 패드는 바깥쪽으로 인출한다. U1은 NI 설명으로 맞췄다.
- **선폭과 확인** [메인](C36/main-net-widths.csv) 132개와 [2층 NMEA](C36/nmea-net-widths.csv) 13개 넷을 KiCad 10.0.8에서 다시 읽어 회로도·보드·표의 클래스와 폭을 대조했다. NMEA 두 접지와 실드는 별도 넷이며 공통 폭만 적용했다. 시스템·버스 절연 경계와 NMEA PCB 형상은 유지했다. 메인 USB_DN/DP와 MCU_DN/DP 두 쌍은 양방향 인식을 확인했다. 양쪽 보드의 전기 핀 704+58개, 부품값과 풋프린트가 회로도와 맞는다. 배치도는 부품 경계 기준이다. 배선과 비아는 0개다. RF·USB에 들어 있는 숫자는 임시값이며 적층 확정, 전원 인출 폭 조정, 정합 실측 및 최종 검증이 필요하다.

### C36 · 2026-12-15 · PCB 스냅 그리드 조사

**표준 원문** [IPC-2221C 2023년 12월 공식 목차](https://www.electronics.org/TOC/IPC-2221C-TOC.pdf#page=3)는 §5.4.2.1 Grid Systems와 §5.4.2.2 Gridless Systems를 44~45쪽에 둔다. C판 본문의 수치 규정은 미확인이다. [IPC-2221B 2012년 11월](https://studylib.net/doc/28567332/ipc-2221b) §5.4.2 45~46쪽은 제조·검사에 맞춰 그리드 사용 여부를 정하며 대표 위치 단위로 관통형 0.5 mm, 표면실장 0.05 mm의 배수를 든다. §8.1.2 74쪽의 0.5 mm 우선, 필요시 0.05 mm 권고는 부품 배치에 해당한다. [IEC 60097 제4판](https://webstore.iec.ch/en/publication/733)은 부품과 기판의 접속 위치 호환에 관한 것으로 2016-12-30 철회됐다. [국내 KS C IEC 60097](https://www.kssn.net/search/stddetail.do?itemNo=K001010131396)의 폐지일은 인용표준 목록상 2013-12-18이다.

**적용 사례** [MicroPython PYBv11b 도면 2쪽 DESIGN RULES](https://micropython.org/resources/PYBv11.pdf#page=2)는 외곽·커넥터 1.27 mm, 부품 0.25 mm, 배선 0.05 mm, 최소 선폭·간격 각각 0.15 mm로 구분한다. [Jefferson Lab EE CAD Guidelines 6쪽](https://www.jlab.org/eng/eecad/pdf/eecad_guidelines.pdf#page=6)은 가능하면 SMD 배치·배선 모두 5 mil 이상을 권한다.

**설계 판단과 정정** 0.05 mm가 배선에 지나치게 세밀하다는 단정은 철회한다. 메인·NMEA 일반 신호 0.15 mm와 간격 0.20 mm에서 수평·수직 평행선의 최소 중심 간격은 0.35 mm로 0.05 mm 7칸이다. 일반 부품 0.25 mm, 배선 0.05 mm를 제안한다. RAK3112의 핀 피치 하나로 전체 그리드를 정하지 않는다. 제조사 랜드 및 기구 치수를 우선한다.

**사용자 결정** 표준과 사례 조사만 요청했다. 그리드 미확정, CAD 설정 변경 및 DRC 실행 없음.

### C36 · 2026-12-15 · PCB 작업 그리드 확정

**사용자 결정** 메인과 NMEA 모두 주요 모듈 배치 0.5 mm, 일반 배치 0.25 mm, 정밀 배치 0.1 mm, 배선 0.05 mm를 사용한다. 앞 절의 미확정 상태를 갱신한다.

**근거와 적용** [KiCad 10 PCB Editor, Grid settings](https://docs.kicad.org/10.0/en/pcbnew/pcbnew.html#grid_settings)와 [10.0 PCB_GRID_HELPER의 항목별 선택](https://github.com/KiCad/kicad-source-mirror/blob/10.0/pcbnew/tools/pcb_grid_helper.cpp#L950-L1032)을 대조했다. 이 Mac의 PCB 편집기 공통 설정 pcbnew.json에서 시작 그리드 0.25 mm, 빠른 그리드 1과 2에 각각 0.5 mm와 0.1 mm를 저장했다. 부품은 활성 그리드를 따르며 트랙과 비아는 0.05 mm로 재정의했다. 설정 파일을 다시 읽어 확인했다. 보드·프로젝트·회로도 변경 및 DRC 실행 없음.

### C36 · 2026-12-15 · 중앙 하단을 비운 메인 외곽 검토

**사용자 제안과 상태** 좌하단 전원, 우하단 부저, 하단 중앙 Qi 대안을 비교했다. 형상과 수신기 미확정. PCB와 실장표는 변경하지 않았다.

**근거와 사례** [Adafruit 1901 Technical Details](https://www.adafruit.com/product/1901) 웹 사양은 지지판 48×32 mm, 코일 40×29 mm다. 2021-01-13 변경 공지가 있어 수신 회로 기판과 배선까지 포함한 외곽은 실물 확인이 필요하다. 위에 기록한 TI SLVSC58B 32쪽 §11과 NXP AN4247 §3의 전원 루프와 자력계 이격 원칙을 적용했다.

**계산과 판단** 메인 좌상단 기준 mm. 상단 100×50에 아래로 좌측 19×24, 우측 27×24를 연장한다는 가정이다. U2 (78,10) 유지, L1을 (46.3,47)에서 (6,62)로 옮기면 평면상 중심 거리가 48.7에서 88.8로 증가한다. Qi 패널 중심을 (46,72)에 고정하면 U2와 69.8로 동일하다. 54 폭 개구에 패널 양쪽 3, 위 6 여유는 기구 계산이며 자기 간섭 보증값이 아니다. J10·J16과 좌측 LoRa 안테나의 전원 잡음, J2·J5·J6·J9 탈착 공간, 수신 PCB와 18650 여유 및 고정홀 재배치를 확인해야 한다. 코치보트는 별도 NMEA 보드를 하부 공간에 둔다.

### C36 · 2026-12-15 · Qi 수신기 영구자석과 자성 시트

**근거** [WPC Qi v1.3 Introduction 9쪽 그림 6](https://www.wirelesspowerconsortium.com/media/cd4ljryt/qi-v13-introduction.pdf#page=9)과 [WPC 2023-11-13 발표 1쪽](https://www.wirelesspowerconsortium.com/media/2vebz55l/qi2-certification-rolls-out-news-release-11132023.pdf#page=1)은 유도 충전 원리와 MPP 자석 정렬을 구분한다. [Würth ANP016 2013-10-15 4쪽](https://www.we-online.com/components/media/o109045v410%20ANP016c%20EN.pdf#page=4)의 수신 코일 뒤 페라이트 시트는 자속을 유도한다.
**제품 및 판단** [Adafruit 1901](https://www.adafruit.com/product/1901)은 코일과 후면판 치수를 제공하지만 후면판 재질과 정렬용 영구자석 유무는 명시하지 않는다. 경기정은 자석·철제 정렬 링 없는 조합과 플라스틱 가이드를 권장한다. 도크에서 떨어져 무전원 수신 모듈 부착 전후 같은 자세의 8방위 헤딩을 비교한다. 사용자 질문에 대한 검토로 수신부는 미확정이다.

### C36 · 2026-12-15 · 고정 자석과 자력계의 공존

**사례와 원문** [Apple iPhone 15 사양](https://support.apple.com/en-us/111831)에는 MagSafe 자석 배열·정렬 자석과 디지털 나침반이 함께 명시된다. [Apple Core Motion magneticField](https://developer.apple.com/documentation/coremotion/cmmagnetometerdata/magneticfield)는 기기 자체가 만드는 편차를 보정한 값과 원시값을 구분한다. 웹 문서이며 MagSafe 개별 보정 절차는 공개하지 않는다. [CEVA BNO08X v1.17 31·38쪽](../sources/selected-parts-2026-12-06/BNO08X-v1.17.pdf#page=38)은 자석과 자성체에 의한 왜곡을 동적으로 보정할 수 있다고 설명한다.
**판단** 고정 자석까지 일괄 배제할 필요는 없다. 센서 포화 여부와 최종 조립·보정 후 도크 분리 상태의 방위별 오차를 확인한다. 자석 추가 결정은 없다.

### C36 · 2026-12-15 · 충전 전 자력계 보정값 유지 검토

**원문** [BNO08X 1000-3927 v1.17 38~39쪽 §3.1.6, §3.2, §3.4](https://www.ceva-ip.com/wp-content/uploads/BNO080_085-Datasheet.pdf#page=38)상 I²C와 UART-SHTP는 자력계 동적 보정이 기본 활성이다. 자세 변화가 보정 기회를 제공한다. 5초는 RAM 기록 간격이다. 일반 리셋 때 RAM의 마지막 보정값이 FRS에 저장될 수 있다. [SH-2 1000-3625 v1.2 §6.4.6~8, PDF 50~52쪽](https://cdn.sparkfun.com/assets/4/d/9/3/8/SH-2-Reference-Manual-v1.2.pdf#page=50)은 DCD 저장, 센서별 동적 보정 제어와 주기적 저장을 구분한다.
**사용자 전제와 제안** 충전 중에는 헤딩을 쓰지 않는다. 도크에서 떨어진 정상 상태의 양호한 보정값을 미리 저장하고, 충전 대기 중 자력계 보정 갱신을 끈다. 충전 중 재부팅 시 설정을 다시 적용한다. P04·P05만으로 물리 분리가 확인되지 않으므로 운항 시작 때 다시 활성화하고 Rotation Vector 정확도를 확인한다. 펌웨어 구현 및 실기 검증 전이다.

### C36 · 2026-12-15 · 경기 중 자력계 보정 갱신을 끄는 대안

**사례와 근거** [CEVA 1000-4044 v1.6 §1~1.1, PDF 2쪽](https://www.ceva-ip.com/wp-content/uploads/2019/09/BNO080-BNO085-Sesnor-Calibration-Procedure.pdf#page=2)은 최종 조립 후 개별 보정과 DCD 저장을 설명한다. 동작 중 튐을 줄이기 위해 자동 보정을 끄는 예는 AR/VR 대상이다. [BNO08X v1.17 §3.1.1, 37쪽](https://www.ceva-ip.com/wp-content/uploads/BNO080_085-Datasheet.pdf#page=37)상 보정 활성화 설정은 리셋 후 유지되지 않는다.
**설계 제안** 앞 절에서 제안한 운항 시작 시 자동 재활성화를 보류한다. 장착 위치가 일정한 경기정은 보정 모드에서만 자력계 보정을 갱신하고 검증한 DCD를 저장한다. 부팅·센서 리셋 후 자력계 보정 갱신을 끄되 Rotation Vector는 유지한다. 설치 환경 변화 시 재검증한다. 실제 방위 오차와 순간 변화량은 두 방식의 비교 시험 전이며 사용자 확정·구현 전이다.

### C36 · 2026-12-15 · 별도 도크 없이 USB-C 포고 케이블 사용 검토

**사용자 제안** 경기정 35대에 기성 USB-C 포고 충전 연결부를 지급하는 방안이다. 방식과 구매는 미확정이다.
**사례** [KINPOGO](https://kinpogo.com/2-pin-magnetic-charging-cable/)는 원형 8.5 mm, 2 A, IP67, USB-C 옵션을 제시한다. 주문형으로 35세트 가격과 기기 측 자석은 확인되지 않았다. [QH 2핀 원형 세트](https://www.made-in-china.com/showroom/caf466d7ed37997a/product-detailpQdRLjPxVEcu/China-2-Pin-Round-Magnetic-Cable-Connector.html)는 암수 양쪽 자석을 명시하며 MOQ 1, 표시가 US$3.75~4.00이다. USB-C 사양·방수 등급은 불명이다. [USB-C 암단자형 어댑터](https://dipscout.com/product/magnetic-pogopin-charging-adapter-typec-female-to-7-62mm-2pin-4pin-connector-for-smart-wat-i3256812923754519)는 7.62 mm 2·4핀 선택형의 12월 3일 가격 추적값 US$1.93으로 기기 접점 포함 견적이 아니다. 모두 웹 문서다.
**설계 판단** 현 J6 1번 안정화 5 V, 2번 GND, D9 뒤 U7 충전 경로를 쓴다. [TI USB Type-C 가이드 17쪽](https://www.ti.com/lit/eb/slyy228/slyy228.pdf#page=17)의 CC 싱크 감지를 외부 케이블 또는 어댑터가 처리하는지 확인한다. USB-C 양방향 5 V 출력과 접점 극성, 단락 보호, 기기 쪽 자석 성분과 헤딩 변화, 해수 부식·실링 시험이 필요하다. 케이블과 본체 접점, 가공·밀봉·검사 추가비를 앞 절 Qi 비용과 같은 조건에서 비교한다. CAD 변경 없음.

### C36 · 2026-12-15 · 2핀 포고 상대 접점 치수

**확인한 사례** [Cablecc UC-150-TC002 판매 사양](https://www.newegg.com/p/181-013X-00764)은 USB-C 입력, 5 V 최대 1 A, 2핀 전원형 접점 중심 간격 7.62 mm를 기재한다. 앞 절 가격 추적 제품과 동일 형번인지는 불명이다. [KINPOGO](https://kinpogo.com/2-pin-magnetic-charging-cable/)의 1.50 mm와 3.25 mm는 서로 다른 모델의 피치, Ø8.50 mm는 원형 모델의 지름이다. [QH 원형 세트](https://www.connectors-cables.com/cable/2-pin-round-magnetic-cable-connector/)는 양쪽 자석과 주문 사양을 명시한다. 모두 웹 자료이며 본체 케이스 가공 치수는 미확인이다.
**판단** [KINPOGO 호환 지침](https://kinpogo.com/?p=1376)에 따라 피치, 헤드와 접점 크기, 작동 높이, 전기 극성, 자석 배치 및 극성을 결합 상태에서 대조한다. 7.62 mm형은 중심선 기준 ±3.81 mm이며 Yokowo 2.5 mm 패드와 호환되지 않는다. 방향키로 역방향 접촉을 막고 스프링 작동 높이를 단턱으로 결정한다. 기기 쪽 상대품과 밀봉 도면이 확보된 조합을 우선한다. 사용자 확정 및 기구 가공 없음.

### C36 · 2026-12-15 · 알리익스프레스 원형 USB-C 충전 세트

**판매 사례** [알리 한국 상품 1005003191740861](https://ko.aliexpress.com/item/1005003191740861.html)에서 90 Type C F Wire 선택 시 사진에 MG0140 90도 수단자 USB-C 1 m와 전선 달린 암단자가 명시된다. 원가 표시 4,893원, 상품 전체 191개 판매, 평점 5.0 리뷰 3개. [RTLECS 매장](https://ko.aliexpress.com/store/900038) 긍정 97.3%, 팔로워 2,972명. 옵션별 판매량, 수량 할인과 배송비, 전체 시장 순위는 미확인이다. [YipDeal](https://yipdeal.com/p/1005003191740861)의 230개와 달라 알리 직접 표시값을 우선했다.
**제조사 근거** [RTLECS MG0140](https://rtlecs.com/Products_22/77.html) 웹 문서 Notes (Male) 1~3절. 원형 지름 4 mm, 1 Pole, 수단자 NdFeB, 2 A, 12 V 정격. 위 자료 모두 웹 페이지로 판본과 쪽수 없음.
**설계 판단** 4 mm는 케이스 타공 치수가 아니다. J6에는 안정화 5 V만 인가한다. 기기측 암단자 자석 유무와 BNO086 영향, 접점 극성, USB-C 전원 동작, 해수 방수와 부식은 시제품 확인이 필요하다. 사용자 선정 및 구매 미확정.

### C36 · 2026-12-15 · 경기정 충전 방식별 추가 부품비

**근거와 사례** 5쪽 main_battery와 C36 main-Race_I2C의 J2·J6·U7을 대조했다. [Amphenol 12402484XX12A Rev.1, 2024-10-30, 2/3쪽](https://cdn.amphenol-cs.com/media/wysiwyg/files/drawing/12402484e512a.pdf#page=2) 16핀 IPX8, 실링 접착제, PCB·패널 도면. [Heyco Hole Plugs 18쪽](https://www.heyco.com/wp-content/uploads/2024/08/Hole_Plugs_broch.pdf#page=18)의 3584B M20은 일체형 밀봉 링이 있는 구멍 마개다. 반복 충전용 사용 수명은 미확인이다. [Apple 젖은 충전 단자의 부식 주의 사례](https://support.apple.com/ko-kr/102643)는 완제품 안내이며 본 장치 시험값이 아니다.
**비교 계산** DigiKey 한국 웹 표시 25개 구간 단가. [USB4105-GF-A-120](https://www.digikey.kr/en/products/detail/gct/USB4105-GF-A-120/14559044) 912.64원 대비 [12402484E512A](https://www.digikey.kr/en/products/detail/amphenol-icc-commercial-products/12402484E512A/26246984) 2,439.48원으로 교체 시 35대 추가 53,439원. 기존품과 [3584B](https://www.digikey.kr/en/products/detail/heyco-products-corporation/3584B/15906886) 사용 시 추가 38,980원. 위 MG0140 세트 35개는 171,255원이다. 기존 USB-C 전원과 일반 케이블 보유 가정. 가공·실링·조립·시험·설계비 및 배송·세금 제외.
**판단** 새 보드라면 방수 J2 하나로 충전과 디버깅을 겸하는 안을 우선 비교한다. 추가 가공과 설계비가 포고 대비 총 117,816원보다 커지면 이점이 사라진다. 풋프린트와 위치 변경, 케이스 접합부 별도 밀봉 및 누수·염수 시험 필요. 마개는 가공 깊이와 플러그 간섭, 재밀봉 불량 가능성을 고려한다. 사용자 선정·CAD 변경 없음.

### C36 · 2026-12-15 · 원형 2핀 포고 충전용 공급처 추가 비교

**제조사 자료** [KINPOGO Circular 2 Pin Magnetic Charging Cable](https://kinpogo.com/2-pin-magnetic-charging-cable/)은 Ø8.50 mm, 2 A, USB-C 선택, IP67, 48시간 염수분무, 1만 회 이상을 예시 사양으로 제시하며 상대 커넥터 공급이 가능하다. 케이블 분리 상태에서 기기측 실링이 성립하는지와 35세트 가격은 미확인이다. [GOOD-LINK](https://www.szgood-link.com/pogo-pin-connector/magnetic-charging-pogo-pin-360-connector.html)는 8~10 mm 원형 2핀 암수와 Type-C 형태를 소개하나 표의 전류와 예시가 달라 도면별 확인이 필요하다. [Yuzhan](https://www.pogopinconnectors.com/round-magnetic-charging-cables/68741513.html)은 최소 1개, 기본 USB-A다. 모두 웹 상품 자료로 쪽수와 판본 없음.
**가격 사례** [SUNMON 901-00005](https://smeconn.com/product/2pin-round-pogo-pin-magnetic-cable/) 1 m 전선 끝단 케이블 $1.09~1.53과 [904-00002](https://smeconn.com/product/custom-2-pin-waterproof-magnetic-connectors/) PCB용 암단자 $0.78~1.09의 단순 합산 $1.87~2.62다. 기기측 N52 자석이 명시된다. [皓月实业 타오바오 가격 추적](https://www.taouq.com/id-VrOkmMk6F6tw52DDm4vU2kkTvtV-WkRwwpuQDpP60vGTdo/) Ø8 mm 표시 4.50위안은 옵션 구성이 미상이다. 모두 USB-C 완성품 35세트 견적으로 쓸 수 없다.
**판단** J6용 5 V, USB-C 수플러그, 전선 달린 장비측 암단자와 실링 도면, 미결합 방수, 자석 유무 조건으로 비교한다. MG0140 기준가 대비 같은 조건의 총비용을 확인하기 전 최저가 및 납품처 미확정. 견적 요청 발송·구매·설계 변경 없음.

### C36 · 2026-12-15 · KINPOGO 직접 결제 가능 여부

**사용자 조건** 판매자 견적 없이 온라인으로 주문 가능한 제품을 우선한다.
**근거와 판단** [KINPOGO 원형 2핀 8.50 mm 제품 안내](https://kinpogo.com/2-pin-magnetic-charging-cable/)와 [한국어 공식 사이트](https://kinpogo.com/ko/)는 샘플 및 견적 요청을 제공한다. 웹 자료로 판본과 쪽수 없음. USB-C 케이블과 암단자가 포함된 세트의 가격·장바구니·결제 가능한 유통처를 확인하지 못했다. 즉시 구매 후보에서는 제외한다. RTLECS MG0140은 별도 규격이다.

### C36 · 2026-12-15 · 경기정 포고 충전 채택과 도크 개발 시점

**사용자 결정** 경기정 모듈은 포고 접점으로 충전한다. 첫 단계는 기성 USB-C 포고 케이블을 사용하고, 전용 충전 도크는 레이스 운영 시스템 단계에서 개발한다. 이번 경기정 구성에서 Qi 수신부는 사용하지 않는다.

**설계 반영 기준** 본체 충전 접점은 전원 전용으로 J6의 안정화 5 V와 GND에 연결한다. 기존 U7 TP4054와 개발용 J2는 유지한다. RTLECS MG0140의 90 Type C F Wire는 1순위 후보이며 부품 확정 전이다. 샘플에서 충전 극성, 접촉 안정성, 분리 시 본체 방수, BNO086 헤딩 영향을 확인한다. 추후 같은 접점을 도크에서 쓸 수 있도록 케이스 설계 시 접점 중심 위치·높이·극성 및 도크 접근 공간을 기록한다. 이번 결정은 회로도·PCB 변경이나 발주를 포함하지 않는다.

### C36 · 2026-12-15 · USB 2.0 통신용 기성 4핀 포고 구매 사례

**제조사 자료** [Seeed 100082287](https://www.seeedstudio.com/SenseCAP-T1000-E-Magnetic-Pogo-Pin-to-USB-C-Charging-Data-Adapter-7-62mm-4Pin-p-6829.html) Specification, Hardware Overview, Part List 기준 T1000-E용 USB-C 소켓형 5 V 1 A 어댑터. 제조사 그림 순서 1=5 V, 2=D−, 3=D+, 4=GND. 어댑터 1개 구성으로 케이블과 기기측 접점은 별도다. [Seeed 114993534](https://www.seeedstudio.com/Card-Tracker-T1000-E-Charger-Accessory-p-6263.html)는 USB-C 입력 6대 충전용이며 2.5 mm 피치 표기, 전체 최대 2 A, USB 허브 기능 미확인이다. 100082287 상품명의 7.62 mm를 접점당 피치로 해석하지 않는다. [Adafruit 5412](https://www.adafruit.com/product/5412)는 반대편 단자까지 포함한 USB-A 4핀 데이터 케이블이다. 웹 자료로 판본·쪽수 없음.

**판매 페이지 화면** 100082287 직영몰 중국 창고 100개 이상 US$3.50, [마우저 713-100082287](https://www.mouser.kr/ko/ProductDetail/Seeed-Studio/100082287?qs=LnCj936TGbWIkWAviaRE9g%3D%3D) 0개 발주 중 12개. [디지키 1528-5412-ND](https://www.digikey.kr/en/products/detail/adafruit-industries-llc/5412/24639132) 0개, Adafruit 직영 11개 US$4.95. 재고는 조회 시점 기준이다.

**판단** 현 J6는 전원 전용이다. 4핀 데이터형 도입 시 J2·U21 경로와 중복 연결되지 않도록 설계하고 본체 접점 중심 거리와 자석 극성·방수·헤딩 영향을 실측한다. 구매 가능성 검토이며 사용자 변경 결정, CAD 변경, 발주 없음.

**C36 · 2026-12-15 · Seeed 상대 접점 재확인** [100082287 제조사 PDF 5쪽 Hardware Overview](https://files.seeedstudio.com/Bazaar/product_pdf/100082287.pdf#page=5)와 [T1000-E 공식 설명](https://wiki.seeedstudio.com/t1000_e_intro/)은 트래커 본체의 4접점을 보여준다. 위 직영몰 Part List는 어댑터 1개다. 본체측 접점 부품을 별매하거나 동봉하는 Seeed 주문 품번은 공개 판매 목록에서 확인되지 않았다. 타사 상대품 호환도 미확인이다.

### C36 · 2026-12-15 · 경기정 1차 시제품 RTLECS 선정

**사용자 결정** 4핀 통신형 비교 후 경기정 시제품은 RTLECS 포고 충전으로 진행한다. Qi 수신기·코일을 제외하고 전용 도크는 레이스 운영 시스템 단계로 미룬다.

**적용 기준** 앞서 검토한 [MG0140 90 Type C F Wire](https://ko.aliexpress.com/item/1005003191740861.html)를 1차 기준으로 삼는다. 케이스의 전선형 암단자에서 J6 1번으로 안정화 5 V, 2번으로 GND를 연결한다. 기존 U7 TP4054와 USB 통신용 J2를 유지한다. C36 5쪽과 Race_I2C 실장표의 J6 표기는 기존 공용 입력명이다. PCB 배치에 Qi 공간을 예약하지 않는다. 양산 전 샘플로 극성·접촉·방수·BNO086 헤딩 영향을 검증한다. CAD 변경과 주문은 하지 않았다.

### C36 · 2026-12-15 · 하단 중앙을 비운 외곽과 메인 접지 검토

**사용자 제안** 상단 안테나와 IMU를 유지하고 아래 왼쪽에 전원, 오른쪽에 부저와 기압·온도 센서를 배치한다. 기능별 접지면을 한 곳에서 잇는 방안을 비교했다. 외곽과 치수는 미확정이다.

**근거** [TI SLLA414A 개정 2026-01, 7쪽 그림 3-4](https://www.ti.com/lit/an/slla414a/slla414a.pdf#page=7)는 기준면 단절을 가로지르는 신호의 리턴 우회와 방사를 설명한다. [ADI 혼합신호 레이아웃 그림 4](https://www.analog.com/en/resources/analog-dialogue/articles/what-are-the-basic-guidelines-for-layout-design-of-mixed-signal-pcbs.html)는 연속 기준면과 기능 배치를 설명한다. [Bosch BST-BMP5xy-HS000-00 14·16쪽 그림 9·13·14](https://www.bosch-sensortec.com/media/boschsensortec/downloads/handling_soldering_mounting_instructions/bst-bmp5xy-hs000.pdf#page=14)는 고정점과 응력 집중부에서 센서를 띄우도록 권고한다. 14쪽 온도 설명은 BMP580 대상이다. 전원과 안테나는 위의 SLVSC58B §11, Taoglas Rev N, Johanson Rev 5 기준을 유지한다.

**배치 판단** 100×74 mm, 윗부분 깊이 50 mm, 하단 양쪽 폭 30 mm씩을 가정하면 중앙 40×24 mm가 비게 된다. 현재 J2·J5·J6·J9·J12가 이 공간과 겹친다. 상단 폭 전체를 리턴 경로로 유지하고 메인 L2는 안테나 지정 영역 등 필수 이격을 제외하고 연속 GND로 둔다. L3 전원 영역을 나누고 L4 신호의 인접 기준면도 확인한다. 고전류 루프는 U8과 U3 각각 근처에 제한한다. U30은 우측의 평탄한 곳에 두고 BZ1·U3·고정홀·오목 모서리와 거리를 둔다. 좌측 LoRa 급전과 인덕터 사이 공간, 홀 3개 지지, 안테나 조립 후 정합과 부저 구동 중 센서 오차는 검토가 남았다. CAD 변경 및 DRC 실행 없음.

### C36 · 2026-12-15 · 상태 표시용 RGB LED 후보 검토 — 미확정

- **사용자 맥락** 측정 상태 표시는 필요 없고 BLE 연결 대상이 여러 개여서 단일 연결 표시의 의미가 불명확하다고 했다. 멀티컬러/레인보우용 LED와 신형 부품을 질문했다. 3개 표시창(전원·충전, REC, 지정 코치의 수신 확인)은 검토 제안이며 LED 수·품번·색·배정 동작의 사용자 확정은 아니다.
- **현 회로 대조** C36 `main-Race_I2C.csv`의 D1~D4는 LTST-C190KRKT/KGKT/TBKT/KFKT 단색 LED, U15는 TCA9535PWR다. `main_ui.kicad_sch`에 LED1_ON~LED4_ON이 있고 D12는 별도 충전 표시용 LTST-C190KRKT다. 기존 +3V3/U15와 D12 충전 경로에 주소지정 RGB를 그대로 대체한다고 가정하지 않는다.
- **제조사 원문 — WS2812B-2020-V6** [Worldsemi 영문 자료 V1.2, 1~5쪽(TME 보관본)](https://www.tme.com/Document/f57342b0dc3e7d573aa1f8b6b5942fcf/WS2812B-2020-V6_V1.2_EN.pdf): 2020 패키지, 3.3 V 지원, 800 kbit/s 단선 직렬·24 bit RGB·256단계·2 kHz PWM·reset >280 µs. 4쪽의 quiescent current ≤1 µA 및 광특성은 DC 5 V 시험 조건이다. 각 색 12 mA, 백색 36 mA는 광특성 시험 전류이며 켜진 LED 전체 소비를 1 µA라고 해석하지 않는다. 3쪽 전압 표에는 3.3~5.3 V, 공식 제품 페이지에는 3.3~5.5 V가 있어 상한은 확정 설계에 재검토한다. 1쪽의 외부 커패시터 불필요 문구와 5쪽 100 nF 응용회로도도 불일치하므로 디커플링 삭제 근거로 쓰지 않는다.
- **제조사 변경 통지** [Worldsemi WS2812B Series products upgrade notice, 2025-09-30, 1쪽](https://www.tme.eu/Document/b595af8dc60cf69c7a13d19c3f98cb32/WS2812B%20PCN.pdf): V6의 IC 대기전류 ≤1 µA, IC 동작전류 200 µA, 3.3 V 정전류 구동 지원. IC 소비와 LED 발광 전류는 별개다. 구형 WS2812B/2020 재고까지 V6 사양으로 취급하지 않는다.
- **비교 후보** [Worldsemi WS2812B-2020-V7 공식 제품 페이지](https://www.world-semi.com/products/ws2812b-2020-v7.html), 2026-12-15 조회: 3.3~5.3 V·16 mA 및 V6 대비 밝기 2배를 제조사가 표기한다. 상세 데이터시트·색별 비교·실물 밝기·조립 재고는 이번에 확인하지 않았다. [Kingbright APTF1616LSEKJ3ZGKQBC, DSAO4460 V.5B, 2025-03-19, 1~2쪽](https://www.kingbrightusa.com/images/catalog/SPEC/APTF1616LSEKJ3ZGKQBC.pdf)은 1.6×1.6×0.7 mm 일반 RGB이며 2 mA에서 색별 광특성을 제시한다. 별도 세 채널 구동·전류 제한이 필요하다.
- **적용 사례 구분** 위 내용은 제조사 데이터시트·변경 통지·제품 안내다. 동일 V6 부품이 요트 장치에 채택된 공개 사례나 현 함체에서의 직사광 시인성을 확인한 것은 아니다.
- **설계 판단** 주소지정형의 1차 시험 후보는 WS2812B-2020-V6다. 여러 개를 한 MCU 데이터 선으로 직렬 제어할 수 있지만 기존 U15의 일반 I²C GPIO 구동을 그대로 사용할 수는 없으며 MCU 신호 할당과 타이밍 구동을 검토한다. 색 역할은 고정하고 배정 확인 등에만 일시 패턴을 쓰는 방향이다. 전원이 꺼진 동안 충전/완료 색이 자동으로 바뀌어야 한다면 충전 대기 중 제어기 동작 또는 별도 하드웨어 표시 경로가 필요하다. 주소지정 LED만으로 충전 상태를 해석하지 못한다. 기존 CHG_IN_N/CHRG_N 판별과 완충 판단의 한계는 C36 기록을 유지한다.
- **남은 확인** 정확한 공급 판본·조립 재고, 3.3 V 레일 최저 전압에서 동작, MCU 핀, 전원 차단 시 데이터 역급전, 케이스 표시창과 야외 밝기, 충전 중 제어기 운용. 검토 기록만 추가하며 CAD·BOM·펌웨어·구매 목록은 변경하지 않는다.

### C36 · 2026-12-15 · WS2812 소형 패키지 추가 확인

- **제조사 안내·유통 자료** [WS2812B-1313-V6 공식 페이지](https://www.world-semi.com/products/ws2812b-1313-v6.html)는 3.3 V 지원을 표기한다. [JLC C52941388](https://jlcpcb.com/partdetail/Worldsemi-SMD_RGB_LED_IC/C52941388)은 1.3×1.3×0.65 mm, 공급 3.3~5.3 V, SMD1313-4P로 등록되어 있다. 2026-12-15 조회이며 실장 가능 재고 수량을 확인한 것은 아니다. 공식 링크의 [V1.0 PDF](https://www.world-semi.com/downloads/datasheets/en/ws2812b-1313-v6-1.0.pdf)는 8쪽으로 제공되나 이번에는 상세 도면 내용을 추출·검증하지 못했으므로 실제 패드 작성 전 원문 치수·핀 배치를 확인한다.
- **더 작은 후보** [WS2812B-0909 공식 페이지](https://www.world-semi.com/products/ws2812b-0909.html)에서 0909 패키지와 내장 제어기를 확인했다. 상세 외형, 3.3 V 동작 보장, 대기전류 및 조달은 미검증이므로 1313/2020-V6 사양을 전용하지 않는다.
- **판단·결정** 작은 상태 표시용으로 1313-V6를 2020-V6와 비교할 수 있다. 1.3×1.3 mm 몸체의 평면 면적은 명목 2×2 mm 대비 약 58% 작다. 함체 표시창 밝기·색 혼합과 실장 조건은 별도로 검증한다. 기존 C36 단색 LED 회로 대조 결과를 재사용하며 새로운 실물 적용 사례·사용자 품번 확정·CAD 변경은 없다.

### C36 · 2026-12-15 · 소형 주소지정 LED 마우저·디지키 및 MCU 구동

- **구매처 확인** Adafruit 4684는 WS2812B-2020 2×2 mm LED 10개 포장이다. [마우저 485-4684](https://www.mouser.fr/en/ProductDetail/Adafruit/4684?qs=DPoM0jnrROWIv9%2FMCIm5vw%3D%3D) 등록과 [디지키 1528-4684-ND](https://www.digikey.kr/en/products/detail/adafruit-industries-llc/4684/13170959)를 확인했다. 디지키 열린 페이지 표시값은 1,465팩·1팩 5,566원이었다. 검색 요약의 1,363팩·5,505원과 다르며 판매 페이지를 우선하고, 실시간 재고 확약으로 취급하지 않는다. 마우저 페이지 직접 열기가 실패해 현재 가격·재고는 미확인이다. [Adafruit 원문](https://www.adafruit.com/product/4684)은 5 V 급전을 안내하며 V6를 명시하지 않는다. V6의 3.3 V·≤1 µA 사양을 적용하지 않는다.
- **1.5 mm 대안** Inolux IN-PI15TAT5R5G5B는 [마우저 743-IN-PI15TAT5R5G5B](https://www.mouser.kr/ko/ProductDetail/Inolux/IN-PI15TAT5R5G5B?qs=sGAEpiMZZMv0DJfhVcWlKxHzv%2FYltZfuSyDS3tWbNqBdaZvO6RmyZQ%3D%3D), [디지키 1830-IN-PI15TAT5R5G5BCT-ND](https://www.digikey.kr/ko/products/detail/inolux/IN-PI15TAT5R5G5B/14555725)에 등록되어 있다. 상품 직접 열기가 실패해 현재 재고·가격은 미확정이다. [제조사 V1.2, 2025-02-18, 1·4·6~7쪽](https://www.inolux-corp.com/datasheet/SMDLED/Addressable%20LED/IN-PI15TAT5R5G5B_v1.2.pdf)은 1.5×1.5×0.65 mm, 단선 800 kbit/s, 24 bit GRB, 권장 공급 3.5~5.5 V, 5 V 급전에서 VIH 최소 3.4 V, static 전류 전형 0.5 mA를 제시한다. 3쪽 절대최대 표의 3.7~5.5 V와 권장범위 표 하한은 서로 다르지만 두 표 모두 3.3 V 동작을 보장하지 않는다. 현 MCU 3.3 V 데이터 직결을 5 V 급전 조건에서 보장하지도 않는다.
- **V6 공급** 이번 두 판매처 검색에서는 WS2812B-1313-V6와 WS2812B-2020-V6의 정확한 판매 항목을 확인하지 못했다. 미취급·단종으로 확정하는 의미가 아니다. 기존 LCSC/JLC 및 TME 근거와 구분한다.
- **구동 판단** 사용자는 MCU 데이터 핀 한 개 및 여유 시간에 소프트웨어로 갱신하는 방향을 제안했다. WS2812의 색 갱신 시작 시점은 유연하지만 프레임 전송 중 펄스 타이밍은 지켜야 한다. [Espressif ESP32-S3 RMT 안내·WS2812 예제](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/rmt.html)에 근거해 색 계산은 소프트웨어, 파형 전송은 내부 RMT 사용을 권고한다. 외부 제어 IC를 추가한다는 뜻이 아니다. 정확한 GPIO 배정·코드·부품 선정 및 CAD 변경은 아직 없다.

### C36 · 2026-12-15 · Adafruit 4684 현재 출고 버전 재검토

- **재확인 요청** 사용자가 Adafruit 판매품이 최신판일 가능성을 제기해 공식 상품 페이지와 연결된 원문, 제조사 전환 공지를 재확인했다.
- **Adafruit 공개 자료** [4684 현 상품 페이지](https://www.adafruit.com/product/4684)는 약 12 mA/색·5 V 급전을 안내하고 V6 여부나 출고 로트는 밝히지 않는다. Technical Details가 직접 연결하는 [WS2812B-2020 V1.3 PDF](https://cdn-shop.adafruit.com/product-files/4684/4684_WS2812B-2020_V1.3_EN.pdf) 9쪽의 마지막 개정은 2019-01-25다. 3쪽에는 공급전압 3.7~5.3 V(절대최대 표 제목), quiescent <0.6 mA, 5 V 전원 시험 조건에서 입력 HIGH 최소 2.7 V가 있다. 이는 공개된 문서의 판본이며 현재 출고 실물의 판본을 확정하는 자료는 아니다. 100개 포장 [6428](https://www.adafruit.com/product/6428)에서도 V6 전환 명시를 확인하지 못했다.
- **제조사 전환 근거 재사용** [Worldsemi 2025-09-30 PCN 1쪽](https://www.tme.eu/Document/b595af8dc60cf69c7a13d19c3f98cb32/WS2812B%20PCN.pdf)은 V6 명명, 패키지·통신 유지 및 즉시 재고 전환 시작을 알린다. 따라서 Adafruit 실물은 신형으로 바뀌고 설명·첨부 문서만 이전 자료일 가능성이 있다. 이 공지가 Adafruit 또는 마우저·디지키 각 보유 로트의 교체 완료를 보증하지는 않는다.
- **판단 명확화** Adafruit의 5 V 사용 안내만으로 구형 출고나 3.3 V 불가능을 확정하지 않는다. 정확한 결론은 ‘현재 공개 자료에서 V6 이상 여부 미확인’이다. 문서의 V1.3은 문서 개정 번호이며 부품 V6와 같은 번호 체계가 아니다. 현 출고품의 3.3 V 급전 및 ≤1 µA를 설계 보증값으로 쓰려면 공급 로트 확인이 필요하다. Adafruit 첨부 구형 문서도 입력 HIGH 최소 2.7 V이므로 3.3 V 데이터 제어와 LED 자체 3.3 V 급전은 구별한다. 현 회로·실장표 대조는 기존 C36 기록을 재사용하며 부품 확정·회로 수정·외부 문의 전송은 없다.

### C36 · 2026-12-15 · V6 직접 구매처와 실시간 판매 화면

- 2026-12-15 LCSC 브라우저 상품 화면의 동적 재고·가격을 확인했다. [WS2812B-2020-V6 / C52917434](https://www.lcsc.com/product-detail/C52917434.html): 2×2×0.84 mm, 재고 1,073,650개, 최소 5개·5개 단위, 5개 이상 USD 0.0923/개, 50개 이상 USD 0.0743/개. [WS2812B-1313-V6 / C52941388](https://www.lcsc.com/product-detail/C52941388.html): 1.3×1.3×0.65 mm, 재고 14,900개, 최소 5개·5개 단위, 5개 이상 USD 0.1095/개, 50개 이상 USD 0.0873/개. 두 화면 모두 정확한 V6 품번과 3.3~5.3 V를 명시한다. 표시 단가는 운송·세금 포함 최종 견적이 아니다. 재고는 조회 시점 값이다.
- [TME WS2812B-2020-V6](https://www.tme.com/us/en-us/details/ws2812b-2020-v6/smd-colour-leds/worldsemi/) 웹 조회에는 12,524개와 최소 1개·1개 단위, 국제 판매 페이지 이용 안내가 있었다. TME는 브라우저 실시간 확인·한국 배송 견적까지 진행하지 않았다.
- 기존 제조사 전기 사양 판단을 재사용하며 이번에는 조달 가능성만 확인했다. 부품 확정·주문·CAD 변경은 없다.


### C36 · 2026-12-15 · V7 후속 제품과 구매 가능성 확인

- 원문·판본: Worldsemi 공식 WS2812B-2020-V7 제품 페이지(2026-12-15 조회, https://www.world-semi.com/products/ws2812b-2020-v7.html)는 3.3–5.3V, 16mA 및 V6 대비 밝기 2배를 안내한다. 밝기 배수는 제조사 주장이고 자체 측정이 아니다. 연결된 공식 데이터시트는 ws2812b-2020-v7-1.0.pdf, 10쪽이며 이번에는 상세 전기표·랜드를 검증하지 않았다. 공식 제품 목록·검색에서 V8/V9 및 1313-V7을 확인하지 못했으며, 부존재나 출시 순서를 단정하지 않는다.
- 판매 화면: LCSC C55109526 / WS2812B-2020-V7 / SMD2020-4P(https://www.lcsc.com/product-detail/C55109526.html)를 브라우저로 직접 확인했다. 현재 Out of Stock, 최소·배수 각 1개이며 1개 US$0.189, 200개 US$0.0755는 Reference Only 가격이다. 즉시 구매 가능한 재고 가격으로 취급하지 않는다.
- 적용 사례·설계 판단: 상태 표시용 V7 고휘도 후보는 존재하나 이번 LCSC 조회에서는 재고가 없다. 기존 V6와 동일 조건의 소비전력·야외 시인성·핀 배치 검증은 미완료다. 기존 C36 회로 및 앞선 V6 검토를 재사용하고 CAD·BOM·펌웨어는 변경하지 않았다.
- 사용자 결정: V6 이후 제품 존재 여부를 질문했으며 V7 채택·주문 지시는 없다.


### C36 · 2026-12-15 · Worldsemi V6 제품군 확장 조사

- 사용자 요청: Worldsemi에서 다른 V6 제품도 있는지 확인. 후보 조사이며 품번 확정·구매 지시는 없다.
- 제조사 제품 목록(2026-12-15): https://www.world-semi.com/web/index.php?classid=302&lanstr=en&topclassid=16 에 WS2812B-V6, B-MINI-V6(3535), B-MINI-X1-V6(3535 얇은형), B-B-V6(5050), B-4020-V6(측면 발광), B-2020-V6, D-V6(5/8 mm 리드형), S-V6(5050 6핀, RGB 각 16 mA)가 있다. B-2427-V6 공식 개별 페이지 https://www.world-semi.com/products/ws2812b-2427-v6.html 도 확인했다. B-1313-V6와 B-2020-V6의 상세 근거는 기존 기록을 재사용한다. 목록의 패키지 옵션을 모든 접미 품번의 실재·재고로 확대하지 않는다.
- WS2812B-2121-V6: TME 공식 유통 페이지 https://www.tme.com/us/en-us/details/ws2812b-2121-v6/smd-colour-leds/worldsemi/ 는 실제 외형 2.2×2.2×1.05 mm를 표기한다. 연결 제조사 원문 V1.0, 1~2쪽 https://www.tme.eu/Document/d87a66dbfac3d345a0fb7c8b6f8618b6/WS2812B-2121-V6_V1.0_EN.pdf 는 3.3 V 지원, 6핀 중 2개 NC를 명시한다. 명칭 2121을 2.1×2.1 mm라고 단정하지 않는다.
- WS2812C-V6 추가 근거: 제조사 2026-05-25 공지 https://www.world-semi.com/web/index.php?classid=22&id=589&lanstr=en&topclassid=19 는 WS2812C-V6(5050), WS2812C-2020-V6(2020)의 개정과 3.3 V 정전류, IC 대기 ≤1 µA, IC 동작 200 µA, VIH 0.55VDD를 안내한다. WS2812C-2020-V6 중국어 원문 9쪽(LCSC C55109522 보관본, 문서 버전 문자열 미확인): https://datasheet.lcsc.com/datasheet/pdf/8c7f104c99e52e4adb687ae84e594e95.pdf?productCode=C55109522 . 1쪽 색당 5 mA·3.3 V 지원·800 kbit/s, 2쪽 3.3~5.3 V 전압표, 3쪽 5 V 시험에서 대기 ≤1 µA와 색별 5 mA 광특성·VIH 0.55VDD, 4쪽 24 bit GRB·reset >280 µs, 5쪽 100 nF 응용회로를 확인했다. IC 동작 전류와 발광 채널 전류는 구분한다. 예전 웹 표의 보호기능과 새 PDF 설명이 달라 보호 기능의 확정 설계 근거로 쓰지 않는다.
- 적용·판단: 작은 표시용으로 C-2020-V6(색당 5 mA)를 B-2020-V6(색당 12 mA)와 비교할 수 있다. B형도 PWM 밝기 조절이 가능하므로 C형의 동일 밝기 소비전력 우위를 단정하지 않는다. B-4020-V6는 PCB 가장자리에서 옆으로 표시할 기구 구조의 비교 후보다. 0909는 공식 개별 품명이 WS2812B-0909로만 확인되어 V6 접미 품번으로 확정하지 않는다. 실제 함체 시인성·양산 채택 사례·새 부품 재고는 이번에 확인하지 않았다.
- 현재 C36 단색 D1~D4/D12와 U15 연결 대조 결과 및 기존 전원 판단을 재사용한다. CAD·BOM·펌웨어 변경 없음.

### C36 · 2026-12-15 · Worldsemi WS2812B-2020-V6 라이브러리

- **사용자 결정** [LCSC C52917434](https://www.lcsc.com/product-detail/C52917434.html) 부품의 프로젝트 라이브러리만 먼저 추가한다. 실장 수, 데이터 핀, 전원, D1~D4와 충전 표시 D12의 대체 여부는 이번 변경에 포함하지 않는다.
- **제조사 원문** [Worldsemi 영문 V1.4, 2~3쪽](../sources/worldsemi/WS2812B-2020-V6_V1.4_EN.pdf#page=2) · [제조사 배포본](https://www.world-semi.com/downloads/datasheets/en/ws2812b-2020-v6-1.0.pdf). 배포 파일명은 1.0, 본문은 V1.4다. 2쪽 상면도와 3쪽 핀표 기준 좌상 3 DI, 우상 2 GND, 좌하 4 VDD, 우하 1 DO다. 이전 V1.2의 DI/DO 교환 가능 문구에 의존하지 않는다.
- **적용 사례** 기존 C36 main-Race_I2C 실장표 및 main_ui의 U15 LED1_ON~LED4_ON은 단색 LED 개별 구동이다. 이 부품은 직렬 데이터로 제어하므로 현재 회로에 바로 꽂아 쓸 수 없다. 이번에는 회로 적용이나 실물 시험을 하지 않았다.
- **설계 판단** sailing_device_reference:WS2812B-2020-V6, LED_Worldsemi_WS2812B-2020-V6_2.2x2.0mm. 2쪽 PCB Solder Pad의 0.70 × 0.70 mm 사각 랜드, 안쪽 간격 X 1.13 / Y 0.40 mm를 사용한다. 중심 좌표는 X ±0.915 / Y ±0.550 mm다. 실크 삼각형·Fab 모따기·STEP 상부 점은 1번 표시다. STEP은 2.20 × 2.00 × 0.84 mm 간섭 확인용 단순 외형이며 표시점과 단자 홈은 설명용이다.
- **검증** KiCad 10.0.8 심볼·풋프린트 SVG 출력 및 대조, STEP 재입력 및 외곽 확인. KLC 검사에서 프로젝트 구매 필드(S6.2), 제조사 사각 패드(F6.3), 프로젝트 상대 모델 경로(F9.3)를 유지했다. 심볼 검사에는 형식 변환한 검사용 사본만 사용했다.

### C36 · 2026-12-15 · 함체 접착식 벤트 LCSC 확인

- **판매처 화면** [LCSC VE70308](https://www.lcsc.com/search?q=VE70308) 및 [ePTFE](https://www.lcsc.com/search?q=ePTFE) 각각 0건. [vent 검색 중 Box Accessories](https://www.lcsc.com/category/1491.html?scene=FULL_MATCH&globalKeyword=vent&s_z=n_q_t_vent)는 Amphenol C599521·C599522 두 건이며 LCSC 자체 재고는 모두 0개다. C599521은 M12 나사식으로 외부 공급사 재고와 구분한다. GORE 접착식 스티커 판매 품번을 찾지 못했다.
- **대안** 기존 GORE 설치 가이드 2~3쪽과 같은 VE70308은 [RS Korea 425-411](https://kr.rs-online.com/web/p/enclosure-ventilation/0425411)에서 재고 있음, 50개 팩 237,640원으로 재확인했다. 판매 페이지는 조회일 기준이며 판본과 쪽수는 없다.
- **적용과 결정** 경기정 함체용 구매처 조사만 했다. 장착 및 방수 실증, 제품 선택과 주문은 하지 않았다.

### C36 · 2026-12-15 · VE70308 대체 접착식 벤트 비교

- **제조사 자료** [Microvent MV-7 제품표](https://china-venting.com/product/showproduct.php?id=52) MV-70308은 내경 3.3 / 외경 7.6 mm, 내측 부착 권장, 70 mbar에서 ≥0.7 L/h, 막 내수압 ≥0.35 bar/60초. [iVent 구 배포본 1쪽](https://www.ivent.co.nz/dbdocument/2801548/MV-70308-DS.pdf#page=1)의 ≥2.5 L/h와 >0.6 bar/60초와 다르다. 현 판매처 연결 PDF는 재확인하지 못해 낮은 수치를 비교에 사용한다. [GORE Adhesive Series 2025-09 배포본 2~3쪽](https://www.gore.com/sites/default/files/resources/pdf/2025-09/gore-ptv-adhesive-series-datasheet-en.pdf#page=3)의 7 kPa 통기량은 VE70308 25, VE80308 282, VE70510 69 mL/min이다.
- **판매처 화면** [iVent MV-70308](https://www.ivent.co.nz/product/hygrophobic-e-ptfe-membrane-sticker/38659) 25개 이상 NZD 0.8157, 실제 페이지의 공급일 2027-01-12를 검색 사본 737개보다 우선했다. [Selectronix Nitto SEL-3254-8/4](https://selectronix.co.uk/collections/waterproof-adhesive-vent/products/vent-adhesive-patch-int-ext-200kpa-8x4mm-oleophobic-grey)는 외경 8 / 내경 4 mm, 물 진입압 200 kPa, GBP 1.15, 7060개 중 일부 예약, 온라인 통기량 미확인. 두 곳 모두 한국 직배송 미확인.
- **적용 검토** [Takachi VE7](https://www.takachi-el.co.jp/products/VE7)은 2 m 1시간 표기, [마루츠 VE70510](https://www.marutsu.co.jp/pc/i/3933416/) 외경 10.2 mm, 5개 1903엔, 공급처 25팩, 약 4영업일. [VE80308](https://www.marutsu.co.jp/pc/i/2226043/) 8개 1562엔, 즉납 4팩. [Takachi VE8](https://www.takachi-el.co.jp/products/VE8)은 내측 부착 IPX7 기준으로 비교한다. [일본 내 구매 경로 필요](https://www.marutsu.co.jp/pc/static/contact/faq). 판매 페이지는 판본과 쪽수 없음.
- **사용자 결정** 저가 대체품을 요청했다. 제품 미선정, 발주와 CAD 변경 없음. 소금물 노출 후 접착과 통기 회복, 실제 함체 방수 및 BMP581 응답 검증 전이다.

### C36 · 2026-12-15 · 접착식 벤트 3사 직접 조회 및 M6 차선책

- **판매 화면** MV-70308과 SEL-3254-8/4는 [Mouser KR](https://www.mouser.kr/c/?q=MV-70308), [DigiKey KR](https://www.digikey.kr/en/products/result?keywords=MV-70308), [LCSC](https://www.lcsc.com/search?q=MV-70308)에서 해당 제품을 찾지 못했다. 유사한 번호의 커넥터 등은 제외했다. GORE VE70308도 세 곳에서 정확히 일치하는 주문 품목을 확인하지 못했다.
- **다른 장착 방식** [Amphenol LTW VENT-PS2NGY-O8001 제조사 제품표](https://amphenolltw.com/product-info/Vent/Vent.M6Plastic/VENT-PS2NGY-O8001)에는 IP68, M6×0.75 나사, 발유 ePTFE, 7 kPa에서 300 mL/min 초과가 명시됐다. 판매처의 IP69K 문구와 구분한다. 온라인 사양표는 쪽수와 판본 미표기다. [Mouser 523-VENT-PS2NGYO8001](https://www.mouser.kr/en/ProductDetail/Amphenol-LTW/VENT-PS2NGY-O8001?qs=l7cgNqFNU1hS%2F%252BcCFwQiZg%3D%3D) 809개 즉시 출고, 30개부터 3382.1원. [DigiKey 1754-1548-ND](https://www.digikey.kr/en/products/detail/amphenol-ltw/VENT-PS2NGY-O8001/9920611) 225개, 25개부터 USD 2.5624. 검색 캐시 대신 직접 확인한 판매 화면 기준이다.
- **판단·결정** 40대 동시 발주가 가능한 비교안이며 접착식과 케이스 가공이 다르다. 사용자 요청은 구매처 조사이며 선택, 변경, 발주 및 실물 방수 시험은 없었다.

### C36 · 2026-12-16 · 메인 하단 홈과 부품 배치 초안

- 사용자가 RF와 IMU를 우선하는 배치 작업을 승인했다. 100 × 78 mm 외곽, 중앙 홈 폭 34 mm 깊이 22 mm 안쪽 R2, H3 (29, 61)은 설계 초안이다. 12월 15일의 100 × 74 mm 검토안과 기존 100 × 62 mm 직사각형을 대체한다. [양면 배치도](C36/placement-U.png)
- 좌측에 U8·U7과 전원 입력, 중앙에 J2·J9, 우측에 BZ1·U3과 버튼을 배치했다. U30과 안테나·IMU 위치는 유지했다. D14~17은 라이브러리의 F.Fab 기준점이 보드에서 벗어나 있어 각 LED 중심에 맞췄다. L2·L3 영역을 연장하고 SYS_RAW 영역을 옮겼다. 구리 채움은 배선 후 진행한다.
- KiCad 재열기 기준 232개 풋프린트와 751개 패드의 상대 위치와 넷을 대조했다. 회로도 및 NMEA 보드는 변경하지 않았다. 배선·DRC 전이다. 기존 mounting.pdf 및 과거 배치 이미지는 이전 외곽 기준이다. 우측 하단 케이스 받침, USB·SD 탈착, 포고 배선과 측벽 벤트는 실물 확인이 필요하다.

## 2026-12-16 · C36 메인보드 첫 배선

- 사용자 요청으로 ㄷ자 메인보드를 배선했다. NMEA 보드 및 회로도는 유지했다. 아래 내용은 설계 판단과 KiCad 검사 결과다. 새로 인용한 제조사 자료는 없다.
- USB 및 전원 인입 경로 확보를 위해 R91, TP13, J1을 이동했다. 232개 풋프린트의 패드 751개와 연결 네트, 방향은 배선 전과 동일하다. L1과 L4에 1,946개 선분과 관통 비아 489개를 넣었다. L2 GND와 L3 전원 및 GND를 채웠다. R117 양단에서 U29 감지선을 별도로 뺐다.
- 저장된 프로젝트 규칙으로 구리 채움 후 KiCad DRC 오류 0건, 미연결 0건, 회로도 불일치 0건. 실크 문자 높이 13건, 두께 13건, J12 IO41·IO42 간격 1건은 남았다. 기존 무배선 기록은 배선 전 상태다.
- 제작 보류. RF와 USB는 임시 선폭으로 제조사 적층에 맞춘 임피던스 검토가 필요하다. SD 배선은 약 77~100 mm에 신호별 비아 4~5개로 경로 단축 후보이다. 전원 병목, 접지 귀환 경로와 센서 주변 간섭도 검토해야 한다.

## 2026-12-16 · C36 메인 배선 2차 · microSD J9

사용자 요청에 따라 위치 제약이 적은 부품만 이동했다. 아래 좌표는 기판 왼쪽 위를 원점으로 오른쪽이 +X, 아래쪽이 +Y인 mm 단위 중심점이다. 모두 뒷면이며 Y는 36.25로 유지했다.

| 부품 | X 변경 | 이동 이유 |
|---|---|---|
| R65 | 55.25 → 55.50 | SD_CS_N을 카드 쪽에서 분기하고 풀업 패드에서 비아까지 직선으로 연결했다. |
| R67 | 62.50 → 62.25 | SD_MISO가 J9 금지 영역을 피해 패드에서 분기 비아까지 곧게 이어지도록 했다. |
| R68 | 64.25 → 64.00 | SD_DAT1의 위아래 비아와 저항을 같은 축에 놓고 J9 옆 우회를 줄였다. |

R64 이동안은 주변 비아 간격 때문에 철회했다. R66 위치를 유지하고 MOSI 분기점만 바꿨다. 풀업 전원 비아 2개를 인접한 동일 전원 연결로 통합했고 J12의 DISP_RST_N은 앞면에서 바로 빼 비아 2개를 줄였다. IMU 주변을 피하는 디스플레이 신호 재배선안은 연결이 끝나지 않아 채택하지 않았다.

- 평면 선분 길이 합계로 계산했다. 비아 수직 길이는 제외하고 풀업 분기까지 포함했다. SD 6개 네트 합계 377.84 → 355.26 mm, CS 87.22 → 77.88 mm, MOSI 99.73 → 88.73 mm, MISO 76.89 → 75.50 mm다. SCK는 84.03 mm로 유지했다. SD 비아 수는 그대로다.
- 기판 전체 1,925개 선분, 비아 489 → 485개. 232개 풋프린트, 패드 751개의 네트와 방향 유지. 구리 재채움 후 프로젝트 DRC 오류 0건, 미연결 0건, 회로도 불일치 0건. 기존 실크 경고 27건 유지.
- 제작 보류. CS·MOSI 풀업 분기 및 SCK의 신호 품질, RF·USB 임피던스, 전원과 귀환 경로는 추가 검토 대상이다.

## C36 배선 2차 검토 · L3 경계와 관통 비아

- 현재 PCB에서 0.30 mm 관통 비아 485개 중 GND 175개, +3V3 59개, +1V8_GNSS 16개, SYS_RAW 9개다. L4 SD_SCK 선분은 L3 SYS_RAW 외곽의 y=46 및 x=32 mm를 통과한다. 외곽 왼쪽 위 기준이며 실제 귀환 임피던스는 미측정이다.
- 근거는 TI AFE79xx Layout Guide Rev. B, SBAA405B p.25의 기준면 분할 횡단 회피 예시다. https://www.ti.com/lit/an/sbaa405b/sbaa405b.pdf . JLCPCB 제조 역량 Drilling 표 https://jlcpcb.com/capabilities/Capabilities?type=1 및 한샘디지텍 양산 추가비용 표 https://www.new.hsdgt.com/order/mass.html 참고. 웹 표는 판본·쪽수 미표기. 현 주문의 실제 할증 여부는 견적 미확인.
- 제안 단계. SD 클럭을 L2 기준의 L1에서 우선 검토하고 외층 국부 전원·접지 구리와 저속 신호 재배선을 비교한다. 비아 숫자만으로 접지·바이패스 비아를 삭제하지 않는다. PCB 변경 없음.

## 2026-12-16 · C36 메인 배선 3차 · 비아와 전원면

사용자 요청으로 한샘디지텍 비용 조건을 확인하고 메인 보드 비아를 줄였다. NMEA 보드와 회로도는 그대로다.

- 제조사 근거(웹, 별도 판본·쪽수 없음) [제작 기준 §5](https://www.hsdgt.com/order/information.html), [샘플 가격표 추가비용 3·4](https://www.hsdgt.com/order/sample.html). 1.6T 이하에서 0.20/0.25 mm 비아는 20% 할증. PCB 한 개 1만 타 이상 또는 1매/장 이하 합계 5만 타 이상은 홀 수 비례 협의. 이번 설계는 0.30 mm 드릴, 0.60 mm 비아 유지. 실제 견적 감소는 미확인.
- KiCad 드릴 보고서 기준 504 → 416곳(도금 411, 비도금 5, 슬롯 4 포함). 비아 485 → 397개. GND 175 → 130, +3V3 59 → 46, GNSS 1.8V 16 → 10, 나머지 235 → 211. L1/L4에 국부 전원·접지 구리를 추가해 인접 패드 연결을 공유했다. L2 시스템 GND는 한 면으로 유지했다. L3의 SYS_RAW와 GNSS 전원 영역을 줄이고 잔여 접지 영역은 상단과 좌측으로 제한했다.
- 기판 좌상단 기준 mm. GNSS RTS의 TP11 (50.25,26.25) → (49.75,33), U29 출력 TP13 (35,48.25) → (35,46.5). 각각 4개, 2개 비아 감소. UI_SDA와 CURRENT_EN도 각각 2개 감소. BNO_SCL은 GNSS 안테나 근처 우회를 피하려고 6개 유지. SD_SCK는 3개로 줄이면 약 104 mm로 늘어나 기존 84.03 mm와 5개 유지. 뒷면 SD_SCK 선분당 101점으로 L3 3.3V 채움을 대조해 비아 이격부 외 전원면 경계 통과를 해소했다. 신호 품질 보증은 아니다.
- 232개 풋프린트·751개 패드의 네트, 방향 및 상대 위치 유지. 구리 재채움 후 DRC 오류·미연결·회로도 불일치 0건, 실크 경고 27건(크기·두께 26, J12 간격 1). 제작 보류. RF와 USB 임피던스, 전원 루프, SD 신호 품질과 귀환 경로 확인이 남았다.

## 2026-12-16 · C36 메인 배선 4차 · 기능별 재배치와 비아 절감

사용자가 요청한 인접 부품의 같은 면 연결을 우선했다. 3차와 같은 KiCad 10 메인 PCB, 회로도, 제조 규칙과 실장 선택을 기준으로 비교했다. 설계 판단과 CAD 검증 기록이며 새 제조사 사양은 없다. NMEA 보드, 공유 회로도와 실장표는 변경하지 않았다.

- 29개 위치 또는 방향 변경. 주 모듈 U1·U2·U10, 안테나와 정합소자, 전원 IC와 L1, 커넥터, LED, 고정홀 위치 유지. U15는 주변 입출력 확장기로 분류해 뒷면 (62.2, 7.1)에서 (80, 31) mm로 옮기고 회전했다. 좌표 원점은 PCB 왼쪽 위다.
- C50, R48·49, R57·83·84와 R82·106, TP2를 U15 근처에 모았다. R44~47은 뒷면에서 D14~17의 기존 도금홀로 앞면 LED와 연결했다. LED 제어선 12 → 0개, BUZZ_EN1/2 합계 6 → 0개. R54~56은 J12 근처 앞면으로 옮겨 DISP_DC·RST_N·BUSY 합계 14 → 3개. CURRENT_EN은 51.32 → 69.44 mm, BUZZ_PWM은 99.01 → 108.68 mm로 길어졌다.
- R3·TP1과 TP8은 해당 신호에 붙였다. R95는 외장 GNSS 안테나 전원 제어용 풀다운이다. R95와 L5의 DC 급전 비아 위치를 조정해 두 클록을 정합부 뒤쪽 L4로 옮겼다. 3차의 BNO_SCL 6개 유지 결정을 변경했다. L2 접지면을 사이에 두고 안테나 구리 금지영역 하단 y=10.30 mm 밖에서 BNO_SCL y=11.75 mm, UI_SCL y=12.25 mm로 통과한다. 각각 비아 6 → 2개, 7 → 4개. 수신 감도 영향은 조립 후 클록 동작 유무에 따른 C/N0 비교가 필요하다.
- R64·68은 J9 양옆 뒷면, R65·66은 앞면 신호 도중에 배치했다. SPI와 DAT1/2 합계 22 → 14개. SD_SCK 5개 84.03 mm와 3개 104.50 mm를 대조했다. 두 경로 모두 간격·연결 오류 0건이다. 3개 안은 전원부 아래까지 우회하고 L4에서 L3 3.3 V 영역을 벗어난다. 기존 5개 경로는 선분당 101점 표본에서 비아 이격부 외에 해당 경계를 지나지 않아 유지했다.
- R114는 U26과 U27 사이로 이동했다. U26으로 가는 저전류 3V3_AON 가지에 0.30 mm 폭을 적용하고 주 공급선 0.80 mm를 유지했다. SYS_ON, J2 CC1은 앞면에서 연결했다. C13~15는 U3와 같은 뒷면으로 모아 CP1·VOUT 층 전환을 없앴다. CN1은 4.55 → 8.39 mm로 늘어 충전펌프 전류 루프의 추가 검토가 필요하다.
- 비아 397 → 311개. GND 130 → 127, +3V3 46 → 42, GNSS 1.8 V 10개와 SYS_RAW 9개 유지. 0.60/0.30 mm 유지. 드릴 파일 기준 416 → 330곳(도금 325, 슬롯 4 포함, 비도금 5). 견적 절감액은 미확인이다. L2 연속 GND와 L3 전원 및 잔여 GND 영역을 유지했다. 외층 국부 구리는 U15·J9·J12의 변경에 맞췄다.
- 232개 풋프린트와 751개 패드의 품번·넷·치수 대조. 트랙 1,879 → 1,613개. 겹쳤던 동일 넷 선분도 정리했다. 구리 재채움 후 오류·미연결·회로도 불일치 각 0건. 실크 경고 27건 유지(글자 높이·두께 26, J12 간격 1). 제작 보류. RF·USB·SD 신호 품질, 전원·부저 루프, 기구 실측 미완료.

## 2026-12-16 · C36 메인 PCB 5차 배선

- 사용자 요청은 핵심 부품을 유지하면서 주변 부품의 같은 면 연결을 우선하고 모듈 사이의 층 전환을 줄이는 것이다. 기존 C36 자료와 4차 배선 파일을 기준으로 비교했다. 신규 외부 자료나 부품 변경은 없다. 회로도·NMEA 보드·규칙·실장 조건은 그대로다.
- J1을 RAK3112 뒷면으로 옮겼다. 서비스 UART TX/RX와 BOOT/RESET 네 선에서 비아 10 → 4개, 트랙 합계 144.1 → 67.3 mm. R71·R72를 옮겨 방향을 돌렸다. CAN_TX·RX 비아 합은 6 → 2개다. TX는 62.3 → 87.8 mm로 늘고 RX는 100.3 → 66.7 mm로 줄었다. TP10·TP11·R107은 GNSS와 같은 앞면으로 이동해 CTS·RTS 신호 비아를 없앴다. R41은 반 바퀴 돌려 PPS 풀다운을 근처 접지로 연결했다.
- Q8을 충전 입력 근처 뒷면으로 이동했다. VEXT_CHG 99.1 → 63.1 mm, 비아 4 → 1개. 대신 CHG_IN_N 36.4 → 76.3 mm, 비아 1 → 2개. BUZZ_PWM도 108.7 → 119.0 mm로 늘었다. U2·U3·U11 등 주변 전원과 접지는 가까운 패드와 같은 면 구리를 활용했다. L2 시스템 GND는 채움 후 연결된 한 영역, L3는 +3V3·SYS_RAW·GNSS 1.8 V와 잔여 GND다.
- 비아 311 → 270개. GND 127 → 115, +3V3 42 → 32, +1V8_GNSS 10 → 8, SYS_RAW 9 → 8, VEXT_CHG 4 → 1, 나머지 합계 119 → 106개. 외경 0.60 mm, 드릴 0.30 mm 유지. 드릴 보고서상 도금 325 → 284곳(슬롯 4개 포함), 비도금 5곳 유지, 총 330 → 289곳이다. 실제 견적 차이는 미확인이다.
- 남은 교차 예시는 RAK3112 아래 BNO_INT_N이다. 기판 왼쪽 위 기준 (19.60, 30.55)와 (20.75, 31.70) mm 사이에서 L4로 1.63 mm만 지나 L1 BNO_SCL을 건넌다. 이 비아 두 개를 더 줄이려면 교차점 밖에서부터 두 경로 중 하나를 바꿔야 한다. 앞선 SD_SCK 우회안은 채택하지 않았다. RF·USB·SD 트랙은 4차와 동일하다.
- KiCad 전후 보드의 232개 풋프린트와 751개 패드 품번·넷·치수 동일. 7개 위치 이동과 R41 제자리 회전. 트랙 1,613 → 1,554개, 총 길이 3,570.49 → 3,508.15 mm. 트랙과 비아의 좌표·넷·폭·층을 그림과 집계의 원본 데이터에 대조했다. 채움 후 오류·미연결·회로도 불일치 각 0건. 실크 경고 27건 유지(문자 높이·두께 26건, J12 IO41·IO42 간격 1건). 제작 보류. 전원·부저 전류 경로, 신호 품질, RF 및 시험 패드 접근성 확인이 남았다.

### C37 · 2026-12-16 · WS2812 상태등, 전원등과 RF 배선

- **사용자 결정** 구매한 C52917434로 상태등 네 개를 교체한다. 전원등은 따로 둔다. 경기정 충전등 D12는 기존 0603을 유지하고 MCU가 정지해도 TP4054가 자동 표시한다. 코치보트의 충전부 제외 조건은 그대로다.
- **원문** [Worldsemi WS2812B-2020-V6 V1.4, 2–5쪽](../sources/worldsemi/WS2812B-2020-V6_V1.4_EN.pdf#page=2). DI 3, DO 1, GND 2, VDD 4. 24비트 GRB, MSB 우선, 리셋 LOW 280 µs 초과. 3쪽 절대최대정격 표의 전원 하한이 3.3 V다. 5 V에서 측정한 전기 특성과 4쪽 백색 광학 시험 전류 36 mA를 3.3 V 보증치로 쓰지 않는다. [TI TCA9535 SCPS201F, 1·4쪽](../sources/ui-can-2026-12-06/TCA9535.pdf#page=4) I²C 상한 400 kHz, 미사용 포트는 약 10 kΩ으로 전위 고정.
- **적용 사례** [Espressif RMT FAQ](https://docs.espressif.com/projects/esp-faq/en/latest/software-framework/peripherals/rmt.html)에서 WS2812 구동과 무선 통신 동시 사용 시 ESP32-S3 RMT DMA를 권장한다. [ESP32-S3 부트 설정](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html)에서 CHIP_PU 상승 뒤 3 ms 동안 스트랩을 유지한 다음 GPIO로 쓸 수 있다. 이 보드의 GPIO0 연결은 설계 선택이며 실측 전이다.
- **설계 판단** U1.24 GPIO0 부트 후 RMT → R121 100 Ω → D1 → D2 → D3 → D4. J1.5는 R122 1 kΩ으로 분기한다. U15 P00~P03은 R44~R47을 10 kΩ 풀다운으로 바꿔 예비 입력으로 사용한다. D20은 R120 10 kΩ을 거쳐 측정 대상 +3V3에 연결한다. 경기정 D12, R28, U7의 넷은 C36과 같다.
- **RF 원문과 배치** [RAK3112 온라인 데이터시트](https://docs.rakwireless.com/product-categories/wisduo/rak3112-module/datasheet/) Pin Definition, RF, Layout Recommendation 및 [Espressif PCB 지침](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/pcb-layout-design.html) RF와 USB 절을 2026-12-16 대조했다. 페이지 번호가 없는 웹 문서다. [Johanson Rev.5 3쪽](../sources/antenna-c16/Johanson_2450AT18B0100001E_Rev5.pdf#page=3)과 [Taoglas Rev.N 중앙 배치도, PDF 26–27쪽](../sources/antenna-c16/Taoglas_GGBLA.125.A_RevN.pdf#page=26)를 참조했다. RAK 모듈 전체 아래의 배선 금지 지시는 확인되지 않았다. RF 급전선 아래 타 신호 회피, 분기 억제, 접지 보강은 일부 미충족이다. 적층 임피던스, 완제품 EMC와 무선 성능은 미검증이다.
- **검증** [C37 회로·핀·실장표와 규격 검토](C37/README.md). 메인 236개 풋프린트, 767패드, 비아 279개. DRC 오류·미연결·회로 불일치와 ERC 위반 0건, 실크 경고 27건. NMEA 보드와 펌웨어는 유지한다. 제작 보류.

### C37 추가 검토 · 2026-12-16 · GPIO0 대안 및 RF·EMI

- **사용자 요청과 결정 상태** GPIO0 대신 TCA9535에 기존 신호를 옮기는 방안과 국제 규격 대조 요청. 변경 승인 전 검토로 남긴다. 회로와 펌웨어는 C37 상태다.
- **원문과 적용 사례** [ESP-IDF ESP32-S3 SDMMC](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/sdmmc_host.html) 및 [SD 풀업 지침](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/sd_pullup_requirements.html), 열람본 v6.1.1 웹 문서. [v5.5.2 SDSPI 115~127행](https://github.com/espressif/esp-idf/blob/v5.5.2/components/esp_driver_sdspi/src/sdspi_host.c#L115-L127)은 로컬 GPIO로 CS를 제어한다. 시험기 firmware-idf/main/sdcard_idf.cpp 28~57행의 RAK15002 풀업 문제와 달리 C37 네 실장 예시는 R64~68 각 10 kΩ이다. power.cpp 493~504행의 SPI 절전 처리도 포팅 대상이다.
- **설계 판단** 경기정 단독은 R71·R73 미실장 시 GPIO38 활용 가능. 양쪽 공용은 SDMMC 1비트 CLK46·CMD11·DAT0 13, J9.2를 R65에 유지하고 GPIO12를 RMT LED에 쓰는 방안을 우선 검토한다. SD_CS_N을 U15 P00으로 옮기면 R44 풀다운 충돌과 I²C 버스 장애 의존성이 생긴다. 전환 전 SD 단축과 실기 기록 시험이 필요하다.
- **판정과 한계** [상세 검토 및 원문](C37/gpio-rf-check.md) · [도면](C37/emi-crossings.png) · [좌표](C37/ref-splits.csv). IPC-2228 2022-10 공개 목차 §3.2.4.1.2~3 p.4, §6.2 p.10, 부록 A.3과 IEC 60945:2002 공개 시험 항목 §9.2~3 p.89~91, §10.3~4 p.97, §10.9 p.103을 대조했다. IEC 62742:2021·60533:2015는 선체별 설치 EMC 검토 후보. C37에서 4층 12개 넷의 3층 기준면 전환 26곳과 SD_SCK의 J16 하부 통과를 확인했다. 규격 위반 수로 해석하지 않는다. USB 두 비아는 U21용 분기이며 주 신호는 전면을 유지한다. TI SLVSC58B p.32, ST DS4260 Rev.7 p.6과 전원 및 ESD 경로를 대조했다. EMC 실측 및 임피던스 검증 전이다.

### 2026-12-16 · C37 · SD 기록량과 지연 검토

- **사용자 요구** 운항 중 자주 기록하더라도 센서 수집을 방해하거나 기록이 밀리지 않아야 한다. 방식 변경 결정은 없다.
- **원문** ESP-IDF v6.1.1 ESP32-S3 [SDMMC Host Driver](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/sdmmc_host.html) 및 [SD SPI Host Driver](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/sdspi_host.html), 웹 문서. SDMMC 1비트는 CLK·CMD·DAT0을 쓰는 하드웨어 인터페이스다. SPI와 SDMMC 1비트 모두 20 MHz 단일 방향의 이론 전송량은 2.5 MB/s다. 실효 쓰기 속도와 최대 대기시간은 카드와 구현에 따라 달라진다.
- **이전 시험기와 계산** lora-range-test/firmware-rak/include/hlog.h 43·64행, SDLOG.md 43~44·139~159행. IMU 19 B × 100 Hz + NAV 40 B × 10 Hz = 2,300 B/s, 헤더·TXT·추가 센서 제외. 과거 20시간 분량 쓰기 벤치에서 관측한 최장 대기는 1.9초였다. 이 시간 동안 위 레코드는 약 4.37 kB 발생한다. 1.9초는 C37 측정값이나 보장 상한이 아니다.
- **펌웨어** firmware-idf/main/hlog_idf.cpp 116~129·325~390·460~486행. 별도 코어에서 4 KiB 또는 500 ms마다 쓰기를 시도하고 5초 주기로 동기화한다. PSRAM 1 MiB 우선, 512/256/64 KiB 순으로 축소한다. 3,080 B/s 설계 예산에서 빈 1 MiB는 약 340초치다. 쓰기·동기화 오류와 전원 차단은 버퍼로 해결되지 않는다. sdcard_idf.cpp의 SPI2와 lora.cpp의 SPI3는 분리돼 있다.
- **설계 판단** GPIO 확보 효과와 저장 성능을 분리해 평가한다. 기록 안정성 비교 기준은 SPI 20 MHz로 유지한다. SDMMC 전환 전에는 동일 카드와 실제 로그로 무선 동시 동작 중 데이터 누락, CRC 오류, 쓰기·동기화 실패, 최대 지연, 버퍼 최고 사용량과 재시작을 확인한다. C37 실물 비교 시험은 하지 않았다.

### 2026-12-16 · C37 핀맵 대조와 BNO086 인터럽트

- **원문** [CEVA 1000-3927 v1.17](../sources/selected-parts-2026-12-06/BNO08X-v1.17.pdf) 13쪽 그림 1-11은 I²C의 H_INTN을 기상 가능한 GPIO에 연결하도록 권장한다. 16쪽 그림 1-18은 UART-SHTP 전송 직전의 하강 에지를 시각 기록에 활용한다. 48쪽 그림 6-10, 6-13에 각 시점이 있다. 19쪽 SPI 절의 응답 시간은 I²C 요구 사항으로 옮기지 않는다.
- **사례** [SparkFun BNO086 v1.0 회로](../sources/selected-parts-2026-12-06/SparkFun-BNO086-schematic-v10.pdf) 1쪽 U2.14 → J7.2. [SparkFun의 ESP32 연결 가이드](https://docs.sparkfun.com/SparkFun_VR_IMU_Breakout_BNO086_QWIIC/single_page/)는 라이브러리 v1.0.3부터 I²C에 INT·RST를 추가한다. [MicroPython 드라이버](https://github.com/bradcar/bno08x_i2c_spi_MicroPython)는 I²C 예제에서 INT를 GP14에 연결한다. [Adafruit 예제](https://github.com/adafruit/Adafruit_BNO08x/blob/master/examples/rotation_vector/rotation_vector.ino)는 I²C 초기화에 별도의 INT를 넘기지 않는다. 사용 비율 통계는 없다.
- **대조** 메인 C37과 NMEA C36의 KiCad XML 넷리스트, 메인 PCB의 U1 44개·U15 24개 패드, C37 경기정·코치보트 I²C/UART 실장표 4종을 비교했다. 경기정은 R71~R74와 J17을 비운다. 코치 GPIO38(U1.11) → R71 → J17.3 → J18.3 → U16.2, GPIO42(U1.19) ← R72 ← J17.4 ← J18.4 ← U16.3. 화면용 R73·R74는 각각 J12.4 MOSI·J12.5 CS 선택 자리이며 네 구성 모두 비운다.
- **판단** BNO_INT_N은 U2.14 → U1.34 GPIO14 직결을 유지하는 편이 좋다. 인터럽트에서 시각을 기록하고 별도 작업에서 센서 데이터를 읽으면 SD 기록 지연과 구분하기 쉽다. U15.1 INT는 별도 미연결이다. [TI TCA9535 SCPS201F](../sources/ui-can-2026-12-06/TCA9535.pdf) 24쪽 표 6-7에 따라 P00~P05 입력, P06~P07 출력의 방향 예시는 0x06=0x3F다. P1은 0x07=0xB0을 유지한다.
- **사용자 요청** 기존 핀맵 엑셀을 C37로 갱신한다. GPIO 재배정이나 SDMMC 전환은 확정하지 않았다.

### 2026-12-16 · C37 CAN 신호명과 위치 안내

- **사용자 요청** GPIO38·42에 CAN 송수신 방향을 표시하고 NMEA 커넥터로 가는 위치를 명시한다.
- **회로** 메인 1장 U1.11 GPIO38(MCU_CAN_TX) → 8장 R71 → 9장 J17.3(CAN_TX) → NMEA J18.3 → U16.2 TXD. U1.19 GPIO42(MCU_CAN_RX) ← R72 ← J17.4(CAN_RX) ← J18.4 ← U16.3 RXD. J17과 J18은 6핀 케이블로 같은 번호끼리 잇는다.
- **판단** 선택 저항 앞뒤의 넷 이름을 분리하여 저항을 우회하지 않는다. 경기정은 R71~R74 및 J17 미실장, 코치는 R71·R72와 J17 실장이다. 기존 화면 선택과 GPIO 배정, 핀 연결 및 구리 배선은 유지한다.
- **검증** 메인 넷리스트의 183개 넷, 722개 핀 접속을 변경 전후 대조했다. MCU 쪽 두 이름을 제외하고 동일하다. PCB도 두 이름 외 바이트 일치. ERC 위반, DRC 오류, 미연결, 회로 대조 불일치 모두 0건이며 기존 실크 경고 27건은 동일하다.

### 2026-12-16 · C37 공용 상태등 GPIO 후보 검토

- **사용자 요청과 결정 상태** 상태등 핀을 검토했다. GPIO 재배정은 미확정이다. C37은 GPIO0에서 R121로 상태등을 구동하고 GPIO42에서 R72로 CAN RX를 받는다.
- **원문** [RAK3112 데이터시트 Pin Definition](https://docs.rakwireless.com/product-categories/wisduo/rak3112-module/datasheet/) 패드 11·19·26은 GPIO38·42·1이다. [ESP32-S3 v2.2](../sources/ui-can-2026-12-06/ESP32-S3.pdf) 18쪽 표 2-2의 GPIO1 전원 투입 시 LOW 글리치와 20~22쪽 IO MUX 표를 확인했다. ESP-IDF v6.1.1 [GPIO](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/gpio.html), [TWAI](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/twai.html), [RMT](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/rmt.html) 웹 문서의 입출력 경로와 핀 설정 항목을 대조했다.
- **적용 근거** C37 메인 넷리스트에서 VBAT_ADC는 U1.26·R21.2·C17.1뿐이다. 경기정 I²C·UART는 U5·R21·C17 실장 및 R72 미실장, 코치보트 두 구성은 그 반대다. R74는 네 구성에서 모두 미실장이다.
- **제안** 두 모델 모두 GPIO42 → R121 → D1, GPIO0 부트 전용. GPIO38은 코치 CAN TX 유지. GPIO1은 경기정 배터리 ADC, 코치 CAN RX로 택일한다. R72의 MCU 쪽을 GPIO1로 옮기고 ADC 분기가 짧도록 U1.26 가까이에 놓는다. R72와 U5·R21·C17은 상호 배타다. R74 화면 CS와 R121 LED도 동시에 사용하지 않는다. GPIO42 외부 JTAG는 병용하지 않는다. 공통 보드에서 SD SPI2 및 GPIO14 인터럽트를 유지할 수 있어 앞서 제안한 SDMMC 전환보다 변경 범위가 작다. CAD 반영 전이며 부팅 시 GPIO1과 U16 RXD 파형, CAN 수신, 배터리 ADC 및 LED 동작은 실측 전이다.

### 2026-12-16 · C38 공용 메인 PCB 실장 선택과 상태등

- **사용자 결정** 경기정과 코치보트가 동일한 메인 PCB를 사용하고 회로도에 실장 조건과 연결 경로를 설명한다. 앞 절의 GPIO42 상태등과 GPIO1 입력 선택안을 반영했다. 별도 C36 NMEA 보드는 유지한다.
- **원문과 적용 사례** 앞 절의 RAK3112 Pin Definition 패드 11·19·26, ESP32-S3 데이터시트 v2.2 18쪽 표 2-2 및 20~22쪽, ESP-IDF v6.1.1 TWAI·RMT와 WS2812 사례를 재사용했다. RF C72는 앞서 확인한 Taoglas SPE-19-8-045-N §7.2, 23쪽 중앙 배치의 초기 개방 조건을 따른다.
- **설계 판단** 경기정은 U5·R21·C17만, 코치보트는 R72만 GPIO1에 연결한다. 두 출력의 충돌과 CAN RX의 100 nF 부하를 피한다. GPIO38 송신은 R71을 유지한다. 두 모델의 GPIO42는 R121로 상태등을 구동한다. 디버그 R73은 R71과, R74는 R121과 택일한다. GPIO0은 부트 전용이다. R72와 R74의 위치를 바꿔 두 미사용 분기를 줄였다.
- **정정** 기존 실장표와 C72 주석은 초기 미실장인데 KiCad의 모델별 선택 정보가 빠져 있었다. 네 가지 실장 예시에만 기존 조건을 복원했고 공유 회로에는 C72를 그대로 표시한다. 실장표의 품번과 수량 변화는 없다.
- **검증** [설정표·검사 결과](C38/README.md). 183개 넷, 722개 핀의 전후 대조와 네 가지 BOM 대조 완료. 메인 ERC 위반·DRC 오류·미연결·회로도 불일치 0건. 기존 실크 경고 27건. GPIO1 기동 및 수신 파형과 부하 상태의 실측은 남아 있다. 펌웨어는 변경하지 않았다.

### 2026-12-16 · C38 메인 실크 정정과 배선 대조

- **사용자 요청** 남아 있던 실크 경고 27건의 원인 해소와 앞서 정한 PCB·RF·EMI 기준 재검토. 메인 실크 13개의 문구는 유지했다. 배선·부품·마스크와 NMEA PCB는 변경하지 않았다.
- **원문** [Hirose U.FL 2025년 8월판 12쪽](../sources/expansion-selection-20261208/hirose-ufl.pdf#page=12)의 중앙 배선 금지와 스텐실 치수, [TI TPS63070 SLVSC58B §11.1 32쪽](../sources/support-circuits-2026-12-06/TPS63070.pdf#page=32)의 전력·제어 귀환, [Bosch BMP581 DS004-13 §8.2 69쪽](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp581-ds004.pdf#page=69)의 하부 배선 회피를 대조했다. 기존 C36 제작 사양과 C37 IPC·IEC 공개 자료는 [검토서](C38/routing-review.md)에 적용 범위를 남겼다.
- **사례와 측정** TI SBAA405B 25쪽의 분리면 횡단 회피 예시를 적용했다. [C38 실제 배선](C38/route-lengths.csv)의 4층 12개 넷에서 [기준면 전환 26곳](C38/ref-splits.csv)을 확인했다. C37과 동일하다. SPI SCK는 J16 아래를 지난다. U8.10과 4는 같은 국부 구리면의 비아 1개를 공유한다. U30.8~9 사이 앞면 접지와 뒷면 CHG_IN_N의 우회를 권한다.
- **제조 판단** J10·14·15의 중앙 F.Mask와 3개 패드 개구 사이에 각각 0.01 mm 마스크가 남는다. 앞면 동박·페이스트를 유지하고 중앙 개구만 1.95 × 1.60 mm로 줄인 복사본에서 해당 9곳의 폭 0.15 mm를 확인했다. 사용자 확정 사양으로 적용하지 않았다. 실제 원본 거버의 개구 사이 최소는 앞면 0.01, 뒷면 0.10 mm다. 원본에서 [실크 수정 전](C38/silk-before.drc.json) 27건 → [재검사](C38/main.drc.json) 경고·오류·미연결·회로도 불일치 0건이다. 임피던스와 완제품 EMC는 실물 시험 전이다.

## 2026-12-16 · C38 메인과 C36 NMEA 2000의 배치·배선 및 선박 EMC 재검토

[검토서 및 원문 링크](C38/standards-review.md) · [CAD 좌표와 거리 43건](C38/standards-measurements.csv) · [검사 원본](C38/standards-check/) · [GNSS](C38/gnss-input.png) · [SD와 버튼](C38/sd-esd.png) · [절연 경계](C38/clearance.png)

- **사용자 요청** 지정한 IPC·IEC 5개 기준을 적용해 부품 위치와 배선을 다시 확인한다. 이번에는 검토만 수행했다. 4층 전환, 부품·배선 이동 및 외장 안테나용 실장 변경은 제안 상태다.
- **공개 범위** [IPC-2221C 2023-12](https://www.electronics.org/TOC/IPC-2221C-TOC.pdf) 목차 §8.1.2·9.2.1.2·9.3·10.1.3(73·99·102·107쪽), [IPC-2228 2022-10](https://www.electronics.org/TOC/IPC-2228_TOC.pdf) §3.2.4.1.1~3·6.1~2·A.3(4·10·20쪽)의 공개 항목에 대응해 검토했다. IPC 전문 대조와 조항별 수치 판정은 미완료다.
- **선박 EMC** [IEC 60945:2002 §9.3, 91~93쪽](https://law.resource.org/pub/us/cfr/ibr/inc/iec/iec.60945.2002.pdf#page=93)은 156~165 MHz 특별 측정 절차가 있다. [IEC 62742:2021 공개본 9~10쪽](https://cdn.standards.iteh.ai/samples/19058/9125c001e435455c8faa6bbde059c8aa/IEC-62742-2021.pdf#page=12)은 비금속 선체의 VHF·AIS 인접 방사원을, [IEC 60533:2015 부록 B.2.5 40~41쪽](https://law.resource.org/pub/us/cfr/ibr/inc/iec/iec.60533.2015.pdf#page=42)은 금속 선체의 케이블 분류와 이격을 다룬다. 장비 케이스와 선체 분류를 구분한다. 실선·시험실 검증은 남았다.
- **제조사 원문과 사례** [TI ISO1044 SLLSFB0A 25~27쪽 §10·11 및 그림 11-1·2](https://www.ti.com/lit/ds/symlink/iso1044.pdf#page=26)의 저방사 설계는 최소 4층을 명시하고 VCC2 디커플링은 같은 면에서 가깝게 배치한다. [TRACO TMR 6-2411WI 2024-02-07 3쪽](../sources/review-c10/TMR6WI.pdf#page=3)의 EN 55032 방출값은 외부 필터 조건이다. [MCP1792 DS20006229D §4.2 13쪽](../sources/review-c13/MCP1792-DS20006229D.pdf#page=13)은 출력 커패시터 근접 배치, [Telit 1VV0301705 Rev.5 17~18쪽](https://manualzz.com/doc/77923850/telit-wireless-solutions-se868sy-d-hw-design-manual)은 전원 입력 바이패스 근접 배치를 설명한다. [TI SLVA680A 4쪽](https://www.ti.com/lit/an/slva680a/slva680a.pdf#page=4)의 ESD 분기 최소화와 [ST USBLC6-2 Rev.7 6쪽](../sources/support-circuits-2026-12-06/USBLC6-2.pdf#page=6)을 J3·4에 적용했다.
- **현 설계와 판단** 메인 DRC·ERC 0건이다. U10.8과 HOST_RX_3V3 간격 0.20 mm, UI_SDA의 모듈 하부 11.42 mm, J9.4와 C55.1 간격 13.84 mm, J3의 R14 분기에서 U4.1까지 3.37 mm가 수정 후보이다. 네 실장표 모두 R43·70 연결, R81·93·94 개방으로 내장 안테나를 선택한다. U25는 미실장이다.
- **NMEA 실험** 2층 원본 재충전 시 앞·뒷면 버스와 시스템 동박 최소 1.865 / 1.824 mm다. C68·69를 오른쪽으로 0.65 mm, 시스템 GND 경계의 단차를 아래로 2.35 mm 옮긴 2층 복사본은 3.282 / 3.500 mm다. 양쪽 모두 실크 경고 16건·미연결 26건이다. 4층 전환과 U16·C52, U17·C54, D7·F1 근접 배치 후 모든 층에서 다시 계산한다. 수치만으로 절연 인증을 판정할 수 없다.

## 2026-12-16 · 메인 C38 · NMEA C36 모듈별 배선 08

- **사용자 결정** 모듈 내부 연결을 우선하고 모듈 간 배선이 이를 가로지르는 곳을 줄인다. 버튼·상태 신호는 우회를 허용한다. 실장표와 논리 연결은 기존 구성으로 유지한다.
- **원문 재사용** [직전 검토와 출처](C38/standards-review.md). Telit 1VV0301705 Rev.5 §4.3.2 17~18쪽, TI TPS63070 SLVSC58B §11.1 32쪽, TI SLVA680A 4쪽, ST USBLC6-2 Rev.7 6쪽, BMP581 §8.2 69쪽, Hirose U.FL 2025년 8월 12쪽, TI ISO1044 SLLSFB0A §10~11 25~27쪽을 대조했다. [KiCad 10 PCB 편집기 사용자 설명서](https://docs.kicad.org/10.0/en/pcbnew/pcbnew.html#custom_design_rules)는 온라인 문서로 고정 쪽수가 없다.
- **적용 사례** U10 전원 핀 25·27·32에 C38~40을 근접 배치했다. J9.4의 C55·56은 앞면으로 이동했다. J3.1은 U4.6→U4.1을 거쳐 R14로 간다. U8.10은 접지 비아를 추가했다. U30.8·9는 외곽으로 연결했다. NMEA는 ISO1044 권장 4층 구성을 적용해 버스·시스템 사이에서 전원과 접지면을 모두 분리했다.
- **설계 판단** GNSS RF_IN과 HOST_RX_3V3 간격 0.50 mm, SD 클록 최대 80 mm·비아 3개, NMEA 양쪽 간격 3.00 mm는 이 프로젝트의 배선 목표다. IPC·IEC 규격값으로 인용하지 않는다. [새 규칙으로 이전 원본을 검사한 결과](C38/routing-08/main-before-new-rules.json)에는 메인 위반 59건이 검출됐다. 재충전된 동박까지 포함한 NMEA 최소 간격은 [보조 측정](C38/routing-08/planes.txt)에서 연결된 도체 3.50 mm, U20 미연결 패드 포함 3.38 mm다. 단순 영역 간격 검사로 절연 내력과 연면거리를 확정하지 않는다.
- **결과와 한계** [배선 08](C38/routing-08/README.md) 기준 메인 비아 279→290, L4 경로의 L3 넷 변경 26→12. 양쪽 DRC·ERC·미연결·회로도 불일치 0건이다. 50 Ω·90 Ω, U1 하부 텐팅, NMEA 절연, 완제품 EMC는 추가 확인한다.

## 2026-12-16 · 메인 C38 · NMEA C36 모듈별 배선 09

- **사용자 결정** 모듈 내부 배선을 먼저 확보한다. 다른 모듈을 가로지르는 선을 줄이기 위해 중요도가 낮은 경로의 우회를 허용한다.
- **원문 재사용** [CEVA BNO08X v1.17 13·16쪽 그림 1-11·1-18](../sources/selected-parts-2026-12-06/BNO08X-v1.17.pdf#page=13), [Diodes PAM8904E DS41667 Rev.4-2 핀 설명 2쪽](../sources/antenna-c16/Diodes_PAM8904E_DS41667_Rev4-2.pdf#page=2), [TI SN74LVC1G34 SCES519O §8.3~8.4 15쪽](../sources/usb-bias-sense-c22/sn74lvc1g34.pdf#page=15), [TI TPS63070 SLVSC58B §11.1 32쪽](../sources/support-circuits-2026-12-06/TPS63070.pdf#page=32), [기존 검토의 TI ISO1044 SLLSFB0A §10~11 25~27쪽](C38/standards-review.md)을 적용했다.
- **적용 사례** U2 주변 Y1과 부하 커패시터를 정렬했다. U3의 두 승압용 커패시터는 핀별 CN·CP 연결을 유지하며 순서를 바꿨다. U28과 100 nF C85를 충전부에 함께 배치했다. U7의 PROG 선을 1.71 mm로 줄이고 U8 아래 충전 상태선을 제거했다. NMEA의 선택 종단 R62는 앞면으로 옮겼다. 기존 모델별 실장 조건은 유지했다.
- **설계 판단** PPS 측정 분기와 U28 출력 경로를 늘려 주 PPS와 버퍼 앞의 약한 풀업 신호를 짧게 유지했다. U28 입출력 길이는 각각 24.07 mm와 107.71 mm다. 일반 신호 폭은 사용자 지정 0.15 mm를 유지했으므로 TI 권장 8~12 mil과 차이가 있다. 전환 파형을 확인한다. U29 중심의 3 × 3 mm 영역을 피하도록 부저 PWM을 우회한 것은 이 보드의 배치 판단이다.
- **결과와 한계** [배선 09와 검사 기록](C38/routing-09/README.md)에서 메인 비아 290 → 282, NMEA 35 → 33, 메인 4층 경로 아래 3층 넷 변경 12 → 3곳을 확인했다. 두 보드 모두 기존 설정에서 DRC·ERC 위반, 미연결과 회로도 불일치 0건이다. 50 Ω·90 Ω 임피던스, 텐팅과 기구 간섭, 실장 후 RF·센서·절연·EMC 시험은 남아 있다.

## 2026-12-16 · C38 배선 09 선폭 전환 검토

- **사용자 관찰** 굵은 선과 가는 선의 접속부가 끊겨 보이고 선폭이 갑자기 바뀐다. 다음 내용은 별도 검토용 사본에서 비교한 결과다. 원본 보드와 프로젝트 설정은 유지했다.
- **원문** [KiCad 10 PCB Editor, Teardrops](https://docs.kicad.org/10.0/en/pcbnew/pcbnew.html#teardrops) 온라인판은 고정 쪽수가 없다. 폭이 다른 트랙 사이에 전환 동박을 추가할 수 있고 영역 채우기 때 재생성한다. 선폭 선택 근거는 [배선 09](C38/routing-09/README.md)와 기존 제조사 자료를 따른다.
- **적용 사례** [거버 확대 비교](C38/routing-09/width-review/width-comparison.png)와 [같은 좌표에서 폭이 바뀌는 지점](C38/routing-09/width-review/width-junctions.csv)을 확인했다. 메인의 동일 넷·동일 층·동일 끝점 25곳 중 12곳은 패드 또는 비아, 13곳은 그 밖이다. 도중에 합류한 T 분기와 패드 자체의 폭 차이는 이 집계에서 제외했다. NMEA는 동일 조건 0곳이다. U8에서 L1은 0.25 → 0.80 mm, U3 승압부는 0.15 → 0.30 mm다.
- **설계 판단** 사본에서는 GNSS_PPS_1V8을 0.15 mm로 통일하고 나머지 12곳의 폭 전환을 완만하게 했다. C29·C84 패드 내에서 미세하게 어긋난 선의 중심을 맞추고 VBUS_5V의 사선 한 곳을 45도로 정렬했다. USB J2 전원 인출선 0.20 mm를 일괄 0.30 mm로 넓히면 고정홀과의 최단 간격이 0.2533 mm로 줄어 현행 0.30 mm 규칙을 위반하므로 기존 폭을 유지했다. RF와 USB 데이터선은 유지했다.
- **결과와 한계** KiCad 10.0.8 [메인](C38/routing-09/width-review/main.json)과 [NMEA](C38/routing-09/width-review/nmea.json), [메인 검토안](C38/routing-09/width-review/preview.json)의 DRC 위반·미연결·회로도 불일치는 각각 0건이다. 네 층 거버의 넷별 동박을 합치고 설계상 도금 비아·관통 패드로 층을 연결해 분리된 접점이 없음을 확인했다. 사본은 재충전 후에도 거버 형상이 같았다. 이 검사는 가공 공차, 전류 허용량, 실물 도통을 판정하지 않는다.

## 2026-12-17 · 메인 C38 배선 09 선폭 전환 원본 반영

- **사용자 결정** 12월 16일의 개선안 13곳을 모두 원본에 반영한다.
- **원문 재사용** [KiCad 10 PCB Editor, Teardrops](https://docs.kicad.org/10.0/en/pcbnew/pcbnew.html#teardrops) 온라인판으로 고정 쪽수가 없다. 바로 위 선폭 검토의 제조사 근거와 프로젝트 간격 규칙을 유지했다.
- **적용 사례** [적용 좌표](C38/routing-09/width-review/applied.csv)와 [거버 비교](C38/routing-09/width-review/applied.png). U8 주변 4곳, U3 주변 5곳, VBUS_5V 두 곳, VEXT_CHG 한 곳은 트랙 사이 티어드롭을 적용했다. GNSS_PPS_1V8은 0.15 mm로 통일했다. C29·C84 분기와 VBUS_5V 사선은 검토안대로 정렬했다.
- **설계 판단** 선폭 차이가 큰 구간을 완만하게 하는 목적이다. 패드와 비아의 일괄 적용은 생략했다. KiCad가 생성한 13개 전환 동박 중 VEXT_CHG의 두 개는 같은 좌표에 겹쳐 트랙 사이 접속부는 12곳이다. SYS_RAW와 3V3_AON은 기존 구리면 안에 들어가므로 10곳에서만 티어드롭으로 외곽이 달라진다. 메인 프로젝트의 트랙 간 자동 생성은 이후 배선에도 적용된다.
- **결과와 한계** [검증 결과](C38/routing-09/README.md)에서 원본 거버 네 층이 검토안, 재채움 결과와 일치했다. 메인 DRC·ERC 위반, 미연결 및 회로도 불일치 0건이다. RF와 USB 데이터 배선, 부품과 비아, NMEA 보드, 회로도는 유지했다. 제조 적층과 실물 RF·EMC 검증은 남아 있다.

## 2026-12-17 · 메인 C38 배선 09 RF 급전선과 접지 비아 재확인

- **사용자 요청** RF 급전선 옆 비아의 필요성과 기존 표준 충족 여부를 확인한다. 변경 승인 전 검토이며 회로도·PCB·실장표·규칙은 그대로다.
- **제조사 원문** [Johanson 2450AT18B0100001E Rev.5, 3쪽](../sources/antenna-c16/Johanson_2450AT18B0100001E_Rev5.pdf#page=3)은 평가 기판의 50 Ω GCPW 양옆 접지와 비아를 보여 주며 효율을 위해 접지 비아를 강력히 권한다. [Taoglas GGBLA.125.A Rev.N §7.6~7.7, 인쇄 25~26쪽](../sources/antenna-c16/Taoglas_GGBLA.125.A_RevN.pdf#page=26)은 중앙 배치의 금지영역 둘레에 접지 비아를 권한다. [Analog Devices RF 배선 가이드 그림 1·4·5](https://www.analog.com/en/resources/technical-articles/pcbs-layout-guidelines-for-rf--mixedsignal.html)는 마이크로스트립의 연속 기준면과 접지형 코플래너의 측면 접지 및 비아를 구분한다. [Espressif ESP32-S3 RF](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/pcb-layout-design.html#rf)는 칩 기준 참고 사례다. 두 웹 문서 모두 고정 쪽수 없음.
- **현 보드** [앞면 동박과 비아 확대](C38/routing-09/rf-vias.png). 보드 SHA256 앞 12자리 3988ee14e921. 비아 282개 중 GND 124개. RF 15개 넷의 트랙은 전부 앞면, 신호 비아 0개, FTE 2개만 폭 0.40 mm, 나머지는 0.20 mm다. 두 안테나 금지영역 밖의 RF 트랙 동박을 거버 2층 GND 채움에 투영한 미피복 면적은 0 mm²다. 네 실장 예시 모두 R43·R70·R69 실장, R81·R93 개방이다. U1.14·16·36·38 및 U10.7·9에는 각각 근처 GND 비아가 있고 J10·14·15는 접지 패드마다 비아 한 개씩 있다.
- **측정 정정** 과거 C37·C38 검토서의 4.31 mm는 현 WIFI_ONBOARD_RF 전체의 최단거리가 아니다. C74.1 쪽 끝점 (11.675, 1.70)에서 (9.30, 5.30)까지 4.31 mm다. 현 C74~R70 중심선 12.97 mm를 0.01 mm 이하 간격으로 표본화하면 각 점에서 가장 가까운 GND 비아 중심까지 1.40~5.31 mm다. 좌상단 기준 (13.40, 1.70)에서 (11.60, 6.70), (15.20, 6.70) 양쪽까지 5.314 mm다. 비아 간 피치 및 규격 한계와 구분한다.
- **판단** Wi-Fi 급전선 양옆의 1층 접지 동박과 2층 연결을 먼저 검토한다. GNSS는 금지영역 안을 비우고 양옆과 하단 바깥의 접지를 보강한다. LoRa는 U1.37 주변, C57·58, J10 국부 접지 유지가 우선이다. 비아만 일괄 추가하지 않는다. 측면 동박을 추가하면 실제 제조 적층으로 선폭과 간격을 함께 재계산한다. [IPC-2228 2022-10 §6.2, 10쪽](https://www.electronics.org/TOC/IPC-2228_TOC.pdf)은 공개 목차에서 항목만 확인했다. 현 DRC는 RF의 앞면 배선과 신호 비아 금지를 확인한다. 접지 비아 밀도, 50 Ω, IPC 전문 적합성, 완제품 EMC는 미검증이다.

## 2026-12-17 · C38 배선 10 · GCPW와 접지 비아 적용

- **사용자 결정** 한샘디지텍 4층 기준으로 50 Ω을 계산하고 Wi-Fi/BLE, GNSS, LoRa 급전을 GCPW로 변경한다. 원본 메인 PCB와 프로젝트에 반영했다. [설계와 검증](C38/routing-10/README.md) · [전후 비교](C38/routing-10/compare.png)
- **원문** [한샘디지텍 샘플 4Layer 1.6T 적층표](https://www.hsdgt.com/order/sample.html)와 [작업사양 §13 Impedance](https://new.hsdgt.com/order/information.html), 2026-12-17 열람한 웹판, 고정 쪽수 없음. 외층 40 µm, 7628HRC 200 µm, 내층 32 µm, 코어 1.040 mm, 마스크 각 12 µm다. [Isola FR406 Dk/Df Tables 3쪽](https://www.isola-group.com/wp-content/uploads/data-sheets/fr406-laminate-and-prepreg__Dk_Df_Tables.pdf#page=3)은 비슷한 7628의 예다. 한샘 사용 자재의 유전율은 미확인이다.
- **적용 사례** 앞 항목의 Johanson Rev.5 3쪽과 Taoglas Rev.N §7.6~7.7의 배치 원칙을 적용했다. RF 13개 넷의 선폭 0.30 mm, FTE2·3은 0.40 mm 유지, 1층 접지 간격 0.20 mm, 신규 접지 비아 52개. C74~R70에서 가장 가까운 접지 비아 중심까지의 최대 평면거리가 5.314 mm에서 1.472 mm로 줄었다. 앞 항목의 282개와 0.20 mm 선폭은 변경 전 수치다.
- **설계 판단** 절연재 Dk 4.15와 마스크 Dk 3.5를 가정한 2차원 직선부 계산값 50.13 Ω. 선택부, 정합 소자, U.FL, 안테나까지의 실효 임피던스와 EMC는 미검증이다. 제작 전 제조사에 실자재 기준 50 Ω 확인과 쿠폰 측정을 요청하고 조립 후 경로별 VNA 검증이 필요하다.

## 2026-12-17 · C38 · D1~D4 WS2812B-2020-V6 치수와 방향 재검증

- **사용자 요청** 구매한 [C52917434](https://www.lcsc.com/product-detail/C52917434.html)의 크기와 핀을 재확인했다. CAD와 실장 조건은 그대로 유지했다.
- **원문과 정정** LCSC의 2 × 2 mm는 상품표 수치다. [Worldsemi V1.4, 2쪽 외형·권장 랜드와 3쪽 핀표](../sources/worldsemi/WS2812B-2020-V6_V1.4_EN.pdf#page=2)에서 외형 2.20 × 2.00 × 0.84 mm, 단자 상면 좌상 3 DI / 우상 2 GND / 좌하 4 VDD / 우하 1 DO를 확인했다. 실크 삼각형은 설계자가 1번에 둔 표시다. 실물은 상면 내부의 큰 사각형이 위, G·R·B 세 칩이 아래인 방향을 기준으로 한다.
- **적용 사례와 판단** [C38 실장표 네 종류](C38/README.md)와 실제 앞면 0°인 D1~D4를 확인했다. 라이브러리 및 PCB의 16개 랜드는 각 0.70 mm 정사각, 중심 간격 X 1.83 / Y 1.10 mm, 동박·마스크·페이스트 일치. STEP 정점 외곽도 일치했다. C38 회로도에서 다시 추출한 넷리스트와 보드에서 GPIO42 → R121 → D1 → D2 → D3 → D4, 마지막 DO 개방, 2번 GND와 4번 +3V3가 일치한다. 3.3 V 동작 여유는 앞의 C37 검토대로 실기 확인 사항이다.

## 2026-12-17 · C38 배선 10 및 C36 NMEA 전반 CDR

[상세 보고서 39쪽](C38/CDR-20261217/SailingAnalyzer-CDR.pdf) · [모듈별 확대와 근거](C38/CDR-20261217/index.html) · [조치표](C38/CDR-20261217/CDR-actions.csv) · [DRC 비교](C38/CDR-20261217/DRC-comparison.png)

- **사용자 요청과 범위** 위성전자 신뢰성, 상용 태블릿, 해양전자 세 역할의 AI 검토와 원본 대조를 진행했다. PCB와 회로, 원본 실장표, DRC 규칙 및 펌웨어는 변경하지 않았다. 실장·제작·비아 감축 결정을 대신하지 않는다. [검토 원본 해시](C38/CDR-20261217/checks/cli.txt)는 메인 3266ee1f12f1 및 NMEA 82f1f69f77d6이다.
- **검사 결과** KiCad 10.0.8의 원본 ERC, 동박 재채움 DRC, 미배선과 회로 불일치는 각각 두 보드 0건이다. 4층씩 출력한 동박의 연결성 그래프에서 단일 패드 등 포함 메인 183개·NMEA 16개 네트 중 분리 0건이다. 진행 중인 공개 표준 검토와 공인 적합성 시험은 구분한다. [검사 기록](C38/CDR-20261217/checks/geometry.txt)에서 부품쌍 숫자는 순서대로 패드 투영 최단거리와 중심거리 mm다.
- **DRC 원문과 정정** [KiCad 10 PCB 설명서](https://docs.kicad.org/10.0/en/pcbnew/pcbnew.html)의 Board Setup, Solder mask to copper clearance 및 Custom Rule Constraints의 hole_clearance와 physical_hole_clearance 항목을 확인했다. 앞의 두 규칙은 다른 네트의 구리를 검사한다. 프로젝트의 구멍–동박 일반 0.30 mm와 마스크 개구–다른 동박 0.09 mm는 해당 비아와 동일 네트인 패드 개구의 여유를 판정하지 않는다. J2 전면 고정홀의 0.20 mm 예외는 이 세 곳과 무관하다. 양면 텐팅 설정만으로 완전한 피복이 보증되지 않는다. [한샘 작업사양](https://www.hsdgt.com/order/information.html) §2 Solder Mask·Via 처리와 Hole 공차 표를 참고한다. 두 개구 사이 마스크 댐 폭과 이번 비아 구멍–개구 이격은 다른 치수다.
- **적용 사례** 동일한 원본의 별도 복사본에 [비아–SMD 물리 이격 0.15 mm 보조 규칙](C38/CDR-20261217/checks/test-only-rule.txt)을 하나 추가했다. [메인 기본](C38/CDR-20261217/checks/main-baseline.json) 0건에서 [메인 시험](C38/CDR-20261217/checks/main-same-net.json) 3건, [NMEA 시험](C38/CDR-20261217/checks/nmea-same-net.json) 0건이다. 전체 367개 비아의 앞뒷면을 마스크·페이스트 출력과 대조했다. [메인 개구](C38/CDR-20261217/checks/main-mask.csv)와 [NMEA 개구](C38/CDR-20261217/checks/nmea-mask.csv)에서 U28.5만 마스크 이격 0.10 mm 미만이다. U28.5와 같은 +3V3 비아의 드릴에서 패드까지 0.075 mm, 패드의 개구 확장 0.050 mm를 빼면 0.025 mm다. R100.2 및 C35.2는 GND이고 개구까지 각각 0.125와 0.134902 mm다. 0.15와 0.10 mm는 조건 비교용이며 공급자의 불합격 규격으로 해석하지 않는다.
- **원문과 사례** [Espressif USB 배치](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/pcb-layout-design.html#usb) 90 Ω ±10%, [GCT B4 1쪽](../sources/usb-bias-sense-c22/usb4105.pdf#page=1)과 [Hirose DM3D-SF EDC3-156814 Rev.3 3쪽](../sources/connectors-2026-12-08/Hirose_DM3D-SF.pdf#page=3) 대조. 한샘 4층 공칭 치수와 앞선 Dk 가정에서 [USB 2차원 단면 계산](C38/CDR-20261217/checks/usb.txt)은 폭 0.20 mm의 균일 구간을 약 110.8~111.7 Ω으로 추정했다. J2 0.60 mm 도금 장공은 한샘 특수 가공 범위이므로 완성 공차 확인이 필요하다. SCK 72.39 mm 중 L4 64.36 mm이며 U29.5~R118.1은 42.13 mm, SCK와 0.204 mm 간격으로 7.42 mm 평행한다. U28 신호 폭과 입출력 길이는 직전 기록을 유지한다.
- **전원과 구성** [Worldsemi V1.4 3쪽](../sources/worldsemi/WS2812B-2020-V6_V1.4_EN.pdf#page=3)은 절대최대 표에 VDD 3.3~5.3 V를 적고 전기 특성은 5 V에서 명시한다. [TPS63070 SLVSC58B 6~7쪽](https://www.ti.com/lit/ds/symlink/tps63070.pdf#page=6), [TPS22918 SLVSD76C 1쪽](https://www.ti.com/lit/ds/symlink/tps22918.pdf), R117을 적용해 0.30 A 부하 가정 시 약 3.285 V다. [TPL5010 SNAS651A 9~10·14쪽](https://www.ti.com/lit/ds/symlink/tpl5010.pdf#page=9) 기준 R114는 기존 초기 기동 안내처럼 GPIO9 검증 전 개방이다. 예시 4종은 모두 R114 실장으로 되어 있다. R43 실장, R81·R94 개방으로 코치 예시도 GNSS 내장 선택이며 R95가 U22를 끈다. 보드가 외장 안테나에 전원을 공급하는 경우 R43 개방, R81·R94 연결이 필요하다. Q6와 D13은 동시 실장 금지다.
- **해양전자** [TMR 6WI 1~4쪽](../sources/review-c10/TMR6WI.pdf#page=3), [JST GH 1쪽](https://www.jst-mfg.com/product/pdf/eng/eGH.pdf#page=1), [D13 2쪽](https://www.onsemi.com/pdf/datasheet/mbr140sft1-d.pdf#page=2), [ISO1044 SLLSFB0A 8·25~27쪽](https://www.ti.com/lit/ds/symlink/iso1044.pdf#page=8)을 대조했다. U20의 1.2 A를 GH·D13 허용전류로 적용하지 않는다. J17↔J18 1~6번 순서와 GPIO38 TX·GPIO1 RX가 현재 구성이다. [실측 전 설계 기하](C38/CDR-20261217/checks/marine.txt) 기준 절연 간격은 3.50 mm, REMOTE·NC 패드 포함 3.38 mm다. J8에서 F1까지 15.86 mm다. 전원 보호·CAN 귀환과 외부 필터를 검토한다.
- **접지 비아 비교와 판단** Johanson Rev.5 3쪽과 Taoglas Rev.N §7.6~7.7은 직전 기록을 따른다. [ADI/Hittite 3쪽](https://www.analog.com/media/en/technical-documentation/application-notes/layout_guidelines_for_mmic_components.pdf#page=3)과 [Seeed Wio LR2021 §2.1](https://wiki.seeedstudio.com/wio_lr2021_pcb_design_guide/#21-via-spacing)은 간격 비교용이다. 수량 52개는 표준 의무값이 아니다. [복사본](C38/CDR-20261217/checks/trial.drc.json)에서 추가분을 43개로 줄이고 일부 위치를 조정해 총 325개로 검사했다. 단절과 금지영역 내 GND는 0이다. (46.30, 19.90) mm 국부 단독 접지 비아는 유지한다. 334개 원본을 보존했으며 두 안의 RF 동등성은 미확인이다.
- **설계 판단** U28 개구 여유, USB 임피던스·장공, LED 전압, SD·전류 측정 겹침과 코치보트 전원 경로를 우선 검토한다. 열·방수·EMC·실기 검증 전이며 제작 승인 보류를 권한다. 표준 검토 범위, 조립 조건, 모듈별 조치와 검증 방법은 보고서와 색인을 따른다.

## 2026-12-17 · 메인 C38 / NMEA C36 · 한샘디지텍 제조 간격 재검토

- **사용자 결정** 두 프로젝트에 빠진 제조 규칙을 반영하고 U28.5, R100.2, C35.2 인접 비아를 수정한다.
- **원문** [한샘디지텍 작업사양 §1·2·3·5·6](https://www.hsdgt.com/order/information.html), [4층 샘플 적층표](https://www.hsdgt.com/order/sample.html), [KiCad 10 PCB 편집기 Custom Rule Constraints](https://docs.kicad.org/10.0/en/pcbnew/pcbnew.html#custom_design_rules). 2026-12-17 온라인판, 고정 쪽수 없음. J2는 [GCT USB4105 B4 1쪽](../sources/usb-bias-sense-c22/usb4105.pdf#page=1)과 대조했다.
- **설계 판단** 같은 네트 비아 드릴–SMD 동박 0.15 mm, 개별 마스크 확장이 0.05 mm 초과면 0.20 mm, 동박 연결 폭 0.15 mm를 두 보드에 적용했다. 이 값들은 이 프로젝트의 여유 기준이다. 한샘의 비노출 동박 이격과 마스크 댐 기준은 별도로 적용했다. [규칙 표와 출력 검증](C38/routing-11/README.md).
- **적용 사례 및 정정** 새 규칙으로 [수정 전 메인](C38/routing-11/main-before.json) 4건을 재현했다. 세 곳의 가장 가까운 앞면 개구 여유는 각각 0.025→0.191, 0.125→0.287, 0.135→0.203 mm다. 추가로 검출된 J15.2 옆 In2.Cu 접지 연결 폭 0.079 mm는 비아를 0.20 mm 이동해 해결했다. [거버 비교](C38/routing-11/changes.png). [메인](C38/routing-11/main-drc.json)·[NMEA](C38/routing-11/nmea-drc.json) 저장본과 영역 재채움 결과 모두 위반과 미연결 및 회로도 불일치가 없다. NMEA PCB 형상과 기존 RF 접지 비아 52개는 유지했다.
- **조건** U29·U15의 최소 마스크 댐 0.100 mm는 녹색 등 기준에 맞고 흑백 등 0.120 mm 조건에는 부족하다. 추가 마스크 확장과 J2 폭 0.60 mm 특수 장공의 도금 후 공차를 제조사에 확인한다. 기존 CDR은 수정 전 기록으로 보존한다. USB 차동 임피던스 등 미해결 항목은 계속 제작 보류다.

## 2026-12-17 · 메인 C38 / NMEA C36 · DRC 비활성 항목과 선폭 검증

- **사용자 요청** DRC 설정을 재확인했다. CAD와 규칙의 변경은 시험 사본에만 적용했다.
- **원문** [KiCad 10 PCB Editor](https://docs.kicad.org/10.0/en/pcbnew/pcbnew.html) Net Classes, Design Rules Checker의 Ignored Tests, Track width 및 Custom Design Rules, 2026-12-17 웹판, 고정 쪽수 없음. 넷 클래스의 선폭은 배선 기본값이다. DRC에서 해당 선폭을 강제하려면 별도의 최소·최대 제약이 필요하다. [AE1 근거](../sources/antenna-c16/Taoglas_GGBLA.125.A_RevN.pdf#page=23)는 기존 중앙형 검토 Rev.N §7.2~7.7을 재사용했다.
- **정정** [메인](C38/routing-11/audit/main-original.json)과 [NMEA](C38/routing-11/audit/nmea-original.json)의 0건은 현재 활성 검사 기준이다. 개별 제외 0건이며 두 프로젝트에서 비아 중심 정렬, 심볼의 풋프린트 필터, 풋프린트 유형, 코트야드 누락, 튜닝 프로파일 형상 5종이 비활성이다. KiCad 10.0.8에서 다섯 항목을 경고로 켜고 영역 재채움과 회로도 대조를 포함해 검사했다.
- **실제 결과** [메인 경고 3건](C38/routing-11/audit/main-strict.json), [NMEA 0건](C38/routing-11/audit/nmea-strict.json). U28.5 쪽 +3V3 비아를 직전 작업에서 X 119.900 mm로 옮기면서 선 두 개의 공통 끝점 X 119.925 mm와 0.025 mm 차이가 남았다. 미연결은 0건이다. AE1 심볼과 캐시 필터에는 Corner가 남았고 기본값, 회로도, PCB, 실장표 4종은 모두 Centre다.
- **위반 재현** [이전 메인 형상](C38/routing-11/audit/main-former.json)에서 동일 네트 비아 3건과 접지 연결 폭 1건을 검출했다. NMEA 사본의 [D6 드릴 간격](C38/routing-11/audit/nmea-drill-d6.json)과 [절연 간격 위반](C38/routing-11/audit/nmea-isolation.json)도 검출했다. 메인에서 [USB_DN](C38/routing-11/audit/main-width-usb.json)을 0.20에서 0.15 mm로, [WIFI_RF](C38/routing-11/audit/main-width-rf.json)를 0.30에서 0.15 mm로 한 구간씩 바꾼 사본은 각각 통과했다.
- **시험 사본** U28 비아 중심을 기존 꺾임점에 맞추고 AE1 라이브러리와 시트 캐시의 필터를 Centre로 정정했다. 비활성 5종을 켜고 현재 폭 USB 0.20, RF 0.30, AE1 FTE 0.40 mm를 범위 제약으로 시험했다. [메인](C38/routing-11/audit/main-proposal.json)과 [NMEA](C38/routing-11/audit/nmea-proposal.json) 경고·오류·미연결·회로도 차이 모두 0건이고 [USB](C38/routing-11/audit/main-proposal-USB_DN.json)와 [RF](C38/routing-11/audit/main-proposal-WIFI_RF.json) 폭 변경을 각각 검출했다. 이 시험은 선폭 변경 검출용이다. [USB 단면 추정](C38/CDR-20261217/checks/usb.txt)은 약 111 Ω이므로 90 Ω 목표에 맞춰 최종 선폭·간격을 결정해야 한다.

## 2026-12-17 · C38 메인과 C36 NMEA 원본에 검사 활성화 및 선폭 제약 반영

- **사용자 결정** 양쪽 프로젝트의 비활성 검사 복원, PCB 경고 세 건 수정, RF와 USB 선폭 검사 및 거버·리턴패스 재검토를 승인했다. USB 용도는 개발과 로그 위주다. 직전 시험 사본의 상태를 [원본 검증 결과](C38/routing-12/README.md)로 갱신한다.
- **원문** [KiCad 10 PCB Editor](https://docs.kicad.org/10.0/en/pcbnew/pcbnew.html) Net Classes, Ignored Tests, Custom Design Rules. [Espressif ESP32-S3 PCB Layout](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/pcb-layout-design.html) RF 및 USB 항목은 외층 RF와 주변 접지 비아, USB 90 Ω ±10%를 권고한다. 웹 문서는 2026-12-17 확인, 고정 쪽수 없음. [ESP32-S3 v2.22 56쪽 §4.2.1.8](https://documentation.espressif.com/esp32-s3_datasheet_en.pdf#page=56)에서 Serial/JTAG의 Full-speed 장치를 확인했다. [TI SBAA405B 25~26쪽](https://www.ti.com/lit/an/sbaa405b/sbaa405b.pdf#page=25)은 기준면 전환의 리턴패스 검토에 적용했다.
- **적용 및 정정** 각 프로젝트 DRC 62종, ERC 47종의 무시·제외 0건이다. U28.5의 +3V3 비아를 X 119.925로 맞춰 두 트랙을 정렬했다. C85.1 개구까지 최솟값은 0.1733 mm다. AE1은 [Taoglas GGBLA.125.A Rev N](../sources/antenna-c16/Taoglas_GGBLA.125.A_RevN.pdf#page=23)의 중앙 배치에 맞게 심볼과 시트의 필터를 고쳤다. 선폭은 RF 0.30, FTE2·3 0.40, USB 0.20 mm로 감시한다. 19개 넷의 상·하한 위반을 모두 재현했다. DRC는 두 프로젝트 0건이다. ERC는 오류 0건, [경고 메인 10건과 NMEA 1건](C38/routing-12/erc-review.csv)이다. 이전의 ERC 0건 기록은 비활성 검사 복원 전 결과다. 수정 전후 199개 넷, 핀 780개 연결이 일치한다.
- **비용 근거** [한샘 샘플](https://www.hsdgt.com/order/sample.html) 및 [양산](https://www.hsdgt.com/order/mass.html) 추가 가격 3·4항, 2026-12-17 웹판. 1.6T 이하 0.20/0.25 mm 드릴 20% 할증과 PCB 한 개 1만 타, 원판 한 장 5만 타 조건을 대조했다. 메인 345홀과 NMEA 42홀이다. [비아 334개와 33개](C38/routing-12/vias.csv)는 전부 일반 0.60/0.30 mm 관통형이다. RF 접지 52개도 1~4층을 관통하며 1층과 2층 GND에 모두 닿는다. RF 신호 비아는 없다. J2의 도금 장공 네 개는 별도 견적 조건이다.
- **설계 판단** 비아 수에 따른 현 수량의 추가비가 작을 것으로 보아 RF 접지 52개를 유지한다. 52개라는 수량은 규격 요구가 아니다. [거버와 드릴](C38/routing-12/drilled.txt)의 연결은 유지됐다. [기준면 그림](C38/routing-12/return.png)에서 SD_SCK 3.68 mm 층 왕복과 U21 보호 분기, NMEA CANH/L의 버스 전원면 구간을 확인했다. USB 기존 단면 계산은 약 111 Ω이다. 목표 조정, 시제품 시험과 실제 비용 확정은 남아 있다.

## 2026-12-17 · C38 J2 USB4105-GF-A-120 실드 고정 장공 비교

- **사용자 요청** 한샘 일반 장공과 원형 홀 대안 비교. 채택 결정은 보류했다. 기준 PCB 8e514f164ee7, 보드·규칙·라이브러리 원본은 그대로다.
- **원문** [GCT USB4105 B4, 2023-12-18, 1쪽](../sources/usb-bias-sense-c22/usb4105.pdf#page=1)에서 셸 접지는 SH 4개다. PCB 가장자리 쪽 0.60 × 1.40 두 개, 신호 패드 쪽 0.60 × 1.70 두 개의 도금 장공을 권장한다. PCB 레이아웃 공차 ±0.05 mm. Ø0.65 두 개는 위치결정용 비도금 홀이다. [한샘 작업사양 5절](https://www.hsdgt.com/order/information.html) 온라인판 2026-12-17 확인, 고정 쪽수 없음. 장공 공차 ±0.20 mm, 일반 최소 폭 0.70 mm, 특수 최소 0.50 mm, 양호한 가공 길이 기준 2 × 비트 지름 + 0.20 mm. 특수 가공의 별도 요금은 확인하지 않았다.
- **사본 검증** KiCad 10.0.8에서 J2 장공 예외를 제거하고 양쪽 구리 링 0.20 mm를 유지했다. 기존 중심에 원형 Ø1.40 / 1.70을 넣으면 24건, Ø1.20 / 1.50이면 18건의 DRC 위반이 생긴다. 각각 비교용 지름이다. 일반 장공 0.70 × 1.60 / 0.70 × 1.70과 패드 1.10 × 2.00 / 1.10 × 2.10은 형상 변경만으로 SD_SCK·CHG_IN_N 간격 5건, 별도 드릴 최소 간격 0.433 mm로 기준 0.45 미달이다.
- **배선 대안** 절대 좌표 mm 기준 GND 비아 (146.75,148.65)를 (146.85,148.65)로 이동, SD_SCK는 J2 부근 일부만 Y 152.20 → 152.10, CHG_IN_N은 154.60 → 154.70으로 이동하고 양끝 45도 연결을 조정했다. USB D±, 탭 중심, 위치결정 홀은 유지했다. 재채움 DRC 오류·경고·미연결·회로도 불일치 0건, [기존 거버·드릴 검사](C38/routing-11/check_cam.py) 0건, 최소 홀 간격 0.506 mm. 이는 실장 공차, 솔더 충전, 강도 보증과 별개다.
- **설계 판단** GCT 지정 도금 후 완성 치수로 제작 가능하고 별도 비용 부담이 작으면 현 규격을 유지한다. 일반 가공을 원하면 0.70 mm 장공을 우선한다. 제조사 권장 랜드와 달라지므로 양산 전 삽입, 납땜 및 반복 탈착 실물 확인이 필요하다.

## 2026-12-17 · C38 J2 일반 도금 장공 확정

- **사용자 결정** 한샘 일반 폭 0.70 mm를 채택했다. 앞서 검토한 0.60 mm 특수 장공 유지안은 종료했다. J2 USB4105-GF-A-120의 프로젝트 풋프린트와 메인 원본을 변경하고 0.60 mm 예외를 제거했다. SH 네 곳은 기존과 같이 GND다.
- **근거** [GCT USB4105 B4 1쪽](../sources/usb-bias-sense-c22/usb4105.pdf#page=1)과 [한샘 작업사양 5절](https://www.hsdgt.com/order/information.html) 2026-12-17 온라인판. 신호 핀 쪽 0.70 × 1.70 mm, 삽입구 쪽 0.70 × 1.60 mm 각 2개, 둘레 링 0.20 mm다. GCT 권장 레이아웃에서 넓힌 형상으로 첫 조립에서 금속 탭 삽입, 납 채움 및 반복 탈착을 확인한다.
- **적용 및 검증** [원본 결과와 거버](C38/routing-13/README.md)에서 앞서 검증한 SD_SCK, CHG_IN_N과 GND 비아의 국부 조정을 적용했다. 저장본과 구리 재채움 DRC 및 별도 CAM 간격 검사 위반 0건이다. 도금 장공 포함 최소 홀 이격 0.5062 mm. USB D±, J2 탭 중심, 위치결정 홀, 실장표는 유지했다. USB 임피던스는 조정 전이다.

<a id="usb-j2-c38"></a>

## 2026-12-17 · C38 J2 양산 전 확인과 USB 차동 임피던스 검토

- **사용자 결정** J2 일반 도금 장공 변경에 따른 탭 삽입·납땜·반복 탈착 확인을 [양산 전 확인 목록](production-checklist.md)에 등록했다. USB 배선은 검토 단계로 원본은 유지했다.
- **원문** [GCT USB4105 B4 1쪽](../sources/usb-bias-sense-c22/usb4105.pdf#page=1), [Espressif ESP32-S3 Hardware Design Guidelines의 USB 절](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/pcb-layout-design.html#usb), [한샘 작업사양 13절](https://www.hsdgt.com/order/information.html). 온라인판은 2026-12-17 확인, 고정 쪽수 없음. 차동 목표 90 Ω ±10%, 등길이 평행 배선, 연속 기준면과 최소 층 전환이 기준이다. 한샘은 임피던스 검사 성적서와 쿠폰을 안내한다.
- **계산** [4층 1.6T 적층 가정](C38/routing-10/README.md)과 [기존 2차원 해석](C38/CDR-20261217/checks/usb.py)의 solve(w, g, step=0.003)을 사용했다. L1–L2 유전체 0.200 mm, 동박 0.040 mm, 마스크 0.012 mm, 상대유전율 4.15 및 3.5다. W는 각 선폭, S는 두 선 가장자리 사이 거리다. 연속 L2 GND 위 균일한 구간에 대한 추정이며 측면 동박·패드·비아·커넥터·U21 분기는 모델에 포함하지 않았다.

| 거버에서 확인한 구간 | W (mm) | S (mm) | 차동 추정 (Ω) |
|---|---:|---:|---:|
| 원본 수평·수직 | 0.200 | 0.250 | 110.8 |
| 원본 45도 | 0.200 | 0.25962 | 111.7 |
| 사본 수평·수직 | 0.300 | 0.210 | 90.3 |
| 사본 45도 | 0.300 | 0.20912 | 90.2 |

- **적용 사례** C38 메인 사본의 USB_DP/DN, MCU_DP/DN과 전용 선폭 규칙만 조정했다. 주요 평행 구간 중심 간격은 0.45 → 0.51 mm다. 대각선 시작점을 왼쪽으로 이동해 USB_DP와 DISP_MOSI 배선 최소 간격을 0.214 → 0.489 mm로 확보했다. 기존 부품, 비아, 타 신호선은 그대로다. KiCad 10.0.8 구리 재채움 DRC 오류·경고·미연결·회로도 불일치·무시 0건이다.
- **설계 판단** 사본의 0.30 / 0.21 mm로 제조사에 문의하고 최종 적층, 동박과 마스크, 주변 구리에 맞춰 보정한다. DRC와 단면 계산만으로 실물 임피던스를 확정하지 않는다.

## 2026-12-17 · C38 메인 USB 0.30 / 0.21 mm 적용

- **사용자 결정** 사본에서 검토한 선폭과 평행 간격을 메인 원본 및 DRC에 반영했다. 상단의 0.20 / 0.25 mm 기록은 변경 전 치수다.
- **근거** [이전 적층 가정과 Espressif 지침](#usb-j2-c38), [KiCad PCB Editor 10.0 사용자 규칙](https://docs.kicad.org/10.0/en/pcbnew/pcbnew.html#custom_design_rules)의 diff_pair_gap 및 track_width 항목. 온라인판 2026-12-17 확인, 고정 쪽수 없음.
- **적용과 검증** [원본 및 거버](C38/routing-14/README.md)에서 4개 넷 38개 트랙의 폭은 모두 0.30 mm다. 45도 구간도 0.21000 mm로 조정했다. 저항과 커넥터·ESD 분기에는 부품 피치를 반영했다. 사본에서 간격 과소·과대와 선폭 오류 검출을 확인했다. 원본 재채움 및 저장본 DRC, CAM 간격 검사와 드릴 반영 183개 넷 도통 검사에서 위반 0건이다.
- **설계 판단** 90.3 Ω은 평행 단면 예상치다. 제조사 적층과 임피던스, USB 양방향 인식 및 J2 장공 실물 검사는 [양산 전 목록](production-checklist.md)에서 관리한다.

## 2026-12-17 · C38 배선 14 이후 임피던스 검토

- **원문** [RAK3112 데이터시트 RF 절](https://docs.rakwireless.com/product-categories/wisduo/rak3112-module/datasheet/)은 50 Ω 급전선을 지정한다. [Espressif ESP32-S3 SDIO 절](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/pcb-layout-design.html#sdio)의 50 Ω ±10%는 SDIO 기준이다. [ESP-IDF SD SPI 부하 진단](https://docs.espressif.com/projects/esp-idf/en/latest/esp32s3/api-reference/peripherals/sdspi_share.html)과 [Garmin NMEA 2000 종단](https://www8.garmin.com/manuals/webhelp/GUID-1415AAD0-FE63-42A6-8F8D-DB713D616122/EN-US/GUID-FABDEBBC-4930-4460-BC64-232E160406E3.html)을 함께 대조했다. 온라인판 2026-12-17 확인, 고정 쪽수 없음. GNSS 중앙 배치는 Taoglas SPE-19-8-045-N PDF 23~27쪽, Wi-Fi는 Johanson Rev.5 3쪽을 재사용했다.
- **적용 사례** [배선 14 거버](C38/routing-14/rf-usb.csv)와 [접지 검사](C38/routing-14/drilled.txt)에서 RF 15개 넷은 L1 전용이고 신호 비아는 없다. 대표 단면 4곳의 폭은 0.30 mm, 양측 접지 간격은 각각 0.2005 mm다. [공칭 50.13 Ω 계산](C38/routing-10/README.md)은 해당 균일 단면에 한정한다. LoRa 분기점에서 J10 중심까지 1.45 mm, J16 중심까지 1.80 mm다. J16 선 안테나와 J10 외장 안테나는 하나만 연결한다. R69는 0 Ω, C57·C58은 측정 전 개방이다.
- **설계 판단** 현 RF 선폭은 유지하고 배터리와 케이스까지 조립한 시료에서 정합 및 무선 성능을 확인한다. SD는 SPI 방식이다. [SD_SCK](C38/routing-14/references.csv)는 U1.25에서 J9.5까지 72.39 mm, 비아 3개다. L4에서 L1으로 올라갔다 돌아오는 3.68 mm 구간을 먼저 검토하고 수신단 파형과 연속 기록을 확인한다. NMEA 일반 드롭은 기존 R62 미실장을 유지한다. 사용자 질문에 따른 검토 기록으로 PCB와 규칙은 변경하지 않았다.

## 2026-12-17 · C38 메인 microSD SPI 배선 적용

- **사용자 결정** 메인 원본의 SCK를 50 Ω 목표로 설계하고 네 신호의 길이와 비아를 줄여 DRC와 거버를 재검증한다.
- **원문과 적용 사례** [한샘디지텍 4층 1.6T 표](https://www.hsdgt.com/order/sample.html), [ESP32-S3 배치 지침 SDIO 절](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/pcb-layout-design.html#sdio), [ESP-IDF SD SPI 부하 진단](https://docs.espressif.com/projects/esp-idf/en/latest/esp32s3/api-reference/peripherals/sdspi_share.html)은 2026-12-17 확인 온라인판으로 고정 쪽수가 없다. [기존 단면 모델](C38/routing-10/README.md)과 같은 재료 가정을 썼다. SDIO 사례의 수치는 SPI 클록 설계의 참고값이다.
- **설계 판단** U1.25–J9.5 선폭 0.35 mm, 균일 단면 50.28 Ω 예상. SD 신호 비아 12→4개, 분기 포함 평면 길이 295.75→252.94 mm. R65·R66은 뒷면으로 옮기고 R67·R76 위치를 조정했다. 위에서 검토한 72.39 mm와 비아 3개는 변경 전 SCK다. [원본과 거버 대조](C38/routing-15/README.md)에서 66개 구간이 일치하고 DRC 및 CAM 위반은 0건이다.
- **남은 검증** SCK의 L2 GND에서 L3 +3V3로의 기준면 전환은 실물 검증 전이다. 쿠폰 및 수신단 파형과 연속 기록은 [양산 전 목록](production-checklist.md)에 남겼다.

## 2026-12-17 · C38 SD_SCK 귀환 경로와 C21 이동 가능성 검토

- **사용자 질문과 적용 상태** 기존 바이패스 커패시터를 옮길 수 있는지 사본으로 검토했다. 원본 PCB·회로도·실장표·기존 거버는 유지했다. C21 공통 실장과 아래 좌표는 제안이며 미확정이다.
- **원문** [Microchip MCP6041/2/3/4 DS20001669E, 2019, 15쪽 §4.6](https://ww1.microchip.com/downloads/en/DeviceDoc/20001669e.pdf#page=15)은 0.01~0.1 µF를 전원 핀 2 mm 이내, 선택형 1 µF 이상 벌크를 100 mm 이내에 둘 수 있다고 설명한다. [TI SLLA284G, 2023-09 개정, 16~17쪽 그림 4-14](https://www.ti.com/lit/an/slla284g/slla284g.pdf#page=16)는 GND와 전원 기준면 전환 시 두 비아와 커패시터를 거치는 귀환 경로를 보인다. [TI SBAA405B, 2021-04 개정, 25~26쪽](https://www.ti.com/lit/an/sbaa405b/sbaa405b.pdf#page=25)의 면간 커패시터 배치도 참고했다. 후자의 두 자료는 타 기기 설계 사례이며 SD SPI의 의무 규격이 아니다.
- **부품 선정 판단** [저장된 RAK 최소 회로](../sources/support-circuits-2026-12-06/RAK3112-minimal-schematic.png)에 해당하는 C1~C3 및 카드용 C55·56을 유지한다. C21은 U5용 1 µF 0603 CGA3E1X7R1E105K080AC다. [경기정 I²C](C38/main-Race_I2C.csv)와 [경기정 UART](C38/main-Race_UART.csv)는 C21을 실장한다. [코치 I²C](C38/main-Coach_I2C.csv)와 [코치 UART](C38/main-Coach_UART.csv)에서는 U5와 함께 C21을 비운다. 코치에서도 적용하려면 C21만 실장 대상으로 바꾼다. 이전 19.58 mm는 네 구성 공통인 C3까지의 거리다. 경기정에서는 SCK 비아와 현행 C21 중심 거리가 9.20 mm다.
- **사본 배치와 검증** [거버 비교 그림](C38/routing-15/C21-study/C21.png). 기판 좌상단 기준 mm, 모두 뒷면이다. C21 (19.05,28.75), C20 (25.05,18.65), R66 (17.90,27.225). SCK 비아 (20.50,27.20)에서 C21 중심까지 2.12 mm, 기존 +3V3 비아 (19.70,27.65)까지 0.92 mm, 새 GND 비아 (20.55,28.075)까지 0.88 mm다. 두 기준면에 각 비아 동박 접촉 확인. U5.8에서 C20.1까지 패드 중심 간 2.61→1.86 mm, C21.1까지 11.25 mm. U5의 기존 접지 비아를 (26.75,19.15)로 옮기고 SVC_TX 일부를 조정했다. R66을 위로 0.425 mm 옮겨 MOSI의 풀업 분기가 1.225→1.650 mm가 된다. SCK·RF·USB 트랙은 유지한다. 총 비아 327→328개. [KiCad 저장본 DRC](C38/routing-15/C21-study/drc.json), [재채움 후 DRC](C38/routing-15/C21-study/refill.json), [CAM 간격](C38/routing-15/C21-study/cam.txt) 위반 0건, [드릴 반영 도통](C38/routing-15/C21-study/drilled.txt) 183개 넷 단선 0건이다. 고주파 귀환 임피던스와 J9.5 파형, 연속 기록은 실측 전이다.

## 2026-12-17 · C38 SD_SCK 귀환 경로 원본 적용

- **사용자 결정** 기존 C21을 옮기고 주변 배선을 정리한다. 직전 제안에 따라 C21을 경기정과 코치보트 공통 실장으로 반영했다. [원본 배치와 검증](C38/routing-16/README.md) 및 [네 실장 구성](C38/README.md)이 현행 기준이다.
- **근거** 바로 위 Microchip DS20001669E 15쪽 §4.6, TI SLLA284G 16~17쪽 그림 4-14, SBAA405B 25~26쪽의 같은 조건을 재사용했다.
- **최종 배치** 뒷면 C21 (19.50,28.75)과 R66 (17.90,27.25)의 3.3 V 패드를 일렬로 놓았다. SCK 비아에서 C21 중심 1.84 mm, 전원 비아 0.90 mm, GND 비아 1.26 mm다. 두 면의 비아를 X 19.60 mm에 정렬해 0.825 mm 간격으로 배치했다. C20 (25.05,18.30)과 U5.8의 전원 패드 중심 간격은 1.825 mm다. SCK 배선은 유지하고 MOSI 풀업 가지선은 0.40 mm 늘렸다. SVC_TX는 0.44 mm 짧아졌다.
- **검증** ERC 오류 0건 및 기존 경고 10건, DRC·CAM 위반 0건, 원본 도통 검사 183개 넷 단선 0건. J9.5 파형과 연속 쓰기는 실측 전이다.

## 2026-12-17 · C38 · R123, C85, U29 및 NMEA 2000 배선

- **원문** [TI SCES877B 19쪽 §7.3.9](https://www.ti.com/lit/ds/symlink/sn74axc4t245.pdf#page=19)에서 U12 내부 풀다운 71 kΩ 전형값과 외부 풀업 권장 상한 7 kΩ을 확인했다. [ESP32-S3 데이터시트 17쪽](https://documentation.espressif.com/esp32-s3_datasheet_en.pdf#page=17) 및 [ESP-IDF GPIO](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/gpio.html)를 대조했다. [Worldsemi V1.4 3~5쪽](../sources/worldsemi/WS2812B-2020-V6_V1.4_EN.pdf#page=3)의 전기 특성은 5 V 조건이다.
- **적용 사례와 정정** C38의 R105는 499 Ω이다. GPIO43 LOW일 때 R39의 전류는 약 590 µA로 계산된다. HIGH로 유지해도 내부 풀다운 경로는 남는다. 원래 C85.1과 비아 링은 둥근 모서리를 반영하면 0.023 mm 떨어져 있었다. 이동 후 0.131 mm다. [두 보드의 전후 비교와 검증](C38/routing-17/README.md).
- **설계 판단** D1 입력 R123 100 kΩ을 공통으로 추가했다. GPIO43 HIGH와 GPIO42 LOW 유지 코드는 ESP-IDF v6.1 컴파일 예제다. 운항 펌웨어 적용과 실측은 남아 있다. U29 출력과 SD_MISO 사이 평행 배선 간격을 늘렸다. NMEA는 F1을 J8 반대면에 배치하고 U20을 우측으로 2.75 mm 이동했다. CAN 귀환 경로에 3층 버스 접지면을 배치했다.
- **사용자 결정** 검토한 변경안을 커밋하고 푸시한다. D20과 R120 실장 조건은 기존대로 유지했다. 경기정의 D20 생략은 제안 단계다.

## 2026-12-17 · C38 e916421 · RF 심층 검토와 J16 납땜 패드 비교

- **원문** [RAK3112 Pin Definition·RF](https://docs.rakwireless.com/product-categories/wisduo/rak3112-module/datasheet/) 웹판, [Johanson Rev.5 2–3쪽](../sources/antenna-c16/Johanson_2450AT18B0100001E_Rev5.pdf#page=3), [Taoglas Rev.N §7](../sources/antenna-c16/Taoglas_GGBLA.125.A_RevN.pdf#page=23), [Hirose U.FL 2025년 8월 12쪽](../sources/expansion-selection-20261208/hirose-ufl.pdf#page=12), [Telit Rev.5 25쪽](../sources/usb-bias-sense-c22/Telit_r5_p25_active_reference.jpg), [TI SLVSEZ7A 4–5·9쪽](../sources/usb-bias-sense-c22/tps22948.pdf#page=9)을 대조했다.
- **적용 사례** [TI SWRA046A 14·28–29쪽](https://www.ti.com/lit/an/swra046a/swra046a.pdf#page=14) 915 MHz 모노폴 절단 시험, [TI SWRA726 14–26쪽](https://www.ti.com/lit/an/swra726/swra726.pdf#page=14) VNA 보정, [Quectel LC26G-TAA V1.0 PDF 31쪽](https://www.quectel.com/content/uploads/2024/05/Quectel_LC26G-TAA_Hardware_Design_V1.0.pdf#page=31) 초크와 바이패스 배치 원칙을 참고했다. 다른 수신기의 부품값을 Telit에 적용하지 않았다.
- **실측 전 설계 검토와 정정** [거버 확대도와 검토서](C38/rf-review-e916421/README.md) · [RF 15개 넷 41개 핀](C38/rf-review-e916421/rf-nets.csv). 과거 문서의 LoRa 3.25 mm는 두 신호 패드 중심 간 거리다. 분기점에서 J10까지 1.45 mm, J16까지 1.80 mm다. C57·58은 4종 BOM에서 빠져 있으나 기본 SMD 좌표와 페이스트에는 남는다. 실제 조립 좌표는 실장표와 대조한다.
- **설계 판단** J16 원본 1.6 × 1.6 mm를 포함한 [7개 복사본](C38/rf-review-e916421/J16.csv)의 DRC·미연결·회로도 불일치는 0건. 중심 유지 2.4 × 1.4 mm를 제안한다. 기존 대비 CAN_RX 간격 1.175 → 0.775 mm, GND 드릴 간격은 둥근 모서리 포함 0.378 → 0.450 mm다. 외장 GNSS 바이어스용 L5.1–C78.1 배선 합계는 17.78 mm로 C78 근접 배치를 제안한다. VNA·방사·동시 송수신 성능은 미측정이다.
- **사용자 요청** LoRa를 포함한 RF 검토, 선 납땜 패드 길이와 주변 부품 배치 검토. 원본 CAD·구매표·실장 구성은 변경하지 않았다.

## 2026-12-17 · C38 · U.FL 직결 안테나 시험 후보

- **원문** [Taoglas FXP890 SPE-23-8-181-A 1·3–4쪽](https://www.taoglas.com/datasheets/FXP890.07.0100C.pdf), [FXP74 SPE-12-8-137/F/OH 1·4쪽](https://www.taoglas.com/datasheets/FXP74.07.0100A.pdf), [TE Linx L000518-01 제품 사양](https://www.te.com/en/product-L000518-01.html) 및 [SHL15 데이터시트 A 1–2쪽](https://www.mouser.com/datasheet/2/418/9/ENG_DS_dnd_ds_GNSS_FPC_25x25_1123_A-3402539.pdf). [Taoglas AGVLB.25B SPE-23-8-223-C 1·5쪽](https://www.taoglas.com/datasheets/AGVLB.25B.07.0060A.pdf)은 1.8–5.5 V, 18 mA, LNA L1/L5 28.3/30.3 dB. [Telit SE868SY-D 예비판 Rev.1 PDF 22쪽](https://atoma.spb.ru/sites/default/files/documents/telit_se868syd_hardware_design_guide_r1.pdf#page=22)은 외부 이득 33 dB까지 기재하지만 EMI 측면에서는 0–8 dB를 권장한다. 최신판 확정 조건으로 간주하지 않는다.
- **적용 사례** [C38 RF 경로](C38/rf-review-e916421/README.md)의 J10·15·14 모두 Hirose U.FL-R-SMT-1(80)이다. 각각 [FXP890.07.0100C](https://www.digikey.kr/ko/products/detail/taoglas-limited/FXP890-07-0100C/21704199), [FXP74.07.0100A](https://www.digikey.kr/en/products/detail/taoglas-limited/FXP74-07-0100A/3877416), [ANT-GNFPC-SHL15100UF](https://www.digikey.kr/ko/products/detail/te-connectivity-linx/ANT-GNFPC-SHL15100UF/22481914)는 100 mm 케이블과 U.FL 호환 플러그를 가진 내장형 비교 후보다.
- **판단** 플라스틱 케이스 안에서 각 포트의 비교 시험에 쓰는 후보로, GNSS는 우선 패시브에 R94 개방을 권한다. 액티브는 바이어스와 수신기 입력 이득 및 동시 송신 시 감도 확인 후 결정한다.
- **사용자 요청** 직결 제품 유무 조사. 선정·구매·CAD 및 실장표 변경 없음.

## 2026-12-17 · C38 · 코치보트 외장 안테나와 방수 패널 선정안

- **원문과 호환 범위** [I-PEX TR-1029, 2쪽](https://www.gradconn.com/Files/Specs/GradConn-MHF-HRS-UFL-Compatibility-Report.pdf#page=2)은 MHF와 Hirose U.FL의 교차 체결 시험이다. 당시 시험 리셉터클은 U.FL-R-SMT(10)으로, 현 U.FL-R-SMT-1(80) 개별 조합의 인증으로 확대하지 않는다. [C38 실장표](C38/main-Coach_I2C.csv)와 [회로 경로](C38/rf-review-e916421/README.md)를 대조했다. 내부는 50 Ω MHF I 플러그형 100 mm 피그테일을 가정하며 MHF4는 제외한다.
- **패널 원문** GCT 제조사 웹 규격과 부품별 1쪽 도면 링크. [N 잭](https://gct.co/connector/n-sp-rm-s-j-o-wp) · [RFCT-N006-F78](https://gct.co/files/drawings/rfct-n006-f78.pdf), [RP-SMA 잭](https://gct.co/connector/sma-rp-rm-s-j-o-wp) · [RFCT-SMA008-F78](https://gct.co/files/drawings/rfct-sma008-f78.pdf), [SMA 잭](https://gct.co/connector/sma-sp-fm-s-j-o-wp) · [RFCT-SMA003-F78](https://gct.co/files/drawings/rfct-sma003-f78.pdf). 각 잭의 O링 및 미체결 IP67/IP68 표기 확인. 가공 치수와 허용 판 두께는 미확인이다. 외부 접점, 체결부 내염성 및 완제품의 방수는 별도 검증한다.
- **LoRa 적용 사례** J10 → [GCT CABLE 329 RF-100-A](https://www.digikey.com/en/products/detail/gct/CABLE-329-RF-100-A/9859837) → [RAK 926016](https://store.rakwireless.com/products/5dbi-fiber-glass-antenna-supports-902-928mhz). 제원은 902–928 MHz, 수직 편파, 5 dBi, 길이 480 mm, N 수, IP67. RAK7240·7249·7289 게이트웨이 외함에 직접 부착하는 사례다. 보트에서는 [RAK9732 1.5 m N 수–수](https://store.rakwireless.com/products/pulsar-cable-lmr400-for-12dbi-directional-antenna)와 [910175 전용 브래킷의 N 암 커플러](https://store.rakwireless.com/products/angle-mounting-plate)를 사이에 넣어 난간에 고정하는 안을 우선한다. RAK 표의 902–930 MHz 0.45 dB 이하는 연장선만의 손실이다. J16 선 없이 R69 유지. 선체와 브래킷을 통한 접지 우회와 송신 EIRP를 확인한다.
- **Wi-Fi/BLE 판단** J15 → [GCT CABLE 138 RF-0100-A-2](https://www.digikey.com/en/products/detail/gct/CABLE-138-RF-0100-A-2/9859849) → [Taoglas GW.52.A153 SPE-23-8-272-B, 1·4쪽](https://www.taoglas.com/datasheets/GW.52.A153.pdf#page=4). RP-SMA 플러그, IP67, 203 mm. 2.4 GHz 피크는 자유공간 2.93 dBi, 시험 접지판 15×9 cm와 9×15 cm에서 각각 5.16 및 5.44 dBi. 실장값은 측정 전이다. R70 개방, R93 연결.
- **GNSS 원문 보완** J14 → [GCT CABLE 162 RF-100-A-1](https://www.digikey.kr/ko/products/detail/gct/CABLE-162-RF-100-A-1/9859846) → [u-blox ANN-MB5-00, UBX-22038811 R03, 5–7·9쪽](https://content.u-blox.com/sites/default/files/documents/ANN-MB5_Datasheet_UBX-22038811.pdf#page=5). SMA 플러그, IPX7, 3 m, 3.0–5.0 V. 5 V 측정 전형값은 17 mA, 케이블 포함 증폭 이득 L1/L5 11.4/12.7 dB이다. [Telit 1VV0301705 Rev.5, 21쪽 표 17·24–27쪽](https://www.manualzz.com/doc/77923850/telit-wireless-solutions-se868sy-d-hw-design-manual)에서도 외부 이득 추정 범위 0–33 dB, EMI 권장 0–8 dB를 확인했다. 앞서 인용한 예비판을 보완한다. R43 개방, R81·R94 연결, LNA_EN과 부하 시 3.3 V 급전, C78 위치, 송신 전후 위성별 C/N₀와 픽스를 확인한다. 자석 베이스는 BNO086에서 멀리 두고 별도 고정한다.
- **사용자 요청과 한계** 코치보트의 방수 패널과 외장 안테나 조합 조사 및 추천. 케이스 치수, 배선 경로, 동시 송신 시 간섭, 염수·진동·누수 시험 전이다. 채택·발주 미확정이며 CAD와 실장표는 변경하지 않았다.

## 2026-12-17 · C38 · 코치보트 외함 SMA 통일 대안

- **원문** [GCT CABLE 162 RF-100-A-1](https://www.digikey.kr/ko/products/detail/gct/CABLE-162-RF-100-A-1/9859846)과 [GCT 표준 SMA 잭](https://gct.co/connector/sma-sp-fm-s-j-o-wp) 사양은 표준 SMA 암, 50 Ω, RG178 100 mm, MHF I, 조립품 3 GHz, 미체결 시에도 패널 IP67/IP68이다. [Pulse W5097 Issue 1619 1–3쪽](https://yageogroup.com/content/datasheet/asset/file/DATASHEET_W5097)은 표준 SMA 수, 90도 가동, IP67, 2.4 GHz 피크 2.2 dBi와 5 GHz대 3.5 dBi로 구분한다. [판매처](https://www.digikey.kr/ko/products/detail/pulse-electronics/W5097/6618517) 대표 이득 3.5 dBi를 2.4 GHz에 쓰지 않는다. 길이는 PDF 3쪽(3.92인치)과 판매처(150.4 mm)가 달라 기구 설계 전 실물·외형도를 확인한다.
- **적용 사례와 판단** 외함 J10·J15·J14에 위 GCT를 각 하나씩 적용할 수 있다. LoRa는 [국내 RG-58 SMA 수–N 수 50 Ω DC~1 GHz](https://www.rfmart.co.kr/goods/rg-58/sma-m-n-m-rg-58) → [RAK 910175의 N 암 커플러](https://store.rakwireless.com/products/angle-mounting-plate) → RAK 926016으로 연결한다. 앞의 N 수–수 RAK9732는 이 구성에 맞지 않는다. J15는 기존 RP-SMA GW.52.A153 대신 W5097, J14는 ANN-MB5-00과 위 외장 급전 설정을 유지한다. 케이블의 실외 방수·내염 등급 및 완제품 방수는 미확인이다. GNSS 급전 포트는 간격·색상·각인으로 구분하고 케이블도 양끝에 표시한다.
- **사용자 요청** 패널 규격 통일 가능성 검토. 부품 확정·발주·회로·PCB·실장표 변경 없음.

## 2026-12-17 · C38 · 코치보트 패널의 암수와 장비별 관행

- **원문** [IEC 61169-15:2021](https://webstore.iec.ch/en/publication/62310) 공개 범위는 50 Ω SMA 체결면과 검사 조건이다. 이 규격에서 응용별 커넥터 배정을 추론하지 않는다. [TE AN-00600, 2023-08, 1쪽](https://www.te.com/content/dam/te-com/documents/appliances/global/an-00600%20-%20Standard%20vs.%20Reverse%20Polarity%20%28RP%29%20SMA%20Connectors-0823.pdf#page=1) 표에서 일반 SMA 잭은 바깥나사와 중앙 소켓, 플러그는 안쪽나사와 중앙 핀이다. RP-SMA는 나사가 같고 중앙 접점만 반대다.
- **장비 사례** LoRaWAN용 [Milesight UC300](https://www.milesight.com/iot/product/iot-controller/uc300)은 50 Ω SMA 암, [TEKTELIC KONA Micro Gen 2 v1.4, 5쪽](https://tektelic.com/wp-content/uploads/TEKTELIC_Kona-Micro-UG_1.4.pdf#page=5)은 RP-SMA 암, [Milesight UG67 2쪽](https://resource.milesight.com/milesight/iot/document/ug67-datasheet-en.pdf#page=2)은 N 암이다. [RUTX11 QSG](https://wiki.teltonika-networks.com/view/QSG_RUTX11)는 Wi-Fi·BT 안테나 RP-SMA 수, GNSS 안테나 SMA 수이다. [Peplink BR1 Pro 5G 4쪽](https://download.peplink.com/resources/br1_pro_5g_datasheet.pdf#page=4)도 Wi-Fi에 RP-SMA와 GPS에 SMA를 쓴다. [em-trak B900 35쪽](https://em-trak.com/wp-content/uploads/2024/07/B900-Series-manual_EN.pdf#page=35)은 외부 GPS에 TNC를 쓴다.
- **설계 판단과 사용자 요청** 외함에 표준 SMA 암 3개를 쓰면 각 상대측은 SMA 수다. J10은 난간용 연장선의 장비 쪽, J15는 W5097, J14는 ANN-MB5-00 케이블 끝에 해당한다. 3.3 V 바이어스가 가능한 J14를 물리적으로 떨어뜨리고 양쪽에 이름을 표시한다. 사용자는 사례와 암수 확인을 요청했으며 실제 변경이나 발주 결정은 없다.

## 2026-12-17 · C38 · SMA와 RP-SMA 및 N형 용도 비교

- **제조사 근거** [Amphenol RF RP-SMA](https://www.amphenolrf.com/en-us/products/rf-connectors/rp-sma-connectors/)와 [TE AN-00600 1쪽](https://www.te.com/content/dam/te-com/documents/appliances/global/an-00600%20-%20Standard%20vs.%20Reverse%20Polarity%20%28RP%29%20SMA%20Connectors-0823.pdf#page=1)은 안테나 임의 교체를 제한하려던 RP 형식의 배경을 설명한다. [미국 FCC DA 00-1087 1쪽](https://docs.fcc.gov/public/attachments/DA-00-1087A1.pdf#page=1)은 과거 사례다. RP 단독으로 인증 충족을 의미하지 않는다. [Amphenol RF N형](https://www.amphenolrf.com/en-us/products/rf-connectors/n-type-connectors/)은 견고한 옥외 접속용이다. [GCT 장착 표](https://gct.co/connector/n-sp-rm-s-j-o-wp)에서 SMA 체결 나사 호칭 1/4인치, N형 5/8인치는 가공 구멍이나 허용 굽힘 하중 수치가 아니다.
- **적용과 판단** 앞의 RAK 480 mm 직접 체결 예시에서는 N형과 별도 지지를 검토한다. 난간이 안테나 하중을 받으면 본체 표준 SMA 3개 통일과 50 Ω SMA 수–N 수 케이블이 가능하다. 두 방식 모두 동축을 케이스 근처에서 고정한다. N형 자체를 수신 거리나 이득 향상으로 계산하지 않는다.
- **사용자 요청** 사용 관행과 장단점 비교. 구성 확정·구매·CAD 변경 없음.

## 2026-12-17 · C38 · 코치보트 플라스틱 외함 직접 고정 조건

- **사용자 정정** 해먼드와 유사한 플라스틱 박스에 안테나를 직접 고정하는 조건이다. 앞서 가정한 금속 외함과 난간 연장 방식은 이 조건에서 제외한다. 구체 모델과 안테나 구성은 미확정이다.
- **근거·적용 사례** [Hammond 1554 제품 사양](https://www.hammfg.com/electronics/small-case/plastic/1554)의 PC형은 옥외용 UV 안정화와 IP66/67/68 시험을 명시한다. 이는 가공 전 외함 기준이다. [RAK 926016](https://store.rakwireless.com/products/5dbi-fiber-glass-antenna-supports-902-928mhz)은 게이트웨이 외함 직접 체결 사례가 있다. [Taoglas A.85.A.101111 SPE-22-8-112-C 1·5·6쪽](https://www.taoglas.com/datasheets/A.85.A.101111.pdf)은 나사 고정형 L1/L5 예시로, 지름 94.3 mm, 1 m RG-174, SMA 수, 1.8–5.5 V 조건이며 현재 외함에 맞는지 미확인이다.
- **판단** J10은 N 암과 480 mm 안테나 체결부 하중 분산 및 회전 방지 검토. 내부 보강판과 O링을 쓸 경우 유효 나사 길이, 내부 안테나·IMU와 간섭 및 진동 후 누수 검증이 필요하다. W5097 직결은 표준 SMA 암이다. 비전도성 플라스틱에서는 C38 기본 내장 Wi-Fi/BLE와 GNSS도 시험할 수 있다. 변경·구매 지시 없음.

## 2026-12-17 · C38 · 경기정 링크와 코치보트 태블릿 연결 구분

- **근거** [RAK3112 NO-IPEX 제조사 핀표](https://docs.rakwireless.com/product-categories/wisduo/rak3112-module/datasheet/)에서 15번 RF_WiFi와 37번 RF_LoRa가 분리돼 있다. [C38 RF 검토 2·3·5절](C38/rf-review-e916421/README.md)과 코치 실장 예시를 대조했다. 앱 프로젝트 specs/README.md 998–1006행은 선수 LoRa 수신 후 BLE로 코치 태블릿에 전송하는 설계다. specs/sailing-device-functional-spec-v2.md 75행의 수면 위 3 m는 코치 LoRa 안테나 설치 기준이며 3 km는 검증 목표다.
- **시험기 사례** lora-range-test/firmware-idf/main/lora.cpp 176행은 922.55 MHz, netsrv.cpp 364·373·976행은 Wi-Fi 구간 BLE 정지·재시작 및 파일 목록 조회다. 양산 펌웨어 구현을 의미하지 않는다.
- **판단** 코치보트의 J15 외장화는 2.4 GHz 구간에 영향을 준다. LoRa 경기정 수신 개선과 구분한다. 플라스틱 외함의 J10 외장·AE1 내장 조건에서 R70 연결과 R93 연결 중 하나만 선택하여 태블릿 통신과 파일 전송을 비교할 수 있다.
- **사용자 요청** 외장 BLE/Wi-Fi 효과 문의, GNSS 내장 검토. 실장 변경·선정·발주 없음.

## 2026-12-17 · C38 · 코치보트 플라스틱 외함 직결 구매 검토

- **품번 대조** [GCT N 잭 제조사 표, RFCT-N006-F78 항목](https://gct.co/connector/n-sp-rm-s-j-o-wp)은 CABLE 329 RF를 O링이 있는 후면 삽입식 N 잭으로 지정한다. [DigiKey 9859837](https://www.digikey.com/en/products/detail/gct/CABLE-329-RF-100-A/9859837)의 상세 설명 일부는 RP-SMA로 표시되나 같은 표의 1차·2차 단자는 N 암과 MHF I 플러그다. 제조사 표 및 한국 유통 목록의 N형 표기와 일치한다. 웹 자료는 고정 쪽수 없음.
- **적용·판단** J10 → CABLE 329 RF-100-A → [RAK 926016](https://store.rakwireless.com/products/5dbi-fiber-glass-antenna-supports-902-928mhz) 외함 직결은 코치 5대에 각 5개. 독립 패널 잭이나 연장선은 추가하지 않는다. [디지키 한국 목록](https://www.digikey.kr/en/products/filter/coaxial-cables-rf/456?s=N4IgjCBcoLQCxVAYygMwIYBsDOBTANCAG4B2aWehA9lANrhwCsAnAMwAcIAuoQA4AuUECAC+YoA) 한 달 전 색인에서 100 mm 166개·31,398원, RAK 공식몰은 개당 USD 35 장바구니 가능, 5개 즉시 출하 수량 미공개. 실시간 재고 확정이나 견적이 아니다.
- **요청** 구매목록 안내. 보강부 두께, 100 mm 도달 여부와 누수·진동은 첫 세트로 검증 권장. 발주·회로·실장표 변경 없음.

## 2026-12-17 · C38 · 코치보트 BLE/Wi-Fi 외장 비교용 구매 목록

- **근거** 위 SMA 통일 검토의 Pulse W5097 Issue 1619 1–3쪽과 GCT 표준 SMA 잭 사양을 적용한다. 디지키 한국의 한 달 전 웹 색인에서 [W5097](https://www.digikey.kr/ko/products/detail/pulse-electronics/W5097/6618517)은 26,423원·55개, [CABLE 162 RF-100-A-1](https://www.digikey.kr/ko/products/detail/gct/CABLE-162-RF-100-A-1/9859846)은 16,248원·722개로 표시됐다. 실시간 가격과 재고는 미확인이다.
- **적용·판단** J15에 외장 시험 시 R70의 0 Ω을 R93으로 옮긴다. 기본 내장 사용 시 위 두 품목은 추가 구매하지 않는다. 시험 1세트 42,671원, 코치 5대 모두 외장 선택 시 213,355원, 배송비와 세금 별도.
- **요청** 구매목록 안내. 외장 채택, 실장 변경 및 발주 결정 없음.

## 2026-12-17 · C38 · 코치 BLE/Wi-Fi 안테나 품절 및 대체품

- **정정·요청** 사용자가 W5097 품절을 확인하고 다른 안테나를 요청했다. 앞의 검색 색인 55개는 현재 발주 근거에서 제외한다. 캡처와 디지키 한국 판매 화면에서 GCT 005·010 수량 및 단가를 대조했다. 아래 수량은 해당 시점 표시이며 재고 확보를 뜻하지 않는다.
- **원문** [Pulse W1095X Issue 1843 1~4쪽](https://yageogroup.com/download/datasheet/W1095) 기본 W1095는 2.4~2.5 GHz, 1 dBi, SMA 수 직선형, 길이 50.69 ± 1 mm, 자외선 보호, 추가 접지판 없는 자유공간 시험. 디지키 속성의 IP67을 정정하며 제조사 원문 1·2쪽은 IP65다. [GCT RFA-100-005 제품표와 IPX5 시험 보고서 목록](https://gct.co/connector/rfa-100-005)은 1710~2690 MHz 포함, SMA 수, 196.5 mm, IPX5. [RFA-100-010 제조사 표](https://gct.co/connector/rfa-100-010)는 2.4~2.5 GHz, SMA 수, 108 mm, 2 dBi, IP 등급 미기재.
- **적용 사례 및 판단** [W1095](https://www.digikey.kr/en/products/detail/pulse-electronics/W1095/9838679) 797개·USD 5.07, [005](https://www.digikey.kr/en/products/detail/gct/RFA-100-005/21690547) 815개·USD 4.37, [010](https://www.digikey.kr/en/products/detail/gct/RFA-100-010/21690614) 358개·USD 2.60. [기존 GCT CABLE 162 RF-100-A-1](https://www.digikey.kr/en/products/detail/gct/CABLE-162-RF-100-A-1/9859846) 1,205개·USD 12.22. 외함 상면 J15 비교 시험에 짧은 고정식 W1095 우선, 꺾임 필요 시 005. IP67 침수·염수 성능이나 실장 후 링크 개선은 확인되지 않았다. 회로 및 발주 변경 없음.

## 2026-12-17 · C38 · 코치보트 BLE/Wi-Fi 외장용 침수 등급 정정

- **사용자 조건과 정정** 일시 침수 보호를 충족해야 한다. [IEC IP 안내 16쪽](https://www.iec.ch/system/files/2024-05/2024_iec_new_age_mobility_a4_en_lr.pdf#page=16)에 따라 물 분사 보호와 일시 침수 보호를 구분한다. 직전 W1095(IP65), RFA-100-005(IPX5) 구매 권고는 철회한다. RFA-100-010도 등급 미확인으로 제외한다.
- **원문** [Taoglas GW.49.A153 SPE-23-8-273-B 1·3·4쪽](https://www.taoglas.com/datasheets/GW.49.A153.pdf) IP67, RP-SMA(M), 123.7 mm, 2.4 GHz 자유공간 피크 2.58 dBi. [GCT RFCT-SMA008-F78 제조사 웹 표](https://gct.co/connector/sma-rp-rm-s-j-o-wp) CABLE 138 RF용 RP-SMA 잭은 O링이 있고 패널 측 미체결 시에도 IP67/IP68이다.
- **적용·판단** 디지키 한국 실제 판매 화면에서 [GW.49.A153](https://www.digikey.kr/en/products/detail/taoglas-limited/GW-49-A153/21777718) 재고 140개·개당 USD 15.25와 [CABLE 138 RF-0100-A-2](https://www.digikey.kr/en/products/detail/gct/CABLE-138-RF-0100-A-2/9859849) 2,021개·개당 USD 12.24 및 두 품목 모두 장바구니 버튼을 확인했다. J15에 100 mm 50 Ω MHF I 플러그를 연결하고 케이스에는 RP-SMA 암을 쓴다. 표준 SMA CABLE 162와 직접 호환되지 않는다. 개별 등급만 확인했으며 두 부품의 체결면·가공한 외함 전체 침수와 염수 성능은 미검증이다. 실장·발주 확정 아님.

## 2026-12-17 · C38 · 코치보트 2.4 GHz RP-SMA 교체형 IP67 안테나 비교

- **원문** [Siretta Delta 45 Rev 2.0, 1·2·8·12쪽](https://www.mouser.com/datasheet/2/1161/Delta_45_Datasheet_2_0-3579340.pdf) 및 [제조사](https://www.siretta.com/products/antennas/delta-45/)에서 DELTA45/X/SMAM/RP/S/35는 RP-SMA 수, O링, IP67(수심 최대 1 m, 30분), 접지판 불필요, 길이 30 mm·지름 27 mm. 디지키의 다른 안테나 PDF 링크와 대표 이득은 사용하지 않는다. [Pulse W5098 A (05/21) 1~2쪽](https://www.yageogroup.com/content/datasheet/asset/file/DATASHEET_W5098)은 RP-SMA, IP67, 150.4 mm, 해양 적용 예시다. [Taoglas GW.23.A151 SPE-24-8-013-A, 1·3·4쪽](https://www.taoglas.com/datasheets/GW.23.A151.pdf)은 21 mm, IP67, RP-SMA 수, 자유공간 효율 23.2%, 15×9 cm 접지판에서 65.1%. 앞의 GW.49.A153 원문 4쪽은 2.4 GHz 자유공간 효율 93%다.
- **판매 화면** 디지키 한국에서 [Delta 45](https://www.digikey.kr/en/products/detail/siretta-ltd/DELTA45-X-SMAM-RP-S-35/25318014) 17개 USD 38.61, [W5098](https://www.digikey.kr/en/products/detail/pulse-electronics/W5098/6618518) 71개 USD 21.52, [GW.23](https://www.digikey.kr/en/products/detail/taoglas-limited/GW-23-A151/22470055) 384개 USD 10.52, [GW.49](https://www.digikey.kr/en/products/detail/taoglas-limited/GW-49-A153/21777718) 140개 USD 15.25와 각각 장바구니 버튼 확인. 1개 단가, 재고 확보 전.
- **판단·요청** 플라스틱 외함의 기존 J15·CABLE 138 RF-0100-A-2에는 GW.49를 우선하고 낮은 돌출이 중요하면 Delta 45를 검토한다. RP-SMA 체결 규격과 실제 O링 밀착은 별개다. 너트·나사 돌출 및 조립 후 침수·염수 내구는 확인 전이다. 사용자 요청은 IP67 제품 조사이고 구매·설계 변경 없음.

## 2026-12-17 · C38 · 코치보트 J15 관절 없는 2.4 GHz 안테나

- **사용자 요청** 휘지 않는 형태를 조사했다. 제품 확정과 발주는 보류한다.
- **제조사 원문** [Taoglas WCM.01.0151 SPE-16-8-24/B/WY 1~4쪽](https://www.taoglas.com/datasheets/WCM.01.0151.pdf)은 ABS 버튼형 19.8 × 14.3 × 16.4 mm, RP-SMA 수, IP67이다. 2.45 GHz에서 자유공간 효율 30.36%, 피크 0.40 dBi이며 10 × 10 cm 접지판 중앙의 효율은 71.44%다. 판매처의 5.4 dBi는 20 × 20 cm 접지판 가장자리 실측 조건이다. [GW.22.5151 SPE-19-8-001 1~3쪽](https://www.taoglas.com/datasheets/GW.22.5151.pdf)은 약 235 mm, RP-SMA 수 직선형, IP67, IK07, 피크 4.64 dBi, 2.45 GHz 효율 70.87%이며 몸체가 유연한 TPEE다.
- **판매 화면** 디지키 한국의 [WCM.01.0151](https://www.digikey.kr/ko/products/detail/taoglas-limited/WCM-01-0151/7035226) 923개·USD 10.30, [GW.22.5151](https://www.digikey.kr/ko/products/detail/taoglas-limited/GW-22-5151/9972807) 155개·USD 14.89, 각 1개 가격과 장바구니 버튼 확인.
- **적용과 판단** 코치보트 플라스틱 외함에 GCT CABLE 138 RF-0100-A-2를 쓸 때, 단단하고 돌출이 적은 구조는 WCM.01, 관절 없는 장거리 통신 시험은 GW.22가 후보다. 두 안테나의 실장 후 통신 거리와 조립체 방수는 검증 전이다.

## 2026-12-17 · C38 · 코치보트 J15의 RP-SMA 체결 시 방수 범위

- **원문** [GCT RFCT-SMA008-F78 제품표](https://gct.co/connector/sma-rp-rm-s-j-o-wp)는 CABLE 138 RF의 후면 장착 RP-SMA 잭에 O링을 쓰며 안테나 미체결 시에도 IP67/IP68을 명시한다. [제조사 제공 시험성적서 DH1510130042A, Version A, 2015-10-20, 본문 2~4쪽](https://gct.co/files/info/gradconn%20nautilus%20dekra%20-moisture%20ipx7-dust-ip6x%20test%20report.pdf#page=3)에는 해당 잭 1개가 포함됐다. 비동작 상태, 수온 25 °C, 시료 최하단 수심 1 m, 30분 후 육안상 내부 침수 없음. [Taoglas GW.22.5151 SPE-19-8-001 3·11쪽, 도면 D02](https://www.taoglas.com/datasheets/GW.22.5151.pdf#page=11)는 제품 IP67 및 부품 ① 방수형 RP-SMA 수 플러그를 명시한다.
- **적용과 판단** CABLE 138 RF-0100-A-2와 GW.22.5151의 조합을 명시한 시험은 확인하지 못했다. 패널 관통부의 내부 유입 방지와 노출된 두 부품 사이의 접점 보호는 구분한다. 실제 플라스틱 패널에서 O링을 도면대로 장착하고 전자부품 없이 조립한 시료로 침수 후 케이스 내부와 분리한 접점의 물기를 따로 확인한다. 간이 확인과 염수 내구, 완제품 IP 등급 시험은 각각 별개다.
- **사용자 요청** 체결 상태의 방수 근거 확인. 구매 및 설계 변경 없음.

## 2026-12-17 · C38 · GW.22.5151과 CABLE 138 RF의 중앙 접점 둘레 실링

- **사용자 질문** 안테나를 조인 상태에서 외부 물이 중앙 접점까지 들어가는지와 그 자리에 별도 오링이 있는지 확인했다.
- **원문** [GradConn CABLE 138 RF Rev 2.0, 1쪽 분해도 및 Detail A](https://media.ic-find.com/datasheets/6c2906ec90f78967f88d7ad97e475b01.pdf)는 RFCT-SMA008-F78의 패널 장착용 오링을 표시한다. 잭의 안테나 맞닿는 면에 두 번째 오링 표기는 없다. [Taoglas SPE-19-8-001 11쪽 도면 D02](https://www.taoglas.com/datasheets/GW.22.5151.pdf#page=11)의 부품 ①은 방수형 플러그 21021BC010000A다. 플러그 안쪽의 접점 둘레 오링 또는 가스켓 상세는 공개 도면에서 식별되지 않는다. [GCT Nautilus 보호캡 안내](https://www.digikey.com/en/product-highlight/g/gradconn/connector-caps)도 내부 실링과 노출된 접속면의 수분을 구분한다.
- **판단** 이 조합에서 접점 둘레의 별도 밀봉 유무는 미확인이다. 도면에 표시가 없다는 이유로 플러그 내부에 실링이 없다고 단정하지 않는다. 중앙 접점의 건조 유지가 필요한 해수 환경에서는 그 조건을 충족했다고 보고 발주하지 않는다. 구매·회로 변경 없음.

## 2026-12-17 · C38 · 코치보트 5대 외장 안테나 구매 후보와 재고 대조

- **사용자 요청** 기존 플라스틱 박스 직결 구성을 기준으로 재고가 있는 안테나 세트를 정리한다. 주문·대체 확정과 실장표 변경은 하지 않았다.
- **원문과 후보** [Nearson SG1019NM-915 제조사 사양표](https://www.nearson.com/antennas/sg1019nm-915-base-station-antenna-902-928-mhz-5-dbi-gain)에서 902~928 MHz, 5 dBi, 수직 편파, 무지향성, N 수, 528 mm, 128 g, IP67을 확인했다. [GCT RFCT-N006-F78](https://gct.co/connector/n-sp-rm-s-j-o-wp)의 CABLE 329 RF는 N 암이다. 두 웹 사양표는 판본과 쪽수 미표시. 기존 [RAK 926016](https://store.rakwireless.com/products/5dbi-fiber-glass-antenna-supports-902-928mhz)은 공식몰에서 35달러, 판매 가능으로 표시된다. 5개 입력 가능하지만 실제 가용 수량 미공개로 수량 확인 합계에서는 제외했다.
- **판매 화면** 디지키 한국에서 제품별 수량과 1~5개 구간 개당 USD 가격을 확인했다. [730-1069-ND](https://www.digikey.kr/ko/products/detail/nearson-inc/SG1019NM-915/7402746) 77개 53.30, [2073-CABLE329RF-100-A-ND](https://www.digikey.kr/ko/products/detail/gct/CABLE-329-RF-100-A/9859837) 415개 22.53, [931-1544-ND](https://www.digikey.kr/ko/products/detail/taoglas-limited/GW-22-5151/9972807) 155개 14.89, [2073-CABLE138RF-0100-A-2-ND](https://www.digikey.kr/en/products/detail/gct/CABLE-138-RF-0100-A-2/9859849) 2,021개 12.24. 각 1개 102.96, 각 5개 514.80이며 세금·운임·방수 소모품 제외. 재고 예약 전이다.
- **적용 사례와 판단** J10은 R69 유지·J16 선 없음, J15는 R70을 R93으로 옮길 때 외장, GNSS는 AE1 내장 유지다. [RAK 옥외 필터 설치 지침](https://docs.rakwireless.com/product-categories/accessories/cavity-band-pass-filter/installation-guide/)은 노출된 RF 접속부에 PVC와 자기융착 테이프를 적용한 사례다. 선택한 N 및 RP-SMA 양쪽 접점의 침수 등급을 입증하지 않는다. 양산 전에 1세트로 100 mm 케이블 도달, 패널 강성, 체결면 침수와 내염을 확인한다.

## 2026-12-17 · C38 · J10 내장형 LoRa 접착식 FPC 비교

- **사용자 요청** U.FL로 연결할 LoRa FPC 안테나 추천. 구매 확정 및 회로·실장표 변경 없음.
- **원문** [Molex PS-2111400100 Rev A, 2·4–5쪽](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/productspecificationpdf/211/211140/2111400100-001.pdf) 및 [AS-2111400100 Rev A, 3·6·13–19쪽](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/applicationspecificationspdf/211/211140/2111400100-000.pdf)은 2111400100의 38×10×0.1 mm 필름, U.FL 호환 100 mm 케이블 및 3M 9077 점착층을 명시한다. 1.5 mm PC/ABS 시험편에 부착한 902–928 MHz 대역 평균 총효율은 60% 초과, 최대 이득은 1 dBi다. 제조사는 접지면에서 5 mm 이상 띄우고 동축을 되꺾어 필름과 겹치지 않게 하도록 권한다. [Taoglas FXP890.07.0100C SPE-23-8-181-A, 1·3–4·11쪽](https://www.taoglas.com/datasheets/FXP890.07.0100C.pdf)은 62.2×20×1.6 mm, MHF I 호환 100 mm, 902–928 MHz 효율 59.2%, 최대 이득 −0.06 dBi다. 완제품에서의 성능은 미측정이다.
- **판매 화면** 디지키 한국 상세 페이지에서 [WM25681-ND](https://www.digikey.kr/ko/products/detail/molex/2111400100/9953925)는 1,847개, 1개 USD 2.61, 25개 이상 구간 USD 2.12920, [931-FXP890.07.0100C-ND](https://www.digikey.kr/ko/products/detail/taoglas-limited/FXP890-07-0100C/21704199)는 171개, 1개 USD 4.88을 확인했다. 조회 시점 표시값이며 재고 예약 전이다.
- **적용 사례와 판단** [C38 실장표](C38/main-Race_I2C.csv)와 [RF 분기](C38/rf-review-e916421/README.md) 기준 J10 U.FL에 직접 체결하며 J16 선 안테나는 연결하지 않는다. 초기 R69 0 Ω, C57·C58 개방. 경기정 플라스틱 케이스에는 폭과 가격 면에서 Molex를 우선 시험한다. 18650 및 PCB 접지면을 피해 임시 고정하고 케이스를 닫아 시험기 922.55 MHz에서 선 안테나와 수신 세기·패킷 손실률을 비교한다.

## 2026-12-17 · C38 · 경기정 LoRa 직선과 FPC 시험 근거 및 코치보트 2세트 비교

- **사용자 요청** 2026-12-17T065351.csv의 5종 각 2개 기준으로 LoRa 선 안테나 대비 FPC 성능 사례와 다른 4종의 절감안을 비교한다. 주문, 조립 방식 확정, CAD 및 구매 파일 수정 없음.
- **실험과 한계** [Mark Zachmann, Testing LoRa Antennas at 915MHz, 2018-08-08, Addendum](https://medium.com/home-wireless/testing-lora-antennas-at-915mhz-6d6b41ac8f1d)은 저자가 Molex 205261로 표기한 FPC와 U.FL 동축 실드를 벗겨 만든 3.2인치 직선을 비교했다. 양쪽 VSWR 양호, 이 두 안테나 간 RSSI·거리 표는 없다. 본문 수신 레벨 표는 다른 안테나들이다. [Electronic Clinic Ra-02 433 MHz, Out of Sight 및 Line of Sight](https://www.electroniclinic.com/arduino-lora-ra-02-range-test-using-different-types-of-antennas/)에서는 양단 FPC와 양단 시판 휩의 장애물 구간이 각각 243 m와 91 m, 가시거리 955 m 지점에서 모두 수신됐다. 직접 납땜한 직선과 다르다. [Makerfabs Nomad Terminal, Outdoor LoRa Field Test](https://www.makerfabs.com/blog/post/exploring-nomad-terminal-from-ceramic-to-fpc-lora-sub-ghz-antenna-optimization)는 868 MHz, SF10, BW125 kHz, 17 dBm에서 동축 FPC판 1.7 km, 포고 FPC판 3 km까지 확인했다. 시험판이 다르고 최종 3 km에서 장소 제약으로 중단했다. 웹 원문 고정 쪽수 없음. 2111400100과 J16의 922.55 MHz 수상 비교 실측은 미확인이다.
- **적용 판단** [기존 ¼파장 계산과 시험 시작 길이](C38/rf-review-e916421/README.md)대로 J16 선의 납땜점부터 끝까지 길이를 관리한다. J10에 Molex 안테나 사용 시 J16 선은 완전히 제거한다. 수신기는 동일한 외장 LoRa 한 세트로 두고 송신 설정·장착 높이·위치·방향을 맞춰 케이스와 배터리가 장착된 경기정 송신측만 교체한다. 방위별 동일 송신 개수 대비 수신율과 SNR을 비교한 후 양산을 결정한다.
- **원문과 판매 화면** [RAK 926016](https://store.rakwireless.com/products/5dbi-fiber-glass-antenna-supports-902-928mhz)은 5 dBi·N 수·IP67·USD 35, 공식몰 판매 중이나 재고 수 미공개. [Taoglas TD.95.6H31 제품표](https://www.taoglas.com/product/868-915mhz-omnidirectional-dipole-terminal/)는 860–928 MHz, N형, IP67, 228 mm. [SPE-20-8-072-B 4쪽](https://www.taoglas.com/datasheets/TD.95.6H31.pdf#page=4)은 915 MHz 자유공간 1.54 dBi, 58.9%로 웹 요약의 최대값과 구분한다. [디지키 한국](https://www.digikey.kr/ko/products/detail/taoglas-limited/TD-95-6H31/13534304) USD 17.11, 355개. [AC66001-NPW 사양서 1–3쪽](https://www.antennacompany.com/wp-content/uploads/datasheet/AC66001-NPW-ds.pdf) N 수, IP67, 표의 2.3 dBi는 300×300 mm 접지판 기준, [디지키](https://www.digikey.kr/ko/products/detail/the-antenna-company/AC66001-NPW/26699896) USD 25.25, 168개. [Joymax GHX-1017NX2W](https://www.joymax.com.tw/en/product_1577690.html) 4.5 dBi, N 수, IP67, [디지키](https://www.digikey.kr/en/products/detail/joymax-electronics/GHX-1017NX2W/22156071) USD 48.87, 164개.
- **마운트 변경안** [Seeed 100052125](https://www.seeedstudio.com/3dBi-860-930MHz-Fiberglass-Antenna-p-6910.html) 키트, [제조사 3dBi 860–930MHz 자료, 판본 미표기 2·3·5쪽](https://files.seeedstudio.com/wiki/SenseCAP/LoRaWAN_Gateway/3dBi_860-930MHz_Fiberglass_Antenna_360mm.pdf#page=5). 유리섬유 외피 IP67, 안테나 단독 920/925 MHz 이득 2.77/2.70 dBi. 동봉 N 암 → RP-SMA 수 300 mm RG316 케이블을 쓰면 J10과 J15 양쪽에서 GCT 138을 쓸 수 있다. 안테나 별도 지지와 두 접속부 밀봉이 필요하며 동봉선·체결부 침수 등급은 미확인이다. [디지키](https://www.digikey.kr/en/products/detail/seeed-technology-co-ltd/100052125/29810720) USD 27, 65개. [Quectel YEBT001W1AM V1.2 PDF 2·4–5쪽](https://www.quectel.com/content/uploads/2024/10/Quectel_Antenna_YEBT001W1AM_Datasheet_V1.2.pdf?wpId=125069)은 관절형이며 [판매 화면](https://www.digikey.kr/en/products/detail/quectel/YEBT001W1AM/26236141) USD 5.94, 0개. [GW.48.A151W SPE-18-8-121-B 1·3–4쪽](https://www.taoglas.com/datasheets/GW.48.A151W.pdf)은 유통사 IP67과 달리 IP65로 제외한다. 위 WCM.01.0151과 GW.22.5151의 2.45 GHz 자유공간 효율 차이를 고려해 외장 Wi-Fi는 GW.22를 유지하는 안을 우선한다.
- **산출** 세금·배송·보강 및 방수비 제외. 원본 USD 211.14 중 코치 LoRa 2세트 USD 151.66. 다른 조건 유지 시 외장 LoRa 2개를 RAK로 변경하면 USD 174.54, TD.95면 USD 138.76이다. Seeed 2개와 GCT 138 총 4개, GW.22 2개, Molex 2개면 USD 137.96이다. 비교 시험에서 외장 세트를 1개로 줄이고 Molex 2개 유지 시 원래 Nearson으로 USD 108.18, RAK로 USD 89.88이다. USD 35 RAK를 별도 주문할 시 합산 배송비 차이도 계산한다.

## 2026-12-17 · C38 · 코치보트 RAK 926016 / RAKARG19 검증 범위

- **원문** [공식몰 926016](https://store.rakwireless.com/products/5dbi-fiber-glass-antenna-supports-902-928mhz) USD 35. [RAKARG19 데이터시트](https://docs.rakwireless.com/product-categories/accessories/rakarg19/datasheet/) 웹 판본과 쪽수 미표시. Specifications 및 Peak Gain & Efficiency 표에 902–928 MHz, KR920, 수직편파, N 수, 길이 480 mm, IP67, VSWR ≤ 2.0. 제조사 피크 이득과 효율은 922 MHz 5.1 dBi·84%, 924 MHz 5.0 dBi·84%. 시험 주파수 922.55 MHz에서의 직접 측정값과 수상 통신거리는 미확인.
- **적용 사례** [TÜV Rheinland CN22ZW0R 001, 2022-07-21, 1·8·25쪽](https://fcc.report/FCC-ID/2AF6B-RAK5147/6023182.pdf#page=8)에서 RAK5147의 FCC/IC 시험 안테나로 1번과 3번(RAKARG19)을 선정했다. [RAK7240V2 CN25ANHW 002, 9쪽 §3.2](https://fccid.io/m/25d76895ca67ddcdf060598271a84e4d2e2b7d616c2bb246b9912915b79ea731.pdf#page=9)에도 LoRa 옵션으로 등재됐다. 5.1 dBi는 신청자 신고값이다. 두 자료로 안테나 이득의 독립 검증이나 해수 내구성을 입증할 수 없다.
- **판단** [C38 코치 실장표](C38/main-Coach_I2C.csv)의 J10과 [GCT CABLE 329 RF-100-A의 N형 잭](https://gct.co/connector/n-sp-rm-s-j-o-wp)을 사용한다면 RAK 1개를 우선 시험할 만하다. 해당 조합의 체결부 침수·염수 부식·진동 내구성은 미확인이다. 플라스틱 패널을 보강하고 실제 운항 중 기울기와 방위에 따른 패킷 수신율, 운항 후 접점 수분을 확인한다.
- **사용자 요청** 신뢰성 비교 단계다. 부품 확정, 발주 및 설계 변경은 하지 않았다.

## 2026-12-17 · C38 메인 / C36 NMEA · 시제품 제품화 검토 (e916421)

- **검토 대상과 결과** KiCad 10.0.8 저장본의 메인 13장과 NMEA 1장, PCB 237·21개 자리, 넷리스트 노드 724·58개, 4+2종 실장표를 대조했다. 구리 재채움, 전체 심각도, 회로도 대조에서 두 보드 DRC 위반과 미연결, 불일치, 비활성 검사 모두 0건이다. ERC 오류 0건, 경고 10+1건은 [기존 네 갈래 접점과 단일 라벨](C38/routing-12/erc-review.csv)이다. 앞·뒷면 등 11개 거버와 두 드릴을 기판별로 다시 출력해 [직전 자료](C38/routing-17/README.md)와 비교했다. 24개는 생성 시각 제외 동일, 메인 외층 2개는 다각형 블록 순서만 다르다. 로컬 작업 폴더 `reviews/C38-product-e916421/`에 검토 도면과 시험표(`index.html`), 전체 위치 대조표(`assembly-review.csv`)를 보관했다.
- **조립 파일 검증** 모델을 지정한 sch export bom --exclude-dnp 결과와 실장표가 일치했다. pcb export pos --variant 모델명 --exclude-dnp --format csv --units mm 결과는 경기정 I²C·UART에서 C72가 추가되고, 코치보트 I²C·UART에서 C72·C85·Q8·U28이 추가되며 D20이 누락된다. 메인 PCB의 D20은 두 코치 모델에 dnp yes가 남아 있고 나머지 네 곳은 해당 제외 설정이 없다. NMEA 두 종은 일치한다. X2 페이스트 속성 기준 공용판의 미실장 인쇄 자리는 경기정 I²C 23, UART 26, 코치 I²C 41, UART 44, NMEA 각 1개다. R114는 현 4종 실장표에 모두 포함된다. 첫 기동에서 비우면 각 메인 수에 1개 추가된다.
- **원문과 적용 사례** [Bosch BST-BMP5xy-HS000-00 14~17쪽 그림 10·15·16](https://www.bosch-sensortec.com/media/boschsensortec/downloads/handling_soldering_mounting_instructions/bst-bmp5xy-hs000.pdf#page=14)의 수지 접촉 방지와 방수 기기 공기실 축소 사례, [BMP581 DS004-13 46쪽](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp581-ds004.pdf#page=46)의 미사용 INT 접지 조건, [TI TPL5010 Rev.A 6·9·14쪽](https://www.ti.com/lit/ds/symlink/tpl5010.pdf#page=14)의 22.02 kΩ·1분 예와 320 ms 리셋, [USB 2.0 §7.2.4.1 PDF 205쪽](https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/138/usb_5F00_20.pdf#page=205)의 접속 기준 부하 및 [UMW TP4054 2025.05 10~12쪽](https://www.umw-ic.com/static/pdf/eb3610588054f57e6e6a0d4a4c0d470b.pdf#page=10)의 충전 전류와 칩 열 제한을 참조했다.
- **설계 판단** U30.7은 GND 직결이라 INT_CONFIG.int_en=0 유지. U30과 C88의 Fab 간격 0.75 mm, C88 랜드부터 U30 몸체까지 0.675 mm다. 첫 코팅에서 C88·89와 U30을 묶어 보호하고 응답과 오프셋을 비교하는 안이다. 메인 뒷면 문자 실크 0건. J3·4와 J6은 같은 GH 2핀이라 버튼과 5 V 오접속을 막을 표시와 하네스 길이를 권한다. J2 VBUS가 D8·D10을 거쳐 충전하는 C70·23·25~28 명목 합 40.2 µF다. USB 등가 입력은 파형으로 확인해야 한다. 두 전원의 접지가 연결된 상태에서 역방향 포고 양극이 시스템 GND에 닿는 경우 D9를 우회할 수 있으므로 무전원으로 먼저 검사한다. [C38 실장 가이드](C38/README.md)에 따라 GPIO9 DONE 확인 전 R114 개방, 코치 외장 Wi-Fi 선택 시 R70 개방·R93 실장으로 별도 관리하는 안이다.
- **사용자 결정** 이번 요청은 제작 전 검토다. 실장 변경과 코팅 범위, 기구·안테나 조합을 새로 확정하지 않았다. 회로도·보드·라이브러리와 기존 조립·구매 파일은 변경하지 않았다. 실물 조립·충전·RF·방수·EMC·펌웨어 검증 전이다.

## 2026-12-17 · FETM 로고 10 × 10 mm

- **원본과 결정** 사용자가 제공한 fetm_logo_600.png (600 × 600 px, SHA256 326be0d8b908a6dc3bdaf88e3e2c678d0720a301c5aa44f41698c3417db4ad0f)를 기준으로 흰 여백을 제외한 글자 외곽을 10 × 10 mm로 만들었다. 글자만 납이 묻을 수 있게 개방했다. 원본 로고 권리는 제공자 측에 있다.
- **근거와 적용** [한샘디지텍 표면처리 표](https://new.hsdgt.com/order/information.html)와 [KiCad 10 PCB Editor의 Solder mask/paste 항목](https://docs.kicad.org/10.0/en/pcbnew/pcbnew.html)은 웹 문서로 쪽수 표기가 없다. [ExposedCu](../../libs/sailing_device_reference.pretty/Logo_FETM_10x10mm_ExposedCu.kicad_mod)는 F.Cu와 F.Mask에 동일한 벡터 윤곽을 사용한다. 은색 무연 HASL이나 손납땜에 적합하다. [SolderPaste](../../libs/sailing_device_reference.pretty/Logo_FETM_10x10mm_SolderPaste.kicad_mod)는 추가 납 인쇄용으로 F.Paste를 가장자리에서 0.20 mm 줄인 별도 선택안이다. 인쇄 면적은 노출 면적의 약 57.6%다. 표면 광택과 리플로 결과는 실물 확인 전이다.
- **검증** 원점은 중앙이며 최소 글자 간격 0.243902 mm, 여유 영역 외곽선 중심 기준 10.50 × 10.50 mm다. 기판 전용 독립 그래픽으로 패드·핀·회로 심볼·STEP·가시 실크가 없고 BOM과 좌표 파일에서 제외했다. KiCad 10.0.8의 별도 시험 기판에서 메인·NMEA 규칙으로 검증했다. 양면 전환, 접지면 채움, 동박과 마스크 거버 일치, 페이스트 범위, 실크와 실장 좌표 제외를 확인했고 두 DRC 위반은 0건이다. 원본 PCB와 회로도에는 배치하지 않았다. RF 금지영역과 절연 경계를 피해 배치한 뒤 실제 보드 검사를 다시 한다.

## 2026-12-17 · 메인 C38과 NMEA C36 양면 실크 및 J9 감지 접점

- **기준과 사용자 결정** 양면 표기는 [KiCad KLC G1.11](https://klc.kicad.org/general/g1/g1.11/)과 [F5.1](https://klc.kicad.org/footprint/f5/f5.1/) 웹판의 기본 벡터 글꼴과 참조번호 권장 치수를 따른다. 안내문도 가로·세로 1 mm, 획 0.15 mm로 통일했다. 실장 구성은 그대로 두었다.
- **보드 적용** 메인 앞 78개·뒤 60개, NMEA 앞 18개·뒤 25개 텍스트를 확인했다. J1·J12 핀 순서, J5·J6 극성, J17·J18 양쪽의 메인 기준 TX/RX와 J8 버스 순서를 실제 패드와 대조했다. 밀집된 수동소자의 번호는 Fab에 보존했다. NMEA의 새 실크 글자 획과 선 기본값을 메인과 같은 0.15 mm로 맞췄다.
- **검증** KiCad 10.0.8에서 저장본과 구리 재채움 모두 양쪽 DRC 위반·미연결·회로도 불일치 0건이다. e916421과 비교한 두 보드의 거버·드릴 총 26개 중 양면 실크 4개가 바뀌었고 나머지 22개는 생성 시각을 제외하고 동일했다.
- **J9 검토 근거** [Hirose DM3D-SF 도면 3쪽 주 2](../sources/connectors-2026-12-08/Hirose_DM3D-SF.pdf#page=3)는 카드 삽입 시 접점이 닫히는 구조다. [TI TCA9535 SCPS201F 4·6·7쪽](../sources/ui-can-2026-12-06/TCA9535.pdf#page=4)에서 U15 PW의 P15는 18번이며 초기 입력이고 포트 누설 규격은 전원 레일에서 최대 1 µA다. 현 회로에서 J9.9·10과 U15.1 INT는 NC이고 P15는 R57 10 kΩ을 통해 GND에 연결된다.
- **설계 제안, 미반영** J9.9를 P15에, J9.10을 GND에 연결하고 R57을 +3V3 쪽 100 kΩ 풀업으로 바꾸면 P15 입력 LOW가 카드 삽입을 뜻한다. 삽입 시 풀업 전류는 3.3 V에서 약 33 µA다. 동작 중 주기적으로 읽고 접점 떨림을 걸러낸다. 저장 가능 여부는 별도 마운트 결과로 판단한다.

## 2026-12-17 · C38 메인 FETM 로고 배치와 거버 글자 검증

- **원문** [Ucamco Gerber Layer Format Specification 2026.05, §5.7, 168쪽](https://www.ucamco.com/files/downloads/file_en/554/gerber-layer-format-specification-revision-2026-05_en.pdf#page=168)은 글자를 이미지 도형으로 표현한다. 제조 시 원본 글꼴을 설치할 필요가 없다.
- **사용자 결정 및 적용** 앞서 만든 10 × 10 mm 로고를 메인에 추가했다. 이번에는 LOGO1에 ExposedCu를 적용해 글자만 동박과 마스크를 열고 페이스트는 기존대로 유지했다. 보드 왼쪽 위 기준 중심 (92, 39) mm, 우측 테두리까지 3 mm다. 앞면 보드명과 구분선을 로고 왼쪽에 맞췄다. 은색은 무연 HASL 기준의 예시이며 실제 색상과 광택은 표면처리 공정에 따라 달라진다.
- **배치 판단** C36 NMEA는 양면에서 기존 부품 여유 영역, 체결부와 절연 경계를 유지하고 축에 맞춰 10.5 × 10.5 mm 자리를 확보할 수 없어 그대로 두었다.
- **실제 출력** KiCad 10.0.8의 양쪽 양면 글자 181개에서 0.15 mm 획 6,337개를 SVG와 거버 좌표로 대조해 누락 0건이다. LOGO1은 메인 앞면 동박과 마스크 모두 네 다각형이 일치하며 좌표 파일에 없다. 실크 정리 직후 대비 메인 F.Cu·F.Mask·F.Silkscreen 3개만 변경됐고 나머지 거버와 드릴 23개는 생성 시각을 제외하고 동일했다. 기존 237개 풋프린트, 배선과 접지면을 유지한다. 두 보드 모두 저장본 및 구리 재채움에서 DRC 위반·미연결·회로도 불일치가 0건이다.

## 2026-12-17 · C38 U30 BMP581 패드·벤트·열 검토

- **제조사 원문** Bosch [BST-BMP581-DS004-13](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp581-ds004.pdf#page=69) 18쪽 §4.4.1은 기압 온도 보상에 온도 측정을 사용한다. 68~69쪽 §8.2 그림 32는 부품 밑면 기준이다. 패드 간 최소 0.20 mm, 센서 아래 마스크·비아·배선 회피 권장이다. Bosch [BST-BMP5xy-HS000-00](https://www.bosch-sensortec.com/media/boschsensortec/downloads/handling_soldering_mounting_instructions/bst-bmp5xy-hs000.pdf#page=11) 10~11·13~14·16~17쪽은 직접광·급격한 발열·기판 응력·수지 접촉을 피하고 통기막 유량, 개구 면적과 내부 공기 부피를 검토하도록 한다. 외기온 설명의 14쪽 예시는 BMP580이며 BMP581에 열차단 슬롯을 지정한 조항은 찾지 못했다.
- **적용 및 정정** C38 메인 U30 위치 (65, 30) mm. 실제 거버의 패드와 페이스트는 각각 0.300 × 0.325 mm 10개, 피치 0.50 mm, 최소 패드 간격 0.20 mm다. 하나로 열린 부분은 2.20 × 2.20 mm 솔더마스크다. 이전 앞면 미리보기에서 개구부 전체를 금속으로 표시한 오류를 바로잡았다. 작업 폴더 reviews/C38-FETM에 U30-CAM.png, U30-check.json과 원문 2건을 보존했다. 센서 중심 아래 관통 비아 없음. 뒷면 UI_SDA 동박 가장자리가 공칭 몸체 투영 안으로 0.025 mm 들어와 차기 배선 정리 때 바깥으로 이동 권장.
- **설계 판단** BZ1 몸체 중심까지 33.42 mm, U11 GNSS LDO 중심까지 7.72 mm다. U30 밑 2층 GND·3층 +3V3 및 인접 I²C 경로를 유지한다. 기상 기압 측정은 부저 쪽 벤트와 같은 공기실을 공유하면 현 위치 유지, 절삭 보류를 권한다. 분리된 음향실이라면 통기 경로를 재검토한다. 투명창 직사광과 코팅을 피한다. 조립 후 통신·충전 및 부저 동작 전후 기압과 온도 변화를 비교한다. 외기온 오차와 응답은 미실측이다.
- **사용자 요청** 패턴과 벤트 위치, 열 차단 필요성 검토. 센서 이동이나 PCB 변경은 결정하지 않았다.

<a id="c38-variant-led"></a>
## 2026-12-17 · C38 공용 메인 모델 표시와 상태등 전원 검토

- **사용자 결정** 실장 후 경기정과 코치보트를 구분할 수 있게 한다. D1~D4는 미확정이다. 상태등 부품과 회로, 펌웨어, 실장표는 변경하지 않았다.
- **제조사 원문** [Worldsemi WS2812B-2020-V6 V1.4, 3~4쪽](../sources/worldsemi/WS2812B-2020-V6_V1.4_EN.pdf#page=3)의 절대최대정격 표는 VDD 3.3~5.3 V, 전기·광학 특성은 5 V 기준이다. 단색 12 mA와 백색 36 mA는 광학 시험 조건이다. [TI TPS63070 SLVSC58B 6~7쪽](../sources/support-circuits-2026-12-06/TPS63070.pdf#page=7)은 VFB 전형 0.8 V, [TPS22918 SLVSD76C 1·5쪽](https://www.ti.com/lit/ds/symlink/tps22918.pdf#page=5)은 3.3 V, 25 °C, 200 mA에서 전형 53 mΩ이다.
- **적용 사례** [C38 실장 가이드](C38/README.md)의 I²C·UART 네 예시에서 경기정은 Q6 실장, D13·J17 비움이다. 코치보트는 반대다. D1~D4 전원은 모두 +3V3이고 GPIO42는 R121을 통해 데이터만 보낸다. 메인 앞면 FETM 왼쪽에 RACE와 COACH 및 2.5 mm 정사각형 흰 실크 두 개를 넣었다. 원점은 보드 왼쪽 위이고 각 칸 좌상단은 (69.25, 41.50), (77.65, 41.50) mm다. 기존 1 mm 벡터 글자와 0.15 mm 획을 유지한다.
- **설계 판단** 시험 조건 합산은 단색 48 mA, 백색 144 mA로 전원 용량 부족을 단정할 근거가 되지 않는다. U8 R34·R35로 설정한 명목 출력은 0.8 × (1 + 470/150) = 3.3067 V다. U27과 R117 합계 73 mΩ으로 근사하면 전체 부하 0.30 A 가정에서 +3V3은 3.285 V다. 배선과 온도, 부품 공차, 과도응답은 제외한 계산이다. LED 전원 하한보다 낮아질 수 있으므로 저전압과 복합 부하에서 확인한 뒤 선정한다. 기동 실패나 색 오류가 있으면 3.3 V 조건이 명시된 부품을 우선 검토한다.
- **검증** KiCad 10.0.8 저장본과 구리 재채움에서 두 보드 모두 DRC 위반·미연결·회로도 불일치 0건이다. 직전 FETM 판과 비교해 거버·드릴 26개 중 메인 앞면 실크 한 개만 달라졌다. 거버에서 두 칸의 면 채움과 좌표를 확인했고 양쪽 보드 실크 문자 183개, 0.15 mm 글자 획 6,422개를 SVG와 대조해 누락이 없었다.

## 2026-12-17 · 메인 양면 실크와 FETM 오른쪽 배치 확정

- **사용자 결정** 메인 보드 앞뒤에서 MAIN / C38 인쇄를 빼고 fetm.kr과 2027을 표기한다. 앞면 FETM은 오른쪽에 유지한다. 프로젝트 리비전 C38에는 변경이 없다.
- **배치와 근거** 직전 양면 실크와 같은 KiCad 벡터 글꼴, 1 mm 글자, 0.15 mm 획을 사용했다. 제품명, 도메인과 연도, 모델 표시의 외곽을 글자 획 기준으로 맞췄다. 기존 2.5 mm 표시 칸의 좌상단은 RACE (69.400, 41.500), COACH (77.804, 41.500) mm로 갱신했다. 칸과 글자 간격은 둘 다 약 0.807 mm다. 왼쪽으로 옮겨 본 복사본에서는 LOGO1 동박과 DISP_DC 비아 등의 충돌이 있어 그 안은 적용하지 않았다.
- **검증** KiCad 10.0.8에서 메인과 NMEA 저장본 및 구리 재채움 검사 결과 DRC 위반, 미연결, 회로도 불일치 0건이다. 실크 글자 186개, 글자 획 6,460개를 대조해 누락 0건이다. 직전판 대비 거버·드릴 26개에서 메인 앞뒤 실크만 바뀌었고 실장 좌표는 같다.
