# 회로 검토 근거와 결정 기록

경기정 전용은 [W70 R2 비아와 기준면](#rb01-w70-r2), [W70 R1 전원면과 배선](#rb01-w70-r1), [W70과 P6 배치](#rb01-p6), [70 mm 배치](../../raceboat-w70/README.md), [75 mm 배치](raceboat/placement.md)를 먼저 확인한다.

기존 공통 설계는 [C42 통합 PCB](C42/README.md)와 [9장 NMEA 회로](../preview/main-circuits.pdf#page=9)를 먼저 확인한다. 분리형 NMEA 자료는 C41까지의 이력이다.

검토를 시작할 때 품번, 참조번호, 핀 이름, 넷 이름으로 이 문서부터 찾는다. [저장된 원문](../sources/)과 [C38 메인 J2와 거버](C38/routing-13/README.md), [C38 메인과 분리형 NMEA의 DRC·거버·리턴패스](C38/routing-12/README.md), [이전 제조 DRC](C38/routing-11/README.md), [메인 C38 RF 배선](C38/routing-10/README.md)과 [NMEA C36 및 직전 메인 배선](C38/routing-09/README.md)을 먼저 대조한다. 이전 자료의 설계 결론은 해당 리비전에만 적용한다.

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

## 2026-12-17 · C38 상태등 단색 점등 검토

- **제조사 원문** [Worldsemi 제품군 목록 7번](https://www.world-semi.com/ws2812-family/)은 WS2812B-2020-V6에 채널별 12 mA, 하한 3.3 V를 명시한다. 웹판은 쪽수와 판본이 없다. 상한은 웹 5.5 V와 [보관본 V1.4 3~4쪽](../sources/worldsemi/WS2812B-2020-V6_V1.4_EN.pdf#page=3)의 5.3 V가 달라 웹 수치로 설계 전압을 높이지 않는다.
- **적용과 계산** D1~D4에 각각 RGB 한 채널만 최대 밝기로 켜면 명목 합계 48 mA, 두 채널은 96 mA, 세 채널은 144 mA다. 백색에서 한 채널로 줄일 때 U27과 R117에서 회복되는 전압은 96 mA × 73 mΩ ≈ 7 mV다. 전류와 전압 모두 실측값은 아니다.
- **설계 판단과 사용자 요청** 별도 LED 전원 없이 운용할 수 있는지 문의했다. 시제품에서는 기존 +3V3과 한 채널 점등부터 시험하고 무선 송신·SD 기록이 겹칠 때 D1·D4 단자 전압을 확인하도록 권한다. 부품 선정은 보류하고 회로와 펌웨어는 유지했다.

## 2026-12-17 · C38 TPS63070 3.40 V 검토와 J13 OLED

- **원문** [TI SLVSC58B 7쪽 및 17쪽 식 6·표 4](../sources/support-circuits-2026-12-06/TPS63070.pdf#page=7)은 VFB 800 mV, PS/SYNC High 및 VIN ≥ 3 V에서 −1/+3%, FB 누설 최대 100 nA로 명시한다. [RAK3112 제품 사양](https://docs.rakwireless.com/product-categories/wisduo/rak3112-module/), [CEVA BNO08X v1.17 45쪽](../sources/selected-parts-2026-12-06/BNO08X-v1.17.pdf#page=45), [Bosch BMP581 DS004-13 10쪽 표 4](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp581-ds004.pdf#page=10), [TI AXC4T245 B 포트](https://www.ti.com/product/SN74AXC4T245), [SD Association 물리층 간이규격 7.10](https://www.sdcard.org/cms/wp-content/themes/sdcard-org/dl.php?f=Part1_Physical_Layer_Simplified_Specification_Ver7.10.pdf#page=23)의 관련 동작 상한은 3.6 V다. 웹 사양표는 쪽수 없음.
- **적용 사례** 실제 J13.2는 +3V3 직결이다. [SparkFun LCD-23453 Hardware Overview, Power](https://docs.sparkfun.com/SparkFun_Qwiic_OLED_1.3in/hardware_overview/#power) 웹판은 레귤레이터가 없어 3.3 V 초과 금지다. J1.1, J17.6, R76을 실장한 J12.1도 같은 전압이 된다. U10은 U11의 1.8 V 출력이다. U16 로직 측은 [ISO1044 VCC1 1.71~5.5 V](https://www.ti.com/product/ISO1044)다. U22를 쓰는 외장 GNSS 안테나 바이어스는 안테나 입력 사양도 확인한다.
- **계산과 판단** R34 182 kΩ, R35 56 kΩ 각 0.1%로 바꾸면 0.8 × (1 + 182/56) = 3.400 V다. R101 실장·R102 개방에서 기준과 저항 공차만 적용하면 3.361~3.507 V, FB 누설을 양방향으로 18.2 mV 추가한 보수 계산은 약 3.343~3.526 V다. 배선·과도응답·온도계수는 미포함이다. 0.30 A에서 U27·R117 전형 합 73 mΩ 기준 명목 3.378 V다. 분압기 전류는 약 5.33 → 14.29 µA다. OLED 연결 개발 보드는 현 설정 유지 및 J13 실측, 외장 부하 없이 시험할 때만 3.40 V 후보를 검토한다.
- **파랑** [Worldsemi V1.4 3~4쪽](../sources/worldsemi/WS2812B-2020-V6_V1.4_EN.pdf#page=3)은 파란 다이의 VF 및 내부 드라이버의 최소 전압 여유를 명시하지 않는다. [Kingbright 기술 자료 16쪽](https://www.kingbrightusa.com/webimages/2013/catalog/Technical%20Notes.pdf#page=16)의 다른 InGaN 파랑 10 mA 전형 3.0 V는 비교 예다. 실기에서 파랑 4개 동시 점등과 무선 송신, SD 쓰기 조건으로 D1·D4 전압과 광량을 확인한다.
- **사용자 요청** 공용 전압 상향 가능성 검토다. 저항 변경을 확정하지 않았고 CAD·BOM은 유지했다.

## 2026-12-17 · C38 LCD-23453 실배선과 3.40 V

- **원문** [SparkFun 회로도 v10, 1/1쪽](https://docs.sparkfun.com/SparkFun_Qwiic_OLED_1.3in/assets/board_files/SparkFun_Qwiic_OLED_1.3in_Schematic.pdf)와 [EAGLE 원본](https://docs.sparkfun.com/SparkFun_Qwiic_OLED_1.3in/assets/board_files/SparkFun_Qwiic_OLED_1.3in.zip)에서 Qwiic J1·J2.2는 OLED 6번 VBAT, 9번 VDD, 11번 BS1과 동일한 VDD 넷이다. 10 kΩ R2와 1 µF C7은 RESET용이다. [SparkFun 전원 지침](https://docs.sparkfun.com/SparkFun_Qwiic_OLED_1.3in/hardware_overview/#power)은 모듈 입력 상한 3.3 V를 지정한다.
- **원문 해석** [Solomon Systech SSD1306 Rev 1.1 표 11-1·12-1, 47~48쪽](https://docs.sparkfun.com/SparkFun_Qwiic_OLED_1.3in/assets/board_files/SSD1306.pdf#page=47)에서 VDD 동작 범위 1.65~3.3 V, 절대최대 4 V다. [동봉 앱노트 Rev 0.4, 3쪽, PDF 62쪽](https://docs.sparkfun.com/SparkFun_Qwiic_OLED_1.3in/assets/board_files/SSD1306.pdf#page=62)는 승압 입력 VBAT 3.3~4.2 V, VDD < VBAT, 패널 구동 VCC 7.5 V를 설명한다. SparkFun은 두 입력을 같은 전원에 묶었다. VBAT 허용치를 모듈 전체에 적용할 수 없다.
- **적용 사례** C38 J13.2는 U8 → U27 → R117 → +3V3 경로다. U8 3.400 V 가정, U27·R117 합계 전형 73 mΩ 근사, 전체 부하 0.30 A에서 J13은 3.378 V다. 배선과 케이블 전압 강하를 뺀 계산으로 실측 전이다. J13.3·4의 R48·49 4.7 kΩ과 기본 점퍼로 연결된 OLED R13·14 2.2 kΩ은 선당 약 1.50 kΩ, 3.4 V에서 LOW가 0 V일 때 선당 2.27 mA다. 점퍼를 끊어도 OLED 로직 전압은 유지된다.
- **설계 판단** 3.4 V에서 즉시 손상된다는 근거는 없지만 모듈 직결은 명시 사양 밖이다. OLED 연결 개발용은 3.3 V 명목을 유지하고 J13에서 실측한다. 3.4 V LED 시험은 OLED 분리 상태를 권한다.
- **사용자 요청** OLED 회로와 전압 영향 검토만 요청했다. 전압 변경 미확정, 회로도·PCB·BOM 변경 없음.

### LCD-23453 드라이버 교차 확인 · 2026-12-17

- **원문** [SparkFun 하드웨어 안내](https://docs.sparkfun.com/SparkFun_Qwiic_OLED_1.3in/hardware_overview/)와 위 v10 회로도 1쪽은 Solomon Systech SSD1306을 지정한다. [공식 예제](https://github.com/sparkfun/SparkFun_Qwiic_OLED_1.3in/blob/main/docs/examples.md)의 Qwiic1in3OLED와 [공식 라이브러리](https://github.com/sparkfun/SparkFun_Qwiic_OLED_Arduino_Library)의 LCD-23453 설명도 일치한다. 웹 문서는 쪽수 없음.
- **적용 사례와 정정** [SparkFun 포럼 2024-04-15~05-23](https://community.sparkfun.com/t/lcd-23453-contains-a-ssd1306-and-not-sh1106/47285)에 ESP32에서 SSD1306 드라이버로 동작한 사례와 구 SH1106 링크 표기를 SSD1306으로 정정한 답변이 있다.
- **판단과 사용자 요청** 선정 모델의 드라이버 확인 요청이다. 위 전압 검토는 SSD1306 기준을 유지한다. 보유 실물의 로트 및 동작은 검증하지 않았다.

### SSD1306 3.4 V 이상 사용 사례 · 2026-12-18

- **적용 사례** [Arduino Forum, zapta, 2014-07-17 글 51](https://forum.arduino.cc/t/oled-display-with-4-wire-spi-mode-but-without-cs/211543?page=3)에서 구형 Heltec 1.3인치 SPI 모델은 전원이 컨트롤러에 직결되고 ATmega328P와 화면을 3.8 V로 함께 구동한다고 보고했다. SSD1306을 사용했다는 게시자의 설명이다. 패널 VDD 실측, 사용 기간, 온도 시험은 제시되지 않았다. 글 56에서 언급한 약 30개의 전압 조건은 개별 확인되지 않았다.
- **간접 사례** [Cave Pearl 2020-11-15 및 2021-04-05 추기](https://thecavepearlproject.org/2020/11/15/adding-two-oled-displays-to-your-arduino-logger-with-no-library/)는 SSD1306 모듈의 레귤레이터 우회와 리튬 AA 2개로 무조정 구동한 로거의 점등 시 간헐적 통신 문제를 기술했다. [동 프로젝트 배터리 기록](https://thecavepearlproject.org/2019/01/11/pro-mini-logger-project-for-the-classroom-edu-version-2-2019/)은 새 전지 두 개 약 3.6 V를 명시한다. 로거 시험 때의 OLED VDD 전압과 통신 문제의 원인은 확정할 수 없다. 웹 자료는 쪽수 없음.
- **원문과 판단** 위 SSD1306 Rev 1.1 47~48쪽과 SparkFun LCD-23453 모듈 상한 3.3 V를 유지한다. 동일 모듈 VDD 3.4 V 이상 직접 계측 사례는 찾지 못했다. 디버깅 한정이면 별도 전원 추가 없이 시제품에서 J13 기동·부하 변동 시 전압과 OLED 초기화·I²C 통신을 측정해 예외 사용을 판단할 수 있다. 상시 동작 보증으로 확대하지 않는다.
- **사용자 요청** 디버깅용 OLED의 3.4 V 이상 사용 사례 조사다. 전압 변경은 미확정이며 CAD와 BOM은 유지했다.

### C38 공용 전원 3.50 V 검토 · 2026-12-18

- **원문** [TI TPS63070 SLVSC58B 7쪽](https://www.ti.com/lit/ds/symlink/tps63070.pdf#page=7)은 PS/SYNC High, VIN ≥ 3 V에서 PFM 피드백 정확도가 −1/+3%다. [CEVA BNO08X v1.17 45쪽 그림 6-1·6-2](../sources/selected-parts-2026-12-06/BNO08X-v1.17.pdf#page=45)는 VDDIO 동작 상한 3.60 V와 절대최대 3.63 V를 구분한다.
- **적용 사례와 계산** C38 Race_I2C 실장표의 R101 연결, R102 개방 조건이다. U2.3·U2.28은 U27과 R117 뒤의 +3V3을 공유한다. U8 3.50 V 설정은 피드백 오차만으로 3.605 V에 이를 수 있다. 분압기 양쪽 ±0.1%를 추가한 정적 상단은 0.824 × (1 + 3.375 × 1.001 / 0.999) ≈ 3.611 V다. 같은 계산에서 3.40 V 설정은 3.507 V다. 이 두 값에는 FB 누설과 부하 변동 시 과도응답을 포함하지 않았다.
- **판단** 경부하에서는 전원 스위치와 션트의 전압 강하가 작아 3.50 V 설정으로 IMU 동작 상한 준수를 보장하기 어렵다. OLED를 제외하더라도 3.40 V 시제품 시험을 우선한다. U2 근처에서 기동과 무선 송신 종료 시 최고 전압, D4에서 송신 및 SD 쓰기 중 최저 전압을 확인한다. 실측 전이다.
- **사용자 의견** 3.50 V 후보를 제시했다. 설정 변경 미확정, CAD·실장표 변경 없음.

### C38 상태등 데이터 단절 검토 · 2026-12-18

- **원문** [Worldsemi WS2812B-2020-V6 V1.2, 1쪽](https://www.tme.com/Document/f57342b0dc3e7d573aa1f8b6b5942fcf/WS2812B-2020-V6_V1.2_EN.pdf)은 각 픽셀이 신호를 다음 픽셀로 전달한다. [TI TCA9535 SCPS201F, 16·25쪽](https://www.ti.com/lit/ds/symlink/tca9535.pdf#page=25)은 개별 출력으로 상태 표시 LED를 구동하는 용도를 설명한다.
- **적용 사례** C38은 D1~D4 전원은 병렬, 데이터는 GPIO42 → R121 → D1 → D2 → D3 → D4다. 발광부 고장과 데이터 전달 고장은 구분한다. D1의 DO 전달이 멈추면 D2~D4도 새 데이터를 받지 못한다. U15 P00~P03은 R44~R47 풀다운이 붙은 예비 핀이다.
- **설계 제안** 회로 변경 시 일반 0603 LED를 각각 직렬 저항과 함께 사용하고 기록 확인등만 GPIO42로 제어한다. LoRa·BLE·GNSS는 U15 P00~P02로 분리한다. 기록등은 SD 쓰기 성공에 연동해 I²C 표시 경로가 멈춰도 마지막 상태를 계속 표시할 가능성을 줄인다. 전원과 MCU는 여전히 공유한다.
- **사용자 의견** 유일한 상태 표시 수단을 한 줄에 묶는 데 우려를 표했다. LED 구성과 전압 변경은 미확정이며 CAD와 실장표는 유지한다.

### C38 LED 전용 5 V 후보 · 2026-12-18

- **사용자 요청** 메인 3.3 V를 유지하면서 LED만 5 V로 구동하는 소형 저비용 전원 검토다. 실장, 부품 선정과 CAD 변경은 미확정이다.
- **원문과 적용 사례** [TI LM2775 SNVSA57 1·3·5·10·12~14쪽, 그림 19](https://www.ti.com/lit/ds/symlink/lm2775.pdf#page=12)는 3.1~5.5 V 입력에서 5 V 최대 200 mA, WSON-8 2 × 2 mm다. 예제 회로는 CIN·COUT 각 10 µF, C1 1 µF다. PFM High, OUTDIS High에서 저부하 절전과 종료 시 출력 방전을 사용한다. EN Low에서 부하 분리, 셧다운 전류 전형 0.7 µA다. [TI TPS610333 SLVSGI6D 1~6·17~18쪽](https://www.ti.com/lit/ds/symlink/tps61033.pdf#page=4)은 FB를 VIN에 연결하면 5 V 고정, 인덕터 전형 0.47 µH, 입출력 세라믹 커패시터가 필요하다. 전압 설정용 저항이 필요 없고 종료 시 입력과 출력을 분리한다.
- **계산** [WS2812B-2020-V6 V1.4 3~4쪽](../sources/worldsemi/WS2812B-2020-V6_V1.4_EN.pdf#page=3) 광학 시험 조건 합계는 단색 48 mA, 백색 144 mA다. 최대 규격은 아니다. LM2775 13쪽 식 3~5로 3.3 V 입력에서 이론 효율 약 76%, 백색 시 3.3 V 부하 약 288 mA와 발열 약 0.23 W다. IC 자체 소모와 과도응답은 제외했다.
- **제어 검토** C38에서 U27·R117 뒤 +3V3으로 승압기를 구동하면 기존 측정과 전원 재기동 대상에 포함된다. U15 P00과 R44 10 kΩ 풀다운을 EN에 쓸 수 있다. 전원 투입 전과 종료 전 GPIO42를 Low로 둔다. 5 V에서 D1 입력 High 최소 2.75 V, [ESP32-S3 v2.2 표 5-4 65쪽](https://documentation.espressif.com/esp32-s3_datasheet_en.pdf#page=65) 3.3 V 기준 VOH 최소 2.64 V라 직결 여유를 보증하기 어렵다. [SN74AHCT1G125 SCLS378P 4·9~10쪽](https://www.ti.com/lit/ds/symlink/sn74ahct1g125.pdf#page=9)은 5 V 전원에서 2 V부터 High로 인식한다. 이 버퍼 1개와 100 nF로 D1 앞에서 변환하는 안이다. 전원 분리는 직렬 데이터 단절 문제를 해결하지 않는다.
- **구매 비교** DigiKey 한국 검색 표시 1개 기준 [LM2775DSGR](https://www.digikey.kr/en/products/detail/texas-instruments/LM2775DSGR/5438061) 약 2,800원, [TPS610333DRLR](https://www.digikey.kr/ko/products/detail/texas-instruments/TPS610333DRLR/22106777) 약 1,700~1,850원, [SN74AHCT1G125DBVR](https://www.digikey.kr/en/products/detail/texas-instruments/SN74AHCT1G125DBVR/375382) 약 200원이다. 결제 가격과 실물 동작은 미확인이다.

### C38 WS2812 4개 데이터 분리와 5 V 비용 비교 · 2026-12-18

- **원문** [TI SN74AHCT08 SCLS237P 5·9쪽 표 8-1](https://www.ti.com/lit/ds/symlink/sn74ahct08.pdf#page=9)은 독립 AND 게이트 4개, 전원 4.5~5.5 V, VIH 2 V, VIL 0.8 V, 3.3 V → 5 V 변환을 명시한다. [Worldsemi WS2813B-2121, LCSC C22371528 배포본 1~3쪽, 판본 미확인](https://datasheet.lcsc.com/datasheet/pdf/1de48041e2ea8cc08583bbc611ae89cb.pdf?productCode=C22371528#page=1)은 주·예비 데이터 입력과 6개 패드, 백색 전형 48 mA, 5 V에서 VIH 최소 3.25 V다. 4개 192 mA면 200 mA 전원 여유가 작다. [판매처](https://www.lcsc.com/product-detail/C22371528.html)는 2.2 × 2.2 mm, 5개 단위다. 기존 4패드에 호환되지 않는다.
- **설계 제안** 위 LM2775를 R117 뒤에 넣고 U15 P17과 기존 R84 풀다운을 EN에 쓴다. 이 안에서는 P00~P03이 각각 D1~D4 선택선이며 기존 R44~R47 풀다운을 유지한다. P15는 카드 감지 후보로 남는다. GPIO42의 RMT 신호를 4게이트의 공통 데이터 입력으로 사용하고 각각의 출력은 각 LED DIN 하나에 연결한다. LED DO는 모두 개방한다. 단일 버퍼 SN74AHCT1G125는 불필요하다. GPIO42를 LOW로 둔 상태에서 선택 비트를 바꾼 후 24비트씩 송신하고 각 DIN의 리셋 LOW 280 µs 초과를 지킨다. U15 출력 래치를 먼저 LOW로 초기화하고 나머지 포트 비트를 보존한다. I²C 장애, 전원 단락, 게이트 IC 공통 고장은 남는다. C38에서 전원·데이터 재배선과 펌웨어 변경이 필요하며 위 조합은 설계 제안으로 실측 전이다.
- **가격 예시** LCSC 표시 단가 기준 3대분 최소 구매는 [LM2775DSGR](https://www.lcsc.com/product-detail/C473361.html) 5개 × $0.4718, [SN74AHCT08PWR](https://www.lcsc.com/product-detail/C155175.html) 5개 × $0.3753, [10 µF](https://www.lcsc.com/product-detail/C91606.html) 10개 × $0.0875, [1 µF](https://www.lcsc.com/product-detail/C106248.html) 50개 × $0.0157, [100 nF](https://www.lcsc.com/product-detail/C14663.html) 50개 × $0.0124다. 약 $6.52이며 칩 두 종류만 약 $4.24다. 40대는 두 IC를 각각 50개로 구매해도 $18.35 + $15.00이고, 10 µF 80개 × $0.0626 및 1 µF·100 nF 각 50개를 포함하면 약 $39.76이다. 배송·세금·LED·PCB·실장 제외, 웹 수집 시점별 변동 및 DC 바이어스 실효 용량 재검토 필요.
- **사용자 요청** 대안 조사다. 회로·PCB·펌웨어·구매목록은 변경하지 않았다.

### C38 LM2775와 TPS63070 비교 · 2026-12-18

- **원문** [TI TPS63070 SLVSC58B 1·13·15쪽](https://www.ti.com/lit/ds/symlink/tps63070.pdf#page=1)의 D001 곡선은 5 V 출력에서 입력 3 V와 4.2 V의 효율을 보여준다. §8.4.7의 VSEL은 한 출력의 전압을 전환한다. [TI LM2775 SNVSA57 12~14쪽](https://www.ti.com/lit/ds/symlink/lm2775.pdf#page=12) 그림 19와 식 3~5에 따르면 2배 차지펌프는 커패시터로 전하를 옮겨 5 V로 조정한다.
- **적용 사례** C38 Race_I2C 실장표와 메인 PCB에서 U8.7/8은 3V3_AON, U8.15는 GND, FB2는 개방이다. L1은 1.5 µH, R34/R35는 470 kΩ/150 kΩ이다. 기존 U8 단독으로 3.3 V와 5 V를 동시에 공급할 수 없다.
- **설계 판단** 동일한 3.3 V 입력에서 LED 4개 백색 예시 5 V × 144 mA를 비교했다. LM2775 이론 효율 75.8%에서 약 288 mA, 손실 230 mW다. 두 번째 TPS63070을 90%로 가정하면 약 242 mA, 손실 80 mW다. 전단 손실을 제외한 계산이며 최대전류 보증이나 실측값은 아니다. R117 뒤에서 승압하면 기존 부하 측정과 워치독 차단은 유지되며 3.3 V 전원과 부하 변동을 공유한다.
- **사용자 요청** 방식 비교만 요청했다. 회로·PCB·구매목록은 변경하지 않았다.

### C38 SYS_RAW 직결과 LED 딥슬립 · 2026-12-18

- **원문** [TI LM2775 SNVSA57 3~5·10~13쪽](https://www.ti.com/lit/ds/symlink/lm2775.pdf#page=5) 입력 2.7~5.5 V, 200 mA 조건 3.1~5.5 V, EN High 1.2 V~VIN, Low 0~0.4 V, 절대최대 VIN+0.3 V 및 6 V 이내. EN Low 시 입력과 출력 분리, OUTDIS High로 방전. 3.6 V 시험 조건에서 셧다운 0.7 µA 전형, 3 µA 최대. [TI TCA9535 SCPS201F 16~18·24쪽](https://www.ti.com/lit/ds/symlink/tca9535.pdf#page=16) 전원 리셋 시 입력으로 복귀한다.
- **적용 사례** C38 메인 PCB 및 Race_I2C, Coach_I2C 실장표에서 경기정 Q6 또는 D8·9 중 하나와 D10, 코치 D13 경로로 SYS_RAW에 급전한다. U8 → U27 → R117 → +3V3에서 SYS_RAW로 분기점을 바꾸면 LED 부하가 U29 전류 측정에서 빠지며 U27과 U8 저전압 정지의 직접 차단 대상에서도 빠진다. U15 P17(20번)은 +3V3로 구동되는 예비 핀이며 R84 10 kΩ 풀다운이 있다.
- **계산** 식 3~5에서 5 V 144 mA 예시일 때 입력 3.3 / 3.7 / 4.2 / 4.6 V 각각 펌프 효율 약 76 / 68 / 60 / 54%, 손실 약 0.23 / 0.35 / 0.49 / 0.60 W다. 외부 전원 4.6 V는 가정값이다. U8 90% 가정 시 3.3 V 경유 합산 약 68%, 분기점 약 3.67 V다. 고정 소비와 U27·R117 손실은 제외했다.
- **설계 판단** R117 뒤를 우선 제안한다. 직결 대안은 P17 → 4.7 kΩ → EN, EN → R84 10 kΩ → GND로 EN 약 2.24 V를 만든다. PFM과 OUTDIS는 LM2775의 VIN에 연결한다. +3V3를 유지하는 딥슬립 전에 데이터·선택선을 LOW로 두고 P17 LOW를 기록·확인한다. 재기동은 출력 래치를 LOW로 준비하고 출력으로 전환한다. 워치독이나 저전압으로 +3V3가 내려가면 R84로 EN을 내리는 안으로, 전원 전환, I²C 고착, 역급전, 저전압과 최대 부하 발열은 실측 전이다.
- **사용자 요청** SYS_RAW 직결 및 딥슬립 동작 검토다. 회로·PCB·펌웨어·구매목록 변경 없음.

### C38 휴대기기·헤드랜턴 LED 전원 사례 · 2026-12-18

- **헤드랜턴 제조사 자료** [Convoy H2 18650의 출력 사양](https://convoylight.com/products/convoy-h2-18650-l-shape-flashlight?data_from=search_detail)에서 519A는 3 V급 6 A 선형, B35AM·719A는 6 V급 2.2 A 승압, XHP50.3 HI는 6 V급 3 A 승압이다. [Sofirn HS21 공식 사양](https://us.sofirnlight.com/products/sofirn-hs21-led-rechargeable-red-and-white-headlamp)은 18650 한 셀에 벅 정전류 방식이다. [1Lumen 리뷰](https://1lumen.com/review/sofirn-hs21/)도 벅 구동을 보고한다. LED 등급과 전류는 제조사 옵션 표기이며 고정 전원 레일이나 실측 지속 출력으로 해석하지 않는다.
- **스마트폰 원문** [PinePhone v1.2a 10~11쪽](https://files.pine64.org/doc/PinePhone/PinePhone%20v1.2a%20Released%20Schematic.pdf#page=10)을 직접 대조했다. U1000 AW3641EDNR은 VBAT를 받아 플래시를 구동한다. [AW3641E V1.3 1~4쪽](https://datasheet.lcsc.com/datasheet/pdf/e23034f69f138d62e02106774ae9ab87.pdf?productCode=C164096#page=1)은 1배·2배 자동 전환 정전류 차지펌프다. 같은 폰의 LED2 상태등은 PD18~20에 R1111~1113 각 220 Ω 직렬, LCD 백라이트는 PS에서 L1100·U1100으로 승압한다. [iPhone 13 Pro iFixit 부품 식별 6단계](https://www.ifixit.com/Teardown/iPhone+13+Pro+Full+Chip+ID/144993)는 TI LM3567A1 플래시 드라이버로 식별한다. 이 자료만으로 내부 변환 방식은 확정하지 않는다.
- **태블릿 원문** [PineTab2 V2.0 20230417 5·27쪽](https://files.pine64.org/doc/PineTab/PineTab2_V2_schematic-20230417.pdf#page=27)에서 단셀 전원 경로 VCC_SYS를 L12·U17·D21으로 승압한다. VCC_LED−의 R122 1.5 Ω로 전류를 검출하고 LCD_BL_PWM을 EN에 연결하며 R121 100 kΩ으로 당겨 내린다. 3.3 V 계통 및 USB용 5 V 계통과 분리돼 있다.
- **참고 설계** [ADI Design Note 231 그림 1~3](https://www.analog.com/en/resources/design-notes/tiny-regulators-drive-white-led-backlights.html)은 단셀에서 5 V 차지펌프로 백색 LED 4개를 각 15 mA로 켜는 예와 정전류 승압 방식을 비교한다. [오픈소스 타이머 손목밴드 Rev 1.0 2·4·6~8쪽](https://github.com/muquitarif/LED-Timer-Wristband/blob/main/LED_TIMER_BAND.pdf)에서는 VBAT에서 3.3 V 벅부스트와 별도의 5 V TPS61023을 병렬로 공급하고 ESP32가 5V_BOOST_EN을 제어한다. 공개 회로 사례이며 양산 검증 자료는 아니다.
- **설계 판단** 일반 저전류 상태등은 전압 여유와 밝기 편차가 허용되면 직렬저항으로 시작한다. 조명은 LED 순방향 전압과 셀 전압 범위에 맞춰 정전류 회로를 고른다. C38 D12·D20은 저항 방식이며 D1~D4는 드라이버 내장형이다. 일정한 5 V가 필요하면 SYS_RAW에서 전용 승압기를 분기하는 안이 있다. [TI TPS610333 SLVSGI6D 1·2·4~6쪽](https://www.ti.com/lit/ds/symlink/tps61033.pdf#page=6)은 정지 시 입출력 분리와 EN을 지원한다. P17·R84 활용은 제안이며 U29 전류 측정 및 U8 저전압 차단 우회는 앞 절과 동일하다.
- **사용자 요청** 일반 휴대용 장비·휴대폰·태블릿·헤드랜턴 조사다. 부품 변경 결정은 없으며 CAD·실장표·구매목록은 유지했다.

### C38 LED용 TPS610333과 TPS60131 · 2026-12-18

- **원문** [TI TPS6013x SLVS258B 1·5~6쪽](https://www.ti.com/lit/ds/symlink/tps60130.pdf#page=1)에서 TPS60131은 3 V 입력에서 5 V 300 mA, 1.5배·2배 자동 전환, 외부 커패시터 4개, HTSSOP-20이다. 셧다운 전형 0.05 µA다. [TI TPS61033x SLVSGI6D 1~2·4~6쪽](https://www.ti.com/lit/ds/symlink/tps61033.pdf#page=4)에서 TPS610333은 SOT583-8, VIN 1.8~5.5 V, FB를 VIN에 연결해 5 V 출력, EN High 1.2 V 이상, 종료 시 입출력 분리, 셧다운 전형 0.1 µA(3.6 V, 25 °C)다. 권장 전형값은 0.47 µH, 실효 입력 4.7 µF·출력 10 µF(1 A 이하)다. VIN이 출력 설정보다 높으면 통과 모드다.
- **적용 사례와 가격** 앞 절의 타이머 손목밴드는 TPS61023을 병렬 분기한 사례다. TPS610333은 이 프로젝트용 별도 제안이다. DigiKey 한국 검색 스냅샷에서 1개 단가 [TPS610333DRLR](https://www.digikey.kr/ko/products/detail/texas-instruments/TPS610333DRLR/22106777) 1,840원, [TPS60131PWPR](https://www.digikey.kr/ko/products/detail/texas-instruments/TPS60131PWPR/1671982) 6,525원이다. 수동소자와 배송비 제외, 주문 시점 가격은 달라질 수 있다.
- **설계 판단** 5 V가 필요하면 SYS_RAW → TPS610333 → D1~4를 우선 제안한다. 3 V 입력, 5 V 144 mA, 효율 85% 가정에서 평균 입력 약 282 mA다. 144 mA는 광학 시험 조건 합산이며 실측 최대치가 아니다. P17·R84로 EN 기본 LOW, 딥슬립 전 데이터 LOW 및 EN LOW. 이 경로는 R117과 U8 UVLO를 우회한다. +3V3 상실 시 EN이 확실히 LOW가 되는지, 5 V 데이터 입력 레벨, 동시 점등 기동과 자력계 영향을 시제품에서 확인한다.
- **사용자 결정** 비교와 추천 요청이다. 품번 확정, CAD·구매목록 수정은 하지 않았다.

### C38 AW3641E와 5 V LED 데이터 입력 · 2026-12-18

- **원문과 사례** 위 PinePhone U1000에 사용된 [AW3641E V1.3 1~2·6~7·12쪽](https://datasheet.lcsc.com/datasheet/pdf/e23034f69f138d62e02106774ae9ab87.pdf?productCode=C164096#page=12)은 1배·2배 자동 전환으로 토치 모드에서 검출 저항 양단 47 mV를 제어한다. 0.22 Ω 사용 예는 약 214 mA다. 1 A는 플래시 모드이며 연속 0.4 A는 절대최대정격이다. 이 제어 방식은 일반 백색 LED용이고 WS2812용 5 V 정전압을 보증하지 않는다.
- **회로와 판단** C38 보드와 Race_I2C에서 U1.19 → R121 100 Ω → D1.3, R123 100 kΩ 풀다운과 D1.1 → D2.3을 확인했다. [Worldsemi V1.4 3쪽](../sources/worldsemi/WS2812B-2020-V6_V1.4_EN.pdf#page=3) 및 [ESP32-S3 v2.2 65쪽 표 5-4 각주 2](https://documentation.espressif.com/esp32-s3_datasheet_en.pdf#page=65)에서 VDD 5 V와 3.3 V 기준 HIGH 여유 최솟값은 2.64 − 2.75 = −0.11 V, LOW 여유는 0.70 − 0.33 = 0.37 V다. 양산용 직렬 구성은 첫 DIN 앞에서 5 V LED 전원과 함께 켜지는 SN74AHCT1G125 한 개를 권한다. 4채널 분리 제안에서는 앞 절 SN74AHCT08이 변환도 겸한다.
- **사용자 요청** 적합성 검토만 진행했다. 실제 LED 공급은 아직 +3V3이며 회로·보드·구매표에 변경은 없다.

### C38 U12 잔여 채널과 범용 LED 버퍼 사례 · 2026-12-18

- **원문 및 현 회로** [TI SN74AXC4T245 SCES877B 4·6·20쪽](https://www.ti.com/lit/ds/symlink/sn74axc4t245.pdf#page=4)에서 A/B 전원은 각각 최대 3.6 V로 동작한다. C38 Race_I2C와 메인 PCB에서 U12.1은 +1V8_GNSS, 16은 +3V3, 3과 14는 GND다. 2B1→2A1이 GNSS 수신 경로라 남는 2B2(10번, GND)→2A2(7번, 개방)도 3.3 V→1.8 V다. R96은 없다. GPIO42를 현재 10번에 직접 묶으면 GND와 연결된다.
- **적용 사례** [WLED 권장표](https://kno.wled.ge/basics/compatible-hardware/), [Adafruit 가이드](https://learn.adafruit.com/neopixel-levelshifter), [QuinLED Dig-Quad 부품표](https://quinled.info/2020/06/23/quinled-dig-quad-hardware-guide/)에서 공통으로 확인한 품번은 4채널 74AHCT125다. [TI SCLS264R 5쪽](https://www.ti.com/lit/ds/symlink/sn74ahct125.pdf#page=5)과 [SCLS378P 4쪽](https://www.ti.com/lit/ds/symlink/sn74ahct1g125.pdf#page=4)은 각각 4채널과 1채널의 HIGH 입력 하한이 2 V다. [Adafruit MiniBoost](https://www.adafruit.com/product/4654)와 [bq25185 충전·승압 보드](https://learn.adafruit.com/adafruit-bq25185-usb-dc-solar-charger-with-5v-boost-board)는 [TPS61023 SLVSF14B 1쪽](https://www.ti.com/lit/ds/symlink/tps61023.pdf)을 채택했다.
- **설계 판단** 현재 직렬 LED 4개를 5 V로 구동할 때는 1채널 SN74AHCT1G125DBVR 하나를 첫 DIN 앞에 제안한다. LED 공급을 끄기 전 데이터는 LOW를 유지한다. 4채널 채택 사례와 1채널 추천을 구분한다. TPS61023은 승압기 적용 사례이고 기존 TPS610333 제안은 그대로다.
- **사용자 요청** 사례와 재사용 가능성 검토다. 회로, PCB, 주문 목록을 수정하지 않았다.

### C38 TPS61023의 LED 부하 적용 사례 · 2026-12-18

- **실제 LED 연결 사례** [BLE Roundpad](https://www.hackster.io/piotrvv/ble-roundpad-f616b4)는 WS2812B 12개를 배터리에서 TPS61023으로 5 V 승압해 사용 시에만 켠다. [Adafruit Supernova POV Pixel Poi V2 배선도](https://learn.adafruit.com/supernova-pov-pixel-poi-v2/wiring-diagram)는 Feather BAT → TPS61023 MiniBoost → DotStar VCC이며 EN은 Feather EN과 전원 스위치로 제어한다. [LED Timer Wristband Rev 1.0 2·4·6~8쪽](https://github.com/muquitarif/LED-Timer-Wristband/blob/main/LED_TIMER_BAND.pdf)은 U11이 배터리에서 WS2812B-2020 25개와 LED 스트립 접점용 5 V를 만들고 ESP32가 EN을 제어한다. 공개 제작 사례와 회로이며 시장점유율 자료는 없다.
- **원문·용도 구분** [TI TPS61023 SLVSF14B 1·3~5쪽](https://www.ti.com/lit/ds/symlink/tps61023.pdf#page=5)은 출력 설정형이며 피드백 분압이 필요하다. EN LOW에서 입출력을 분리하며 VIN=VSW=3.6 V, 25 °C에서 VIN·SW 셧다운 전류 전형 0.1 µA다. [TI TPS61169 SNVSA40B 1쪽](https://www.ti.com/lit/ds/symlink/tps61169.pdf)은 백색 LED 직렬 부하용 정전류 승압기이며 [Adafruit 6354](https://www.adafruit.com/product/6354)가 적용 예다.
- **설계 판단·사용자 요청** 5 V LED 승압 실사용 사례를 우선하면 TPS61023DRLR을 제안한다. 피드백 저항을 줄이는 목적에서는 기존 고정 출력 TPS610333도 후보로 유지한다. P17 제어 및 SYS_RAW 분기 시 저전압 차단과 전류 측정 검토는 앞 절을 따른다. 변경 결정은 없고 회로와 주문목록은 유지했다.

## 2026-12-18 · C39 메인 1·3·13장 · D1~D4 전용 전원 및 데이터

- **사용자 결정** 경기정과 코치보트 모두 SYS_RAW 직결 TPS61023, SN74AHCT1G125, U15 P17로 딥슬립 전 차단, 좌우 표시를 적용한다. 메인 전압은 3.3 V로 유지한다. C38의 차지펌프, TPS610333 및 전압 상향은 비교 이력으로 남긴다.
- **원문** [TI TPS61023, SLVSF14B, 2020-08, 3~5·12~15·18쪽 및 DRL0006A](../sources/led-c39/tps61023.pdf) 표 8-2의 [Würth 74438357010, 003.002, 1쪽, 패턴 1](https://www.we-online.com/components/products/datasheet/74438357010.pdf)을 L6에 적용했다. TI의 입력 0.5~5.5 V, 최소 기동 전압 1.8 V, EN LOW에서 입출력 분리, VIN이 설정값보다 높을 때 통과 동작을 구분한다. C95는 10 µF, C96·C97은 22 µF 두 개다. 실제 직류 바이어스와 온도에서 유효 입력 1 µF 이상, 출력 4~1,000 µF 조건을 확인한다. R124 732 kΩ / R125 100 kΩ에서 기준전압 전형값 595 mV와 601 mV를 8.32배 하면 PWM 4.950 V, PFM 5.000 V다. 전형값 계산이며 실측 전이다.
- **원문** [TI SN74AHCT1G125, SCLS378P, 2024-03, 3~5쪽 및 DBV0005A](../sources/led-c39/sn74ahct1g125.pdf)에서 VCC 4.5~5.5 V, VIH 최소 2 V, 1번 OE는 LOW에서 활성이다. U32도 LED_5V로 구동한다. [Worldsemi WS2812B-2020-V6 V1.4, 3~4쪽](../sources/worldsemi/WS2812B-2020-V6_V1.4_EN.pdf#page=3)의 데이터 임계, 타이밍과 리셋 시간에 맞춰 GPIO42의 3.3 V 신호를 버퍼로 전달하고 소등 데이터 후 300 µs 이상 LOW를 둔다. 기존 U12의 전원과 연결은 그대로 둔다.
- **원문** [TI TCA9535 SCPS201F, 23~25쪽](../sources/ui-can-2026-12-06/TCA9535.pdf#page=23)에서 P17은 포트 1의 bit 7이다. 처음에 출력 래치는 HIGH, 핀 방향은 입력이다. R84 10 kΩ은 P17이 입력일 때 EN을 LOW로 유지한다. GPIO 방향을 바꾸기 전에 래치부터 LOW로 설정한다. MCU 단독 리셋이나 딥슬립 진입 시 확장기 출력이 자동으로 초기화된다고 가정하지 않는다.
- **적용 사례** [BLE Roundpad](https://www.hackster.io/piotrvv/ble-roundpad-f616b4)는 배터리에서 TPS61023으로 5 V를 만들어 WS2812B를 켠다. 이 보드의 부품 배치, 통신 품질 및 전류는 별도로 검증한다.
- **설계 판단** U31은 좌하단 전원부에, U32는 D1 뒷면에 둔다. U31이 R117 및 U8보다 앞에서 분기되므로 U29에 LED 전원 전류가 잡히지 않는다. U8의 EN 분압이 U31을 직접 차단하지 않는다. 전지 하한 전 P17을 끄고 U15가 꺼질 때 EN과 실제 배터리 전류를 확인한다. 측정 전에는 배터리 총전류, 저전압·재기동과 절전 동작을 보증하지 않는다.
- **검증** [C39 실장표 및 검증](C39/README.md)과 [P17 제어 예제](C39/c39_led_sleep.h)에 경로와 확인 범위를 기록했다. 기존 시험기 펌웨어에는 이식하지 않았다.

## 2026-12-18 · C39 · U10 PPS와 사용자 표시 구분

- **제조사 원문** [SE868SY-D HW User Guide 1VV0301705 Rev.1, 23쪽 §5.3.3](https://atoma.spb.ru/sites/default/files/documents/telit_se868syd_hardware_design_guide_r1.pdf#page=23)과 [Telit 제품 설명 2024-10, 2쪽](https://www.telit.com/wp-content/uploads/2024/10/TC_SE868SY-D_Product_Brief.pdf#page=2)은 동기용 1PPS를 명시한다. [V50 SW User Guide r11](https://www.telit.com/se868sy-d-download-zone/) 원문은 로그인 화면으로 연결됐다. 현 펌웨어가 최초 위치 획득 전과 위치 상실 시 펄스를 차단하는지 미확인이다.
- **적용 사례** [Telit SE868SY-D EVK User Guide 1VV0301700 Rev.0, 13쪽 표 4-1](https://atoma.spb.ru/sites/default/files/documents/telit_se868sy_d_evk_user-guide_r0.pdf#page=13)은 DL102를 1PPS 표시등으로 정의한다. 현재 위치 유효성을 직접 표시하는 사례로 해석하지 않는다.
- **실제 회로** C39 넷리스트에서 U10.28 → GNSS_PPS_1V8(TP9) → U12.5/12 → HOST_PPS_3V3 → U1.18(GPIO41)이다. J12.3 분기 R75는 네 가지 실장 예시에서 모두 개방이다. D1~4는 GPIO42 직렬 데이터로 제어한다.
- **설계 판단** GNSS 위치 표시는 최신 수신 데이터의 유효 상태와 경과 시간을 함께 확인한다. 위치 무효 중에도 SD 저장은 독립 표시한다. 평가 시 TP9와 위치 유효 값을 동시에 기록해 냉간 기동, 수신 상실 및 재획득을 비교한다.
- **사용자 요청** 장비에서 즉시 확인할 상태와 BLE 앱에서 확인할 진단을 구분한다. IMU 보정 등 세부 진단은 앱으로 제안한다. 표시 패턴이나 배정은 미확정이며 CAD와 펌웨어는 그대로다.

### C39 · 2026-12-18 · 적색 상태등 4개 대안 검토

- **기존 설계와 대조** C36의 단색 LED 독립 구동 선례와 C39 넷리스트, 경기정·코치보트 실장 예시를 대조했다. C39 U15 P00~P03은 각각 R44~R47 10 kΩ 풀다운만 연결된 예비 포트다. 고정 표시 네 개를 따로 구동할 수 있다. GPIO42는 R121 또는 디버그 R74와 택일한다.
- **원문** [TI TCA9535 SCPS201F 6쪽](../sources/ui-can-2026-12-06/TCA9535.pdf#page=6) 권장 IOH 크기는 포트당 10 mA다. [Lite-On LTST-C190KRKT DS-22-99-0151 전기 특성](https://optoelectronics.liteon.com/upload/download/DS-22-99-0151/LTST-C190KRKT.PDF#page=5)의 순방향 전압 1.60~2.40 V는 20 mA 조건이다. 저전류에서의 밝기는 실물 확인이 필요하다.
- **설계 판단** REC를 GPIO42로 직접 구동하고 나머지 세 등은 U15로 구동하면 I²C 오류 중에도 MCU가 기록 상태를 계속 표시할 수 있다. 소스 출력 → 직렬저항 → LED → GND, 출력 3.3 V와 Vf 2.0 V 가정 시 470 Ω에서 약 2.8 mA/개다. 직사광과 케이스를 포함해 실측 전이다.
- **사용자 질문** D1~D4 적색 단색화 가능성을 검토했다. 별도 D12와 D20의 외부 노출, 실장·표시 배정, 부품 변경 모두 미확정이다. C39의 5 V 회로, 구매목록, 보드는 유지한다.

### C40 · 2026-12-18 · 3.3 V 단색 표시 회로 채택

- **사용자 결정** WS2812 4개와 전용 5 V 승압부를 제거하고 고휘도 적색 LED 4개로 바꾼다. REC는 GPIO42, 나머지는 현행 확장기 TCA9535에서 구동한다. 좌우 중심 위치와 별도 전원·충전 표시는 유지한다. 전면 조작 모듈은 검토 단계다.
- **원문** [Kingbright APTD1608LSURCK DSAO7433 V.6A, 1~2쪽](../sources/led-c40/APTD1608LSURCK.pdf). 1=K, 2=A, 패드 0.8 mm 정사각, 간격 0.85 mm, 몸체 1.6×0.8×0.95 mm. 2 mA, 25°C 조건의 Vf는 최소 1.50, 전형 1.75, 최대 2.10 V다. 주파장 630 nm, 반치 전각 60°다. 시감도 표의 두 수치 계열을 야외 시인성 보증으로 사용하지 않는다. [TI TCA9535 SCPS201F, 6·23~25쪽](../sources/ui-can-2026-12-06/TCA9535.pdf#page=23)의 출력 조건과 0x02/0x06 초기화 순서를 적용한다.
- **사례와 대조** C36 독립 직렬 저항 방식과 C39의 P00~P03 예비 입력을 대조했다. C40에서는 P00·P01·P02만 출력으로 사용한다. 실제 연결은 [메인 13장](../preview/main-circuits.pdf#page=13)과 [검증 기록](C40/verification.txt)에서 확인한다.
- **설계 판단** D1 REC 좌하, D2 GPS 좌상, D3 LoRa 우상, D4 BLE 우하다. GPIO42와 P00~02에서 470 Ω 1%를 각각 거쳐 양극으로 들어간다. 3.3 V와 2 mA의 전형 Vf로 단순 계산하면 3.3 mA/개다. 케이스와 실제 출력 전압에서 확인한다. [LED](https://www.digikey.kr/en/products/detail/kingbright/APTD1608LSURCK/7043070)와 [저항](https://www.digikey.kr/en/products/detail/panasonic-industry/ERJ-3EKF4700V/1746781)의 재고는 한국몰 검색 색인의 표시값으로 실시간 확보 수량은 아니다.
- **검증 범위** R84는 P17 풀다운으로 복구했다. 기존 U15의 다른 비트를 유지하는 [예제](C40/c40_leds.h)를 모의 레지스터로 확인했다. D12는 충전기 직결, D20은 3.3 V 표시다. 하드웨어 점등과 절전 전류를 실측하기 전이다.

## 2026-12-18 · C40 / C36 커넥터와 SPI 검토

- **사용자 우선순위** 기존 SD 기록·LoRa 등 우선 기능을 가능한 한 유지한다. 실제 조치 전에 설명을 요청했다. J12 용도 변경이나 삭제, 저항 재배정, 충전 커넥터 변경은 결정되지 않았다.
- **현행 파일 검증** [단자 16곳·테스트 패드 12개 검토표](C40/connector-review/index.html)와 [핀별 대조·원본 SHA256](C40/connector-review/verification.json)을 참조한다. KiCad 10.0.8에서 저장본의 사본을 검사했다. 메인 704핀과 NMEA 58핀의 회로·PCB 넷이 일치하며 DRC와 미배선은 양쪽 0건이다. ERC 오류는 없고 경고는 각각 10건과 1건이다. 내보낸 실장 예시 6개가 기존 파일과 일치한다. 미실장으로 빠진 기능은 DRC가 검출할 수 없다.
- **SPI 원문·사례** [Espressif ESP32-S3 SPI Master v5.1 개요](https://docs.espressif.com/projects/esp-idf/en/v5.1/esp32s3/api-reference/peripherals/spi_master.html), [RAK3112 내부 연결표와 핀표](https://docs.rakwireless.com/product-categories/wisduo/rak3112-module/datasheet/), [ESP-IDF v6.1.1 SD 버스 공유와 초기화 순서](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/sdspi_share.html). 이전 시험기 lora-range-test의 firmware-idf/main/sdcard_idf.cpp 32~48행과 lora.cpp 130~137행은 SPI2와 SPI3를 분리한다. firmware-rak/include/board_rak.h 175~178행의 MISO10·SCK13은 C40 MISO13·SCK46과 다르다. GPIO10은 전류 ADC다. 같은 헤더 251~254행의 LoRa SCK5·MOSI6·MISO3·CS7은 RAK 내부 배선과 일치한다. [Adafruit 2.9형 eInk와 SD](https://learn.adafruit.com/adafruit-2-9-eink-display-breakouts-and-featherwings/pinouts)는 버스를 공유하고 CS를 구분한 사례다. 이 프로젝트의 적용·검증 사례는 아니다.
- **J12 설계 판단** [8장](../preview/main-circuits.pdf#page=8)에서 R73~76과 C61·62는 4개 실장 예시 모두 비었다. 기본은 2·6·7·8만 시스템에 연결된다. R75는 GPIO41 PPS 관측용이며 SCK가 아니다. R73과 R74는 각각 코치 CAN TX와 REC를 점유한다. 현재 회로에 저항만 넣어서는 SPI 화면을 쓸 수 없다. SD 및 내부 무선은 전용으로 유지하고 디버그 OLED는 J13을 권한다. 화면 SPI를 선택하는 경우에도 [TI TCA9535 SCPS201F 16쪽](../sources/ui-can-2026-12-06/TCA9535.pdf#page=16) 기준 P15는 전원 투입 직후 입력이며 현재 R57이 10 kΩ 풀다운이라 그대로 CS에 쓸 수 없다. 선택 배선, 초기 CS HIGH 보장과 기록 지연 검증이 필요하다.
- **정정 필요, 미반영** J5의 Design_Note에 구형 무보호 셀과 CELL_MINUS 표기가 남았다. BT1은 보호팩이며 J5.2는 GND다. J2 1 mm 돌출 문구도 [GCT B4 1쪽](../sources/usb-bias-sense-c22/usb4105.pdf)과 실제 끝면 일치 도형에 맞춰야 한다. [Hirose EDC3-156814 Rev 3 PDF 3쪽](../sources/connectors-2026-12-08/Hirose_DM3D-SF.pdf#page=3) 주 2의 J9 감지 A/B는 NC다. 주 3의 상단 구리 금지 깊이는 10.2−8.2=2.00 mm로 읽히며 현재 1.85 mm보다 0.15 mm 크다. 이 차이를 포함한 두 사선 영역에서 B.Cu 패드·배선·비아·채움 침범은 발견되지 않았다. 풋프린트 경계는 다음 변경 전 재확인한다.
- **하네스와 조립** [JST GH 1~5쪽](../sources/connectors-2026-12-08/JST_GH.pdf)과 [ST DS4260 Rev 7 1쪽](https://www.st.com/resource/en/datasheet/usblc6-2.pdf#page=1) 기준 J6의 5 V를 동일한 J3·J4에 연결하면 U4를 통한 역급전 우려가 있다. 키 B 한 쌍은 후보이며 체결은 미검증이다. [Maretron CLMD16 v2 그림 7](https://www.maretron.com/support/manuals/CLMD16UM_2.0.pdf#page=21)과 J8 순서가 일치한다. J17/J18은 1대1이며 1번 5 V와 6번 3.3 V 역순 압착에 주의한다. GH AWG26 1 A, [F1 1.6 A 지연형 2쪽](../sources/review-c12/UMT_250.pdf#page=2), [U20 1.2 A 1쪽](../sources/review-c10/TMR6WI.pdf), [D13 onsemi Rev 7 2쪽](../sources/tp4054-rak19007-20261208/mbr140sf.pdf#page=2)을 구분한다. [TI TPL5010 SNAS651A 9~10쪽](https://www.ti.com/lit/ds/symlink/tpl5010.pdf#page=9) 기준 첫 디버깅에서 DONE 미지원 시 R114를 개방한다. 네 실장 예시는 R114가 실장이고 J14·J15의 외장 RF 선택은 열려 있다. 검토 기록만 추가했고 설계와 펌웨어 변경은 없다.

## 2026-12-18 · C40 전면 조작부 일체형 유지

- **사용자 결정** 전면 조작부는 현재 메인 PCB에 유지한다. 별도 UI 기판과 10심 연결 케이블은 추가하지 않는다. NMEA 2000은 기존 별도 보드 구성을 유지한다.
- **현행 설계** C40 회로도 [3장](../preview/main-circuits.pdf#page=3)·[4장](../preview/main-circuits.pdf#page=4)·[13장](../preview/main-circuits.pdf#page=13)과 [경기정 실장 예시](C40/main-Race_I2C.csv) 기준 U15, 버튼 단자 J3·J4, U3·BZ1 및 좌우 D1~D4는 메인에 있다.
- **설계 판단** [전면 조작 보드 분리안](C40/README.md)은 검토 이력으로 남긴다. 일체형은 추가 기판과 연결부의 조립 및 접점 관리 부담을 줄인다. 이번 결정은 기판 분할에 관한 것으로, J12 확장 핀 재배정과 부저 배율 저항 선택안은 원본에 미반영 상태다.

## 2026-12-18 · C41 일체형 메인 J12 확장과 U3 부저

- **사용자 결정** U15와 표시등·부저·버튼을 메인에 유지한다. J12에는 U15의 여유 포트 6개, +3V3, GND를 연결한다. U1 핀 배정을 유지하고 U3 전압 배율은 저항으로 선택한다. C40에서 제안 상태였던 두 가지 변경을 원본에 적용했다.
- **원문** [Diodes PAM8904E DS41667 Rev. 4-2, 4~5쪽](../sources/antenna-c16/Diodes_PAM8904E_DS41667_Rev4-2.pdf#page=4)의 EN1·EN2 순서로 LH=1배, HL=2배, HH=3배다. DIN이 LOW로 유지되면 통상 42 ms 후 대기 상태가 된다. [PT-2040PQ Rev F 1쪽](../sources/selected-parts-2026-12-06/PT-2040PQ-revF.pdf#page=1)은 공진 4,000 ± 500 Hz, 정격 5 Vpp, 최대 30 Vpp다.
- **원문과 적용** [TI TCA9535 SCPS201F, 16·23~25쪽](../sources/ui-can-2026-12-06/TCA9535.pdf#page=23)의 기동 상태와 방향 레지스터를 사용한다. 메인 예시에서 출력 래치 0x00·0x02를 먼저 쓰고 방향을 0xF8·0xBC로 쓴다. 표시등·리셋·전류계 이외는 입력으로 시작한다. U15는 부저 배율을 제어하지 않는다.
- **설계 판단** [8장](../preview/main-circuits.pdf#page=8)에서 R73~76과 C61·62를 삭제해 PPS·CAN TX·REC의 겸용과 SPI 오해를 없앴다. 6~8번은 기존 U15 포트를 유지했다. [4장](../preview/main-circuits.pdf#page=4)의 R127·128은 EN1, R129·130은 EN2로 각 쌍에서 하나만 실장한다. P06·P07은 R11·12를 옮겨 10 kΩ 풀다운을 유지했다.
- **적용 사례와 한계** [네 실장 예시](C41/README.md) 모두 소모와 음량을 시험할 시작값으로 1배(R127·130)를 택했다. 같은 쌍을 모두 넣으면 단락이다. 0 Ω은 ERJ-3GEY0R00V를 공용한다. 케이스를 닫고 음량·소비전류를 실제로 측정하기 전이다.

## 2026-12-18 · C41 LoRa J16 왼쪽 이동 검토

- **검토 범위** 원본 C41 메인 PCB 앞면 J16 중심 (10.50, 42.30) mm, 1.60 mm 정사각형, CAN_RX 중심 x=8.45, CAN_TX 중심 x=7.80 mm, 신호 폭 0.15 mm. [네트 간격표](C41/main-net-widths.csv)의 간격 기준은 0.20 mm다. [C38 RF 검토](C38/rf-review-e916421/README.md)의 공통 분기 기하와 동일하다. 새 외부 부품 자료는 없다.
- **적용 사례** KiCad 10.0.8에서 C41 복사본의 J16과 직결 트랙 끝점만 왼쪽으로 옮겨 구리면 재채움 후 회로 대조와 전체 DRC를 실행했다. 원래 CAN_RX와 간격은 1.175 mm다. 0.8 mm 이동은 0.375 mm로 위반 0건, 1 mm 이동은 0.175 mm로 간격 위반 1건, 8 mm 이동은 CAN_RX와 CAN_TX 동층 교차 2건이다.
- **설계 판단** 8 mm 이동 시 선이 PCB 위로 지나는 부분은 줄어든다. 분기를 그대로 두면 J10 사용 시 J16 쪽 개방 분기가 중심 기준 1.8 mm에서 9.8 mm로 길어진다. 가장자리로 옮길 때는 CAN 우회, 접지 연속성, 50 Ω 급전과 안테나 선택부를 같이 검토한다. 정합과 방사 성능은 측정 전이다.
- **사용자 결정** 영향 검토만 요청했다. 원본 CAD는 변경하지 않았다.

## 2026-12-18 · C41 J16 출선과 CAN 우회 제안

- **검토 근거** C41 메인 기판 SHA-1 `97e2a8da35c08350720aa60aede66ac142a454f2`, [기존 길이표](C41/route-lengths.csv), [경기정](C41/main-Race_I2C.csv)·[코치](C41/main-Coach_I2C.csv) 실장표와 KiCad 10.0.8 회로 대조. J17.3/4는 R71·R72 이후의 CAN_TX·CAN_RX 로직 신호다. 경기정에서는 R71·R72·J17이 미실장이다. 이번 검토에는 새로운 외부 문헌이 없다.
- **복사본 검증** J16 (10.5,42.3) mm에서 왼쪽으로 직선 출선 시 두 CAN 신호의 투영 교차가 2곳에서 0곳으로 줄고 가정한 선 중심선과 CAN 신호 동박의 최소 평면 간격은 4.425 mm다. R71 (29.5,21.5,0°), R72 (13.95,20.65,0°), R122 (16.35,21,-90°)에 배치했다. 보드 좌상단 기준 mm다. 워치독 DONE 비아 한 개 위치 및 VBAT 측정 가지의 굴곡을 조정했다. F.Cu에서 왼쪽 출선 영역의 구리 채움을 제한해 세 RF 급전부의 접지 채움 형상 차이 0 mm², 그 아래 L2 형상 차이 0 mm²를 확인했다. SD·USB·IMU의 트랙과 비아는 동일하다. 복사본 DRC·미연결·회로 불일치·거버 간격 위반은 모두 0건이다.
- **설계 판단** R71·R72에서 J17까지 TX/RX 길이는 87.79/62.92 mm에서 76.17/80.58 mm로, 전체 비아는 338개에서 342개로 바뀐다. 경기정에서 쓰는 ADC_CAN_RX의 전체 동박 배선 길이는 5.44 mm에서 6.82 mm로 늘어난다. 안테나 성능과 ADC 노이즈는 실측 전이다. J16 자체를 옮기면 급전 분기를 다시 검토해야 한다.
- **사용자 결정** 설계 우선순위를 지키면서 부품 위치도 조정해 볼 수 있다. 이번 결과는 제안이며 원본 보드와 회로에는 적용하지 않았다.

## 2026-12-18 · C41 메인 LoRa 왼쪽 배치 적용

- **사용자 결정** RF·센서·전원의 우선순위를 유지하면서 LoRa 급전과 정합, J10·J16을 묶어 왼쪽으로 옮기고 CAN 로직선을 우회한다. 직전 제안의 J16 좌표와 4.425 mm 간격은 이동 전 검토값이다. [현재 배치와 실장 조건](C41/README.md)을 따른다.
- **원문과 판본** [RAK3112 Pin Definition 및 RF 절](https://docs.rakwireless.com/product-categories/wisduo/rak3112-module/datasheet/) 웹판 2026-12-18 확인. NO-IPEX의 37번 LoRa와 15번 Wi-Fi를 구분하고 50 Ω 급전을 적용했다. [Hirose U.FL 2025년 8월판 12쪽](../sources/expansion-selection-20261208/hirose-ufl.pdf#page=12)의 중심 배선 금지부와 페이스트 형상을 유지했다. [Analog Devices RF 배선 가이드 그림 4·5 및 Transmission Line Bends](https://www.analog.com/en/resources/technical-articles/pcbs-layout-guidelines-for-rf--mixedsignal.html)의 양쪽 접지 연결과 3W 이상 곡률 권고를 참조했다.
- **적용 사례와 표준 범위** [TI SWRA730 2022-02 §1.2, 5쪽](https://www.ti.com/lit/an/swra730/swra730.pdf#page=5)의 단일 대역 안테나 π 정합 구조를 참고했다. 해당 안테나의 소자값은 이식하지 않았다. [IPC-2228 2022-10 공개 목차](https://www.electronics.org/TOC/IPC-2228_TOC.pdf) §3.2.4.1·6.2·A.3의 전송선과 접지 항목을 참고했다. 전문 적합성 및 완제품 EMC 판정은 하지 않았다.
- **설계 판단** 보드 좌상단 기준 J16 (2.50,36.60), J10 (4.70,39.575) mm. 0603 C57·C58의 신호 패드를 선상에 놓고 직렬 R69 사이의 앞면 GND 돌출을 차단했다. 네 실장 예시는 모두 R69 0 Ω, C57·58 개방, J10 실장으로 유지한다. J16과 J10은 같은 넷이라 안테나는 하나만 연결한다. 급전 폭 0.30 mm, 옆 접지 간격 0.20 mm, 곡선 반경 1.20 mm, 신호 비아 0개다. [한샘 4층 단면 모델](C38/routing-10/README.md)을 다시 계산해 [균일부 50.128 Ω](C41/impedance.txt)을 얻었다. 유전율과 실제 완성 두께, 안테나 정합은 실측 전이다.
- **검증** [검사 기록](C41/verification.txt)과 [검토용 거버](C41/CAM-main-review-only.zip). J16에서 좌측 직선으로 뺀 선 중심과 CAN_TX·CAN_RX 트랙 및 비아의 투영 간격은 11.784 mm다. 급전 동박과 해당 로직선 사이 최단 투영 간격은 7.94 mm다. 실장 케이블은 포함하지 않았다. 2층 GND 누락 0 mm², DRC·미연결·회로 불일치·CAM 검사 위반 각 0건. 기존 ERC 경고 10건 유지. 메인 PCB SHA-256 `b907d2f47dadabc3ba9fb5ff9a675ec34192a8c3bca8d44523a78fbc82dc8ebc`.


## 2026-12-18 · C42 직사각형 메인과 NMEA 통합, U30 회색 표시

- **사용자 결정** 직사각형 복귀 및 NMEA 2000 통합. 외부선 직납과 터미널 선택은 보류했다. 기존 6핀 J17·J18로 두 보드를 잇는 방안은 C42에서 종료한다.
- **제조사 원문** [Bosch BST-BMP581-DS004-13 68~69쪽 §8.2 그림 32](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp581-ds004.pdf#page=69)와 기존 U30 검토를 재사용했다. [Phoenix Contact 1751277, 2026-12-17 출력본 4·6~7쪽](https://www.phoenixcontact.com/en-us/products/printed-circuit-board-terminal-mkds-1-5-35-1751277?type=pdf#page=7)에 3.5 mm 피치, 1.1 mm 홀, 18 × 7.3 mm 몸체와 실장 높이 8.5 mm가 제시돼 있다. U16은 [TI SLLSFB0A 25~27쪽](https://www.ti.com/lit/ds/symlink/iso1044.pdf#page=26), U20은 [TRACO TMR 6WI](../sources/review-c10/TMR6WI.pdf)와 기존 C36의 접지 분리 설계를 이어 쓴다.
- **적용 사례** 이전 C41 메인과 C36 별도 NMEA에서 쓰던 ISO1044BD와 TMR 6-2411WI를 같은 기판의 경계에 배치했다. J8의 1751277은 외형과 구멍 설계에 쓰는 기준품이다. 이 단자대를 실제 제품에 장착한 사례나 구매 결정으로 해석하지 않는다.
- **설계 판단** 100 × 96 mm, H3 (62,90), J2 중앙 하단, J8 공용 PTH를 설계안으로 반영했다. J8.1은 TP12로만 잇고 J8.3과 시스템 GND는 분리한다. U20.6 → D13 → SYS_RAW이며 Q6와 D13은 동시에 실장하지 않는다. 3 mm는 자체 배선 기준이다. 네 층 CAD 투영 최소 3.22 mm, [검증 기록](C42/verification.txt). 간격만으로 인증 또는 내전압을 판정하지 않는다.
- **U30 정정** [C42 거버 비교](C42/U30-mask.png)에서 F.Mask는 2.2 mm 정사각형 한 개로 열린다. 10개 패드와 10개 페이스트의 위치와 치수가 일치한다. 3D STEP과 2D 마스크 또는 배선 제한 영역은 별도 표시다. 센서 위치와 랜드는 유지한다. 실물 단자, 케이스·코팅, 열·EMC·USB·RF 시험은 남았다.

## 2026-12-18 · C42 통합 기판 100 × 78 mm

- **사용자 결정** 100 × 78 mm로 먼저 배치·배선하고 부득이한 경우에만 82 mm까지 허용했다. 78 mm 안에서 배선을 마쳤다. J8 직납 또는 터미널 결정은 보류했다.
- **근거** [C42 배치와 핀 연결 검증](C42/verification.txt), [네 층 배선](C42/layers.png), [거버 검사](C42/main-cam.txt). C42 회로도 13장 및 기존 USB·RF 설계 근거를 재사용했다. 부품이나 원문 사양 변경은 없다.
- **설계 판단** 96 mm 시안의 기구 치수를 대체한다. J8 하단 중앙, J2 우측 하단, H3 (17, 74) mm. U20과 J9 사이에서 SD_MISO 굴절 위치를 조정했다. RF, IMU, TPS63070 스위칭 루프와 SD_SCK 경로를 유지했다. J2 이동에 맞춰 USB 커넥터 구간 규칙 시작점을 KiCad 좌표 Y=167.40 mm로 조정했다. 기본 선폭과 간격은 유지했다.
- **검증** 248개 풋프린트, 관통 비아 377개. 네 층 투영 최소 간격 3.207 mm. DRC 위반·미연결·회로도 불일치·비활성 검사 0건. ERC 오류 0건, 기존 경고 10건. [실물 시험](production-checklist.md) 전이며 3.207 mm는 프로젝트 내 기하학적 측정치다.

## 2026-12-18 · C42 통합 기판 고정홀 4개

- **사용자 결정** 왼쪽 아래 H3 (17, 74)를 유지하고 오른쪽 아래 H4 (96, 74)를 추가한다. 좌표는 앞면 좌상단에서 오른쪽과 아래 방향으로 잰 mm 값이다.
- **설계 반영** [C42 9장](../preview/main-circuits.pdf#page=9)과 [기판](../../sailing_device_main.kicad_pcb)에 기존 H1~H3와 동일한 M2.5용 Ø2.9 mm 비도금홀을 사용했다. 통합 기판의 새 H4는 분리형 NMEA 기판의 옛 H4와 별개다. [고정홀 위치](C42/mounting.csv)
- **검증** [검사 기록](C42/verification.txt)과 [거버·드릴](../../SailingAnalyzer-C42-100x78-4L-fbaf7917.zip)에서 고정홀 네 곳을 확인했다. 기존 풋프린트 248개와 배선·비아는 그대로이고 총 249개다. H4 주변의 양면 체결 공간은 Ø7 mm다. H4 중심부터 J4 패드까지 4.275 mm, 체결 공간과 J4 부품 배치 경계 사이 여유는 0.27 mm다. 지지대와 플러그 실물 조립은 확인 전이다. DRC 위반·미배선·회로도 불일치와 거버 검사 위반은 모두 0건이다. ERC 오류 0건, 기존 경고 10건이다.

## 2026-12-18 · C42 양면 실크 참조번호 대조

- **원본** KiCad 10.0.8, [기판](../../sailing_device_main.kicad_pcb) SHA256 ed83d643c1e1c8bf924be296216809a6a9a67e76e6d14e22f9079ea94d11b3d0. [거버](../../SailingAnalyzer-C42-100x78-4L-fbaf7917.zip) F.Silkscreen 및 B.Silkscreen과 KiCad에서 내보낸 SVG의 앞면 98개·뒷면 60개 문자열을 비교했다. 각각 3,593개·1,999개 글자 획이 일치한다.
- **현재 상태** 선택 실장과 RF 튜닝 패드를 포함한 수동소자 135자리(앞 74, 뒤 61)에 참조번호가 인쇄되지 않는다. 저항 65개, 커패시터 67개, 인덕터 3개다. 이 중 AE2 정합용 L3·L4는 외곽 실크도 없다. 두 부품의 프로젝트 라이브러리는 기본 참조번호를 F.SilkS에 두지만 현재 PCB에서는 F.Fab에 둔다. 실장표에 따른 수량과 구분한다.
- **판단** C38의 밀집 구역 실크 생략 원칙은 이전 항목에 기록했다. 135개 각각의 공간 부족 여부는 확인하지 않았다. 수작업 정합용 부품은 식별 표시를 우선 검토한다. 이번 대조에서 PCB와 실장 설정은 변경하지 않았다.

## 2026-12-18 · C42 부품 번호 검토

- **검증 대상** [공유 회로도](../preview/main-circuits.pdf) 1~13장과 원본 넷리스트, [통합 PCB](../../sailing_device_main.kicad_pcb), [실장표 4종](C42/README.md). 참조번호 기준 249개, 중복 0개. U5의 3개 유닛은 한 부품이다. BT1은 외장 배터리, LOGO1은 기판 그래픽이다. 각 실장표 228행이 BOM 포함 대상과 일치한다.
- **결과** 각 접두사에서 1부터 현재 최댓값까지 비어 있는 번호는 R 38, C 14, U 7, D 5, Q 5, J 2, TP 1, L 1로 모두 73개다. 빈 번호는 실장 누락 수가 아니다.
- **비교안** 종류별 오름차순으로 빈 번호만 당기면 188개, 시트 순서와 Y·X 좌표순으로 1부터 연속 부여하면 224개가 변경된다. 후자의 경우 1·5장 Q6 및 D13 동시 실장 금지 안내는 Q1 및 D6으로 바뀐다. 현재 주문·조립 자료와의 일치를 위해 기존 번호 유지를 권고했다. 번호 변경은 미결정이며 원본 CAD와 실장표는 그대로다.

## 2026-12-18 · C42 양면 실크 확정

- **사용자 결정** 기존 참조번호와 결번을 유지하고 선택 실장 자리까지 양면에 모두 표시한다. 위의 번호 재부여 검토와 실크 누락 집계는 변경 전 이력이다.
- **적용** [통합 PCB](../../sailing_device_main.kicad_pcb)에서 수동소자 135개와 H1~H4에 참조번호를 추가했다. 기판 그래픽 LOGO1을 제외한 248개 자리에 실크가 있다. 글자 높이 1.00 mm와 획 두께 0.15 mm를 유지했다. J8 단자대가 가릴 수 있는 핀 순서는 뒷면에서도 확인한다.
- **검증** [C42 양면 거버 및 검사 결과](C42/README.md)에서 KiCad 10.0.8 실크 SVG의 10,766획이 거버와 일치한다. 글자 간 최소 간격은 앞면 0.25 mm, 뒷면 0.45 mm다. R81과 비아 구멍 사이의 간격은 설계상 약 0.016 mm로 시제품에서 인쇄 상태를 확인한다. 실크 글자 외의 PCB 항목과 네 실장표는 동일하다. DRC 위반·미배선·회로도 불일치·CAM 위반은 모두 0건이다.


## 2026-12-18 · C42 한샘 발주 전 핀·풋프린트 검토

- **사용자 요청과 범위** 모듈·부품 핀 간격, 기능, 방향과 위치를 점검했다. [전체 검토표와 확대도](C42/pin-review/index.html) · [위치 249개](C42/pin-review/components.csv) · [패드 객체 792개](C42/pin-review/pads.csv) · [주요 네트 대조 65건](C42/pin-review/connections.csv). 원본 SHA-256은 `797a520f6ff2fda69746a607e9bf1c6854352b87ee249a2e22179122216fa458`이다. 원본 CAD·실장표·주문 파일은 그대로다. 설계 변경이나 제작 승인은 아직 없다.
- **제조사 원문** [Würth 74438356015 Rev.003.002 1쪽](https://www.we-online.com/components/products/datasheet/74438356015.pdf#page=1)의 두 권장 랜드 도면에서 부품 아래 비아·배선을 피하도록 명시했다. [Telit 1VV0301705 Rev.5 25~26쪽](https://manualzz.com/doc/77923850/telit-wireless-solutions-se868sy-d-hw-design-manual)은 GNSS 급전선 주위 접지를 최소 2 mm마다 접지면에 연결하도록 한다. 13~15쪽 및 29~30쪽은 핀 배치·NSMD 기준이다. [핀표](../sources/Telit_r5_p13_pinmap.jpg) · [랜딩 도면](../sources/Telit_r5_p29_footprint.png). [제조사에 등재된 제품군 Rev.17](https://www.telit.com/se868sy-d-download-zone/) 본문은 대조하지 못했다.
- **부품 원문과 적용 사례** [Diodes DS11303 Rev.40-2 4쪽](https://www.diodes.com/datasheet/download/2N7002.pdf#page=4) 대비 Q5·8은 Nexperia 2N7002 그림 14의 소형 리플로 랜드다. SOT-23 방향을 맞추면 0.70×0.60 mm 대 권장 0.90×0.80 mm다. 핀 순서·1.90 mm 피치는 일치한다. D11은 [Good-Ark Doc.USBZT52BxxxxZD4.0 1·6쪽](https://goodarksemi.com/docs/datasheets/zener_diodes/BZT52Bxxx.pdf#page=6)의 띠 방향·길이 3.55~3.85 mm와 비교했다. U3 중앙 접지는 [기존 Adafruit X1 사례](../sources/c33/README.md) 근거다. [RAK 패턴](../sources/selected-parts-2026-12-06/pcb_footprint.png), [CEVA v1.17 54쪽](../sources/selected-parts-2026-12-06/BNO08X-v1.17.pdf#page=54), [Bosch DS004-13 46·69쪽](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp581-ds004.pdf#page=69)도 대조했다.
- **실측 대신 CAD에서 측정한 결과** [위치 확대도](C42/pin-review/layout.png). 앞면 좌상단 기준 L1 아래 GND 비아 (16.40,58.00)와 앞뒤 GND 패턴이 있다. (17.95,60.25)의 링도 공칭 외형에 0.10 mm 걸친다. C49.2~U10.8 RF_IN 3.80 mm 직선에서 C49.2와 가장 가까운 GND 비아 (42.90,25.20)의 중심까지 2.983 mm다. 입력선 양쪽 2 mm 범위에 2.90 mm 길이의 GND 비아 공백이 있다. 이 수치는 급전선에서 비아까지의 거리와 선을 따라 측정한 빈 길이를 구분했다.
- **설계 판단** L1 아래 비아와 GND 패턴을 옮기고 PGND 귀환 경로를 짧게 유지한다. GNSS는 안테나 금지 영역과 50 Ω 단면을 보존하며 국부 접지를 보강한다. 두 구간 수정·재검증 전 현 거버 제출 보류를 권한다. Q5·8은 구매품 기준으로 납땜 여유를 확보하는 안을 권한다. 기능 불량이 실측된 것은 아니다.
- **제조 조건** 새 출력 14개가 기존 검토 ZIP과 시각 필드를 제외하고 일치했다. KiCad 10.0.8 [DRC](C42/pin-review/drc.json) 위반·미배선·회로도 불일치 0, [ERC](C42/pin-review/erc.json) 오류 0·기존 경고 10. [한샘 작업사양 2절](https://www.hsdgt.com/order/information.html)과 [0.10 mm 재검사](C42/pin-review/cam-0.10mm.txt), [0.12 mm 비교](C42/pin-review/cam-0.12mm.txt)에 따라 U29 6곳과 U15 22곳의 0.10 mm 댐 유지 여부를 CAM 단계에서 확인한다. 녹색·ENIG, 원동박 1 oz 이하 조건을 권한다. 검정·흰색, 침지 주석 또는 원동박 2 oz 이상이면 현 28곳은 제거 대상이다.
- **실장 조건** 네 실장표에서 Q6/D13 및 ADC/CAN과 I²C/UART 전환은 서로 분리된다. 모두 R114가 실장으로 기재되어 있어 개발 시 GPIO9 DONE 펌웨어가 준비되기 전에는 분리한다. J1 외부 UART 연결 전 R108·109를 모두 분리한다. J8은 직납 또는 3.50 mm 단자대 방식이 미정이다.

## 2026-12-18 · C42 제작 전 국부 수정 · PCB fbaf7917

- **사용자 결정** L1 아래 비아·통과 배선을 옮기고 수신기 RF_IN에 접지 비아를 추가한다. Q5·Q8은 구매한 Diodes 2N7002-7-F의 권장 패턴을 쓴다.
- **제조사 도면** [Würth 74438356015 Rev.003.002 1쪽](https://www.we-online.com/components/products/datasheet/74438356015.pdf#page=1), [Telit 1VV0301705 Rev.5 25~26쪽](https://manualzz.com/doc/77923850/telit-wireless-solutions-se868sy-d-hw-design-manual), [Diodes DS11303 Rev.40-2 4쪽](https://www.diodes.com/datasheet/download/2N7002.pdf#page=4)을 기존 검토와 같은 조건으로 적용했다. Telit의 최신판 본문과 실물 RF 특성은 미확인이다.
- **적용 결과** L1을 우측으로 0.35 mm 이동하고 R27·R29를 재배치했다. 최대 4.30 mm 정사각형 아래 비아·뒷면 패드·통과 배선이 없다. 전면 두 단자 인입과 내층 평면은 유지했다. 새 L1 풋프린트에 양면 비아 및 뒷면 배선 금지 영역을 추가했다. C49.2~U10.8의 0.30 mm 직선을 유지하고 일반 접지 비아 세 개를 추가해 좌우 각각 최대 간격 1.65 / 1.05 mm를 확보했다. 거버에서 세 링의 전면 및 2층 접지 동박 접속을 확인했다.
- **설계 판단** Q5와 Q8의 핀 1·2·3은 G·S·D, 피치 1.90 mm, 두 열 간격 2.00 mm다. 보드 방향에 맞춰 동박 0.90 × 0.80 mm, 페이스트 1대1, 마스크 사방 0.05 mm 확장으로 설정했다. 3D 외형은 기존 SOT-23 공용 모델을 유지했다. SD·RF 배선 및 전기 연결은 그대로다.
- **제조 조건** DRC·미배선·회로도 불일치 0건, ERC 오류 0건과 기존 경고 10건. 거버·드릴은 0.10 mm 마스크 댐 기준 위반 0건이다. 0.12 mm 조건에서는 U29와 U15의 댐 28곳을 유지하기 어렵다. 0.10 mm 댐 유지 조건을 한샘 CAM 담당자와 확인한다.

[수정 전후 거버와 검증 결과](C42/dfm-fix/README.md)

## C42 · 2026-12-18 · KiCad 3D 연결과 실장 확인

- **사용자 결정** KiCad 기본 모델이 있으면 우선 사용한다. 설치 디렉터리 의존성을 피하기 위해 원본을 프로젝트 3D 폴더에 복사한다. [KiCad 라이브러리](https://www.kicad.org/libraries/download/)와 [커뮤니티의 프로젝트 라이브러리 연결 사례](https://forum.kicad.info/t/adding-3d-models-to-the-library/51324)를 참고했다.
- **원문과 적용** [품번별 도면·쪽수와 대조 결과](C42/3d/README.md), [참조번호별 출처·해시](C42/3d/models.csv). U1 RAK3112-9-SM-NI, U10 SE868SY-D, J8 단자대 예시, U20 TMR 6WI, J5 및 BZ1은 도면 기반 표시용 모델이다.
- **판단** 229개 중 217개는 설치본과 같은 KiCad STEP이다. 기타 12개는 프로젝트 모델이다. 3D 연결 누락 62곳을 복구했다. 회로도와 4개 조립 예시 CSV의 실장 항목이 일치한다. 모델은 실장 지시가 아니다.
- **검증** 기존 PCB의 위치 파일은 9개 부품에서 구성별 실장표와 달랐다. R127~R130 네 개 동시 실장은 단락이다. PCB에 저장된 구성별 실장 속성은 이번 3D 작업 범위 밖이므로 유지했다. **PCB 자동 실장 좌표는 사용 보류**. 아래 차이를 먼저 해결한다. **실장 주의**　코치보트용 PCB 좌표 목록에 R127~R130이 동시에 들어간다. 목록을 실장 발주에 사용하지 않는다. 네 실장표 모두 R127·R130만 사용하며 R128·R129는 비운다. 두 쌍 중 하나라도 상하 0Ω을 함께 실장하면 3.3V와 GND가 단락된다. 현재 보드 9457184d의 거버·분리 드릴 등 14개는 생성 시각 외 기존 ZIP과 같다.
- **사용자 결정** 금속 덮개를 은색으로 표시한다. U1·U10 각 STEP의 색상 값 두 개만 바꿨다. 원래 형상과 기판 파일은 유지했다. [게시용 렌더와 뷰어 표시 차이](C42/3d/README.md)

### C42 · 3.40 V 시험용 R34·R35 구매 안내 정정

- **사용자 결정** 저항을 추천할 때 Panasonic ERJ를 사용한다. 앞서 제시한 YAGEO 저항 두 품번은 이 조건에 맞지 않아 추천을 철회했다. 출력 전압이나 저항값 변경은 확정되지 않았다.
- **원문** [Panasonic ERJ PC 데이터시트 ast-ind-394031 1쪽](https://industrial.panasonic.com/cdbs/www-data/pdf/RDM0000/ast-ind-394031.pdf#page=1)에서 ERJ-PC3의 0603, ±0.1%, ±25 ppm/°C 사양과 [TI TPS63070 SLVSC58B 17쪽 식 6](../sources/support-circuits-2026-12-06/TPS63070.pdf#page=17)을 확인했다.
- **적용 사례** C42 전원 시트와 네 가지 실장표는 R34 ERJ-3EKF4703V 470 kΩ, R35 ERJ-3EKF1503V 150 kΩ이다. 기존 3.40 V 시험안의 [182 kΩ ERJ-PC3B1823V](https://www.mouser.ie/en/ProductDetail/Panasonic-Industry/ERJ-PC3B1823V?qs=G4MbTVxgV4FWrumLjQCmIA%3D%3D)는 마우저 조회 자료에서 비재고로 표시된다. [마우저 ERJ-PC3 목록](https://www.mouser.com/en/c/passive-components/resistors/smd-resistors-chip-resistors/?series=ERJ-PC3)에 91 kΩ과 28 kΩ은 컷 테이프 재고 표시가 있다. 한국 주문 시점의 재고는 미확인이다.
- **설계 판단** 3.40 V 대체 시험안은 R34 ERJ-PC3B9102V 91 kΩ과 R35 ERJ-PC3B2802V 28 kΩ을 한 쌍으로 사용한다. 0.8 × (1 + 91/28) = 3.400 V 명목이다. 분압기 전류는 28.57 µA로 182 kΩ·56 kΩ 시험안보다 14.29 µA 증가한다. J13에 SparkFun LCD-23453을 직결하는 구성은 기존 3.3 V 설정을 유지한다. 회로와 실장표는 그대로다.

#### C42 · 디지키 소량 구매 조건

- **사용자 요청** 디지키에서 Panasonic ERJ로 찾는다. 마우저의 재고는 디지키에 적용하지 않는다.
- **판매처 자료** 디지키 [ERJ-PC3B2802V](https://www.digikey.hk/en/products/detail/panasonic-industry/ERJ-PC3B2802V/28884026)는 비재고, 릴 5,000개부터 표시된다. [ERJ-PB3B9102V](https://www.digikey.com/en/products/detail/panasonic-electronic-components/ERJ-PB3B9102V/6212979)와 [ERJ-3EKF2802V](https://www.digikey.kr/en/products/detail/panasonic-industry/ERJ-3EKF2802V/196257)는 컷 테이프 판매 및 재고 표시를 확인했다. 모두 웹 조회 자료이며 실시간 재고는 미확인이다.
- **적용과 판단** 0603 시험용 대안은 R34 91 kΩ ±0.1% 50 ppm/°C와 R35 28 kΩ ±1% 100 ppm/°C다. [TI SLVSC58B 7·17쪽](../sources/support-circuits-2026-12-06/TPS63070.pdf#page=17)의 식 6, PS/SYNC High, VIN ≥ 3 V에서 기준 오차 −1/+3%, FB 누설 ±100 nA를 적용하면 명목 3.400 V, 정적 약 3.329~3.541 V다. 온도 변화와 과도응답은 제외했다. 공차 변경은 미확정이며 회로와 실장표는 유지한다.

### C42 · J9 microSD 삽입 방향과 인출 공간

- **원문** [Hirose DM3D-SF EDC3-156814 Rev.3 PDF 3쪽](../sources/connectors-2026-12-08/Hirose_DM3D-SF.pdf#page=3)에서 소켓 깊이 11.45 mm, 카드 길이 15 mm, 삽입 시 전체 길이 15.8 mm를 확인했다. [DM3 카탈로그 D49662_en 9쪽](https://www.hirose.com/product/document?clcode=CL0609-0033-6-00&documentid=D49662_en&documenttype=Catalog&lang=en&productname=DM3AT-SF-PEJ2M5&series=DM3#page=9) 기준 DM3D는 직접 밀고 당기는 표준형이다.
- **적용** PCB 9457184d의 J9는 B.Cu, (158, 145.5) mm, 180°다. [뒷면 보기](C42/3d/C42-all-back.jpg)에서 하단 커넥터 쪽부터 J9 MICROSD 글씨를 향해 위로 삽입한다. 기판 좌상단 기준 Y는 입구 약 51.2 mm, 삽입한 카드 끝 약 55.6 mm, 기판 하단 78 mm이다.
- **판단** 기판 뒷면이 노출된 상태에서 카드 전체가 소켓을 막 벗어날 때 끝은 Y 약 66.2 mm다. [모델](C42/3d/models.csv)과 실장 좌표 기준 U21 상단 Y 68.05 mm까지 약 1.8 mm 남는다. 기판 하단부터의 직선 경로는 U21과 일부 겹친다. 손가락 공간과 케이스 조립 후 접근성은 실물에서 확인해야 한다.
- **사용자 요청** 삽입 방향 확인이며 부품 위치와 보드는 유지했다.

#### C42 · 디지키 182 kΩ 재고 안내 정정

- **판매처 근거** 디지키 웹 상품표에서 [Panasonic ERJ-3EKF1823V](https://www.digikey.com/en/products/detail/panasonic-electronic-components/ERJ-3EKF1823V/P182KHCT-ND/198208)는 182 kΩ 0603 ±1%이며 컷 테이프 P182KHCT-ND 소량 판매와 재고가 표시된다. ±0.1% ERJ-PC3B1823V의 디지키 소량 재고는 확인되지 않았다. [ERJ-PC3B5602V](https://www.digikey.com/en/products/detail/panasonic-industry/ERJ-PC3B5602V/28883649)는 56 kΩ 0603 ±0.1% 컷 테이프 판매가 확인된다. 재고 표시는 검색 자료 기준이다.
- **적용과 판단** R34 182 kΩ과 R35 56 kΩ은 3.40 V 시험용 후보이다. R34 ±1%에는 앞서 두 개 모두 ±0.1%로 산정한 오차 범위를 적용하지 않는다. 사용자는 182 kΩ 재고를 재확인했다. 공차와 실장값 변경은 확정되지 않았다.

#### C42 · R35 56 kΩ ±1% 구매 후보

- **사용자 요청과 판매처** R35도 Panasonic ERJ 0603 ±1%로 조회했다. [디지키 한국 ERJ-3EKF5602V](https://www.digikey.kr/ko/products/detail/panasonic-industry/ERJ-3EKF5602V/1746436)는 0.1 W, 컷 테이프 P56.0KHCT-ND이며 조회 자료에 10개 571원으로 표시됐다. 주문 시점 가격과 재고는 변동될 수 있다.
- **적용과 판단** R34 ERJ-3EKF1823V와 R35 ERJ-3EKF5602V를 한 쌍으로 시험할 때 [TI SLVSC58B 7·17쪽 식 6](../sources/support-circuits-2026-12-06/TPS63070.pdf#page=17) 기준 명목 3.400 V다. PS/SYNC High, VIN ≥ 3 V에서 기준 −1/+3%, 두 저항 ±1%, FB 누설 ±100 nA로 계산한 정적 범위는 약 3.297~3.574 V다. 온도 변화와 과도응답은 제외했다. 구매 후보 조회이며 CAD와 실장표는 유지했다.

#### C42 · 6장 U8 출력 전압 선택 주석

- **사용자 결정** 기본 3.3 V의 R34 470 kΩ과 R35 150 kΩ을 유지한다. 3.4 V를 시험할 때는 R34 182 kΩ과 R35 56 kΩ을 모두 1%로 함께 교체한다.
- **적용과 검증** [전원 시트](../../sheets/main_power_adc.kicad_sch)와 [공유 PDF 6장](../preview/main-circuits.pdf#page=6)에 주석을 추가했다. 전압 계산 근거는 위 TI SLVSC58B 17쪽 식 6을 따른다. 전후 넷리스트는 생성 시각 외 동일하며 191개 넷, 249개 부품이다. ERC 오류 0건, 기존 경고 10건으로 변화가 없다. 보드와 실장표는 유지했다.

## 2026-12-19 · C42 · 코치보트 인클로저 후보와 패널 단자 공간

- **사용자 결정** STA Shenzhen Electronics의 전선 부착형 M12 A코드 5핀 패널 커넥터를 구입했다. 안테나 단자는 사용자가 선정했으며, 케이스 품번은 아직 미정이다.
- **원도면** [Hammond 1554H, Rev 28.02.2020, 1쪽](https://www.hammfg.com/files/parts/pdf/1554H2GY.pdf)과 [1554H2GYCL 제품표](https://www.hammfg.com/part/1554H2GYCL). PC 투명 뚜껑, 가공 전 IP68, 제조사 최대 PCB 167.13 × 106.68 mm, 내부 높이 54.50 mm, 바닥 M3 인서트 간격 132 × 84 mm. 1554H2GYSL은 같은 외형의 스모크 뚜껑이다. [BOPLA Bocube 96023224 도면 1쪽, 1K 5390.035.03](https://www.bopla.de/fileadmin/product_data/Alle_Bocube/96023224_B-141306-PC-V0-G-7024.pdf)은 외형 151 × 125 × 60 mm, 바닥 쪽 내부 114.4 × 118.4 mm, 높이 52 mm다. [Hammond 1557FA, Rev 05.08.2022, 1쪽](https://www.hammfg.com/files/parts/pdf/1557FA2BK.pdf)은 160 × 160 × 70 mm로 1557FA2BK는 불투명 검정이다.
- **적용 및 설계 판단** [C42 좌표](C42/mounting.csv)와 [코치 구성](C42/main-Coach_I2C.csv) 기준. 1554H에서 100 mm 변을 짧은 축으로 두면 기판 한도 기준 좌우 약 3.34 mm씩 남는다. 비대칭 M2.5 네 홀은 절연 어댑터판으로 기존 보스에 연결하고, J10·J15 쪽과 J8 M12 쪽을 양 끝에 나눠 두는 제안이다. 뚜껑에 비금속 필름을 쓰고 D1~D4 창을 남길 수 있다. STA 정확한 부품도와 패널 두께, 안쪽 너트 및 배선, 실제 외장 안테나 각도와 하중, 내장 GNSS 수신, LED 시야각, 조립 후 누수는 시제품 실측 전이다. 케이스 가공이나 회로 변경을 확정하지 않았다.

## 2026-12-19 · C42 · 코치보트 패널 단자 방향

- **원문과 사례** [Raymarine 81394 Rev 9, Mounting using a single bracket](https://docs.raymarine.com/81394/en-US/latest/MountingSystemsUsingTheBracket-7E947DF6.html)은 해당 모듈을 수직 거치하고 커넥터가 아래를 향하도록 규정한다. [Garmin Boat Switch 설치 지침](https://support.garmin.com/en-US/?faq=RRfeAc6o0X7kL5SziC6EqA)은 X1·X2 하네스 하향 및 NMEA 2000 드롭 케이블의 물끊기 루프를 지시한다. [RAK7249 Quick Start Guide 2쪽, Step 1·2](https://downloads.rakwireless.com/LoRa/DIY-Gateway-RAK7249/Application-Notes/RAK7249_Quick_Start_Guide.pdf#page=2)는 직접 체결하는 LoRa·Wi-Fi·LTE를 위쪽, GPS와 PoE 이더넷을 아래쪽에 둔다. [Taoglas GGBLA.125.A 3쪽](https://www.taoglas.com/datasheets/GGBLA.125.A.pdf#page=3)은 방향이 바뀌는 기기에 적용 가능한 전방향성 루프 안테나로 설명한다.
- **설계 판단, 미확정** 직선형 막대 안테나를 직접 체결한다면 본체를 세워 고정 측벽 위쪽 양 끝에 RF, 아래쪽에 M12를 두고 케이블은 단자보다 아래에서 굽힌다. 외부 안테나를 브래킷에 별도로 설치하면 동축 케이블 단자도 하향 배치할 수 있다. 내장 GNSS와 IMU는 실제 거치 방향에서 수신과 좌표축을 검증한다. 위쪽 RF 체결면의 방수·하중은 별도 검증한다. 직전 평면 배치도와 같은 PCB 방향으로 본체를 세우는 대안이며 사용자 거치 방향 결정이나 가공 지시는 없다.

## 2026-12-19 · C42 · Bocube 내부판과 Ø50 카본 파이프 거치 검토

- **원문** [B 141306 PC-V0-G 7024, 1K 5390.035.03, 2014-09-08, 1쪽](https://www.bopla.de/fileadmin/product_data/Alle_Bocube/96023224_B-141306-PC-V0-G-7024.pdf)의 외형은 151 × 125 × 60 mm, 본체 고정 홀 간격은 127 × 108 mm다. [B M 1413, 3K 5390.064.01, 2012-07-13, 1쪽](https://www.bopla.de/fileadmin/product_data/Alle_Bocube/96603200_B-M-1413.pdf)은 110.5 × 116 × 2 mm, 본체용 외곽 홀 간격은 100 × 105 mm다. 내부판 96603200에 B M-SHR 96600010 한 봉지(4개)를 별도 사용한다. 기판 지지대는 별도다.
- **설계 검토** C42 기판 100 × 78 mm의 왼쪽 위를 판 기준 (5.25, 18.00) mm에 두면 H1~H4 중심은 (9.25, 44), (101.25, 44), (22.25, 92), (101.25, 92) mm다. M2.5 절연 지지대 높이 8 mm로 가조립하고 H4 주변 빈 홀, 나사 머리와 보스, J8 하네스, 뒤쪽 부품의 간섭을 대조한다. 외장 Wi-Fi용 J15는 R70을 비우고 R93을 0 Ω로 선택한다. 가공 좌표는 실물 확인 전이며 스케치의 안테나와 M12 형상은 예시다.
- **순정 부품 적용 사례** [Bocube 거치 선택표 2021-03-23, 1쪽](https://www.bopla.de/fileadmin/product_data/_Product_Information/MH_Auswahl_Befestigungssatz_Selection_Mounting_Kit_Bocube.pdf) B 141306 H는 MH 167, V는 MH 122, 나사는 모두 BFS MH 1이다. H와 V는 케이스 방향을 가리킨다. [현행 카탈로그 인쇄 15쪽](https://www.bopla.de/fileadmin/product_data/00_the_red_book/bocube_en.pdf#page=14)의 MH-2 167(96502167)은 2개 한 세트, BFS MH 1(96500001)은 5대분, 밴드 MH S 50-70(96500070)은 10개 포장이다. [MH-2 167 도면 3K 5200.210.02, 2025-06-13, 1쪽](https://www.bopla.de/fileadmin/product_data/Alle_Allg.-Zubehoer/96502167_MH-2-167.pdf)은 파이프 외경 40~65 mm에 MH S 50-70을 지정한다. 일반 폴용 치수이며 카본 적용 승인은 미확인이다.
- **사용자 조건과 제안 구분** 사용자는 Ø50 카본 파이프 수직 거치 방법을 문의했다. 151 mm 폭을 가로로 유지해 상단 RF와 하단 M12를 보존하는 H 방향을 제안한다. [Seldén 595-540-E, 68쪽](https://support.seldenmast.com/files/1456145013/595-540-E.pdf#page=68)은 카본 폴의 점하중 균열을 경고한다. 파이프 무타공, 금속 톱니와 밴드를 카본에서 분리하는 하중 분산용 분할 보호 슬리브, 독립 탈락 방지줄을 검토한다. 파이프 제조사의 고정 허용 위치·하중, 슬리브 포함 외경, 미끄럼·회전, 실장 후 GNSS 수신 및 방위 오차는 미검증이다. 거치 부품 구매나 CAD 변경은 확정하지 않았다.

## 2026-12-19 · C42 · 코치보트 외장 안테나 간격과 내부판 체결

- **원문과 적용 사례** [Antenova 배치 지침의 Co-existing antennas](https://www.antenova.com/best-practice-for-antenna-placement)와 [Garmin MARQ Carbon 개발 사례](https://www.garmin.com/en-CA/blog/outdoor/the-making-of-marq-carbon/)는 복수 안테나의 이격과 카본의 GNSS·Wi-Fi·Bluetooth 신호 영향에 관한 참고 자료다. 두 웹 문서에 판본·쪽수 표시는 없으며 이 장비의 최소 간격을 지정하지 않는다.
- **추천안, 미확정** 위 B 141306 도면 및 C42의 J10·J15·AE1 위치 기준. 상단 패널 중앙에서 좌우 35 mm였던 단자 축을 각각 40 mm로 두면 중심 간격이 70 mm에서 80 mm로 늘어난다. 중앙 Ø50 폴의 가장자리와 각 축의 정면 투영 간격은 10 mm에서 15 mm가 된다. 깊이 방향 거리나 안테나 몸체 사이의 간격과는 다르다. 내부 폭 114.4 mm 기준 양쪽 벽까지 축에서 17.2 mm가 남는다. 실물 N 잭 안쪽 육각부와 공구, 나사 보스와 씰 간섭, 동축선 길이·굽힘, GNSS 및 동시 송수신 영향은 확인 전이다. 간섭 시 70 mm 유지도 가능하다. 타공·설계 변경 지시는 없었다.
- **내부판 부속 구분** [B M 1413 구성품](https://www.bopla.de/en/enclosure-technology/bocube/front-and-mounting-panels-3/mounting-panels-laminated-paper-2-mm-1/b-m-1413)과 [B M-SHR 구성품](https://www.bopla.de/en/enclosure-technology/bocube/accessories-28/sets-of-screws/b-m-shr), 웹 제품표로 판본·쪽수 미표시. 내부판 1장에 본체용 96600010 한 봉지(4개)가 필요하다. 5대면 5장과 5봉지다. PCB 지지대 20개와 그 체결구, 폴용 외부 브래킷 및 부속은 별도다.

## 2026-12-19 · C42 · Ø50 폴 장착도와 시판 체결재

- **사용자 결정** 코치보트 케이스의 RF 두 축을 80 mm 간격으로 벌린 흑백 장착도를 요청했다. 케이스, 내부판과 브래킷은 모델을 쓰고 외부 스테인리스 볼트와 밴드 타이는 일반품으로 표시한다.
- **원문** [BOPLA BFS MH 1, 96500001 구성표](https://www.bopla.de/en/enclosure-technology/interzoll/accessories-33/assembly-kit-for-mast-mounting-1/bfs-mh-1)의 Scope of delivery에 스테인리스 SHR Z M4×16 TX VA와 MU M4 VA 너트가 각각 20개로 명시돼 있다. 웹 제품표로 판본과 쪽수는 없다. 위의 Bocube 선택표 1쪽과 MH-2 167 도면 3K 5200.210.02, 2025-06-13, 1쪽을 함께 확인했다.
- **적용안** FETM-C42-pole-80mm-BW 장착도에는 케이스 96023224, 고정판 96603200, 브래킷 96502167 1세트와 본체 한 대당 시판 스테인리스 M4×16 볼트 및 M4 너트 각 4개, 밴드 타이 2개를 표기했다. 내부판 고정 나사 4개와 PCB M2.5 지지대 4개는 용도가 다르다. 일반 타이는 브래킷 입구 폭과 슬리브 포함 둘레, 머리 간섭과 조임 한도를 실물에서 확인한다. 보플라의 순정 밴드 표기와 일반 타이 길이를 동일시하지 않는다. 폴 고정과 안테나 조립을 설명하는 개념도이며 타공 위치와 하중은 검증 전이다.

## 2026-12-19 · C42 · 코치보트 장착재 구매 수량과 공급처

- **사용자 요청** 코치보트 장착안의 구매 목록. 기존 C42 기판과 별도 선정된 RF 단자, 구매한 M12는 제외했다. 실제 주문과 기구 검증은 하지 않았다.
- **원문 및 적용안** [Würth 970080155, Rev 001.003, 2023-09-28, 1쪽](https://www.we-online.com/components/products/datasheet/970080155.pdf)은 M2.5 양쪽 암나사, 높이 8 mm, 대변 5 mm 나일론이다. 4개에 [M2.5×5 나사](https://www.devicemart.co.kr/goods/view?no=10912321) 8개를 조합하는 가조립안이다. [한국미스미 CTSMH-3357-10P 제품표](https://kr.misumi-ec.com/vona2/detail/110400210410/?HissuCode=CTSMH-3357-10P)는 SUS316 폭 7 mm, 길이 335 mm, 결속 직경 89 mm로 표시된다. 10개 한 팩은 5대분이며 여분이 없다. 두 시판 부품은 실물 간섭, 브래킷 및 카본 파이프 적합성 검증 전이다.
- **공급 확인** [Mouser 영국](https://www.mouser.co.uk/en/ProductDetail/BOPLA/96023224?qs=sGAEpiMZZMv0DJfhVcWlK20icQh7WK72%2F3RnV92Ph3%2FfQTHfTJeqbg%3D%3D)에 케이스 1개 표시. [DigiKey](https://www.digikey.com/en/products/detail/bopla-enclosures/96023224/4317081)는 비재고 주문 품목이다. 96502167의 국내 재고는 미확인이라 [피닉스메카노 한국 지사](https://phoenixmecano.com.sg/contact-us-2/)를 납기 확인처로 기록한다. 웹 판매 페이지와 지사 정보는 판본·쪽수 미표시이며 재고는 예약 수량이 아니다.

## 2026-12-19 · C42 · 코치보트 기구 구매처 한정

- **사용자 결정** 구매처를 마우저와 디지키로 한정한다. 기존 구매 페이지 `output/coach-enclosure/C42-coach-enclosure-buy.html`을 갱신했다. 앞 기록의 다른 판매처는 이번 구매 대상에서 제외한다.
- **원문과 공급 조사** [마우저 Bocube 카탈로그 14쪽](https://www.mouser.com/datasheet/2/1444/bocube_en-3177230.pdf#page=14)의 MH 167은 96500167이다. 기존 2025-06-13 도면의 MH-2 167은 96502167이며 두 유통사에서 현행품의 주문 페이지는 확인하지 못했다. [디지키 한국 96603200](https://www.digikey.kr/en/products/detail/bopla-enclosures/96603200/4318286) 5장, [96600010](https://www.digikey.kr/en/products/detail/bopla-enclosures/96600010/4318282) 15봉, [970080155](https://www.digikey.kr/en/products/detail/w%C3%BCrth-elektronik/970080155/9488691) 1,707개 표시. [디지키 96023234](https://www.digikey.kr/en/products/filter/boxes/ip66-ip67/594?s=N4IgjCBcoOwAwyqAxlAZgQwDYGcCmANCAG4B2UALgE4CuhIA9lANogDMAbHNwCwgC6RAA4UoIAMrUAlqQDmIAL5KgA)는 90 mm 깊이 후보로 기존 60 mm 선정 유지. 웹 판매표의 판본·쪽수는 없으며 공개 색인과 실제 주문 가능 수량은 다를 수 있다.
- **적용 후보** [CNC Tech 109-360M-STS 도면 2024-06-08, 1쪽](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/6452/109-360M-STS.pdf) SUS316 폭 8 mm 길이 360 mm 최대 결속경 102 mm. [디지키 미국 판매표](https://www.digikey.com/es/products/detail/cnc-tech/109-360M-STS/24420794)에 100개 표기, 최소 1개. 카본 보호 슬리브와 브래킷 사용 시 체결 및 허용 하중, 국내 판매 조건은 미확인이다. 일반 스테인리스 M2.5×5, M4×16, M4 너트의 소량 일괄 주문은 미확인이다. 실제 발주 및 기구 설계 변경 없음.

## 2026-12-20 · C42 · 트랜섬 속도계와 코치 모듈, 풍향계의 독립 NMEA 2000 망

- **사용자 구상** M12 A코드 5핀 다분기형에 장비 세 대를 연결한다. 사진 속 제품의 정확한 품번, 센서 모델, 패널 단자 성별 및 배선 길이는 미확인이다.
- **원문** [Amphenol LTW H-555555-FFFFFM-S001](https://amphenolltw.com/product-info/NMEA-2000-Connector-System/NMEA2000.Accessory/H-555555-FFFFFM-S001.html) 및 [NMEA 2000 Connector V092722, PDF 34~35쪽](https://www.mouser.com/catalog/specsheets/Amphenol_3-12-2024_ALTW%20NMEA%202000%20Connector.pdf#page=34)에서 Micro-C 4분기 T와 수·암 종단 HMC-05BMMT-SL8001 및 HMC-05BFFT-SL8001을 확인했다. [Actisense Complete Guide Rev.4, 2021, PDF 15쪽](https://actisense.com/wp-content/uploads/2021/08/Complete-Guide-to-NMEA-2000_Revision_4_2021.pdf#page=15) 핀 번호, [Actisense 종단과 접지](https://actisense.com/news/3-fundamentals-of-designing-an-nmea-2000-network/), [Garmin 급전 방법](https://www8.garmin.com/manuals/webhelp/GUID-1415AAD0-FE63-42A6-8F8D-DB713D616122/EN-US/GUID-816FDA8B-B36A-4003-BDB6-D161F9020E15.html)과 [드롭 6 m 제한](https://support.garmin.com/en-US/?faq=arc0giXnf67FFuq813k9Z5)을 적용했다. 웹판은 고정 쪽수가 없다.
- **적용안** 새 독립망은 아래 네 포트에 장비 세 개와 12 V 급전 한 개, 양끝에 120 Ω씩 두 개를 둔다. 전원을 끄고 4–5번 사이 약 60 Ω을 확인한다. C42 PCB와 main_can 시트에서 J8.1~5는 SHIELD, NET-S, NET-C, H, L 순서다. 코치 실장표에서 R62·Q6 미실장, U20·D13·R71·R72 실장이다. 기존 망 확장에는 종단과 전원을 중복하지 않는다.
- **구매 후보** [전원 전용선 HPC-05CMMM-SL8AXX Rev.A, 2017-06-15, 1쪽](https://tc.amphenolltw.com/down.php?prod_files=144486)에는 3 A 퓨즈, 1 드레인, 2 양극, 3 음극, 4·5 미사용이 표기된다. [일반 한쪽 인출선 HPC-05BMMM-SL8A01](https://amphenolltw.com/product-info/NMEA-2000-Connector-System/NMEA2000.MicroScrew/HPC-05BMMM-SL8A01.html)과 별도 퓨즈는 직접 제작할 때의 후보로 부하, 선재, 결선 및 방수 검증 전이다. 연결도 및 마우저·디지키 구매표는 작업 폴더의 `output/coach-enclosure/C42-NMEA2000-4way.html`에 기록했다. CAD·실장표 변경 및 구매 없음.

## 2026-12-20 · C42 · NMEA 2000 한국 판매처 재고 정정

- **재확인** 검색 색인에 남은 값과 브라우저에서 확인한 한국 판매 페이지의 수량이 달라 한국몰의 즉시 출고 값을 적용했다. 주문 예약과 입고 예정은 포함하지 않는다. 아래 웹 판매표는 판본과 쪽수가 없으며 조회 시점의 표시값이다.
- **한국몰 현장 조회** [마우저 4분기 T](https://www.mouser.kr/en/ProductDetail/Amphenol-LTW/H-555555-FFFFFM-S001?qs=Wmhir8UuqEkfZrfUYmeLmQ%3D%3D) 808개, [수형 종단](https://www.mouser.kr/en/ProductDetail/Amphenol-LTW/HMC-05BMMT-SL8001?qs=Wmhir8UuqEnw3Gkt0LR72Q%3D%3D) 225개, [암형 종단](https://www.mouser.kr/en/ProductDetail/Amphenol-LTW/HMC-05BFFT-SL8001?qs=Wmhir8UuqEkoknomuL3znQ%3D%3D) 367개. 디지키는 같은 순서로 84·20·0개였다. 마우저 퓨즈 내장 HPC-05CMMM-SL8A01/02 [1 m](https://www.mouser.kr/en/ProductDetail/Amphenol-LTW/HPC-05CMMM-SL8A01?qs=rrS6PyfT74d4%2FqHbVwbOYQ%3D%3D) 39개, [2 m](https://www.mouser.kr/en/ProductDetail/Amphenol-LTW/HPC-05CMMM-SL8A02?qs=rrS6PyfT74cciUbG9gAkZQ%3D%3D) 9개, 디지키는 10·0개였다.
- **선정안** 위 제조사 Rev.A 1쪽의 퓨즈 내장 전원선을 사용하면 자작 부품 3종은 제외한다. 2 m 수–암 장비 케이블 HMC 금속형의 양사 재고는 합계 4개여서 [HPC-000505-0MF-CSA02 플라스틱 체결형](https://www.mouser.kr/en/ProductDetail/Amphenol-LTW/HPC-000505-0MF-CSA02?qs=rrS6PyfT74dI8tRculwwaQ%3D%3D) 74개를 대안으로 표시했다. 장비선 길이와 수량은 미정이다. 기존 C42-NMEA2000-4way.html에 구매 링크와 수량을 정정했다. 발주와 회로 변경은 하지 않았다.

## 2026-12-20 · C42 · 검정 NMEA 2000 분배기 및 양단 종단 후보

- **제조사 원문** [S-555555-FFFFFM-S001 도면 Rev.F, 2020-11-23, 1쪽](https://www.mouser.kr/datasheet/3/59/4/S_555555_FFFFFM_S001.pdf)과 [제품 사양](https://amphenolltw.com/product-info/NMEA-2000-Connector-System/NMEA2000.Accessory/S-555555-FFFFFM-S001.html)에서 검정 커넥터, 금속 너트, 정격 4 A, 체결 시 IP68, 고정홀 중심 간격 76 ±0.5 mm, 5핀 직결을 확인했다. [수형 MC-05BMMT-SL8001 Rev.C](https://www.mouser.kr/datasheet/3/59/4/MC_05BMMT_SL8001.pdf) 및 [암형 MC-05BFFT-SL8001 Rev.B](https://www.mouser.kr/datasheet/3/59/5/MC_05BFFT_SL8001.pdf) 2014-12-09 도면 각 1쪽은 검정 외장과 4–5번 사이 120 Ω ±5%를 명시한다. [ALTW 20170622 13-12·13-14쪽](https://www.mouser.com/datasheet/2/18/1/13_ALTW_NMEA2000connectors-2324151.pdf#page=12)에서 MC는 미인증형이고 S형 제품 사양도 인증란 N/A다. 인증형은 별도 E 및 UMC 품번이다.
- **적용 사례 및 판단** 사용자 사진과 같은 형태의 독립망에서 장비 3대와 전원 1개를 아래로 연결하고 백본 양끝에 종단 한 개씩 적용한다. 사진 속 물품의 품번은 확정하지 않았다. S형을 파란색 H형과 구분한다.
- **한국몰 조회** [마우저 S형](https://www.mouser.kr/en/ProductDetail/Amphenol-LTW/S-555555-FFFFFM-S001?qs=IzEXb42eLufzmfJGL0OGWQ%3D%3D) 51개, [디지키 수형](https://www.digikey.kr/ko/products/detail/amphenol-ltw/MC-05BMMT-SL8001/7618952) 8개, [디지키 암형](https://www.digikey.kr/ko/products/detail/amphenol-ltw/MC-05BFFT-SL8001/7618943) 15개. 세 품목 약 92,882원이며 케이블·운송·세금 별도다. 마우저 암형의 입고 예정 20개는 가용 수량에서 제외했다.
- **사용자 결정** 검정 후보 조회 요청이다. 기존 연결도 내 구매 비교표에 선택지를 추가했다. 발주·품번 확정·회로·실장표 변경은 없다.

## 2026-12-20 · C42 · 디지키 Bocube 141306 동형 모델

- **원문** [BOPLA Bocube 88112502, 8쪽](https://www.bopla.de/fileadmin/user_upload/Bocube_GB_88112502.pdf#page=8)과 [현행 PC-V0-G 제조사 표](https://www.bopla.de/en/enclosure-technology/bocube/pc-ul-94-v0-crystal-clear-lid)에서 96023224와 96023225는 각각 흑연색 7024·연회색 7035이고 두 모델 모두 투명 덮개, 151 × 125 × 60 mm, 내부 높이 52 mm다. 96023234는 흑연색 151 × 125 × 90 mm, 내부 높이 82 mm다.
- **적용 및 공급** 디지키 한국 원화 상품 페이지 당일 조회. [96023224](https://www.digikey.kr/ko/products/detail/bopla-enclosures/96023224/4317081)는 비재고·제조사 표준 4주, [96023225](https://www.digikey.kr/ko/products/detail/bopla-enclosures/96023225/4318267)는 1개 재고, 두 품번 모두 1개 표시가 59,057원이다. [96023234](https://www.digikey.kr/ko/products/detail/bopla-enclosures/96023234/4317082)는 재고 6개, 1개 65,106원, 5개 278,309원이다. [내부판 96603200](https://www.digikey.kr/ko/products/detail/bopla-enclosures/96603200/4318286)은 세 모델과 호환되며 5장 재고, 1장 7,955원이다. 판매표는 판본·쪽수가 없으며 수량은 예약 전이다.
- **판단 및 사용자 결정** 원형과 같은 크기인 96023225는 시제품 1대 대안이다. 96023234 사용 시 깊이가 30 mm 늘어난다. 동형 제품 조회 요청이며 케이스 변경은 미확정이다.

## 2026-12-20 · C42 · 디지키 우선 구매안

- **사용자 결정** 가능한 한 디지키에서 조달한다. 색상이나 길이 변경을 확정하거나 주문하지 않았다. 기존 C42-coach-enclosure-buy.html과 C42-NMEA2000-4way.html에 대체안과 소계를 기록했다.
- **제조사 원문** Amphenol LTW [HMCP-05BMMT-SL8001](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/5849/HMCP-05BMMT-SL8001%28A%29.pdf) 및 [HMCP-05BFFT-SL8001](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/5849/HMCP-05BFFT-SL8001%28A%29.pdf) Rev.A, 2016-01-05 각 1쪽에서 수·암 양쪽 모두 4–5번 간 120 Ω ±5%, 1/4 W, 파랑 몰딩과 검정 PA66 너트를 확인했다. [수형](https://amphenolltw.com/product-info/NMEA-2000-Connector-System/NMEA2000.Accessory/HMCP-05BMMT-SL8001.html)과 [암형](https://amphenolltw.com/product-info/NMEA-2000-Connector-System/NMEA2000.Accessory/HMCP-05BFFT-SL8001.html) 제품표 모두 NMEA 2000 인증 표시. [HPC-000505-0MF-CSAXX Rev.C, 2018-12-12, 1쪽](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/5849/HPC-000505-0MF-CSAXX%28C%29.pdf)은 수–암 핀 1–5 직결, 01=1 m, 02=2 m다.
- **적용안 및 공급** 디지키 한국몰 실재고 [파랑 H 4분기](https://www.digikey.kr/ko/products/detail/amphenol-ltw/H-555555-FFFFFM-S001/7618412) 84개, [HMCP 수형](https://www.digikey.kr/ko/products/detail/amphenol-ltw/HMCP-05BMMT-SL8001/7618525) 24개, [HMCP 암형](https://www.digikey.kr/ko/products/detail/amphenol-ltw/HMCP-05BFFT-SL8001/7618524) 33개, [1 m 급전선](https://www.digikey.kr/ko/products/detail/amphenol-ltw/HPC-05CMMM-SL8A01/21300722) 10개. 독립망 1개당 100,104원이다. 장비선은 [1 m](https://www.digikey.kr/ko/products/detail/amphenol-ltw/HPC-000505-0MF-CSA01/7618534) 9개, [2 m](https://www.digikey.kr/ko/products/detail/amphenol-ltw/HPC-000505-0MF-CSA02/20371625) 10개이며 길이와 수량은 미정이다.
- **기구 조달** 96023225 1개, 96603200 5장, 96600010 27봉, 970080155 1,627개 재고로 시제품 1대에 1개·1장·1봉·4개 73,864원이다. 96502167과 96500167은 디지키 검색 결과가 없다. 50M025045N005는 나일론 가조립 대안이다. PCB 나사와 폴 부품·장비선은 기본 합계에서 제외했다. 판매 페이지는 판본·쪽수 미표시이며 재고 예약 및 회로 변경은 없다.

## 2026-12-20 · C42 · Bocube 한국 판매처 추가 비교

- **조회 근거** [element14 한국 Bocube 케이스](https://kr.element14.com/c/enclosures-racks-cabinets/enclosures-boxes-cases/plastic-enclosures?brand=bopla&product-range=bocube)는 28종 중 [재고 필터 4종](https://kr.element14.com/w/c/enclosures-racks-cabinets/enclosures-boxes-cases/plastic-enclosures?brand=bopla&product-range=bocube&range=inc-in-stock)이다. 151 × 125 × 60 mm는 네 품목에 없다. [96023225 · 2362369](https://kr.element14.com/bopla/b-141306-pc-v0-g-light-grey/enclosure-pc-light-grey-clear/dp/2362369)는 1개 55,965원, 5개부터 개당 50,469원, 제조사 표준 6주로 표시됐다. 96023224 검색이 연회색 96023225로 연결돼 동일 제품으로 집계하지 않았다.
- **적용 및 판단** [RS 한국 773-9575](https://kr.rs-online.com/web/p/general-purpose-enclosures/7739575) 흑연색 96023224는 개당 64,920원, [773-9578](https://kr.rs-online.com/web/p/general-purpose-enclosures/7739578) 연회색 96023225는 개당 64,480원이다. RS 수량별 배송일 조회에서 1개는 양 색상 2026-12-31, 연회색 5개도 2026-12-31로 표시됐다. 흑연색 5개는 최초 2027-01-15 2개와 2027-02-25 3개 분할로 나왔으나 재조회가 실패했다. 일정 확정 전이며 한국 내 보유 수량으로 간주하지 않는다. 96502167은 RS 한국과 element14 한국에서 정확한 품번 검색 결과가 없다. 웹 상품표는 판본·쪽수가 없고 가격은 배송비 및 세금 반영 전 참고값이다.
- **사용자 요청** 디지키 우선 원칙을 유지하며 다른 판매처만 비교했다. 구매나 설계 변경은 없다.

## 2026-12-20 · C42 · 코치보트 폴 브래킷 MH-2 167 조달

- **제조사 원문** [BOPLA MH-2 167](https://www.bopla.de/en/enclosure-technology/cable-glands-general-accessories/mast-mounting/mast-mounting-stainless-steel-v2a-uncoated-9/mh-2-167)은 96502167이다. [도면 3K 5200.210.02, 2025-06-13, 1쪽](https://www.bopla.de/fileadmin/product_data/Alle_Allg.-Zubehoer/96502167_MH-2-167.pdf) 및 앞서 확인한 Bocube 카탈로그 인쇄 15쪽을 적용한다. B 141306 가로 설치 시 상하 2개 한 세트, 5대에 총 5세트다. 구형 96500167은 별도 품번이다.
- **공급 확인** 디지키·마우저·RS·element14·TME 한국몰은 현행 정확한 품번의 재고 판매 페이지를 확인하지 못했다. [Soyter](https://soyter.pl/en/products/bopla-mh-167-96502167-stainless-steel-mast-mounting-5977.html)는 세전 21.56유로, 납기 확인 주문이며 [배송 안내](https://soyter.pl/en/delivery.html)에서 한국 배송 미확인이다. [LAPP 스웨덴 83657942](https://www.lapp.com/en/se/SEK/mast-mount/p/83657942)는 MH-2 167로 등록됐지만 한국몰에서 찾지 못했다. 웹 판매표는 판본·쪽수 미표시다.
- **사용자 요청 및 판단** 재고와 한국 직배송이 모두 확인되는 판매처를 요청했다. 두 조건을 충족하는 곳은 확인하지 못했다. [보플라 한국 판매 담당](https://www.bopla.de/en/contact/sales/international)인 [피닉스메카노 한국지사](https://phoenixmecano.com.sg/contact-us-2/) 051-517-6924, info@pmecano.co.kr은 국내 및 본사 가용 수량 문의처다. 재고와 납기는 미확인이다. 문의 발송·주문·대체품 결정은 하지 않았다.

## 2026-12-20 · C42 · 코치보트 3 m 마스트와 4분기 배치 제안

- **사용자 조건** 3 m 마스트 끝의 중량과 박스 크기를 제한하며 풍향풍속계·코치 모듈·트랜섬 속도계와 전원을 연결한다. 장착 위치와 트랜섬 센서 실물 모델은 미확정이다.
- **원문 및 적용 사례** [Calypso ULP NMEA2000 영문 매뉴얼 v1.0, 2023-10-20, 5·9쪽](https://www.calypsoinstruments.com/web/content/99276#page=5)은 마스트 끝 설치, 반경 2 m 안의 기류 방해물 회피, 선수 방향 North 표식과 6 m 초과 시 종단 변경을 안내한다. [Garmin 드롭 길이](https://support.garmin.com/en-HK/?faq=YAVjvOOkeh5TQIzXrUw0Y7)는 개별 드롭 6 m를 넘으면 백본 연장을 안내한다. [Actisense Rev.4, 2021, 9쪽](https://actisense.com/wp-content/uploads/2021/08/Complete-Guide-to-NMEA-2000_Revision_4_2021.pdf#page=9)은 백본 양끝 종단을 설명한다. [검정 ALTW S-555555-FFFFFM-S001](https://amphenolltw.com/product-info/NMEA-2000-Connector-System/NMEA2000.Accessory/S-555555-FFFFFM-S001.html)의 IP68은 체결 조건이다. 웹 제품표·Garmin 웹 문서는 고정 판본·쪽수가 없다.
- **설계 제안** 마스트 최상단은 CMI1035만 두고 박스와 안테나는 기류 방해를 줄이려고 마스트 하부 A프레임 쪽에 둔다. 4분기는 외부 하단 물보라가 적고 손이 닿는 위치에 고정한다. 각 드롭 6 m 이내인 독립망, 양단 120 Ω, C42 main-Coach_I2C.csv의 R62 미실장 유지, J8에는 전원과 데이터를 한 선로로 연결한다. 기존 specs/README.md의 [NASA EML-2 설명서 3쪽](https://www.nasamarine.com/wp-content/uploads/2018/12/EML-2-User-manual.pdf#page=3) 기준이면 별도 NMEA 0183→2000 변환이 필요하다. 직결형 속도계 사용 여부와 GNSS 시야·LoRa 통신거리는 현장 확인 대상이다. 배치 확정이나 CAD 변경은 없다.

## 2026-12-20 · C42 · 코치보트 LoRa 안테나 높이와 외장 동축 연장

- **사용자 우선순위 및 정정** 마스트는 LoRa 통신거리를 위한 것이므로 앞선 하단 박스 직결 그림으로 LoRa 위치까지 확정하지 않는다. specs/sailing-device-functional-spec-v2.md 75행의 기준은 수면에서 안테나까지 3 m다. 폴 자체의 길이와 구분한다. lora-range-test/firmware-idf/main/lora.cpp 176행은 시험 주파수 922.55 MHz다. C42 메인 회로도 및 main-Coach_I2C.csv에서 J10 U.FL, R69 0 Ω 경로를 확인했다.
- **원문** Times Microwave Systems 표준 50 Ω [LMR-240](https://timesmicrowave.com/wp-content/uploads/2022/06/lmr-240-datasheet.pdf) 및 [LMR-400](https://timesmicrowave.com/wp-content/uploads/2022/06/lmr-400-datasheet.pdf), 제조사 2022-06 경로 각 PDF 1쪽 기계 사양과 2쪽 전형 감쇠식. f 단위 MHz, dB/100 ft 기준으로 각각 0.242080√f + 0.000330f, 0.122290√f + 0.000260f다. 25°C 및 정합 조건이다. [Radiall N-Type 2018 D1C165CE, PDF 5쪽](https://www.radiall.com/media/document_library/N-Type_2018_D1C165CE_Section4.pdf#page=5)에서 N 직선형 손실 사양 예시를 확인했다. 실제 연장선에 대한 보증치는 아니다.
- **계산 및 적용안** 922.55 MHz에서 3 m 표준 LMR-240은 0.754 dB, 6.10 mm, 약 150 g이며 LMR-400은 0.389 dB, 10.29 mm, 약 300 g이다. 중량과 감쇠는 커넥터 제외. 기존 N 암 패널과 N 수 안테나를 쓴다면 박스 쪽 [N 수](https://timesmicrowave.com/connectors/ez-240-nmh-x-coax-connectors/)와 상부 지지대의 [N 암 벌크헤드](https://timesmicrowave.com/connectors/ez-240-nf-bh-x-coax-connectors/)를 단 LMR-240 연장선을 우선 검토한다. 두 단부 및 조립 오차에 0.2 dB를 가정한 3 m 연장분 예산은 약 0.95 dB다. 기존 내부 피그테일은 별도다. Calypso 반경 2 m 기류 조건, 카본 폴 영향, 상부 방수와 실제 수신율은 미검증이며 길이·부품·장착 위치 확정 및 CAD 변경은 없다.

## 2026-12-20 · C42 · 코치보트 박스 상부 설치와 단일 마스트

- **사용자 결정** LoRa 수신 높이를 위해 박스를 3 m로 올리고 외부 동축 연장선을 사용하지 않는다. A프레임은 비용상 제외한다. 직전 박스 하단 배치도와 LMR-240 연장 제안은 현행 설치안에서 제외한다. 칼립소는 위 또는 옆으로 분리하는 방향으로 검토한다.
- **기준과 해석** specs/sailing-device-functional-spec-v2.md 75행의 수면 기준을 사용해 이번 도면은 수면에서 박스 중심까지 약 3 m로 해석했다. 실제 LoRa 안테나는 그보다 높다. 폴 절단 길이나 센서 높이는 미확정이다.
- **제조사 근거 및 사례** [Calypso ULP NMEA2000 영어판 v1.0, 2023-10-20, 5·9쪽](https://www.calypsoinstruments.com/web/content/99276#page=5)은 반경 2 m 안에서 기류를 방해하는 물체를 피하도록 한다. [Scanstrut SC100 Pole Mount](https://www.scanstrut.com/marine/mount/radar/pole)는 트랜섬·갑판용 베이스와 전후·좌우 지지 부속을 쓴다. 웹 원문 판본·쪽수 미표시. 이 사례로 Ø50 카본 폴·고정구 강도나 선체 무타공 가능 여부를 확정하지 않는다.
- **배치 제안** 기존 박스 상단 LoRa와 Wi-Fi/BLE 직결 유지. 안테나 끝보다 높은 조절식 연장봉을 우선하고 측면 방식을 비교한다. 안테나와 박스에 의한 풍향별 오차 및 RF 수신, 카본 폴 흔들림과 하중, 선외기 최대 조향·틸트 간섭은 검증 전이다. 4분기는 선미 안쪽, 박스와 풍향계는 각각 별도 NMEA 2000 드롭 한 개를 쓴다. 도면은 작업 폴더 output/coach-enclosure/FETM-C42-single-pole.svg 및 PNG, output/pdf/FETM-C42-single-pole.pdf다. CAD·BOM·발주 변경은 없다.

## 2026-12-20 · C42 · 해외 이동용 코치보트 계측 키트

- **사용자 요청** 보트를 바꿔도 파이프, 분기 커넥터, 코치 모듈, 풍향풍속계가 일체로 이동하고 트랜섬 속도계는 별도로 탈착한다. 파이프를 보트에 고정하는 방식은 사용자 담당이다. 앞선 선미 고정형 분기 T 구상을 폴 부착형으로 변경한다.
- **제안** 폴 하단에 외부 4분기 T와 양단 120 Ω 두 개를 부착하고 A 코치 모듈과 D 풍향계의 케이블 및 C 급전선을 연결한 채 운반한다. B 속도계만 T에서 뽑고 C는 보트 전원 출력 쪽에서 분리한다. 도면의 A~D는 식별용이다. 보트별 전원 단자가 달라질 경우 퓨즈 등 보호를 포함한 보트 측 12 V 전원 어댑터를 맞춘다. 보트의 기존 NMEA 2000 망과 별개의 독립망 전제다. 현장에서는 폴의 선수 기준 표시로 회전 방향을 맞춘다. B가 NMEA 0183 전용이면 속도계 쪽 변환기와 전원이 필요하다. 해외 보트 단자·속도계 모델과 실제 운송 규격은 미확정이다.
- **원문과 대조** [Actisense A2K-SCREWCAPS](https://actisense.com/products/a2k-screwcap/)는 T의 미사용 분기구와 케이블 끝용 보호 마개 적용 예다. [Garmin NMEA 2000 전원 연결](https://www8.garmin.com/manuals/webhelp/GUID-1415AAD0-FE63-42A6-8F8D-DB713D616122/EN-US/GUID-816FDA8B-B36A-4003-BDB6-D161F9020E15.html)은 전용 케이블, 12 V, 스위치를 명시한다. 웹판은 쪽수 미표시다. 2026-12-20 독립망 항목의 종단·급전선 자료, specs/README.md 키 연동 전원 박스, C42 main-Coach_I2C.csv의 R62 미실장 조건을 재사용한다. 작업 폴더 output/coach-enclosure/FETM-C42-portable-mast.svg 및 PNG, output/pdf/FETM-C42-portable-mast.pdf에 반영했다. 구매·회로·PCB 변경 없음.

## 2026-12-20 · C42 · Ø50 카본 폴 1 m 3단과 상단 장비 배치 검토

- **사용자 조건과 선호** 1 m 봉 세 개로 3 m를 구성한다. 장비를 상단 한 봉에 모으고 4분기 T의 돌출과 노출 배선을 줄이는 방향을 검토한다. 하부 고정은 사용자 담당이다. 이전 도면의 하단 T 위치는 비교안으로 남긴다.
- **원문 재확인** Amphenol LTW [S-555555-FFFFFM-S001 Rev.F, 2020-11-23, 1쪽](https://www.mouser.kr/datasheet/3/59/4/S_555555_FFFFFM_S001.pdf) 길이 138 mm 참조, 분기 방향 47.3 ±0.5 mm, 지지부 포함 두께 28.5 mm, 고정홀 Ø5.0 mm 2개 중심 76 ±0.5 mm, 분기 피치 25.4 mm. [HPC-000505-0MF-CSAXX Rev.C, 2018-12-12, 1쪽](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/5849/HPC-000505-0MF-CSAXX%28C%29.pdf) 수 커넥터 46.0 mm, 암 커넥터 42.5 mm, 케이블 Ø6.7 mm. 플러그 자체 길이가 체결 후 돌출 길이는 아니다. 실물 품번과 최소 굽힘 반경은 미확인이다.
- **적용 제안** 폴 앞쪽 BOPLA 141306 반대편에 두 개의 넓은 분할 클램프와 완충 패드로 후면판을 잡는다. 카본 관을 직접 뚫지 않는다. T는 후면판 한쪽에 세로로 체결해 플러그가 후면판을 따라 향하도록 한다. 양단 120 Ω, 분기 D 풍향계와 A 모듈은 상단에 유지하고 C 전용 급전선과 B 속도계 연장선만 내린다. 하단에서 탈착한다. 후면 덮개 폭 151 mm 이내는 설계 목표이며 조립 치수 확정이 아니다. 기존 박스 브래킷과의 간섭, 상부 추가 하중, 클램프 허용 조임 및 풍향 오차 검증 전이다. 내부 통선에는 중공 조인트 유효 내경과 별도 측면 인입 경로가 필요하다. 대안은 후면 탈착식 배선 덮개다.
- **제약 및 사례** [Calypso 영문 v1.0, 5·9쪽](https://www.calypsoinstruments.com/web/content/99276#page=5) 기류 방해물 반경 2 m와 [Garmin 기술 참조 웹판 용어집](https://www8.garmin.com/manuals/webhelp/GUID-1415AAD0-FE63-42A6-8F8D-DB713D616122/EN-US/GUID-9C47C97C-88A2-4EC6-9846-9B6937C3ACA7.html) 장비별 드롭 최대 6 m를 적용한다. 상단 T에서 속도계까지 연장선과 센서 기본선을 합산한다. [Scanstrut SPR-1i-RM](https://www.scanstrut.com/marine/mount/mfd/scanpod/rail/spr-1i-rm)은 클램프를 통해 레일 내부로 통선하는 상용 사례다. 두 웹 자료는 판본·쪽수 미표시. 현재 카본 폴 조인트의 통과 가능성은 별도 확인한다.
- **산출물** 작업 폴더 output/coach-enclosure/FETM-C42-mast-head.svg 및 PNG, output/pdf/FETM-C42-mast-head.pdf. 검토용이며 회로·PCB·구매 내역 변경 없음.

## 2026-12-20 · C42 · 상단 외부 4분기 없이 백본 한 가닥을 쓰는 대안

- **사용자 요청** 상단 1 m 봉의 4분기 T와 후면 덮개를 단순화할 방법 검토. 변경 확정 전이다.
- **제조사 근거** [Garmin Technical Reference for Garmin NMEA 2000 Products, 영문판 Network Termination 그림 2, PDF 11쪽](https://www8.garmin.com/manuals/webhelp/GUID-1415AAD0-FE63-42A6-8F8D-DB713D616122/EN-US/Technical_Reference_for_Garmin_NMEA_2000_Products_EN-US.pdf#page=11) 및 [해당 웹 절](https://www8.garmin.com/manuals/webhelp/GUID-1415AAD0-FE63-42A6-8F8D-DB713D616122/EN-US/GUID-FABDEBBC-4930-4460-BC64-232E160406E3.html)에서 마스트 풍향계를 인라인 종단으로 연결하는 사례를 확인했다. [부품표](https://www8.garmin.com/manuals/webhelp/GUID-1415AAD0-FE63-42A6-8F8D-DB713D616122/EN-US/GUID-615828B1-7687-41A8-B079-1A949B333E37.html)의 010-11096-00은 백본 쪽 수, 장비 쪽 암으로 연결하고 반대쪽 끝은 암형 종단 1개를 쓴다. 웹 자료는 고정 쪽수 미표시. Calypso ULP NMEA2000 v1.0 설치 안내와 대조했다.
- **상용 사례** [Furuno FI-5002 배선 보충 설명서 PDF 2쪽](https://www.furunousa.com/-/media/sites/furuno/document_library/documents/manuals/public_manuals/fi5002_supplemental_instructions.pdf#page=2)에는 하우징 안에서 백본과 드롭을 단자대로 연결한 사례가 있다. [Ancor 2024 카탈로그 19쪽](https://docs.navico.com/view/362211770/19/)은 2분기 270103을 기재한다. Furuno 제품 채택이나 자작 배선의 인증을 의미하지 않는다.
- **제안** 상단은 Calypso 쪽 인라인 종단, 케이블 글랜드, BOPLA 내부의 별도 5심 병렬 분기 하네스, J8로의 짧은 드롭, 하부 M12 한 개로 구성한다. J8에 복수 전선을 물리지 않는다. 기존 C42 main_can 및 main-Coach_I2C.csv의 R62 미실장 유지. 마스트에는 백본 한 가닥만 내려서 탈착식 하부 2분기 T에 전용 퓨즈 급전선과 NMEA 2000 트랜섬 센서를 연결한다. 하부에 암형 종단 유지. 센서 드롭은 하단 T부터 6 m 이내다. 기존 전원 1개인 독립망 전제다. 패널 M12 암수, 내부 배선 공간, 인입구 방수, 케이블 장력과 굽힘, 조인트 실통과 여부 및 전압강하 미검증. 작업 폴더 output/coach-enclosure/FETM-C42-single-trunk.svg 및 PNG, output/pdf/FETM-C42-single-trunk.pdf. CAD·실장표·구매 변경 없음.

## 2026-12-20 · C42 · 코치 박스 내부에 백본과 종단 두 개를 넣는 대안

- **사용자 질문** BOPLA 박스 하나에 분기와 120 Ω 종단을 함께 넣을지 검토. 4분기 T·하단 분기안과의 비교이며 제작 확정 지시는 아니다.
- **원문 및 사례** [Furuno NAVpilot-1000 설치 설명서 IME72890D, PDF 46쪽 §2.3.2](https://www.furunousa.com/-/media/sites/furuno/document_library/documents/manuals/public_manuals/navpilot1000_installation_manual.pdf#page=46)에서 FI-5002 외부 백본 0/1/2개에 따라 내장 종단 2/1/0개를 활성화한다. [Actisense A2K-SBN-1 v2.0, 1쪽](https://actisense.com/wp-content/uploads/2020/01/A2K-SBN-1-Datasheet-v2.0.pdf#page=1)은 4분기, 121 Ω 250 mW 2개 및 급전선 일체형이다. [Furuno CAN bus Network Design Guide §1.2, PDF 2쪽](https://www.furunousa.com/-/media/sites/furuno/document_library/technical_info/interfacing_and_installation/interfacing_and_installation/furuno_can_bus_network_design.pdf#page=2)은 백본 양끝에 120 Ω 1/4 W, 각 드롭 길이 최대 6 m를 명시한다.
- **현행 대조** C42 main_can, PCB, main-Coach_I2C.csv에서 J8.1–5는 SHIELD, NET-S, N2K_GND, CANH, CANL 순서다. R62는 CANH와 CANL 사이의 미실장 선택 종단이며 [ERJ-3EKF1200V](https://www.digikey.com/en/products/detail/panasonic-industry/ERJ-3EKF1200V/1746726)는 120 Ω 1% 0.1 W다. 웹 제품 사양은 판본과 쪽수가 없다.
- **제안과 차이** 독립망으로 작은 수동 분기 기판 안에 백본을 두고 양끝에 120 Ω 1% 0.25 W를 하나씩 H와 L 사이에 넣는다. R62는 열어 두고 외부 종단을 더하지 않는다. J8, 칼립소, 트랜섬 NMEA 2000 장비는 각자 드롭이다. 전원은 별도 퓨즈를 거친 한 곳에서 공급한다. 상단 이후로는 속도계선과 급전선 두 개가 내려가며 속도계 전체 드롭은 상단 기판부터 6 m 이하여야 한다. 기존 한 가닥 백본 대안과 종단 위치를 혼용하지 않는다. B M 1413 기존 배치 하단 투영 여유는 116−18−78 = 20 mm다. 실제 공간과 케이블 굽힘, 전압강하, 속도계 모델 및 길이 확인 전. 작업 폴더 output/coach-enclosure/FETM-C42-integrated-bus.svg 및 PNG, output/pdf/FETM-C42-integrated-bus.pdf에 개념도만 작성했다. CAD·실장표·구매 변경 없음.

## 2026-12-20 · C42 · 코치보트용 BOPLA 96023224와 Hammond 1555F 조립 검토

- **사용자 요청** 기존 메인보드와 소형 NMEA 2000 분기판을 한 외함에 넣는다. 아래 중앙은 트랜섬 센서용 STA 5핀 A코드 M12, 양옆은 풍향계와 12 V 글랜드다. M12는 실측 전이라 넉넉히 잡고 기판 높이 차이를 허용했다. 상부는 안테나 80 mm 간격을 유지하고 필요하면 외부 동축선으로 연장한다. 제품 변경, 분기판 제작, 타공과 구매는 아직 결정하지 않았다.
- **공식 자료** [B 141306 PC-V0-G 7024 외형도 1K 5390.035.03, 2014-09-08, 1쪽](https://www.bopla.de/fileadmin/product_data/Alle_Bocube/96023224_B-141306-PC-V0-G-7024.pdf), [96023224 제조사 3D 모델, 판본·쪽수 없음](https://www.bopla.de/fileadmin/product_data/00_glb/96023224-glb_B-141306-PC-V0-G-7024.glb), [B M 1413 96603200 도면 3K 5390.064.01, 2012-07-13, 1쪽](https://www.bopla.de/fileadmin/product_data/Alle_Bocube/96603200_B-M-1413.pdf)을 사용했다. 고정판 110.5 × 116 × 2, 본체 40, 전체 151 × 125 × 60 mm다. [LAPP DB53017010EN v09, 2026-06-09, 2쪽](https://imager.lapp.com/e/lapp/5g92zdNtODrg0yJgJypzQA~~/DB53017010EN.pdf#page=2) 53017210 M16 × 1.5, 나사 길이 12, 케이블 외경 3.5~8, 본체 Ø21.1, [DB53119000DE 2019-02-19, 2쪽](https://imager.lapp.com/e/lapp/1lXTTkjoAWrz_pWvQ4Z_0g~~/DB53119000DE.pdf#page=2) 53119110 너트 SW22 외경 24.2 높이 5를 두 곳에 적용한 가정이다.
- **현행 대조와 계산** C42 sailing_device_main.kicad_pcb 및 support/docs/C42/3d/models.csv의 Coach_I2C 실장 191개와 기판 외곽을 대조했다. PCB 좌상단 기준 H1~H4 (4,26), (96,26), (17,74), (96,74). 고정판 좌상단 기준 메인 (5.25,14) 100 × 78, 8 mm 지지대, 아래 분기판 (25.25,94) 60 × 15 × 1.6, 32 mm 지지대. 분기판 아래 납 돌출 ≤1.5, 윗면 부품과 선 높이 ≤5, 뒷면은 나사 머리 돌출 없이 고정한다. 본체 좌우 중심에서 X = -35 / 0 / +35, 발 제외 후면에서 Z = 24. M12 안쪽 Ø26 × 20 원통 가정 시 고정판 간격 1, 분기판 납 간격 3.5, 메인보드 끝까지 5.2, 덮개와 분기판 상부 6.4 mm. 같은 높이에 두면 M12와 겹친다. 상단 안테나 단자는 X = ±40, Z = 24에서 왼쪽 Ø24 × 12, 오른쪽 Ø16 × 10 안쪽 공간을 가정했다. 왼쪽 위 고정판 나사 머리 Ø7.4 높이 3일 때 단자까지 보수적 간격 0.68 mm라 높이 2 이하 권장. 고정판을 먼저 설치하고 저상 공구로 너트를 잡는다.
- **비교 사례 및 판단** [Hammond 1555F 제품군](https://www.hammfg.com/electronics/small-case/plastic/1555f), [1555FF42](https://www.hammfg.com/files/parts/pdf/1555F2F42GY.pdf?v=1697661938)와 [1555NF42](https://www.hammfg.com/files/parts/pdf/1555N2F42GY.pdf?v=1697661938) Rev 01.11.2019 각 1쪽, [1555QF42 Rev 23.08.2022, 1쪽](https://www.hammfg.com/files/parts/pdf/1555Q2F42GY.pdf?v=1697661938) 대조. F형 내부판 세로 76, N형 중앙 배치 하단 18.44로 M12가 빠듯하다. 1555Q2F42GY 날개 포함 180 × 141.05 × 62.2. 표준 1554QPL 철판 외곽에 맞춘 2 mm 비금속판 가정, 깊은 몸체 내측 바닥에서 단자 축 25, 내벽까지 65로 잡았다. 판 기준 메인 (18.5,20.75), 분기판 (1,33.75) 세로 방향, 각각 8 mm 지지대. M12와 판 4, 기판 끝 10, 기판 사이 2.5 mm. 2D 치수와 부품 경계 비교다. 후면 나사 접근과 표시등 시인성은 보플라가 유리하다.
- **남은 검증** STA 실제 너트 대각·뒤 몰딩 돌출·고정 구멍 규격, 케이블 외경과 선단 통과, 굽힘, 너트 공구 접근성, 안테나 피그테일과 볼트 머리, 조립 공차 및 수밀은 실물 확인 대상이다. 타공용 지름으로 해석하지 않는다. 작업 폴더 output/pdf/FETM-C42-enclosure-comparison.pdf 및 FETM-C42-BOPLA-A4.pdf, output/coach-enclosure/FETM-C42-enclosure-pair.png 참조. 회로·PCB·실장표·구매목록은 변경하지 않았다.

## 2026-12-20 · C42 · 상단 N형과 RP-SMA, 하단 센서 M12 두 개와 전원 글랜드 한 개

- **사용자 정정** 풍향계도 M12다. 코치보트의 칼립소 풍향·풍속계와 트랜섬 속도계는 각각 M12로 분리하고 전원만 글랜드로 인입한다. 좌우 폭을 좁히고 세로 길이를 늘릴 수 있다. 이전의 하단 글랜드 두 개와 M12 한 개 도면은 비교 이력이다. 외함·글랜드·타공은 아직 구매 또는 제작 확정 전이다.
- **외함 원문** [Hammond 1555HF42, 도면 1쪽, 판본 미표기](https://www.hammfg.com/files/parts/pdf/1555H2F42GY.pdf?v=1697661938#page=1)의 PC 제품 1555H2F42GY를 세로로 돌렸다. 몸체 119.97 × 179.97, 날개 포함 120.79 × 220.79 × 62.34, 깊은 몸체 안쪽 42.50 mm. [1555RF42 Rev 01.11.2019, 1쪽](https://www.hammfg.com/files/parts/pdf/1555R2F42GY.pdf?v=1697661938#page=1) 폭 160.19는 단자 여유가 더 크다. [1555UF Rev 16.01.2025, 1쪽](https://www.hammfg.com/files/parts/pdf/1555U2F42GY.pdf?v=1697661938#page=1)은 세로 240으로 더 길어져도 끝면 모서리 사이 폭은 75다.
- **배선 부품 원문** [LAPP SKINTOP ST-M 53111200 표 2쪽](https://dam-media.lapp.com/9/917/91782/32f1ce4e45eb4b69b2dd28b70730b82a.pdf#page=2) M12 × 1.5, SW15, Ø16.6, 나사 8, 전원선 외경 3.5~7. [SKINDICHT SM-M 52103000](https://www.lapp.com/en_US/us/skindicht-sm-m/p/52103000)과 [LAPP 22260999 v00 2023-05-11, 3쪽 치수표](https://imager.lapp.com/e/lapp/uwa2gKaW8myR0CBNJP7miQ~~/DB22260999EN.pdf#page=3) SW15, Ø16.5, 두께 3. [Calypso 케이블 사례](https://www.calypsoinstruments.com/blog/blog-1/what-cable-length-should-i-use-for-my-wind-meter-209)는 NMEA 2000 나사식 케이블을 안내한다. 실제 사용자 케이블의 성별과 STA 몰딩 크기는 미확인이다.
- **안테나 원문과 실장** 사용자 2026-12-17T065351.csv의 [Nearson SG1019NM-915 제조사 사양](https://www.nearson.com/antennas/sg1019nm-915-base-station-antenna-902-928-mhz-5-dbi-gain) N 수, 528 × Ø20, 128 g이며 [Taoglas GW.22.5151 SPE-19-8-001 D02, 11쪽](https://www.taoglas.com/datasheets/GW.22.5151.pdf#page=11)은 RP-SMA 수, 약 235.5 × Ø13. [GradConn CABLE 138 RF-0100-A-2 Rev 2.0 2021-11-05, 1쪽](https://media.ic-find.com/datasheets/6c2906ec90f78967f88d7ad97e475b01.pdf) 전체 100 ±5, 나사부 11.4. CABLE 329 RF-100-A N 잭의 상세 치수 미확보. 현 C42/main-Coach_I2C.csv는 J10·J15와 R69·R70 실장, R93 미실장이다. 외장 Wi-Fi/BLE 경로는 R70을 비우고 R93에 0 Ω 하나를 넣는다. LoRa R69 유지, J16 선 안테나는 동시에 달지 않는다. GNSS 내장 AE1을 가정했다.
- **검토안** 1555HFPL 외곽을 따른 106.68 × 167.13 × 2 비금속 고정판 좌상단이 기준이다. 메인 100 × 78 좌상단 (3.34,29.57), 하단 60 × 15 납땜형 분기판 (23.34,123.57), 지지대 각각 8. C42 Coach_I2C 실장 191개 모델 및 PCB 경계로 간섭을 계산했다. 상단 중심축 X는 -21.5 및 +24.5로 간격 46이며 Z는 깊은 몸체 안쪽 바닥에서 25. N 안쪽 Ø28 × 20, RP-SMA Ø16 × 10을 가정했다. 내벽부터 J10, J15 중심까지의 동축선 예시 경로 각각 79.4 및 77.7, 굽힘 반경은 3차원 경로 계산상 약 12 및 10이다. 제품 굽힘 한계나 길이 보증치는 아니다. 긴 LoRa 안테나 하중은 별도 지지하고 필요시 외부에서 연장한다.
- **여유와 미확인** 하단은 정면에서 왼쪽 풍향계, 중앙 전원, 오른쪽 트랜섬. X = -22.5, 0, +22.5 및 Z = 23.5, 31.5, 23.5. 모서리 사이 보수적 74, STA 두 곳 모두 안쪽 Ø26 × 20, 바깥쪽 Ø26 가정. 전원과 각 센서 간 내부 2.63, 외부 2.58, 모서리 1.5, M12와 고정판 2.5, 분기판 끝 11.5 mm. 공차 전의 명목 간격이다. 공구 공간, 나사 유효길이, 몰딩·너트 실물, 케이블 휨, 마스트 브래킷, 수밀과 RF 성능을 확인해야 한다. 작업 폴더 output/pdf/FETM-C42-RF-fit.pdf 및 FETM-C42-RF-front.pdf 참조. 회로·보드·실장표·구매목록은 변경하지 않았다.

## 2026-12-20 · C42 · 외장 LoRa와 Wi-Fi/BLE 중심 간격 46 mm의 영향

- **검토 요청** 상단 두 안테나를 가깝게 세우면 생기는 문제를 검토했다. 46 mm는 1555H2F42GY 기구 배치안이고 안테나 제조사가 지정한 최소 이격이 아니다.
- **근거** [TE·Rohde & Schwarz IoT Design Guide §3.2, 10쪽](https://www.te.com/content/dam/te-com/documents/consumer-devices/global/iot-design-guide-eguide-en.pdf#page=10) 근접 도체와 안테나 상호결합이 방사 패턴과 정합에 미치는 영향. [Taoglas APN-11-8-001/C §10, 8쪽](https://www.taoglas.com/assets/application-notes/APN-11-8-001.C.pdf#page=8) 격리도 S21 측정. [Analog Devices AN-1354, 13쪽](https://www.analog.com/media/en/technical-documentation/application-notes/an-1354.pdf#page=13) 대역 밖 강한 신호와 감도 저하 원리. CDMA·LTE 예시 수치는 이 조합의 통과 기준으로 쓰지 않는다.
- **사례 및 제안** [RAK3112 제품 설명](https://docs.rakwireless.com/product-categories/wisduo/rak3112-module/)의 ESP32-S3와 SX1262 조합 및 [Milesight UG65](https://www.milesight.com/iot/product/lorawan-gateway/ug65)의 Wi-Fi와 LoRa 동거 사례는 웹판으로 쪽수 미표기다. C42 실장표 기본값은 Wi-Fi 내장 R70이다. J15로 전환한 조건에서 46 mm는 시험기 922.55 MHz 약 0.142 파장, 2.4 GHz 약 0.368 파장이다. 장치·카본 폴 방향을 바꾸며 약한 LoRa 신호의 패킷 손실률을 Wi-Fi 정지, BLE 통신, Wi-Fi 연속 업로드 조건에서 비교한다. Wi-Fi 안테나를 임시 이격한 상태로도 같은 시험을 한다. 실측 전 손실량·최소 이격·거리 보증은 없다. 사용자의 설계 변경 결정은 없다.

## 2026-12-21 · C42 · 카본 마스트 상단의 풍향계와 무선 안테나

- **사용자 조건** Ø50 카본 1 m 세 구간을 분리 운반하고 상단 구간에 외함과 센서, 안테나를 모은다. LoRa 높이와 설치 폭, 계측 오차를 함께 검토했다. 외함과 연장봉, 아래 치수는 확정 전이다.
- **풍향계 원문** specs/README.md의 Calypso CMI1035 기준. [ULP NMEA2000 영문 v1.0, 2023-10-20, 5~9쪽](https://www.calypsoinstruments.com/web/content/99276#page=5)은 마스트 최상단에 설치하고 N 표시를 선수에 맞추며 반경 2 m 안에 기류를 방해할 물체를 피하도록 안내한다. 안테나와의 수직 간격을 2 m로 지정하지는 않는다. [Gill WindSonic 1405-PS-0019 §5, 29쪽](https://gillinstruments.com/wp-content/uploads/2025/01/1405-PS-0019-WindSonic-Manual.pdf#page=29)의 세로봉 설치 사례도 참고했다.
- **통신 사례와 근거** [Garmin MARQ Carbon, 2023-10-12 웹판](https://www.garmin.com/en-CA/blog/outdoor/the-making-of-marq-carbon/)의 카본 구조물에 의한 무선 방향별 영향과 [Amphenol Procom SMC 500/1000, 2023-07-06, 1쪽](https://amphenolprocom.com/media/pdfdocs/smc-500-smc-1000.en-GB.pdf#page=1)의 무지향 안테나 측면 장착 시 패턴과 정재파비 변화를 참고했다. 이 Ø50 폴의 실측 감쇠나 보장 간격 자료는 아니다. C42 Coach_I2C에서 J15 외장 Wi-Fi/BLE를 사용하려면 R70을 비우고 R93에 0 Ω을 옮긴다. J10 LoRa는 R69 유지, J16 선 안테나 동시 사용 금지. GNSS는 AE1 내장 가정이다.
- **조립 검토안** 카본 상단에서 두 안테나 급전점을 수면 위 3 m로 가정한다. 선수에서 봐서 LoRa는 왼쪽 140, Wi-Fi/BLE는 오른쪽 100, 둘 다 선수 쪽 110 mm. 축 간격 240, 중심의 풍향계 전선 축에서 각각 약 178, 149 mm. LoRa는 짧은 N형 동축선과 비금속 지지대로 옮겨 외함 폭을 유지한다. 카본 위로 분리식 유리섬유 봉을 올리고 급전점보다 1 m 높은 곳에 측정면을 둔다. 528 mm 안테나 끝과의 높이 차이는 약 472 mm다. 수직으로 2 m까지 비운다고 가정하면 약 5.53 m라 별도 강도 검토가 필요하다. 실제 높이는 수면과 마스트 밑단 차이에 따라 달라진다.
- **시험과 한계** 상단 모듈을 45°씩 돌리며 같은 높이의 기준계와 풍속·풍향을 비교한다. 센서의 수평과 세 구간의 회전 고정을 확인한다. 같은 상대 방향에서 Wi-Fi 송신과 BLE 사용 유무에 따라 LoRa 손실률과 GNSS C/N0, 2.4 GHz 연결을 확인한다. [FSU COAPS 선박 진풍 산출 사례, 웹판](https://www.coaps.fsu.edu/woce/truewind/paper/)를 참고해 이동 중에는 PGN 130306의 바람 기준, 진북 기준 선수 방위와 GNSS 속도 벡터를 구별한다. 방향별 편차, 선회와 롤, 접속부 강성 및 수밀은 시험 전이다. output/coach-enclosure/FETM-C42-wind-radio.png 및 output/pdf/FETM-C42-wind-radio.pdf 검토도만 작성했으며 회로·PCB·실장표·주문은 변경하지 않았다.

## 2026-12-21 · C42 · 마스트 상단 LoRa 안테나 단거리 연장 검토

- **사용자 요청과 전제** 이전 상단 모듈 검토도에서 LoRa만 비금속 브래킷으로 옮기는 데 필요한 연장선 제안이다. C42 J10 및 기존 [GCT CABLE 329 RF-100-A 패널 N 암](https://gct.co/connector/n-sp-rm-s-j-o-wp), [Nearson SG1019NM-915 N 수](https://www.nearson.com/antennas/sg1019nm-915-base-station-antenna-902-928-mhz-5-dbi-gain)를 유지한다. 두 제조사 웹판의 판본과 쪽수는 미표시다.
- **시제품 제안** 패널 N 암 → 직각 N 수 → 50 Ω RG-142 → 직선 N 수 → 브래킷에 고정한 N 암–암 벌크헤드 → 안테나 N 수. 이전 도면 기준 급전 단자 사이 수평 거리는 194 mm다. 굽힘과 물방울이 아래로 떨어지는 여유를 포함해 50 cm로 제안했다. 조립 전 실물 확인이 필요하다. [알에프마트 케이블](https://www.rfmart.co.kr/goods/rg-142-test-cable-reel/np-npra-rg-142) 23,000원에서 50 cm 옵션 1,000원 차감, [CM-10074](https://www.rfmart.co.kr/goods/n-adaptor/nf-nf-bulk-head-adaptor) 1개 9,000원, 2~12개 구간 각 8,700원. 2026-12-21 판매 페이지 선택지 기준이며 주문 제작 케이블로 완제품 즉시 출고 수량은 공개되지 않았다.
- **비교와 한계** [Pasternack RG142B/U Rev 1.3, 1쪽](https://www.pasternack.com/images/ProductPDF/RG142B-U.pdf#page=1)의 1 GHz 전형 감쇠 42.32 dB/100 m에서 0.5 m는 0.212 dB다. 국내 케이블의 보증치가 아니며 커넥터 및 어댑터 손실을 제외한 비교다. [Cisco Aironet AIR-ANT5117S 옥외 설치 사례, PDF 11쪽](https://www.cisco.com/c/en/us/td/docs/wireless/antenna/installation/guide/ant5117S.pdf#page=11)의 동축 접속부 밀봉을 참고한다. 실외 체결부 세 곳을 별도 밀봉해도 조립체 IP67과 내염수 성능은 미검증이다. 사용자 채택 전으로 CAD·주문표 변경 없음.

## 2026-12-21 · C42 · 직선형 LoRa 외부 연장선과 체결부 방수

- **사용자 의견** 직각 커넥터는 필요하지 않을 것으로 본다. 직전 제안은 RG-142였다. 특정 케이블 종류와 구매는 미확정이다.
- **원문** [Phoenix Contact 1340122, 제품 사양 및 데이터시트 2~3쪽](https://www.phoenixcontact.com/en-us/products/coaxial-cable-nbc-cox-cnm-05-m-cox-cnm-1340122)은 양끝 N 수 직선, 각각 실리콘 O링과 정상 결합 시 IP67, 50 Ω 0.5 m 외경 4.9 mm, 최소 굽힘 반경 4배, 800 MHz 전형 감쇠 0.2 dB를 명시한다. RG-143이라는 사양은 없다. [Amphenol RF 082-66 제조사 표](https://www.amphenolrf.com/en-us/part/082-66/7266/)는 N 암–암 패널형 50 Ω IP67. 웹판의 별도 판본 및 쪽수는 없다. RFX 접미 제품은 이번 검토에 포함하지 않았다.
- **디지키 한국 조회** 한국 판매 페이지의 USD 단가와 추가 입고 수량을 확인했다. [277-1340122-ND](https://www.digikey.kr/en/products/detail/phoenix-contact/1340122/17939481) 48.70달러, 즉시 출고 1개, 5개 조회 시 4개 추가 입고 예정일은 2027-05-10. [ARF1026-ND](https://www.digikey.kr/ko/products/detail/amphenol-rf/82-66/80292) 57.05달러, 746개. 배송비·세금 별도, 수량 예약 및 발주 없음.
- **조립안과 한계** 검토도에서 외함 단자와 브래킷 축은 좌우 194 mm 떨어진다. 외함 N 암에서 수직으로 올라간 뒤 반경 20 mm 이상으로 휘고 브래킷 아래에서 N 암에 연결한다. 유연부에서 90도 방향을 바꾸는 데 필요한 공간은 플러그와 보강부 길이에 반경을 더한다. 실제 체결 길이, 판 두께, 커넥터 간섭은 실측 전이다. GCT 및 Nearson을 섞은 세 접속부의 동시 IP67, 해수 노출 및 부식 검증은 별도다. 옥외 접속부 밀봉은 기존 RAK 사례를 참조한다. 회로, 기구도, 실장표는 변경하지 않았다.

## 2026-12-21 · C42 · 알에프마트 N형 직선 50 cm 대안

- **요청 및 사양 대조** 직각이 필요 없다는 사용자 의견에 따라 국내 직선 케이블을 비교했다. [RG-142 분류](https://www.rfmart.co.kr/goods/rg-142-test-cable-reel)의 N 수–수 상품은 한쪽이 직각이다. [LMR-200](https://www.rfmart.co.kr/goods/lmr-200/n-male-to-n-male-cable-assembly-lmr-200)은 미국 Times 원선, 국내 커넥터, [RG-58](https://www.rfmart.co.kr/goods/rg-58/n-m-n-m-rg-58)은 국내 원선과 커넥터다. 두 제품 모두 N 수–수 직선 50 Ω이고 50 cm 옵션은 각각 24,000원, 13,500원이다. [CM-10074](https://www.rfmart.co.kr/goods/n-adaptor/nf-nf-bulk-head-adaptor)는 N 암–암 패널 고정형으로 1개 9,000원 및 2~12개 구간 개당 8,700원이다. 판매처 웹판은 판본·쪽수가 없다. 주문 제작 케이블로 즉시 출하 수량 미공개다.
- **계산과 적용 사례** [Times LMR-200 제조사 자료 1~2쪽, 2022-06 경로](https://timesmicrowave.com/wp-content/uploads/2022/06/lmr-200-datasheet.pdf#page=2)에서 922.55 MHz 0.5 m 원선 전형 손실은 (0.320900 × √922.55 + 0.000330 × 922.55) × 0.5 / 30.48 = 0.165 dB다. 설치 굽힘 반경 12.7 mm, 반복 굽힘 50.8 mm. 판매처에는 커넥터 체결부 O링과 IP67 근거가 없다. [RAK 실외 RF 접속부 시공 사례, 웹판](https://docs.rakwireless.com/product-categories/accessories/cavity-band-pass-filter/installation-guide/)에 따라 세 체결부의 추가 방수 처리를 전제로 시제품에 LMR-200을 제안한다. 몰딩 옵션이나 테이프는 체결부 침수 성능 보증이 아니다. 사용자 채택·발주·설계 변경 없음.

## 2026-12-21 · C42 · 마스트 외부 LoRa 체결부 최소화 검토

- **사용자 우려** 실외 커넥터가 많아지면 운항 중 풀릴 수 있다. 끼움부 감소를 우선 검토하며 최종 채택 전이다.
- **제안과 근거** 기존 GCT CABLE 329 RF-100-A 패널 N 암에 [Nearson SG1019NM-915](https://www.nearson.com/antennas/sg1019nm-915-base-station-antenna-902-928-mhz-5-dbi-gain) N 수를 직결하면 외부 LoRa 동축 체결이 한 곳이다. 플라스틱 패널의 보강과 회전 방지, 오링 밀착, 실제 운항 후 풀림과 누수, 기존 46 mm 간격에서 방향별 수신율을 먼저 검증한다. 제조사 웹판에 판본·쪽수 없음. 240 mm 이격이 필요하면 [Fairview FMCA1937-50CM Rev 1, 1쪽](https://www.fairviewmicrowave.com/content/dam/infinite-electronics/product-assets/fairview-microwave/product-datasheets/FMCA1937-50CM.pdf#page=1)처럼 N 수와 브래킷 고정 N 암이 한 케이블에 달린 구조로 외부 체결을 두 곳으로 줄일 수 있다. 구조 예시이며 해당 제품의 방수·구입을 확정하지 않았다. 별도 암–암 어댑터와 수–수 연장선 구입은 보류 권고. CAD와 구매목록 변경 없음.

## 2026-12-21 · C42 · 알에프마트 N 수–브래킷 고정 N 암 일체형 확인

- **원문** [알에프마트 HF300(LWR300) N(M)–N(F)B/H](https://www.rfmart.co.kr/goods/%EA%B5%AD%EC%82%B0lmr-lwr300/hf300-lmr300-n-male-n-female-b) 상품 1581068010 및 [카테고리](https://www.rfmart.co.kr/goods/%EA%B5%AD%EC%82%B0lmr-lwr300) 웹판, 판본·쪽수 없음. 50 Ω, 외경 7.62 mm, N 직선 수 및 패널 체결용 N 암 한 케이블이다. 기본 1 m 18,000원 주문 제작, 최소 1개. 표에 없는 길이는 근접 옵션 선택 후 주문 메모로 커넥터 포함 전체 길이를 지정하도록 안내한다. 500 mm는 별도 선택 옵션이 없어 제작 가능 여부와 최종 가격 미확정. 체결부 방수 등급은 미표기다.
- **적용 제안** 기존 GCT 패널 N 암에 수단을 물리고 브래킷에 고정한 암단에 Nearson 안테나를 직결하면 실외 LoRa 나사 접속 두 곳이다. CM-10074 불필요. 50 cm를 제안하되 기존 LMR-200보다 굵으므로 케이블 고정과 굽힘, 브래킷 두께, 너트와 방수 조건을 별도 확인한다. 상품 채택·발주·도면 변경 없음.

## 2026-12-21 · C42 · Ø50 카본 마스트 1 m 3단 연결 검토

- **사용자 조건** 코치보트용 카본 파이프 세 개를 분해·운반해 약 3 m로 연결한다. 한 대에 이음 2곳이며 풍향계 연장봉과 선체 고정부는 별도다. 조인트 및 관 벽 두께는 미확정이다.
- **원문과 계산** [RJX3166-ID50mm](https://www.rjxhobby.com/rjx-1pcs-5-50mm-aluminum-pipe-connector-carbon-tube-joint-for-drone-quadcopter-uav)의 50mm 옵션은 재고 있음, 개당 USD 38.99, 122.1 g. [판매 도면 2번째 그림](https://www.rjxhobby.com/image/cache/catalog/RJX3166g-20-800x800.jpg)의 길이 98.9 mm, 삽입 40 및 39.8 mm에서 관 세 개 전장 합이 3000 mm이고 모두 끝까지 삽입되면 조립 길이는 3038.2 mm다. 중앙 통로 Ø42.3, 옆면 Ø4 구멍이 있다. 제조사가 카본 관 무타공 체결을 승인했다는 근거는 없다. 웹판, 판본·쪽수 미표기.
- **비교** [RK Rose+Krieger Solid Clamps 영문판 PDF 76쪽](https://www.mouser.com/datasheet/2/1444/vt_solidclamps_rohrverbinder_en-3450120.pdf#page=76) M 50 145000000200은 Ø50.22, 길이 140 mm, 650 g. [RS 한국](https://kr.rs-online.com/web/b/rose-krieger/) 448-9564 검색 표시가 개당 81,160원, 실시간 재고·출하 미확인. [Clearwater Composites FAQ](https://www.clearwatercomposites.com/resources/faq/carbon-fiber-tubing/)의 카본과 금속 사이 절연 및 Seldén 595-540-E 68쪽의 국부하중 주의를 참고한다.
- **적용 사례 및 판단** [Skeeta Rigging Guide 본문 9쪽](https://www.marconyachting.com/notices-skeeta/SW-Skeeta-Rigging-Guide.pdf#page=10)은 2분할 카본 마스트를 끼워 방향을 맞추는 선례다. 휴대용은 중공 슬리브와 회전 방지·이탈 방지 잠금이 적합한지 먼저 검토한다. 카본 파이프 실제 치수·허용 면압, 해수 접촉부 절연, 완성품의 굽힘 하중과 반복 충격 시험 전이며 위 두 금속 부품은 운항 정격을 확인한 제품이 아니다. 발주·설계 변경 없음.

## 2026-12-21 · C42 · Ø50 카본 마스트의 염수 노출과 기성 조인트

- **사용자 조건** 직접 가공과 긴 삽입부의 염분 고착을 피하고 싶다. 기존 중공 슬리브 안은 확정하지 않았다. 1 m 봉 3개를 길이 방향으로 겹치지 않고 연결하는 기성품을 비교했다.
- **원문** [Doughty Barrel Joiner](https://doughty-engineering.co.uk/products/doughty-barrel-joiner/) T57240 은색, T57241 검정. [제조사 개방 사진](https://doughty-engineering.co.uk/wp-content/uploads/2023/01/T57241-Doughty-Barrel-Joiner-Black-3-700x700-c-default.jpg)에서 양 날개너트와 개폐 덮개 확인. [T57240-Data-Sheet-US 1쪽](https://doughty-engineering.co.uk/wp-content/uploads/2023/01/T57240-Data-Sheet-US.pdf) Ø48–51 mm, 길이 153 mm, 1.40 kg/개, AW6082 T6, 스테인리스 핀, 아이볼트 조립품 8.8 등급, WLL Not Rated. [Stage Shop](https://stage-shop.com/aluminium-doughty-tube-barrel-joiner) 검정 선택 시 In stock 표시, 개당 영국 VAT 제외 £70.78, 포함 £84.94. 한국 배송과 실제 수량 미확인. [기존 RK M 도면](https://media.rs-online.com/f_auto,q_auto,t_line/L448953-01.gif)은 한쪽만 갈라진 슬리브.
- **대안과 정정** RJX의 Ø50 옵션 선택 당시 모두 재고 표시. [3166의 계열 분리 사진](https://www.rjxhobby.com/image/cache/catalog/RJX3166-1al-800x800.jpg)에서 중앙 나사 결합 확인. [RJX3064-ID50mm 도면](https://www.rjxhobby.com/image/cache/catalog/RJX3064g-11-1-800x800.jpg)은 90°(USD 96.99), [RJX3787-50mm 도면](https://www.rjxhobby.com/image/cache/catalog/RJX3787g-50-800x800.jpg)은 130°(USD 149.99)로 두 모델 모두 180° 평행 수납을 확인할 수 없다. 각 웹판과 이미지의 판본·쪽수 미표기.
- **적용 사례와 판단** [Aqua Bound 카약 관리 사례](https://www.aquabound.com/blogs/resources/how-to-care-for-your-kayak-properly)는 염수 사용 뒤 민물 세척과 연결부 분리 건조를 권장한다. [Clearwater Composites](https://www.clearwatercomposites.com/resources/how-to-guides/bond-carbon-fiber-tubes/)의 이종재료 절연 주의와 [Seldén 595-540-E 68쪽](https://support.seldenmast.com/files/1456145013/595-540-E.pdf#page=68) 카본 국부 하중 주의 참조. 기성 개폐형은 길게 뽑을 필요가 없으나 두 개 2.80 kg이며 카본 압착·굽힘·비틀림·내염 성능 미검증. 제조사의 금속 클램프 토크 수치를 카본관 조임에 적용하지 않는다. 운항용 채택·주문·설계 변경 없음.

## C42 · 휴대용 마스트의 한쪽 접착식 내부 슬리브 검토

- **사용자 조건** 외경 50 mm 카본관 세 개에 내부 슬리브를 쓰는 방안을 재검토했다. 채택 결정은 아직 없다.
- **원문과 사례** [Rock West Composites BONDING-TUBE-FERRULE](https://www.rockwestcomposites.com/bonding-tube-ferrule.html) 제품 설명은 한쪽만 접착하고 상대 관을 반복 분리하는 시공 사례다. [Reptile Fibra 80 SDM](https://reptilesports.com/gb/windsurf-masts-reptile-fibra/reptile-fibra-80-sdm.html) Windsurf Mast Care Guide 5항은 이음부가 완전히 맞닿는지 확인하고 모래 유입 방지용 테이프를 권한다. 모두 웹판으로 판본 및 쪽수 미표기. 위 자료는 Ø50 코치보트 마스트의 구조 정격이나 방수 보증 근거가 아니다.
- **제안** 하단·중단 관 위끝에 중공 카본 슬리브를 고정하면 돌출 체결부를 줄일 수 있지만 운반 길이는 1 m를 초과한다. 풍향계 기준 회전 및 상단 이탈 방지는 별도 잠금으로 검토한다. 외경으로 끼워맞춤을 정하지 않고 내경·진원도·하중 검토 및 염수 노출 후 분리 시험을 선행한다. 구매·도면 변경 없음.

## C42 · 마스트 내부 슬리브 제작비 비교

- **사용자 조건** Ø50 카본관 1 m 세 개, 이음 2곳에 3D 프린팅 또는 저비용 방식 검토 요청. 관 내경·벽 두께, 조인트 치수 및 재료 선택은 미확정이다.
- **원문** [비에이치산업 Ø45×3T](https://shop.bhatech.kr/product/알루미늄-원형-파이프-45파이-3t/107/category/71/display/1/) 401~500 mm 8,830원과 배송비 7,000원. [iNOVA ASA 1 kg](https://www.jpm3d.com/shop/item.php?device=pc&it_id=1467178064) 19,800원. [Formlabs FDM 적층 방향별 강도](https://formlabs.com/blog/strongest-3d-printing-materials/) 및 [Clearwater Composites FAQ의 Galvanic Corrosion](https://www.clearwatercomposites.com/resources/faq/carbon-fiber-tubing/) 참고. 모두 웹판, 판본 및 쪽수 없음.
- **계산과 판단** 출력물당 100 g 가정 시 두 개 3,960원은 소재비 예시다. 알루미늄관 500 mm 한 본은 배송 포함 15,830원, 절단·절연·접착·잠금 부속 별도. 외경 50 mm, 두께 2 mm이면 Ø45 관과 반경 방향 틈 0.5 mm라 출력 부싱 여유가 작다. Ø40 관은 3 mm 공칭 여유로 출력 부싱 시험 후보. 알루미늄은 고정측과 분리측 모두 카본과 전기적으로 절연한다. 우선 내경에 맞는 카본·유리섬유 보강관 자투리와 짧은 시험용 링을 검토한다. 구조 하중, 회전·이탈 방지와 염수 반복 탈착 미검증. 도면 변경 및 발주 없음.

## C42 · 카본 마스트 내경 44 mm 반영

- **사용자 확인** 카본관 외경 50 mm, 내경 44 mm. 계산상 두께 3 mm다. 앞서 가정한 내경 46 mm와 반경 여유 3 mm는 적용하지 않는다.
- **원문과 판단** [금속재료 판매처 Ø40×2T 알루미늄관](https://www.metalkorea.co.kr/product/2t-x-40파이-알루미늄-튜브-길이선택-무료정밀절단/525/category/1/display/16/) 웹판, 판본·쪽수 없음. 기본 표시 5,890원, 배송 8,000원. 길이별 최종 금액 미확인. Ø45 관은 들어가지 않는다. Ø40 관은 반경 여유 2 mm에 절연층, 부싱과 끼움 여유까지 포함해야 한다. 탈착부는 시험 링의 외경 실측치 43.6, 43.8 mm를 비교하는 안으로, 운항용 최종 공차 및 강도·잠금 설계는 미확정이다. 발주·도면 변경 없음.

## C42 · Ø50 마스트용 Hammond 브래킷 및 내부판 구분

- **사용자 요청** 1555H2F42GY에 맞는 폴 키트와 내부판, 투명 뚜껑 선택지 및 마우저 구매처 확인. 케이스 변경 결정이나 발주 없음.
- **원문** [Hammond PMB 호환표](https://www.hammfg.com/electronics/small-case/accessories/pmb) 1555HF 및 1554/55H 행과 [PMB6687KIT1 도면 1쪽](https://www.hammfg.com/files/parts/pdf/PMB6687KIT1.pdf). Ø38~178 mm, 케이스당 한 키트에 브래킷 2개와 스테인리스 밴드 2개 및 체결품 포함. 카본관 허용 조임력은 이 도면으로 확인 불가.
- **자료 차이** [1555H2F42GY 상품 페이지](https://www.hammfg.com/part/1555H2F42GY)는 1554HPL을 안내하지만 [1555F 시리즈의 해당 품번 행](https://www.hammfg.com/electronics/small-case/plastic/1555f)과 [1555HF42 도면 REV 01.11.2019 1쪽](https://www.hammfg.com/files/parts/pdf/1555H2F42GY.pdf?v=1697661938) 모두 1555HFPL을 지정하여 후자를 우선한다. 해당 플랜지형에 맞는 투명 뚜껑 단품은 확인하지 못했다. [1554H2GYCL](https://www.hammfg.com/part/1554H2GYCL)은 투명 덮개 포함 별도 비플랜지형 IP68 세트이며 1554HPL과 PMB6687KIT1 조합. 웹판 판본 및 쪽수 없음.
- **구매 참고** 마우저 한국 조회 당시 [PMB6687KIT1](https://www.mouser.kr/en/ProductDetail/Hammond-Manufacturing/PMB6687KIT1?qs=EU6FO9ffTwcvkGiCSNfFRQ%3D%3D) 50개, [1555HFPL](https://www.mouser.kr/en/ProductDetail/Hammond-Manufacturing/1555HFPL?qs=7K3lszHfYlfxc3apboeCvw%3D%3D) 2개, [1554H2GYCL](https://www.mouser.kr/en/ProductDetail/Hammond-Manufacturing/1554H2GYCL?qs=AgcxVK4M7e3pXcJJnPoCkg%3D%3D) 203개, [1554HPL](https://www.mouser.kr/en/ProductDetail/Hammond-Manufacturing/1554HPL?qs=qVxIICNKHAEES%2FxgQIUhlA%3D%3D) 221개. 강판과 조립물의 헤딩 영향은 실측 전이다.

### C42 · 1554H2GYCL 비플랜지형 브래킷 체결 확인

- **원문** [1554H 도면 REV 28.02.2020 1쪽 INSIDE BOX](https://www.hammfg.com/files/parts/pdf/1554H2GYCL.pdf)에서 본체 Ø4 관통홀 4개 확인. 세로 배치 시 가로 87 × 세로 167 mm다. 덮개용 M4 인서트는 107 × 167 mm, 내부판 M3 인서트는 84 × 132 mm로 체결 위치가 서로 다르다.
- **적용** [Hammond PMB 호환표 Non-Flanged 1554/55H](https://www.hammfg.com/electronics/small-case/accessories/pmb)에서 PMB6687KIT1, M4-0.7 × 20 mm 지정. [PMBINSERT 1쪽 그림 1~6](https://www.hammfg.com/files/products/pmb/pole-mount-bracket-installation-pmbinsert.pdf)과 [브래킷 도면 1쪽](https://www.hammfg.com/files/parts/pdf/PMB6687KIT1.pdf) 대조. 앞에서 본체 관통홀로 볼트를 넣어 뒤쪽 브래킷 장공에 플랜지 너트로 고정한다. 좌우 87 mm는 장공 65~88 mm 범위에 들어간다. 상하 밴드는 슬롯을 통과해 관에 감는다. 본체나 마스트 추가 타공 불필요. 조립도는 설명용이며 밴드의 카본관 조임 허용값은 미검증이다.

### C42 · 1554H2GYCL 투명 덮개형과 PC 150 × 100 × 3T 고정판

- **사용자 요청** 150 × 100 × 3 mm PC판으로 메인과 NMEA 분기를 함께 고정할 수 있는지 실치수 도면 검토. 장착 위치, 분기판 및 케이스 타공은 미확정이다.
- **원문** [Hammond 1554H REV 28.02.2020 도면 1쪽](https://www.hammfg.com/files/parts/pdf/1554H2GYCL.pdf) SECTION A-A/B-B와 INSIDE BOX. 세로 배치 시 외형 120 × 180 × 60.5, 리브 사이 폭 108.91, 바닥부터 덮개 안쪽까지 54.5, 보스 6, 내부 M3 인서트 피치 84 × 132. PMB 관통홀과 뚜껑 인서트는 위의 기록 참조. 글랜드는 위 1555HF42 검토의 LAPP 53111200 표 2쪽 및 52103000 제원 재사용.
- **현행 대조** 메인 C42 PCB SHA-256 9457184decf06b2778e7595f819d7c88fd67e2c1876a3602045ac1d25ea46d5c에서 기구 모델을 다시 내보냈다. [모델 목록](C42/3d/models.csv) Coach_I2C 191개 전부와 [고정홀](C42/mounting.csv) 4개 대조. 별도 분기부는 수동 배선용 제안이다. 실장모델 경계와 단자 예상 원통 비교이며 실물 조립·공차 검증은 아니다.
- **설계 제안** PC판 앞면 왼쪽 위 (0,0), 오른쪽 +X, 아래 +Y. A1~4는 X 8/92, Y 9/141, Ø3.4. 메인 좌상단 (0,21), 지지대 높이 12, H1~4 (4,47) (96,47) (17,95) (96,95) Ø2.9. 60 × 15 × 1.6 분기판 좌상단 (20,115), 높이 4 지지대 B1~2 (25,122.5) (75,122.5) Ø2.9. 외경 6 지지대와 J4 1.375, 뒷면 부품과 판 7.665, U20과 덮개 20.706. J2 임시 플러그 14 × 8 × 25, 중심 Z 24.25 가정 시 X 54~80에 분기판 상부 돌출을 3으로 제한하면 높이 2.65가 남는다. 뒷면 납은 1.5 이하. J9는 조립 전에 넣는다. LoRa 선은 U1·H1 위에서 중심을 Z 30 전후로 띄우는 안이다.
- **커넥터 제안** 정면 기준 외함 왼쪽 외벽에서 X, 안쪽 바닥에서 덮개 쪽으로 Z. 상단 N (38.5,25) Ø28 × 20, RP-SMA (84.5,25) Ø16 × 10, 하단 M12 (37.5,24)와 (82.5,24) 각 Ø26 × 20, 글랜드 (60,31.5) Ø16.6 × 8 가정. M12와 PC판 2, 분기판 끝과 M12 11.455, 글랜드와 M12 외곽 2.42. STA 몰딩과 너트, RF 단자, J8·USB 등 플러그 실측과 전선 굽힘·방수·공구 공간은 추가 확인. 지지대와 판을 먼저 설치한 후 커넥터를 조이고 기판을 올린다. 작업 폴더 output/pdf/FETM-C42-Hammond-1554H-PC3.pdf 및 output/coach-enclosure/FETM-C42-Hammond-1554H-PC3-plate-proposal.dxf 참조. DXF의 원점은 왼쪽 아래이고 +Y가 위다. KiCad·실장표 변경 없음.

## 2026-12-22 · C42 · ExpressLRS 호환성과 외장 모듈 연결 검토

- **원본과 적용 사례** C42 메인 PCB SHA-256 앞 8자리 `9457184d`의 U1은 RAK3112-9-SM-NI다. [RAK3112 데이터시트 Description·Pin Definition](https://docs.rakwireless.com/product-categories/wisduo/rak3112-module/datasheet/)의 ESP32-S3·SX1262 내장 구조를 [경기정·코치 실장표](C42/README.md), [핀맵](module-pinmap.md), 실제 보드의 R71·R108·R109 및 J1·J12·J13 패드 넷과 대조했다. [ExpressLRS 4.1.0 common.h 5–13행](https://github.com/ExpressLRS/ExpressLRS/blob/4.1.0/src/include/common.h#L5-L13)의 공식 RF 드라이버에는 SX1262가 없다. [같은 칩 조합의 업스트림 논의 #3054](https://github.com/ExpressLRS/ExpressLRS/discussions/3054)가 있다. RAK의 SX1262를 내장으로 쓰려면 별도 드라이버·보드 포팅과 호환성 시험이 필요하다.
- **외장 연결 판단** 경기정 I²C 실장표에서 R71은 미실장이고 MCU 쪽 1번 패드가 GPIO38(MCU_CAN_TX)이다. 단방향 AirPort 벤치 시험의 UART TX로 배정해 외장 ELRS RX 데이터 입력에 연결할 후보이며 모듈 전원은 정격에 맞춰 따로 공급하고 GND를 공유한다. 코치 실장에서는 이 핀이 CAN TX이므로 같은 배정을 쓸 수 없다. J1.3/.4는 GPIO43/44의 GNSS와 공유한다. 공식 안내대로 J1용 UART를 격리하려면 R108·R109 분리가 필요하고 온보드 GNSS UART는 끊긴다. J12는 TCA9535 포트 확장이다. 양방향 UART와 GNSS를 함께 쓰는 시험은 J13 I²C에 UART 브리지를 붙이는 구성도 가능하다. [NXP SC16IS740/750/760 Rev. 7.1, 1~2쪽 및 I²C 주소 표](https://www.nxp.com/docs/en/data-sheet/SC16IS740_750_760.pdf)를 참고해 주소·풀업·전압과 펌웨어를 검증해야 한다. 케이스 실장과 RF 성능은 모듈 선택 후 확인한다.
- **통신 방식 판단** [AirPort의 Description·Data rate·Receiver Wiring](https://www.expresslrs.org/software/airport/)은 1:1 시리얼 링크이며 사용자 데이터 ACK·재전송을 제공하지 않는다. [Team Racing](https://www.expresslrs.org/software/teamracing/)에서도 선택된 한 장치의 텔레메트리만 올라온다. [ExpressLRS 4.1.0 주파수표](https://github.com/ExpressLRS/ExpressLRS/blob/4.1.0/src/lib/FHSS/FHSS.cpp#L16-L25)의 AU915·FCC915를 국내 920MHz 장비 설정과 동일하게 취급하지 않는다. 경기정 35척의 1Hz 수집에는 기존 SX1262 기반 선단 프로토콜과 수집기를 평가한다. 현 펌웨어의 32슬롯 상한은 별도로 확장해야 한다.
- **사용자 요청과 상태** C42의 ELRS 적용 가능성만 검토했다. 외장 모듈 선정·회로 변경·펌웨어 적용·실물 시험은 미확정이다.

## 2026-12-22 · C42 내장 SX1262 한 대로 경기정 3 km 다대일 수신 모의시험

- **원문과 실장 대조** C42 메인 PCB 9457184d, main-Race_I2C.csv와 main-Coach_I2C.csv의 U1 RAK3112-9-SM-NI 및 R69·J10을 확인했다. 저장한 selected-parts-2026-12-06/RAK3112-datasheet.html 및 [RAK3112 웹판 RX Sensitivity, 쪽수 없음](https://docs.rakwireless.com/product-categories/wisduo/rak3112-module/datasheet/)의 SF7·12/125·250 kHz 감도와 [Semtech SX1261/2 Rev 2.1, 19쪽 표 3-8·38쪽 및 §6.1.4](https://uelectronics.com/wp-content/uploads/2022/12/Datasheet-LoRa-SX1262.pdf#page=19)의 500 kHz 감도·SNR·송신 시간을 적용했다. 중간 SF는 보간, SF5·6은 외삽이다. [과기정통부고시 제2026-70호 제8조 제4항](https://www.law.go.kr/admRulLsInfoP.do?admRulSeq=2100000288352) 및 [복사전력 표](https://www.law.go.kr/LSW/flDownload.do?flSeq=171671761) 참조. 무선설비 적합성은 미확인이다.
- **적용 사례** 경기정 40 cm, 수신 3 m, 수신 안테나 Nearson 5 dBi 및 손실 1 dB, 경기정 모의 EIRP 12 dBm, 유효 24 B와 관리·인증 예산 8 B를 가정했다. 3 km 전원 35척, 수면 2경로·변동 4 dB·여유 3 dB·파도 없음에서 검증 18,000초 중 전원 수신 0초, 1척 별도 설정 17,891초다. 모든 배가 매초 빠짐없이 도착하는 설정을 찾지 못했다.
- **설계 판단** PPS 시간 분할과 다른 채널에서 다음 배가 송신 전 감지를 미리 하는 방법은 시험 후보다. 35척 전원 99% 모의 경계는 단일 SF7/500 kHz 약 880 m, 교대 SF5/125 kHz 약 990 m다. 측정된 거리가 아니며 저고도 수면 반사, 장착 이득, 간섭 및 2 ms 전환 시간에 민감하다. sailing analyzer/통신테스트/C42-3km.md, c42-fleet-results.json, c42-distance.json에 비교와 한계를 기록했다.
- **사용자 결정** 수신기 한 대로 다대일 모의시험을 요청했다. 주파수·출력·배치와 신규 프로토콜은 확정하지 않았다. 회로·보드·펌웨어를 변경하지 않았다.

## 2026-12-22 · C42용 다대일 ExpressLRS 변형과 자체 LoRa 비교

- **원문** [ExpressLRS 4.1.0 common.cpp](https://github.com/ExpressLRS/ExpressLRS/blob/4.1.0/src/src/common.cpp#L9-L15)의 SX127x 900 MHz 단일 송신 모드 다섯 개와 [FHSS.cpp](https://github.com/ExpressLRS/ExpressLRS/blob/4.1.0/src/lib/FHSS/FHSS.cpp#L134-L177)의 순서 생성부를 사용했다. [Semtech SX1261/2 Rev 2.1, 38~39쪽](https://uelectronics.com/wp-content/uploads/2022/12/Datasheet-LoRa-SX1262.pdf#page=38)은 SX1276과의 SF6 비호환 및 오류정정 조건을 설명한다. 양쪽 모두 C42의 SX1262를 가정했다.
- **적용 사례** [False Bay FDCR 2025, 47~49쪽 표 I](https://saicsit2025.org.za/FDCR_2025_Final.pdf#page=60)의 3.03 km에서 실측이 모델보다 약 4.9 dB 강했고(송신 이득 및 배선 손실 미상), [이탈리아 실측 Sensors 2019, §5~6 표 2·5·6](https://www.mdpi.com/1424-8220/19/14/3239)에서는 8.33 km에서 약 4.8~6.2 dB 약했다. 이들 측정치는 C42 실측이 아니다.
- **설계 판단과 사용자 요청** 다대일로 변경한 ELRS와 자체 통신을 비교해 달라는 요청에 따라 통신테스트/ELRS-C42에 양단 시간표·수신 코어와 모의시험을 작성했다. 24 B 유효 데이터와 8 B 비용 기준으로 25 Hz 기반은 12척, 100 Hz 기반은 35척 시간표다. 35척·3 km에서 개선 확인은 못 했다. 공식 제품 호환·실기·오류정정 이득 미검증이며 C42 회로와 구동 펌웨어 변경이나 채택 결정은 없다.

## 2026-12-23 · C42 손실장 열풍 작업 순서 검토

- **원문** [Telit SE868SY-D 1VV0301705 Rev. 5, 2021-12-15, 32~33쪽 표 26](https://manualzz.com/doc/77923850/telit-wireless-solutions-se868sy-d-hw-design-manual)에서 리플로는 1회만 허용한다. 온도 기준은 패키지 윗면 실측이다. [RAK3112 데이터시트 웹판 Recommended Reflow Profile](https://docs.rakwireless.com/product-categories/wisduo/rak3112-module/datasheet/#recommended-reflow-profile)도 부품 리플로 곡선을 제시한다. 열풍기 설정값은 별도로 결정해야 한다.
- **적용 사례** [TI SLUA271C 16쪽](https://www.ti.com/lit/an/slua271c/slua271c.pdf#page=16)은 인접 부품 가열을 줄이기 위한 국소 노즐과 배기 방향을 설명한다. [Bosch BMP5xy HSMI BST-BMP5XY-HS000 11쪽](https://www.bosch-sensortec.com/media/boschsensortec/downloads/handling_soldering_mounting_instructions/bst-bmp5xy-hs000.pdf#page=11)은 작업 중 압력 포트 오염 방지용 임시 덮개 사례로 캡톤을 든다. [3M 5413 2021년 7월 1쪽](https://multimedia.3m.com/mws/media/136011O/3m-polyimide-film-tape-5413-tds.pdf?fn=PFT-5413-TDS.pdf#page=1)은 고온 마스킹 용도다. 보유 테이프 품번과 내열 한계는 미확인이다.
- **C42 설계 판단** [앞뒤 패드 위치 비교](C42/C42-hot-air.png)에서 점선은 패드 외접 사각형이다. U1 반대면 C21·R122와 R121 일부, U10 반대면 C38~40 일부가 겹친다. C37 간격은 3.0 mm다. 실측 열 분포는 미확인이다. 06 검증 후 전원을 분리하고 09의 U1 열풍 실장만 앞당긴다. 07·08 지정 부품과 검사를 완료하고 09에서 부팅한다. 13 앞면 U11·C35·C36·Q5·R42 실장과 1.8 V 확인 후 전원을 끄고 14 U10을 한 번만 리플로한다. 식은 뒤 C37~40과 나머지 14 부품을 붙여 전원 시험한다. 15 U12는 인두로 작업한다. 04 U8, 11 U30, 12 U2, 20 U3도 각 단계에서 주변 수동부품보다 먼저 열풍 작업한다.
- **사용자 요청** 캡톤을 보유한 상태에서 기존 단계별 손실장 순서의 위험을 검토했다. 열풍 사용 시 권고이며 실제 조립·측정이나 CAD·기존 조립서 변경은 하지 않았다.


### 2026-12-23 · C42 조립 가이드 열풍 작업 반영

- **사용자 결정** 전원부터 검증한 뒤 열풍 순서와 캡톤 위치를 기존 [조립 가이드](C42/C42-hand-assembly.html)와 [인쇄본](C42/C42-hand-assembly.pdf)에 반영했다. 위 검토의 원문과 적용 근거를 그대로 따른다.
- **적용** 03 입력 시험 후 03A [캡톤 위치도](C42/C42-hot-air.png)에서 잔류 전압을 확인한다. 06 주 전원 검증 뒤 06A U1, 13의 1.8 V 확인 뒤 13A U10과 냉각 후 C37~C40 순이다. 09와 14는 해당 부품을 재가열하지 않는다. 06A 하단에는 07·08을 먼저 진행한 경우의 별도 보호 위치를 표시했다. 21C는 U17을 앞면 D6·F1·J8보다 먼저 붙인다.
- **검증** PCB 9457184d와 기종별 I²C 실장표를 대조했다. 경기정 194자리와 코치보트 191자리의 중복·누락은 없다. 통합 인쇄본은 37쪽이고 03A·06A·13A는 각각 6·11·19쪽이다. 캡톤 범위는 CAD에 근거한 작업 예시다. 실제 기판 열 분포나 통전 시험은 포함하지 않는다.


### 2026-12-23 · C42 전원 시험 후 열풍 실장 순서 확정

- **사용자 결정** 3.3 V를 확인한 다음 나머지 대형 SMD를 붙인다. 위 기록의 06A·13A 및 09 부팅은 이전 순서다. [조립 가이드](C42/C42-hand-assembly.html)와 [인쇄본](C42/C42-hand-assembly.pdf)의 순서와 캡처를 함께 바꿨다.
- **원문과 적용 사례** 위의 Telit 1VV0301705 Rev. 5 32~33쪽, RAK3112 웹판 리플로 곡선, TI SLUA271C 16쪽, Bosch BST-BMP5XY-HS000 11쪽과 3M 5413 자료를 재사용했다. U10은 리플로 1회, U30은 통기구 오염 보호를 적용한다.
- **설계 판단** 04에서 C29, 05에서 U27·R117 뒤 J1.1–J1.2의 3.3 V, 06에서 TP4–TP5의 1.8 V까지 확인한다. 전원을 분리하고 잔류 전압 0 V 확인 후 기준 저항을 기록한다. 07~11은 U1 → U10 → U2 → U30 → U3 순으로 하나씩 가열하고 냉각한 뒤 양면 및 두 레일의 단락 여부를 검사한다. 12~25는 인두 작업, 26~29는 커넥터와 부저, 30은 첫 부팅이다. 코치보트 U20·D13·U16 등은 해당 전원 시험 순서에 맞춰 별도로 붙인다. R114는 43 통과 후 44에서 연결한다.
- **위치 검증** [03A 캡톤 위치도](C42/C42-hot-air.png)는 인쇄본 6쪽이다. U8은 뒷면 R29·C25, U10은 C36·U11·C35 및 바람이 닿을 때 R117, U30은 C35·U11 쪽을 보호한다. C42 PCB 9457184d에서 앞뒤 패드 외접 사각형 사이의 평면 거리는 U8–R29 1.91 mm, U10–C36 3.48 mm, U30–C35 3.30 mm다. 캡톤 표시와 보호 대상 패드의 겹침을 확인했다. 실제 열 분포나 보유 테이프의 내열 성능, 실물 전압과 납땜 품질은 미확인이다.
- **실장표 검증** 경기정 I²C 44단계 194자리, 코치보트 I²C 46단계 191자리 모두 중복·누락이 없다. 통합 PDF 55쪽의 단계와 해당 실장 참조번호를 확인했다. 기종별 화면에서 기존 부품 체크와 이전 메모를 보존하며 변경된 단계의 검사 결과는 다시 기록한다.


### 2026-12-23 · C42 열풍 직전 캡톤 위치 표시

- **사용자 결정** [조립 가이드](C42/C42-hand-assembly.html)에서 별도 03A 단계를 없애고 각 열풍 단계 첫머리에 그때 필요한 캡톤 위치와 보호 대상을 표시했다. 이전 열풍 검토의 제조사 원문과 PCB 적용 조건은 동일하다.
- **적용과 검증** 03 다음은 04R 또는 04C다. J2 분리와 C25 방전을 확인한 뒤 뒷면 R29·C25부터 고정하고 뒤집어 U8을 가열한다. 07~11은 각각의 그림 앞에 보호 지침을 넣었다. [전체 위치도](C42/C42-hot-air.png)는 [통합 인쇄본](C42/C42-hand-assembly.pdf) 55쪽의 참고용 부록이다. 경기정 43단계 194자리, 코치보트 45단계 191자리다. 부품과 전원 검증 순서는 유지했다.


<a id="c42-pl-c23"></a>
### 2026-12-23 · C42 손실장 03단계 C23 구매품 대조

- **근거** [경기정 실장표](C42/main-Race_I2C.csv) 및 1차 구매목록 전체BOM의 ‘1차 주문’ 85행에 C23·C24·C37은 `GMC21X7R106K16NT`로 묶여 있다. 같은 시트 89행의 C27·C28용 `C2012X7S1E106K125AC`는 디지키 2026-12-12T004502.csv 색인 55에 100개 기재됐다. CSV에 기존 C23 품번은 없고 대체품의 사용 위치도 지정되지 않았다.
- **판단 및 사용자 결정** 25 V 부품은 C23 대체 후보로만 기록한다. 실장 안내 시 설계 품번과 주문 내역의 차이를 알리고, [갱신 대기 목록](pending-changes.md)에 남긴다. PL과 설계 파일 갱신은 보류한다.


<a id="c42-pad-ground-via"></a>
### 2026-12-23 · C42 접지 패드 배선과 비아 확대 요청

- **사용자 결정** 다음 PCB 개정에서 모든 부품의 접지 패드에서 접지 비아까지 선폭을 넓히고 해당 비아를 키우도록 [변경 대기 목록](pending-changes.md)에 등록했다.
- **적용 범위** 앞뒷면의 부품 접지 연결 구간을 대상으로 한다. 목표 선폭, 비아 외경과 드릴 지름은 검토 전이다. 이번에는 PCB와 설계 규칙을 변경하지 않았다.

<a id="c42-u8-prototype-34v"></a>
### 2026-12-23 · C42 손실장 04단계 U8 시제품 설정

- **사용자 결정** 이번 시제품의 목표는 3.4 V다. R34 182 kΩ, R35 56 kΩ(각 0603 ±1%)을 함께 사용하는 설정을 [업데이트 대기 목록](pending-changes.md)에 등록했다. 실장 완료 및 출력 실측은 아직 확인하지 않았다.
- **근거 및 정정** [TI SLVSC58B 17쪽 식 6](../sources/support-circuits-2026-12-06/TPS63070.pdf#page=17)에 따라 명목 0.8 × (1 + 182/56) = 3.400 V다. [6장](../../sheets/main_power_adc.kicad_sch)의 3.4 V 주석을 이번 시제품에 적용한다. [조립 가이드](C42/C42-hand-assembly.html)의 기존 470 kΩ / 150 kΩ은 도면 기본값이다. 이번에는 기록만 추가했다.

<a id="c42-power-led-open"></a>
### 2026-12-23 · C42 시제품 전원등 미실장

- **사용자 결정** 이번 시제품은 전원등 D20과 직렬저항 R120을 둘 다 비운다. [업데이트 대기 목록](pending-changes.md)에 등록했다. 보드·회로도·PL·조립 가이드는 변경하지 않았다.
- **근거** [C37 전원등 회로](C37/README.md)와 C42 PCB에서 R117 뒤 +3V3 → R120 → D20 → GND 경로를 확인했다. 딥슬립에도 켜지는 전원등의 전류를 줄이기 위한 선택이다. 05단계에는 J1.1–J1.2에서 주 전원을 확인한다.
- **사용자 실측** 04C에서 보고한 C29 출력은 3.43 V다. 목표 3.40 V 대비 약 +0.88%이며 U27 뒤 전압은 아직 측정 전이다.

<a id="c42-u10-oven-check"></a>
### 2026-12-23 · C42 다음 조립 시 U10 오븐 사용 검토

- **원문** [Telit 1VV0301705 Rev. 5, 32~33쪽 표 25·26](https://manualzz.com/doc/77923850/telit-wireless-solutions-se868sy-d-hw-design-manual)은 SE868SY-D 리플로 1회, 무연 SAC 기준 패키지 윗면 피크 240~245 °C를 명시한다. 유연 크림납 오븐 설정값으로 사용하지 않는다.
- **측정 사례** [KIC Profiling Software 2G User Manual, PDF 26쪽](https://kicthermal.com/wp-content/uploads/2023/10/sft-317000-000-profiling-software-2g-user-manual.pdf#page=26)은 열용량이 서로 다른 위치의 접합부 등에 열전대를 부착해 온도 곡선을 측정한다.
- **사용자 보고와 제안** 기존 소형 오븐은 기판이 탄 이력이 있다. 다음 조립에서 U10의 열풍 작업을 오븐으로 대체하고 설정을 낮추는 방안을 제안했다. 오븐 사용과 온도는 미확정이다.
- **조립 검토** 실장한 U10은 재리플로하지 않는다. 다음 보드는 장비 과열 원인과 제어 상태 점검 후 유사 시험 조립체의 모듈 윗면·접합부·과열 이력 위치에서 온도 편차와 반복성을 검증한다. 크림납과 부품 허용 조건을 함께 만족하면 U10은 기판의 마지막 오븐 공정에 한 번만 넣는 방안을 검토한다. 현재 실장 순서와 설계는 유지한다.

<a id="c42-qs5100-snpb"></a>
### C42 · QS-5100 유연납 사례와 U10 단독 실장 검토

- **사용자 보고** 오븐은 Qinsi QS-5100이고 유연납을 쓴다. 크림납의 정확한 합금비는 미확인이다. 새 기판에 U10만 먼저 실장하는 방안은 검토 중이다.
- **적용 사례** [IoT Expert, 2016-11-28, Run 12 및 13](https://iotexpert.com/qinsi-qs5100-sn63pb37-solder-profile/)에서 Sn63Pb37 사용자가 기판 표면 바로 위에서 측정했다. 예열 150 °C 60초, 가열 180 °C 58초, 납땜 210 °C 30초 설정에 각각 약 145, 186, 219 °C로 보고했다. [Dangerous Prototypes, 2013-02-14](https://dangerousprototypes.com/blog/2013/02/14/workshop-video-55-infrared-reflow-oven-qinsi-qs-5100/)는 해당 장비에서 사용자 설정 0번을 썼다. 두 웹 문서에는 쪽수가 없다.
- **판단** 다른 장비의 온도차를 일괄 차감하지 않는다. [Telit 및 KIC 원문과 측정 조건](#c42-u10-oven-check)을 따른다. 기존 과열 원인 점검과 유사 열용량의 시험 기판 검증을 먼저 한다. 새 기판에 U10만 먼저 리플로하면 이후 전면 재리플로는 제외한다. U10 단독 실장만으로는 통신 또는 위성 수신이 검증되지 않는다.
- **사용자 보고 · QS-5100 표시값** PREH 150 °C, HEAT 180 °C, SLDR 240 °C 30초, KEEP 190 °C, COOL 150 °C. 이전 기판 과열 때의 실제 온도는 미상이다.
- **원문 대조** [Qinsi QS-5100 설명서 스캔 PDF 4·8쪽](https://wiki.makeict.org/images/a/a8/QS-5100_manual.pdf#page=4)의 Sn63Pb37 설정 예에서 SLDR은 230~240 °C 30초, KEEP은 180 °C다. [AIM Sn63/Pb37 합금 제품표, 웹판](https://www.aimsolder.com/products/sn63-pb37-leaded-solder-alloy/)의 용융점 183 °C, 피크 205~215 °C는 합금 자료다. 오븐 설정과 접합부 실측을 구별한다. 사용자 크림납의 규격과 실제 온도 확인 전까지 해당 장비의 작업값은 미확정이다.

<a id="c42-u10-remelt"></a>
### C42 · U10 내부 납과 외부 유연납의 재용융 구분

- **원문** [Telit 1VV0301705 Rev.5, 32~33쪽 표 25·26](https://manualzz.com/doc/77923850/telit-wireless-solutions-se868sy-d-hw-design-manual)의 Sn/Ag/Cu는 모듈 실장용 페이스트다. 내부 접합 합금을 특정하지 않으며 리플로 1회 경고에 저온 예외가 없다. [AIM SAC305 TDS 1쪽](https://www.aimsolder.com/wp-content/uploads/legacy-files/alloy_sac305_tds.pdf#page=1)은 고상선 217 °C, 액상선 220 °C다. [AIM Sn63/Pb37 웹판](https://www.aimsolder.com/products/sn63-pb37-leaded-solder-alloy/)은 183 °C다.
- **사용자 가설 및 판단** 외부가 Sn63/Pb37이고 내부가 SAC305라면 외부가 녹고 내부는 고상으로 남는 조건이 가능하다. 두 합금의 실제 조성과 온도는 확인되지 않았다. [동일 기종 사례](#c42-qs5100-snpb)에서 설정 210 °C일 때 기판 근처가 219 °C였지만 모듈 내부 실측은 아니다. 기존 U10의 두 번째 리플로를 승인된 공정으로 해석하지 않는다. 사용자 결정은 미정이다.

<a id="c42-u10-materials"></a>
### C42 · U10 내부 접합부의 무연납 사용 여부

- **확인 자료** C42 PCB·실장표의 [SE868SYD160T001000](https://www.digikey.com/en/products/detail/telit-cinterion/SE868SYD160T001000/28167359)은 SE868SY-D다. [Telit 제품 개요 2024-10, 2쪽](https://www.telit.com/wp-content/uploads/2024/10/TC_SE868SY-D_Product_Brief.pdf#page=2)에 RoHS 준수가 명시된다. [EU 2011/65/EU 2026-07-01 통합본 부속서 II·III](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A02011L0065-20260701)는 균질 재료별 납 0.1% 한도와 용도별 예외를 구분한다.
- **사례와 한계** [AIM SN100C 제품자료, 웹판](https://www.aimsolder.com/products/sn100c-lead-free-solder-alloy/)는 은을 쓰지 않는 무연납의 예다. U10에 사용된 합금이라는 뜻은 아니다. [1VV0301705 Rev.5, 29·32~33쪽](https://manualzz.com/doc/77923850/telit-wireless-solutions-se868sy-d-hw-design-manual)은 외부 실장 조건을 다룬다. [Telit 다운로드 목록](https://www.telit.com/se868sy-d-download-zone/)의 제품군 Rev.17 본문 및 이 품번 내부 솔더 성분표는 확인하지 못했다.
- **검토 판단** 통상 내부 SMT 접합에 무연납을 사용했을 가능성이 높다. 은 함유 여부와 고상선은 미상이다. 내부가 SAC305라는 가정으로 저온 2차 리플로를 허용할 근거는 없다. 사용자 결정이나 설계 변경은 없다.

<a id="c42-u10-peak"></a>
### C42 · 모듈별 피크와 리플로 횟수

- **원문** [Telit 1VV0301705 Rev.5, 33쪽 표 26과 경고](https://manualzz.com/doc/77923850/telit-wireless-solutions-se868sy-d-hw-design-manual)는 완성 모듈의 사용자 기판 실장 시 윗면 무연 피크 240~245 °C와 1회를 별도로 규정한다. [U1 RAK3112](https://docs.rakwireless.com/product-categories/wisduo/rak3112-module/datasheet/#recommended-reflow-profile)와 [비교용 RAK3172](https://docs.rakwireless.com/product-categories/wisduo/rak3172-module/datasheet/#recommended-reflow-profile)의 웹판 Recommended Reflow Profile은 각각 230~250 °C 피크, 220 °C 초과 30~60초이며 이 항목에는 횟수 명시가 없다.
- **다른 제품 사례** [Telit BL871E2-HI Rev.3, 63쪽](https://atoma.spb.ru/sites/default/files/documents/telit_bl871e2-hi_hardware_user_guide_r3.pdf#page=63)은 뒤집힌 상태에서 내부 부품이 이탈할 위험을 언급한다. SE868SY-D의 제한 사유로 단정하지 않는다.
- **조립 판단** 모듈 생산 공정은 고객 기판 실장 이전이다. 이미 열풍으로 외부 접합을 리플로한 U10의 오븐 재리플로는 두 번째 공정으로 본다. 피크 상한만으로 반복 횟수나 저온 예외를 추정하지 않는다.

<a id="c42-u10-kapton"></a>
### C42 · U10 금속 덮개 위 캡톤과 리플로 횟수

- **원문과 시험 사례** [Telit 1VV0301705 Rev.5 33쪽 표 26 직후](https://manualzz.com/doc/77923850/telit-wireless-solutions-se868sy-d-hw-design-manual)에는 한 번의 리플로만 명시된다. [IPC 공개 비교 시험 11쪽](https://www.ipc.org/system/files/technical_resource/E38%26S17-02%20-%20Bob%20Wettermann.pdf#page=11)과 [Circuits Assembly 웹판 결론](https://www.circuitsassembly.com/ca/editorial/menu-features/24290-rework-1410.html)에서 주변 부품의 차열 성능은 캡톤 단독이 비교 재료 중 가장 낮았다. 해당 시험은 QS-5100 내부의 U10 측정이 아니다.
- **조립 판단** 캡톤을 덮어도 PCB와 패드를 통한 열전달이 남는다. 저온·유연납·캡톤에 대해 이 판본에서 2회차 허용 문구를 확인하지 못했다. 이 제한만으로 두 번째 가열 때 반드시 고장 난다고 결론 내릴 수는 없다.

### C42 · GNSS UART 직렬저항과 첫 부팅 순서

- **원문** [C42 메인 회로도 1장](../../sailing_device_main.kicad_sch)의 R105·108·109·110 설계 메모와 [GNSS 호스트 시트](../../sheets/gnss_host.kicad_sch), [코치 실장표](C42/main-Coach_I2C.csv), [조립 가이드 12단계 15쪽 및 33단계 39쪽](C42/C42-hand-assembly.pdf#page=39)을 대조했다.
- **적용 사례** U1.7에서 U12.11로 가는 선은 R105 499 Ω과 R108 0 Ω을 지난다. U12.13에서 U1.6으로 가는 선은 R109 1 kΩ을 지난다. R110 499 Ω은 J1.4로 나가는 별도 분기다. USB는 U1.2·3과 R103·104를 쓴다.
- **설계 판단과 안내 정정** R109를 분리하면 GNSS 쪽 수신 신호원이 MCU에서 분리된다. 실장 중에는 잘못된 동시 구동 시 전류를 제한하는 효과가 있다. 1 kΩ 선정 계산은 확인되지 않았다. J1 외부 UART를 쓰려면 반드시 전원을 끄고 R108·109를 모두 분리한다. 33단계까지 개방하는 순서는 분리 시험을 위한 것으로 USB 부팅의 전기적 필수 조건은 아니다.
- **사용자 논의** USB로 개발할 시제품에서 두 저항을 12단계에 함께 붙이는 방법을 논의했다. 실물 실장 완료는 확인 전이며 조립 가이드와 CAD는 변경하지 않았다. [후속 결정](#c42-series-470)에 따라 두 보드 모두 GPS를 처음부터 연결한다.

- **R109 대체 검토 근거** [ESP32-S3 Series Datasheet v2.2 22·65쪽](../sources/ui-can-2026-12-06/ESP32-S3.pdf#page=65)의 GPIO44 U0RXD와 표 5-4, [TI SN74AXC4T245 제품 사양 웹판](https://www.ti.com/product/SN74AXC4T245)의 푸시풀 출력 및 C42 코치 실장표를 대조했다.
- **시제품 적용 판단** GPIO44를 수신 입력으로 쓰고 J1에 외부 송신기를 연결하지 않는 조건에서 R109에 R105·110과 같은 ERJ-3EKF4990V 499 Ω 사용 가능으로 판단한다. J1에 잘못 연결한 두 출력이 서로 반대로 구동되는 경우 3.3 V 차이와 직렬 저항만 가정한 전류는 3.3 V / (1 kΩ + 499 Ω) ≈ 2.2 mA에서 3.3 V / (499 Ω + 499 Ω) ≈ 3.3 mA로 증가한다. 동시 구동을 허용하지 않는다. 사용자 대체 문의이며 실제 실장 및 통신은 미확인이다. 원본과 실장표는 1 kΩ 유지.

- **R109 0 Ω 직결 문의** 위 C42 1·11·12장과 ESP32-S3 v2.2 22·65쪽 및 TI SN74AXC4T245 자료를 적용했다. U12.13은 GNSS 송신을 메인 전원 레벨로 변환한 출력이므로 U1.6 GPIO44를 RX 입력으로 유지하고 J1 외부 송신기가 분리된 조건에서 논리 레벨상 0 Ω 직결도 가능하다. U1.7 GPIO43 TX 출력과 U12.13을 연결하면 출력끼리 경합할 수 있다. R109를 0 Ω으로 대체하면 R110은 J1 쪽에만 있어 GPIO44 출력 오설정에 대한 직렬 전류 제한이 사라진다. 파형과 동작 미검증이며 대체 확정이나 원본 변경은 없다.

<a id="c42-r109-499"></a>
### C42 · GNSS 수신 직렬저항 R109 변경 결정 · 2026-12-27

- **원문 및 적용 사례** C42 회로도 1·12장과 [코치 실장표](C42/main-Coach_I2C.csv)에서 U12.13 → R109 → U1.6(GPIO44) 경로의 현행값은 1 kΩ이다. 위의 499 Ω 대체 검토와 같은 조건이다.
- **사용자 결정** 다음 개정에서 R109를 **499 Ω**으로 변경한다. R105·R110과 같은 Panasonic `ERJ-3EKF4990V`(0603, ±1%)를 적용한다. R108은 0 Ω을 유지한다.
- **반영 상태** [다음 개정 대기 목록](pending-changes.md#c42-r109-499)에 등록했다. 원본 회로도·PCB·실장표·조립 가이드는 아직 변경하지 않았다. 실물의 저항값 및 GNSS 수신 확인은 별도다.
- **후속 변경** [470 Ω 통일 결정](#c42-series-470)이 위 499 Ω 계획을 대체한다.

### C42 · U.FL 세 곳과 BMP581의 실물 갈색 영역 · 2026-12-27

- **원문** [Hirose U.FL 2025년 8월판 12쪽](../sources/expansion-selection-20261208/hirose-ufl.pdf#page=12)은 중앙 도전 배선을 금지한다. 오른쪽 금속 마스크 치수는 스텐실용이다. [KiCad 라이브러리 변경 제안 3317, 2023-10-18](https://gitlab.com/kicad/libraries/kicad-footprints/-/merge_requests/3317)은 호환 I-PEX MHF I의 도면도 근거로 중앙 솔더마스크 개구를 추가했다. [I-PEX 20279C33 4쪽 주 4](https://www.i-pex.com/sites/default/files/downloads/pdf/2D_MHF_I_RECEPTACLE_20279C33.pdf#page=4)는 중앙 접지·신호·레지스트를 제외한다. [Bosch BST-BMP581-DS004-13 69쪽 §8.2](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp581-ds004.pdf#page=69)는 센서 하부 마스크 접촉에 따른 성능 영향을 경고한다.
- **적용 사례** C42 발주 ZIP SailingAnalyzer-C42-100x78-4L-fbaf7917.zip의 앞면 동박·마스크·실크·페이스트, 동일 보드와 라이브러리 및 코치 실장표를 대조했다. J10·14·15는 U.FL-R-SMT-1(80)이며 [원본 풋프린트](../../libs/3dmodels/source/expansion-20261208/U.FL_Hirose_U.FL-R-SMT-1_Vertical.kicad_mod)의 2.09 × 1.88 mm 개구를 [프로젝트 패턴](../../libs/sailing_device_reference.pretty/U.FL_Hirose_U.FL-R-SMT-1_ManufacturerPaste.kicad_mod)에서 1.95 × 1.60 mm로 축소해 패드 세 곳과 각각 0.15 mm 간격을 남겼다. J10은 90도 회전이다. [C38 당시 변경 기록](C38/routing-08/README.md). U30은 2.20 × 2.20 mm 마스크 개구 하나와 동박 패드·페이스트 각 10개다.
- **조립 판단** 세 U.FL은 중앙에 전면 동박이 없고 U30은 패드 사이 녹색 마스크가 없으며 일부 인출 배선이 노출돼 있다. U30은 손으로 납을 미리 올릴 때 인출 배선으로 퍼지는 양에 유의한다. 갈색 영역은 납을 채우는 곳이 아니다. 실물 색이나 납땜 상태 자체는 사진으로 판정하지 않았다. 사용자 문의에 따른 확인이며 설계 변경은 없다.
- **기계적 간섭에 대한 비교 근거** [I-PEX MHF-SW23 HIM-13004-04EN Rev.4, 3쪽 그림 4·5](https://www.i-pex.com/sites/default/files/downloads/pdf/MANUAL_MHF-SW23_HIM-13004-04EN.pdf#page=3)는 커넥터 밑의 동박·솔더마스크가 하우징과 간섭하면 실장 불량이 생길 수 있다고 설명한다. SW23은 다른 모델이다. 우리 U.FL의 중앙 개구는 위 KiCad와 MHF I 도면에 따른 처리이며, 밑면 높이 여유 확보는 설계상 해석이다. 히로세가 직접 명시한 마스크 제거 사유나 우리 보드의 실측 결과로 간주하지 않는다.

#### C42 부품 하부 솔더마스크의 설계 출처와 공개 사례

- **원문과 이력** 위 KiCad 변경 제안 3317은 I-PEX 20279C31을 참조했고 후속 도면 20279C33의 4쪽 주 4에도 접지·신호와 레지스트 제외가 명시돼 있다. 우리 프로젝트 보관 원본 58–68행과 초기 283886a, 수정 a6f4e70의 같은 중앙 F.Mask 사각형 식별자를 대조했다. [초기 실장 패턴 선정](expansion-selection.md#L142), [제조 여유 검토](C38/routing-review.md#L20), [수정 결과](C38/routing-08/README.md#L69). 배선 금지와 마스크 개구는 독립된 설정이다. 원본의 개구를 유지하다가 패드 옆 마스크 띠를 0.15 mm 확보하기 위해 개구를 줄였다.
- **같은 품번** [OpenRX-Lite J1](https://github.com/OpenDrone-hw/OpenRX-Lite-UFL/blob/952951c144d984b7ab4470ff31bbfd808c49d2b0/hardware/OpenRX-Lite-UFL.kicad_pcb#L4553-L4586) 및 [ESP32-P4-CAM J4](https://github.com/momszx/esp32-p4-cam/blob/a3621f5866a40b4c0927dc1460e51042e3f94a5a/kicad/MAIN/ESP32-P4-CAM-MAIN.kicad_pcb#L18116-L18229)는 U.FL-R-SMT-1(80)이고 두 설계 모두 KiCad 계열의 2.09 × 1.88 mm 중앙 개구를 사용했다. [J4 뒷면 마스크 거버](https://github.com/momszx/esp32-p4-cam/blob/a3621f5866a40b4c0927dc1460e51042e3f94a5a/kicad/MAIN/fab/gerber/ESP32-P4-CAM-MAIN-B_Mask.gbs#L58-L65)의 회전된 직사각형도 일치한다.
- **다른 U.FL 사례** [SparkFun ZED-X20P J10 기판](https://github.com/sparkfun/SparkFun_GNSS_ZED-X20P/blob/2a6ac010d52d38c1b80ea2da925fffd7c51fc211/Hardware/SparkFun_GNSS_ZED-X20P.kicad_pcb#L10163-L10230) 및 [제작용 마스크 거버](https://github.com/sparkfun/SparkFun_GNSS_ZED-X20P/blob/2a6ac010d52d38c1b80ea2da925fffd7c51fc211/Hardware/Production/SparkFun_GNSS_ZED-X20P_panelized.GTS#L2185-L2191), [Adafruit Ultimate GPS USB-C](https://github.com/adafruit/Adafruit-Ultimate-GPS/blob/70430c1240b49c1e054f1edee84ad0b5ec8ebe56/Adafruit%20Ultimate%20GPS%20USB-C.brd#L240-L260), [SparkFun ZED-F9R v1.2](https://github.com/sparkfun/SparkFun_GPS_Dead_Reckoning_ZED-F9R/blob/5f9ddc4a2083e7c8417bacd10507f2a6bb518ed1/Hardware/UFL/SparkFun_ZED-F9R_v12_uFL.brd#L1525-L1553)는 중앙 동박을 제한하고 마스크를 남긴다. 우리와 동일한 구매 품번으로 단정하지 않는다.
- **BMP581 적용 사례** [SparkFun Qwiic 1×1 마스크 거버](https://github.com/sparkfun/SparkFun_Qwiic_Pressure_Sensor_BMP581/blob/6930241063938e0c3a6b49960bbec4178cf310d6/Hardware/Qwiic%201x1/SparkFun_Pressure_Sensor_BMP581_Qwiic.GTS#L351-L404), [Micro 마스크 거버](https://github.com/sparkfun/SparkFun_Qwiic_Pressure_Sensor_BMP581/blob/6930241063938e0c3a6b49960bbec4178cf310d6/Hardware/Qwiic%20Micro/SparkFun_Pressure_Sensor_BMP581_Qwiic_Micro.GTS#L135-L189), [Adafruit Rev B 패턴](https://github.com/adafruit/Adafruit-BMP5xx-Temperature-and-Pressure-Sensor-PCB/blob/0d42329e09e19452f154789a3a77a89a8873e5c7/Adafruit%20BMP581%20Temperature%20and%20Pressure%20Sensor%20rev%20B.brd#L4137-L4165)과 [실제 IC1 지정](https://github.com/adafruit/Adafruit-BMP5xx-Temperature-and-Pressure-Sensor-PCB/blob/0d42329e09e19452f154789a3a77a89a8873e5c7/Adafruit%20BMP581%20Temperature%20and%20Pressure%20Sensor%20rev%20B.brd#L14242)은 패드별로 마스크를 열고 중앙에는 남긴다. C42 U30은 위 Bosch 69쪽 권고에 따라 하부 전체를 연다.
- **판단과 결정** 공개 설계는 이번 비교용이다. 당시 이 보드들을 참조했다는 기록은 없다. 히로세가 중앙 마스크 제거를 의무화했다거나 두 방식의 수율에 차이가 있음을 뜻하지 않는다. 사례 확인 요청이며 회로·PCB·실장 변경 결정은 없다.
- **설치본 비교** KiCad 10.0.8 Connector_Coaxial.pretty 안의 U.FL 두 항목을 대조했다. U.FL_Hirose_U.FL-R-SMT-1_Vertical.kicad_mod 58–68행에 별도 F.Mask 개구가 있고 328–352행의 동박 제약과 독립적이다. 프로젝트 보관 원본과 파일이 일치한다. U.FL_Molex_MCRF_73412-0110_Vertical.kicad_mod 323–350행은 패드 4개에만 마스크를 열며 중앙에는 별도 개구가 없다. 풋프린트별 차이이며 핀 패턴 상호 호환 판단이 아니다. [C38 표준 검토표](C38/standards-review.md#L86)와 [제작 항목](C38/standards-review.md#L44)을 대조한 결과 국제표준을 직접 근거로 중앙을 개방했다고 볼 기록은 없다. 변경 결정 없음.
- **원작자의 직접 설명과 정정** [2025-10-05 KiCad U.FL 풋프린트 기여자 답변](https://gitlab.com/kicad/libraries/kicad-footprints/-/issues/2705#note_2799208506)은 레지스트를 제외하는 도면과 고주파 성능에 미칠 수 있는 영향을 근거로 들었다. 도면은 [원 변경 기록](https://gitlab.com/kicad/libraries/kicad-footprints/-/merge_requests/3317)에서 인용한 호환 I-PEX MHF I 자료다. [2025-05-16 포럼 8번 글](https://forum.kicad.info/t/is-the-footprint-for-a-u-fl-antenna-connector-supposed-to-look-like-this/61181/8)의 들뜸 방지는 추정이다. 우리 제품의 RF 특성 개선이나 히로세의 의무 조건을 입증하지 않는다.
- **적용 사례** [2025-10-07 최초 쇼트 제보자 정정](https://gitlab.com/kicad/libraries/kicad-footprints/-/issues/2705#note_2803003163)에 따르면 8층 기판에서 금지 영역을 삭제하고 마스크 개구를 유지해 실장면 동박이 드러났다. [후속 변경 4418](https://gitlab.com/kicad/libraries/kicad-footprints/-/merge_requests/4418)은 동박 금지 적용 층을 실장면으로 한정했다. C42의 J10·14·15는 중앙 개구에 앞면 동박이 없어 그 제보와 조건이 다르다. 사용자 요청은 사례 조사이며 설계 변경 결정은 없다.

<a id="c42-rc-parts-consolidation"></a>
### C42 · 저항과 커패시터 구매 품번 통합 검토 요청

- **적용 사례** [코치보트 I²C 실장표](C42/main-Coach_I2C.csv) 9·67행의 C4와 C77은 1 µF 0603이지만 서로 다른 품번이다. C4는 리셋 회로에, C77은 주 전원과 접지 사이에 연결된다. 동일 명목값의 비교 사례로만 남긴다.
- **사용자 결정** 다음 개정에서 기능상 허용되는 비슷한 값과 상위 정격 부품의 공용화를 검토하도록 [대기 목록](pending-changes.md#c42-rc-parts-consolidation)에 기록한다. 지금은 설계·조립·구매에 반영하지 않는다. 이번 요청으로 개별 대체를 승인한 것은 아니다. 앞서 별도로 확정한 R109 변경은 유지한다.

### C42 · R121·R122 499 Ω 공용 가능성 문의

- **원문과 적용** [ESP32-S3 v2.2 65쪽 표 5-4](../sources/ui-can-2026-12-06/ESP32-S3.pdf#page=65), [코치 실장표](C42/main-Coach_I2C.csv) 및 C42 회로 대조. R121은 GPIO42에서 D1으로 가는 470 Ω, R122는 J1.5에서 U1.24 GPIO0으로 가는 1 kΩ이며 R2는 10 kΩ 풀업이다.
- **검토** R121을 499 Ω으로 쓰면 동일 순방향 전압 가정에서 전류가 약 5.8% 줄어든다. R2 유지, J1.5는 접지 또는 개방만 사용, GPIO0은 부트 입력으로 사용한다. 내부 풀업 전형 45 kΩ과 R2 병렬을 가정하면 3.4 V에서 499 Ω으로 접지 시 약 0.20 V로 LOW 상한 0.85 V보다 낮다. 출력 충돌 시 전류 제한 여유는 줄어든다. 두 자리 모두 시제품 조건부 대체 가능성 검토이며 실측 및 설계 변경 결정 없음.

<a id="c42-r121-r122-499"></a>
- **후속 사용자 결정** 위 검토 후 R121(470 Ω)과 R122(1 kΩ)를 다음 개정에서 각각 499 Ω으로 변경하기로 확정했다. [업데이트 대기 목록](pending-changes.md#c42-r121-r122-499)에 등록했다. 기존 설계와 실장표는 유지하며 실측은 아직 하지 않았다.
- **후속 변경** [470 Ω 통일 결정](#c42-series-470)이 위 499 Ω 계획을 대체한다.

### C42 · U.FL 탈착 내구성

- **원문** [Hirose U.FL-R-SMT-1(80) 공식 사양, 2026-09-04 웹판](https://www.hirose.com/product/p/CL0331-0472-2-80) Mating/Unmating Cycles 30. [U.FL 카탈로그 2025년 8월판 4쪽](../sources/expansion-selection-20261208/hirose-ufl.pdf#page=4)도 30회 후 접촉 저항 기준을 명시한다.
- **적용·판단** C42 J10·J14·J15 각각 체결과 분리 한 쌍을 1회로 본다. 정격을 넘기는 즉시 고장 난다는 뜻은 아니다. 반복 탈착은 외부 패널 쪽에서 하는 것을 권장한다. 변경 결정 없음.
- **반복 탈착용 후보** Amphenol RF 웹판 제품 사양(판본·쪽수 없음)에서 [908-22106 MMCX](https://www.amphenolrf.com/part/908-22106)는 푸시온, [132134 SMA](https://www.amphenolrf.com/part/132134)는 나사 체결, 모두 수직 스루홀 50 Ω 잭으로 최소 500회다. [디지키 MMCX](https://www.digikey.kr/ko/products/detail/amphenol-rf/908-22106/2643383). 향후 소형 보드에서 자주 분리하는 용도에는 MMCX가 후보이며 현재 U.FL 자리 및 케이블과 직접 호환되지 않는다. 재설계·선정·구매 결정 없음.

### C42 · BNO086의 보조·호스트 I²C 풀업과 대기 전류

- **원문** [CEVA BNO08X 1000-3927 v1.17 13~14쪽 그림 1-11과 주 7·8, 33·46쪽](../sources/selected-parts-2026-12-06/BNO08X-v1.17.pdf#page=13)은 두 버스 모두 2.2 kΩ을 예시한다. 호스트의 일반 범위는 2~4 kΩ이며 보조 버스는 리셋 중 탐색하므로 센서가 없어도 풀업한다. [TI SLVA689A 3쪽](https://www.ti.com/lit/an/slva689/slva689.pdf#page=3)은 상승 시간과 정전용량에 따른 저항 상한을 설명한다.
- **적용과 검토** C42 코치 I²C 실장표와 회로에서 R6·7은 U2.16·15 보조 SDA·SCL, R8·9는 U2.19·20과 U1.39·40을 연결하는 호스트 SCL·SDA로 모두 2.2 kΩ이다. 3.4 V에서 선 하나가 0 V일 때 약 1.55 mA, 3.3 kΩ 가정 시 1.03 mA다. HIGH가 전원과 같을 때 저항의 직류 전류는 0이다. 실제 대기 중 선 상태와 기동·상승 시간은 미측정이다. 저전력 검토 문의이며 값 변경 결정은 없다.
- **보조 버스 풀업 재확인** [CEVA 1000-3927 v1.17 14쪽 7·8항](https://www.ceva-ip.com/wp-content/uploads/BNO080_085-Datasheet.pdf#page=14)에서 2~4 kΩ은 호스트 19·20번 핀에만 제시한 일반 범위다. 보조 15·16번 핀에는 고정 저항값이나 별도의 강한 풀업 요구가 없다. [SparkFun BNO086 Qwiic v10 1쪽](../sources/selected-parts-2026-12-06/SparkFun-BNO086-schematic-v10.pdf)에서 보조 R9·10은 4.7 kΩ이고 호스트 R12·13은 2.2 kΩ이다. C42 R6·7의 4.7 kΩ은 기동 및 상승 시간 확인이 필요한 시험 후보로만 본다. 대기 중 HIGH가 유지되면 절전 이득은 미미하므로 현재 2.2 kΩ 유지 권고. 변경 결정 없음.
- **보조 버스 전기 사양 재검토** [CEVA 1000-3927 v1.17 45~46쪽 그림 6-3·6-4](../sources/selected-parts-2026-12-06/BNO08X-v1.17.pdf#page=46), [Bosch BMF055 rev.0.4 7·14·16쪽](../sources/selected-parts-2026-12-06/BMF055-rev04.pdf#page=7). 3.4 V에서 VIH(min)=1.87 V, VIL(max)=1.02 V. CEVA는 보조 핀의 슬립 상태, 개별 누설·핀 용량과 외부 풀업 저항 상한을 명시하지 않는다. [SAM D20 DS60001504E 565쪽 표 32-14](https://ww1.microchip.com/downloads/en/DeviceDoc/SAM-D20-Family-Data-Sheet-DS60001504E.pdf#page=565)의 20~60 kΩ은 내부 풀업·풀다운 사양으로 외부 저항 기준으로 쓰지 않는다.
- **적용과 판단** C42 회로와 Coach_I2C 실장표 및 PCB에서 R6–U2.16 SDA 2.77 mm, R7–U2.15 SCL 3.36 mm이며 각각 칩 한 핀만 붙는다. [NXP UM10204 Rev.7.0 43~44·53쪽](https://www.nxp.com/docs/en/user-guide/UM10204.pdf#page=43)의 한 핀 입력전류 10 µA를 가정하면 4.7 kΩ에서 강하 47 mV. 실제 대기전류 보장값은 아니다. [TI SLVA689A 3쪽](https://www.ti.com/lit/an/slva689/slva689.pdf#page=3)의 tr=0.8473·Rp·Cb로 Fast-mode 300 ns 기준 4.7 kΩ은 선당 75.3 pF(저항 +1%에서 74.6 pF), 10 kΩ은 35.4 pF까지다. SparkFun과 같은 R6·7 각 4.7 kΩ을 저전력 시제품 시험 후보로 권한다. R8·9는 기존 2.2 kΩ 유지. 기동 시 상승 시간·반복 리셋·딥슬립 전류 미측정. HIGH 유지 시 절전 이득은 미미하다. 사용자 변경 결정 없음.
- **R6·7 선정 기록 및 SparkFun 원본 대조** [초기 설계 기록](support-circuits.md#L256)은 CEVA 데이터시트와 EVB를 인용해 2.2 kΩ을 기재했고 당시 기판 용량 계산은 찾지 못했다. [SparkFun v10 도면 1쪽](../sources/selected-parts-2026-12-06/SparkFun-BNO086-schematic-v10.pdf) 및 [EAGLE 회로 원본](../sources/selected-parts-2026-12-06/SparkFun_VR_IMU_Breakout_BNO086_QWIIC.sch)에서 16번 S_SDA–R9, 15번 S_SCL–R10은 각각 4.7 kΩ으로 3.3 V에 연결하며 다른 부하는 없다. 19번 호스트 SCL–R12, 20번 호스트 SDA–R13은 각각 2.2 kΩ과 I2C 점퍼를 거쳐 3.3 V로 간다. TI SLVA689A 2~3쪽의 3 mA·0.4 V 기준에 3.4 V를 적용하면 하한 1 kΩ, 300 ns 상한에서 20·50 pF 가정 시 각각 17.7·7.1 kΩ이 상한이다. 이 용량은 계산 예시이고 실측이 아니다. 변경 결정 없음.

<a id="c42-r6-r7-4k7"></a>

- **사용자 결정 · 다음 개정 확정** 위 검토에 이어 BNO086 보조 풀업 R6(ENV_SDA)·R7(ENV_SCL)을 각각 2.2 kΩ에서 4.7 kΩ으로 변경하기로 했다. 호스트 R8·R9는 각 2.2 kΩ 유지. 앞선 시험 후보 상태를 갱신한다. 현행 설계와 실장표에는 적용하지 않았고 절전 효과는 미측정이다. [다음 개정 대기 목록](pending-changes.md#c42-r6-r7-4k7)

### C42 · 앞면 집중 실장의 면적 및 배선 예비 검토

- **원본·방법** [C42 통합 기판](../../sailing_device_main.kicad_pcb) 100 × 78 mm 4층, [코치 I²C 실장표](C42/main-Coach_I2C.csv), [현재 설계 검증 요약](C42/README.md). 원본 CAD·CSV는 쪽수 없음. 회전 반영한 부품별 CrtYd 외접 사각형을 합산했다. 코치 표상 앞 114곳 2,603.3 mm²와 뒤 77곳 921.3 mm²의 합은 한 면의 약 45.2%다. 선택 자리·고정홀·로고·시험점 등 249곳 전부는 4,368.5 mm²로 약 56.0%다. 구리 직선 배선 합은 앞 약 1,876 mm, 뒤 약 1,738 mm, In1 0 mm, In2 약 40 mm다. 면 채움은 이 길이에 포함하지 않았다.
- **판단** 뒷면을 같은 좌표에서 앞면으로 투영하면 J9와 U20, U3와 BZ1, U12와 U10의 배치 경계 등이 겹친다. 재배치가 필요하다. 기존 4층에서 뒷면을 배선용으로 활용하는 안도 가능성은 있다. 외곽과 선택 자리를 모두 유지하면서 앞면을 밀집시키려면 6층을 우선 검토한다. 추가 신호층을 이용해 배선용 간격을 줄이되 안테나 금지 영역, NMEA 절연, 부품 조립·카드 삽입 공간은 별도 확보한다. 면적 합은 배치·배선 성공을 보장하지 않는다. 실배치·재배선·DRC 미수행. 층수와 설계 변경에 대한 사용자 결정 없음.

<a id="c42-schematic-visible-connections"></a>
### C42 · 회로도 연결 표시 방식

- **사용자 결정** 다음 개정에서 저항을 관련 핀 옆에 배치하고 배선과 접속점을 그려 신호의 시작·분기·도착이 보이게 한다. 같은 회로를 라벨만으로 분리하지 않는다. [업그레이드 목록](pending-changes.md#c42-schematic-visible-connections)
- **적용 예시** C42 회로 연결과 [코치보트 I²C 실장표](C42/main-Coach_I2C.csv) 기준으로 U15.19(P16)에서 U29.2로 가는 선에 R83이 GND로 분기하고, U15.8(P04)에 코치보트용 R106이 GND로 연결된다. GNSS 수신선에서는 U12.13에서 R109를 거친 선과 J1.4에서 R110을 거친 선이 U1.6에서 합쳐진다. 이 접속점과 R105·R108 사이 J1.3 송신 분기를 각각 그림에 드러낸다. 이번 결정은 도면 표현에 한하며 현재 회로도·PCB·실장표는 변경하지 않는다.

<a id="c42-r83-r106-silk"></a>
### C42 · U15 근처 뒷면 참조번호 식별 개선

- **현상과 대조** [C42 PCB](../../sailing_device_main.kicad_pcb) 9457184d의 뒷면 실크와 배선을 USB 입구가 아래로 향하는 실물 방향으로 비교했다. 뒷면 좌상단 기준 R83 중심은 (26.00, 31.25) mm, R106은 (29.00, 31.25) mm다. R83 글자가 R106 오른쪽에 있어 잘못 읽기 쉽다. U15.19와 이어진 왼쪽은 R83 100 kΩ, U15.8과 이어진 오른쪽은 코치보트용 R106 10 kΩ이다.
- **사용자 결정** [다음 개정](pending-changes.md#c42-r83-r106-silk)에서 뒷면 실크 위치를 수정한다. 회로도 연결 표시 개선과 별개다. 현재 PCB와 거버는 유지한다.

### C42 · 외부 버튼을 길게 눌러 MCU 응답 없이 주 전원 재시작

- **원문** [TI TPS342x SBVS211B 1·5·9·11쪽](https://www.ti.com/lit/ds/symlink/tps3422.pdf#page=11)에서 버튼 하나는 TPS3422EG, 두 개 동시 입력은 TPS3421EG다. TS를 GND로 두면 감지 시간 6~9초(전형 7.5초), 오픈드레인 LOW 출력 320~480 ms(전형 400 ms)다. [TPL5010 SNAS651A 4·10~11쪽](https://www.ti.com/lit/ds/symlink/tpl5010.pdf#page=11)의 6번 출력도 오픈드레인이다. 3번 DELAY/M_RST는 HIGH로 수동 리셋하는 입력으로 수 초간 길게 누르는 동작을 자체 판별하지 않는다. [TPS22918 SLVSD76C 3·12~13쪽](https://www.ti.com/lit/ds/symlink/tps22918.pdf#page=3) 3번 ON은 HIGH일 때 켜진다.
- **현 회로·검토안** C42 J3·J4는 MCU 입력으로만 가며 U26.3에는 R111이 연결된다. 다음 설계 후보로 상시 전원에서 구동하는 TPS3422EG의 저활성 출력을 R113이 풀업하는 SYS_ON(U27.3)에 연결하고 U26.6에서 R114를 거치는 자동 복구 경로를 유지할 수 있다. 버튼 짧은 입력은 전원을 끊지 않는다. U27 뒤 주 전원만 재기동하며 U8·상시 전원은 남는다. 기존 버튼 공유 시 MCU·ESD 경로 역급전, 전원 차단 중 입력 상태, 주 전원 완전 방전 및 재시동을 별도 검증한다. 펌웨어 검증 전에는 R114를 비운다.
- **사용자 요구와 상태** MCU가 멈췄을 때 외부 버튼을 길게 눌러 수동 복구하는 방법을 문의했다. 워치독 유지 방향이며 추가 부품 선정과 설계 변경은 미확정이다.

#### C42 · 길게 누르는 버튼의 공개 적용 사례

- **원문과 적용 사례** [MIKROE Button 4 Click](https://www.mikroe.com/button-4-click)은 위 TI TPS3422 계열을 사용한다. 앞서 기재한 7.5초와 400 ms는 EG형 TS=GND 조건이다. [ST STM6519 DocID022111 Rev 7 1·20~21쪽](https://www.st.com/resource/en/datasheet/stm6519.pdf#page=21)과 [DevPocket Rev.2 개발 기록](https://hackaday.io/project/205584/logs?sort=oldest)을 대조했다. STM6519AHARUB6F는 전형 4초 뒤부터 버튼을 놓을 때까지 리셋을 유지한다. 이 공개 기기는 MCU 리셋에 사용한다.
- **전원 제어 사례** [Nordic nPM1300 EK 공식 예제, SDK main README](https://github.com/nrfconnect/sdk-nrf/blob/main/samples/pmic/native/npm13xx_one_button/README.rst)는 10초를 넘겨 누르면 PMIC와 그 출력 부하의 전원을 재시작한다. [Toradex Colibri 평가보드 기술지원 답변](https://community.toradex.com/t/power-off-and-power-on-via-button-the-imx6ull-module/17159)은 LTC2954를 사용해 전원을 켜고 끄며 INT와 KILL을 프로세서에서 제어하지 않는다. [PineTab 회로도 v1.2 6쪽](https://files.pine64.org/doc/PineTab/PineTab%20Schematic%20v1.2-20191125.pdf#page=6)의 AXP803과 [공식 복구 절차](https://pine64.org/documentation/PineTab/Tips_and_tricks/)도 확인했다. 태블릿은 7~8초 눌러 끈 후 3초 기다렸다가 다시 눌러 켠다.
- **설계 판단·사용자 결정** 공개 사례는 보급 순위 근거로 사용하지 않는다. 계속 누른 채 자동 복귀해야 한다면 기존 워치독과 U27을 유지하고 정해진 폭의 펄스를 내는 TI 후보가 적합하다. 휴대폰은 비교 대상에서 제외했다. 채택 결정과 회로 변경은 없다.

#### C42 · 긴 버튼 입력과 워치독을 모두 지원하는 부품 비교

- **원문** [X-Powers AXP2101 SWcharge V1.0 1·28·30~31쪽](https://files.waveshare.com/wiki/common/X-power-AXP2101_SWcharge_V1.0.pdf#page=28) QFN-40 5×5 mm. REG22[1:0]·27의 버튼 장시간 입력(4·6·8·10초) 재시작과 REG18·19의 워치독(1~128초, 2배 간격) 재시작을 별도 설정한다. REG19[5:4]=11일 때 DC/DC와 LDO 전원을 재투입한다. 초기 설정과 주기적 서비스가 필요하다.
- **적용 사례** AXP2101은 [LILYGO T-Beam Supreme](https://wiki.lilygo.cc/products/t-beam-series/t-beam-supreme/)의 DC1 ESP32-S3, ALDO3 무선부, ALDO4 GPS, BLDO1 SD용이다. GPS 백업은 배터리에서 따로 공급한다. [T-Beam 1W](https://wiki.lilygo.cc/products/t-beam-series/t-beam-1w/), [T-Watch S3](https://wiki.lilygo.cc/products/t-watch-series/t-watch-s3/), M5Stack [CoreS3](https://docs.m5stack.com/en/core/CoreS3)·[Core2 v1.1](https://docs.m5stack.com/en/core/Core2_v1.1), [Waveshare ESP32-S3-Touch-AMOLED-2.16](https://docs.waveshare.com/ESP32-S3-Touch-AMOLED-2.16)도 동일 칩이다. [XPowersLib ESP-IDF 예제](https://github.com/lewisxhe/XPowersLib/blob/master/examples/ESP_IDF_Example/main/port_axp2101.cpp#L1036-L1046)는 4초 워치독을 활성화한다. 전원 재투입 모드 설정은 확인되지 않는다.
- **다른 후보와 적용** [ST STPMIC1 DS12792 Rev 10 1·54~55·59쪽](https://www.st.com/resource/en/datasheet/stpmic1.pdf#page=54) 표 12에서 RREQ_EN 설정 시 긴 버튼과 워치독 만료 양쪽이 모두 전원 재시작 조건이다. [STM32MP15 DK 리눅스 보드 설정](https://kunit.googlesource.com/linux/%2B/refs/heads/torvalds/master/arch/arm/boot/dts/stm32mp15xx-dkx.dtsi)은 버튼 10초, 해당 워치독 비활성이다. [Nordic nPM1300 TIMER 온라인 사양](https://docs.nordicsemi.com/r/bundle/ps_npm1300/page/chapters/core_components/timer/doc/frontpage.html)에도 전원 재시작 선택이 있다. [ZSWatch](https://github.com/ZSWatch/ZSWatch/blob/main/website/docs/getting-started/hardware.md)에서 칩 채택을 확인했다. [ADI LTC2952 Rev B 2·11·18쪽](https://www.analog.com/media/en/technical-documentation/data-sheets/2952fb.pdf#page=11)은 TSSOP-20 선택이 있으나 워치독은 1.6초 전형에 RST 신호만 낸다. [DC1033B 평가보드 1쪽](https://www.analog.com/media/en/technical-documentation/user-guides/dc1033bf.pdf) 사례.
- **설계 판단·사용자 결정** 채택 빈도 순위나 제품별 두 기능 동시 활성화는 확정하지 않는다. C42 U26 TPL5010의 DONE 입력과 U27 TPS22918 전원 경로를 그대로 대체할 수 없다. 전원부 통합 검토 시 부팅 전 워치독 공백, 딥슬립 중 갱신, 전원별 방전 및 재기동을 다시 검증해야 한다. 사용자는 실제 사례 조사를 요청했고 부품 교체는 결정하지 않았다.

#### C42 · 산업용 모듈 적용과 패키지 구분

- **원문** [ADI 기술 문서](https://www.analog.com/en/resources/technical-articles/keep-the-product-working8212microprocessor-supervisors-offer-big-insurance-in-small-packages.html)는 MAX823을 업계 표준 감시 칩으로 소개한다. [MAX823 19-0487 Rev 5 1·4쪽](https://www.analog.com/media/en/technical-documentation/data-sheets/MAX823-MAX825Z.pdf#page=4)의 SOT-23-5, 워치독 1.6초 전형, MR 입력 펄스 1 µs 조건을 확인했다. 일반 수동 리셋 입력만으로는 수 초 누름을 판별할 수 없다. 제조사 표현을 정식 산업 표준이나 판매 순위로 해석하지 않는다.
- **적용 사례** [DH electronics DHCOM STM32MP1 R01 10~11쪽](https://www.dh-electronics.com/fileadmin/user_upload/USM_DHCOM-STM32MP1_R01_2020-07-13.pdf#page=11)과 [Octavo OSD32MP15x 전원 설명](https://octavosystems.com/app_notes/osd32mp1-power-system-overview/)은 STPMIC1A 채택을 명시한다. STM32MP1 계열의 사례이며 두 기능 동시 설정은 미확인이다.
- **추가 후보** [Nordic nPM1304 온라인 사양](https://docs.nordicsemi.com/r/bundle/ps_npm1304/page/keyfeatures_html5.html)과 [nPM1300·1304 SDK 예제](https://nrfconnectdocs.nordicsemi.com/ncs/latest/nrf/samples/pmic/native/npm13xx_one_button/README.html)에 버튼과 워치독 전원 재시작, QFN-32 선택이 확인된다. [웨어러블 개발자 논의](https://devzone.nordicsemi.com/f/nordic-q-a/124307/npm1304-watchdog-timer-power-cycle/548610)는 설계 검토 단계다.
- **사용자 선호·설계 판단** 손실장에 QFN은 허용하고 [TI TPS3422EG USON-6 1.45 × 1.00 mm, SBVS211B DRY 패키지 도면](https://www.ti.com/lit/ds/symlink/tps3422.pdf#page=26)과 같은 초소형은 피하길 원한다. 현 보드의 짧은 입력 유지와 장시간 입력 전원 재기동을 함께 만족하는 보편적 단일 표준 품번은 확인되지 않았다. 선정·설계 변경 없음.

#### C42 · 태블릿과 개발 보드의 전원 버튼 회로 사례

- **수리 자료·정정** [Galaxy Tab A SM-T350 정비서 8-10·8-13쪽](https://www.scribd.com/document/1055557651/Samsung-SM-T350NZWAXAC-Tablet)에서 전원 인가 실패 시 버튼과 주변 수동 부품을 보고, PM8916의 KPD_PWR_N과 U4000 확인은 초기 부팅 불량 항목이다. [SM-T550 Rev0.5 시트 4](https://www.studocu.com/gt/document/universidad-mariano-galvez-de-guatemala/analisis-quimico/sm-t550-esquematico-completo-anibal-garcia-irepair/124693863)와 [갤럭시 탭 A 공통 Linux 보드 설정](https://linux.googlesource.com/linux/kernel/git/torvalds/linux/%2B/7711f4417f1870e4bfbee1a7d501f789255bc7aa/arch/arm64/boot/dts/qcom/msm8916-samsung-gt5-common.dtsi)에도 PM8916이 있다. [Android 공통 커널 6.6 PM8916 설명](https://android.googlesource.com/kernel/common/%2B/refs/heads/android15-6.6/arch/arm64/boot/dts/qcom/pm8916.dtsi)에서 PON 아래 버튼과 워치독을 정의한다. 삼성 출하 소프트웨어의 활성화 여부나 전원 차단 범위는 확인하지 못했다.
- **응용 사례** [DragonBoard 410c Hardware User Manual, Power and Reset](https://www.96boards.org/documentation/consumer/dragonboard/dragonboard410c/hardware-docs/hardware-user-manual.md.html)은 S4를 PM8916의 RESIN_N에 연결해 짧게 누르면 음량을 낮추고 10초를 넘기면 리셋한다. 전체 전원 재인가 여부는 명시되지 않았다. [DART-SD410 12쪽](https://variscite.com/wp-content/uploads/2017/12/DART-SD410-Datasheet.pdf#page=12)과 [Open-Q 410 20쪽](https://www.mouser.com/pdfDocs/Intrinsyc_Open-Q410_SOM_DG.pdf#page=20)도 같은 계열 프로세서에 PM8916을 사용한다.
- **Apple 사례** [iPad Air A1474 수리 답변](https://www.ifixit.com/Answers/View/436484/Circuit%2Bfor%2Bpower%2Bbutton)은 버튼 LOW를 PMIC에 전달한다고 설명한다. iFixit [iPad 10](https://www.ifixit.com/Teardown/iPad%2B10%2BChip%2BID/155642) 및 [iPad mini 7](https://www.ifixit.com/Teardown/iPad%2BMini%2B7th%2BGeneration%2BChip%2BID/178389)에서 APL1099 표기는 같지만 343S00565와 343S00513으로 다르다. 이 둘의 버튼·워치독 담당 여부는 미확인이다.
- **판단과 사용자 요청** 태블릿 수리·분해 자료만 추가 확인했다. 다른 플랫폼에 이식 가능한 범용 칩 채택을 의미하지 않는다. 회로 변경 결정은 없다.

#### C42 · C71의 변경 전후와 디지키 내역 대조

- **대조 근거** [C42 코치보트 I²C 실장표](C42/main-Coach_I2C.csv)와 조립표의 C71은 Murata GQM1875C2E3R9BB12D, 3.9 pF C0G 0603이다. 기존 1차 구매목록 전체BOM 첫 시트 45행의 C71은 GRM1885C1H100JA01D 10 pF이며 68행 RF 튜닝용 GRM1885C1H3R9BA01D 3.9 pF 10개는 계획 수량이다.
- **구매 확인 범위** 디지키 2026-12-12T004502.csv 색인 43은 구형 10 pF 100개다. 이 파일과 2026-12-17T065351.csv 모두 두 3.9 pF 품번과 해당 용량이 없다. 이 두 자료 이외의 구매·수령 여부는 미확인이다. 사용자는 주문 확인만 요청했고 신규 주문 및 부품 변경은 없다.

#### C42 · C71 4.3 pF 수신 시험 후보

- **원문·연결** [Taoglas GGBLA.125.A SPE-19-8-045-N §7.2 PDF 23쪽](../sources/antenna-c16/Taoglas_GGBLA.125.A_RevN.pdf#page=23)의 중앙 배치 예는 C1 1.2 pF, C2 3.9 pF, C3 미실장이다. C42 코치보트 회로에서 AE1.1에서 C71을 거쳐 R119.1로 가고 C90은 안테나 쪽, C72는 미실장이다. 디지키 2026-12-12T004502.csv 색인 44는 GQM1875C2E4R3BB12D 4.3 pF C0G 0603이다.
- **설계 판단** 수신 안테나 직렬 C71에 4.3 pF를 시험할 때 용량 차이 자체로 수신기가 손상될 가능성은 낮다. GPS L1 1575.42 MHz의 이상적 직렬 리액턴스는 3.9 pF에서 −25.9 Ω, 4.3 pF에서 −23.5 Ω이다. 기생성분과 실장 환경을 반영한 감도·정합 차이는 미측정이다. 사용자는 위험 여부만 문의했으며 기본값 변경·실장 확정은 없다.

<a id="c42-c71-prototype-43"></a>
#### C42 · 시제품 C71 실장값 결정 및 AE1 단자 확인

- **사용자 결정** 위의 시험 후보 검토 후 이번 시제품은 구매한 4.3 pF C0G 0603 (Murata GQM1875C2E4R3BB12D, 디지키 2026-12-12T004502.csv 색인 44)을 C71에 쓰기로 했다. [손실장 18단계](C42/C42-hand-assembly.html#s18)의 부품표·검색·확대도와 [인쇄본 21쪽](C42/C42-hand-assembly.pdf#page=21)에 반영했다. 회로·PCB·네 가지 비교용 실장표의 3.9 pF는 유지한다.
- **원문** [Taoglas GGBLA.125.A SPE-19-8-045-N §6–7.3, 인쇄 19–23쪽](../sources/antenna-c16/Taoglas_GGBLA.125.A_RevN.pdf#page=20). 글자가 있는 면이 위다. 밑면 중앙 1번은 급전, 양 끝 2·3번은 튜닝 단자다. 중앙 배치 예시는 C1 1.2 pF, C2 3.9 pF, C3 미실장, R1·R2·R3 0 Ω, 0402다.
- **적용 사례** C42 코치보트 내장 GNSS는 AE1.1 → C71 → R119 → R43 → C49 → U10.8로 이어진다. R119·R43은 직렬 0 Ω, R81은 미실장이다. AE1.2·3은 각각 R85·R86을 통해 0 Ω으로 접지되고 좌우가 같은 연결이다. C90 1.2 pF와 C49 27 pF는 유지하고 C72·C47·C48은 비운다.
- **설계 판단** [Sensors 23(9), 4472 (2023), 실험 결과와 결론](https://www.mdpi.com/1424-8220/23/9/4472)에서 단일 점퍼는 국부 임피던스에 영향을 주었고 5 GHz까지 추가 감쇠는 뚜렷하지 않았다. C42의 0603 점퍼 두 개와 안테나 정합 회로가 결합된 상태는 별도로 검증해야 한다. 이번 4.3 pF는 수신 시험용이며 최종 정합 및 수신 감도는 미확정이다.

<a id="c42-gnss-active-antenna-option"></a>
#### C42 · 외장 액티브 GNSS 안테나 급전 회로의 모델별 적용

- **사용자 결정** 다음 개정에서 기본형은 외장 액티브 GNSS 안테나 급전 회로를 삭제한다. 고급형에서만 선택 사양으로 제공하고, 그 경우 트랜지스터 두 개로 제어한다. 내장 안테나는 유지한다. 외장 RF 커넥터 자체의 삭제 여부는 별도다. [업그레이드 목록](pending-changes.md#c42-gnss-active-antenna-option)
- **이번 시제품** [코치보트 I²C 실장표](C42/main-Coach_I2C.csv)와 [조립표 19단계](C42/C42-hand-assembly.html#s19)는 외장 급전부를 미리 실장하고 꺼 두는 구성이다. 이번 한 대는 이 단계의 U22·U23·C76~C79·R95·L5 여덟 곳을 생략한다. R81·R94는 계속 비우고 R43을 연결해 AE1의 수신 경로를 유지한다. 현재 회로도·PCB·조립표·비교용 실장표는 변경하지 않았다.
- **원문** Telit SE868SY-D 1VV0301705 Rev.5 [25쪽 그림 7](../sources/usb-bias-sense-c22/Telit_r5_p25_active_reference.jpg)과 [27쪽 §7.3.3 표 23](https://manualzz.com/doc/77923850/telit-wireless-solutions-se868sy-d-hw-design-manual). 모듈은 안테나 전원을 직접 공급하지 않는다. LNA_EN으로 P채널 MOSFET과 NPN을 제어하는 예시이며 동축 단락 시 초크 손상에 주의한다.
- **현행 설계 판단** [C22 설계 기록](usb-bias-sense-c22.md)과 C42 회로를 대조했다. Telit LNA_EN의 LOW 보장 상한 0.45 V가 [U22 TPS22948 SLVSEZ7A 4~5·8~9쪽](../sources/usb-bias-sense-c22/tps22948.pdf#page=4)의 LOW 입력 상한 0.35 V를 넘을 수 있어 [U23 SN74LVC1G34 SCES519O 5쪽](../sources/usb-bias-sense-c22/sn74lvc1g34.pdf#page=5)으로 신호를 정리했다. U22의 240 mA는 전류 제한 전형값이며 안테나에 상시 흐르는 전류를 뜻하지 않는다. U22에는 역전류 차단과 과열 보호도 있다. 트랜지스터 두 개만으로 같은 보호 성능을 가정하지 않는다.
- **적용 사례** [u-blox NEO-F10N UBXDOC-963802114-12193 R05 84~86쪽](https://content.u-blox.com/sites/default/files/documents/NEO-F10N_IntegrationManual_UBXDOC-963802114-12193.pdf#page=84)은 두 MOSFET으로 급전을 제어한다. [SparkFun ZED-F9P와 NEO-D9S 보드](https://docs.sparkfun.com/SparkFun_GNSS_Combo_Breakout-ZED-F9P_NEO-D9S/hardware_overview/)는 NEO-D9S의 VCC_RF 출력과 10 Ω 직렬 저항을 쓴다. [MikroE GNSS 6 Click](https://www.mikroe.com/gnss-6-click)은 전류 제한 스위치 TPS22943을 쓴다. 고급형의 실제 부품값과 단락 보호 방식은 미확정이다.

<a id="c42-gqm-hot-air-evidence"></a>
#### C42 · GQM 계열 RF 커패시터 열풍 재작업 참고

- **원문** [Murata C02E, 2017-11-27, 인쇄 276쪽 표 4와 그림 1](https://www.mouser.com/datasheet/2/281/murata_03122018_GQM_Series-1310188.pdf#page=38) 및 [같은 GQM18 계열 2.0 pF 예시 문서 19쪽](https://www.alldatasheet.net/html-pdf/1960301/MURATA1/GQM1875C2E2R0BB12/6814/19/GQM1875C2E2R0BB12.html). 0603 커패시터의 국소 열풍 재작업 조건은 기판에 대해 45°, 부품과 노즐 출구 사이 5 mm 이상, 출구 열풍 400°C 이하, 10초 미만이다. C71과 같은 계열의 참고 자료이며 4.3 pF 개별 품번과 보유 열풍기를 조합한 시험 자료는 아니다.
- **적용 사례** [중국 수리 포럼의 칩 제거 경험](https://www.china2japan.com/bbs_forum/weixiujingyan/2021/0824/1058111.html)에는 400~450°C 설정으로 수초 안에 제거했다는 답글이 있다. [Quick 861DW로 크림납을 사용해 소형 부품을 실장한 사례](https://www.head-case.org/forums/topic/13520-diy-mini-t2-build-thread/page/9/)는 360°C·풍량 표시 5/120과 굽은 핀셋을 사용했다. 서로 다른 작업자의 경험이다.
- **판단과 결정** 작업자 설정과 실제 노즐 출구 온도는 별도로 본다. 대형 커넥터·칩 제거 사례를 C71의 실장 조건이나 다른 RF 인덕터의 열 한계로 적용하지 않는다. 지정 장비의 작업 조건은 미확정이며 설계·실장 변경은 없다.

<a id="c42-vbat-no-u5"></a>
#### C42 · 다음 개정 · 경기정 배터리 전압 측정 버퍼 제거 및 무전원 입력

- **사용자 결정** 부품 수를 줄이기 위해 다음 개정에서 경기정의 U5 MCP6042T-I/SN을 삭제한다. 배터리가 연결된 채 ESP32 전원이 끊기는 경우를 검토한다. [업데이트 대기 목록](pending-changes.md#c42-vbat-no-u5)에 반영하며 현행 CAD와 실장표는 유지한다.
- **현행 연결** [회로 7장](../../preview/main-circuits.pdf#page=7)과 C42 경기정·코치보트 I²C 및 UART 실장표를 대조했다. 경기정은 VBAT → R15 330 kΩ → BAT_DIV(R16 100 kΩ 및 C19 10 nF로 접지) → U5A → R21 1 kΩ → GPIO1(ADC1_CH0, C17 100 nF)이다. [C36 기록](C36/README.md)과 같이 U5B는 미사용 팔로워다. 코치보트는 U5를 비우고 R72를 통해 GPIO1을 CAN RX로 사용한다.
- **원문** [ESP32-S3 Series Datasheet v2.2](../../support/sources/ui-can-2026-12-06/ESP32-S3.pdf#page=65) 65~66쪽 표 5-4~5-6과 [Espressif 하드웨어 가이드 ADC 절](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html#adc), [배터리 분압 예시](https://docs.espressif.com/projects/esp-iot-solution/en/latest/others/adc_range.html)를 확인했다. ADC1과 입력 100 nF를 사용하고 보정 및 정착 시간을 검증한다. 정상 전원에서의 입력 범위와 디지털 입력 특성으로 무전원 핀의 허용 주입 전류를 판정할 수 없다.
- **적용 사례** [Seeed XIAO 1.47인치 IPS ESP32-S3 v1.0, 2026-06-10, 4쪽](https://files.seeedstudio.com/wiki/Display_Gadgets/resources/schematic/XIAO%201.47%27%27%20IPS%20Display%20%28ESP32-S3%29%20Schematic.pdf#page=4)은 SW1 뒤 VBAT에서 R14 316 kΩ과 R15 160 kΩ으로 나눠 D16에 연결한다. 배터리 스위치가 분압기 전원도 끊는다. [Waveshare ESP32-S3-LCD-1.28 회로도 1쪽](https://files.waveshare.com/wiki/ESP32-S3-LCD-1.28/Esp32-s3-lcd-.128-sch.pdf#page=1)은 R4·R7 각 100 kΩ과 C13 100 nF로 GPIO1에 연결하며 U3의 VIN과 CE도 같은 VBAT에 묶였다. 저항값은 해당 회로도 기준이다. 두 사례 모두 버퍼 생략의 선례이며 C42의 U27 차단 조건을 검증한 사례는 아니다.
- **설계 판단** 4.2 V에서 무부하 분압은 0.977 V, 분압기 전류는 9.77 µA다. ADC가 0 V로 클램프된다고 가정해도 R15를 거쳐 배터리에서 지속 공급되는 전류의 상한은 약 12.7 µA다. 이는 실제 역류 측정값이나 허용 정격이 아니며 커패시터 방전은 별도다. 딥슬립 중 주 전원은 유지되지만 U27이 꺼질 때 VBAT은 남을 수 있다. 현행은 무전원 U5 입력, 버퍼 생략 시에는 무전원 GPIO1 입력을 확인해야 한다.
- **검증 조건** 분압기 상단을 주 전원과 연동해 끊는 안을 비교한다. C17 잔류 전압과 전원 하강 순서, 워치독 차단 중 GPIO1·주 전원 전압 및 재기동, 대기 전류, 분압 오차와 ADC 정착 시간을 실측한다. 차단 소자나 필터 구성은 미확정이다. U5 빈 패드의 2–3번 상시 직결을 현행 실장 방법으로 채택하지 않는다.
- **핀 전류와 보호 경로 재확인** [ESP32-S3 v2.2 64~66쪽 표 5-1, 5-4~6](https://documentation.espressif.com/esp32-s3_datasheet_en.pdf#page=64)에서 50 nA는 3.3 V·25 °C의 디지털 입력 전류 최대값이다. 무전원 GPIO1의 허용 주입 전류·입력 전력이나 전원 방향 보호 다이오드의 유무와 특성은 이 표에 명시되지 않았다. 전원으로 향하는 다이오드가 있다면 역급전 경로가 될 수 있다.
- **전원 차단 선례** [Adafruit HUZZAH32 전원 관리](https://learn.adafruit.com/adafruit-huzzah32-esp32-feather/power-management)는 배터리 분압을 GPIO35로 읽으며 EN으로 3.3 V를 꺼도 BAT 전원은 남는다. [ESP32 Feather V2 핀 안내](https://learn.adafruit.com/adafruit-esp32-feather-v2/pinouts)도 200 kΩ 두 개와 레귤레이터 EN을 쓴다. 두 보드 모두 초기 ESP32로, S3 무전원 핀의 실측 사례와는 구분한다.
- **워치독 차단 시 판단** [TI TPS22918 SLVSD76C 5쪽 §6.5](https://www.ti.com/lit/ds/symlink/tps22918.pdf#page=5)와 [13쪽 §8.3.2 식 1](https://www.ti.com/lit/ds/symlink/tps22918.pdf#page=13), C42 회로 6~7장과 경기정 실장표를 대조했다. 3V3_AON이 유지되고 U27이 OFF이면 +3V3 → R117 20 mΩ → R115 100 Ω → U27.5 QOD → GND로 방전한다. VIN 3.3 V에서 내부 방전 저항 전형 25 Ω을 적용하면, R15를 통한 12.7 µA 전부가 주 전원으로 유입된다고 가정해도 방전 후 전압 기여분은 약 1.6 mV다. 이 경로가 워치독의 전원 차단을 방해할 가능성은 낮다. GPIO1 핀 전압이나 차단 직후 C17 방전 피크, 다른 역급전 경로, 상시 전원까지 꺼진 상태는 이 계산에 포함되지 않는다. 다음 시제품은 별도 차단 소자 없이 분압 직결을 먼저 시험하고 차단 파형과 재기동을 평가하는 안을 제안한다. 추가 소자 채택은 미정이다.
- **보호 다이오드를 가정한 조건별 계산** 경기정에서 U5를 제거하고 R21 없이 직결하는 후보에 한정한다. 4.2 V 완충에서 분압기 등가는 0.9767 V와 76.74 kΩ이다. GPIO1에서 주 전원으로만 전류가 흐르는 다이오드가 있다고 가정하고 U27 방전 경로 약 125 Ω을 포함하면 정상상태 전류는 max(0, 0.9767 V − Vf) ÷ (76.74 kΩ + 0.125 kΩ)이다. Vf를 0.3 / 0.5 / 0.7 V로 각각 가정하면 8.80 / 6.20 / 3.60 µA다. 이 전압들은 비교용 가정이며 실제 다이오드의 존재나 정격을 뜻하지 않는다. 회로가 안정된 뒤 분압점 전압 V분압을 측정하면 (VBAT − V분압) / R15 − V분압 / R16으로 측정기 부하를 포함한 분압점의 추가 유출 전류를 추정할 수 있다. 이 값 전부가 주 전원에 도달한다고 단정할 수 없다. C17의 차단 순간 방전 전류는 별도다.
- **ESP32 계열 입력 보호 근거 보강** [ESP32-S3 데이터시트 v2.2 69쪽 표 5-13](https://documentation.espressif.com/esp32-s3_datasheet_en.pdf#page=69)은 정전기 HBM ±2 kV, CDM ±1 kV 및 JESD78 래치업 시험 전류 ±200 mA를 명시한다. 무전원 GPIO의 연속 주입 허용 전류로 쓸 수 없다. [S3 기술 매뉴얼 v1.8 473~474쪽 그림 6.3-2](https://www.espressif.com/sites/default/files/documentation/esp32-s3_technical_reference_manual_en.pdf#page=474)는 45개 GPIO의 입력·출력 제어와 풀업·풀다운을 그렸다. 다이오드 표기가 없어도 부재를 입증하지 않는다. [Espressif FAQ의 GPIO 내압 항목](https://github.com/espressif/esp-faq/blob/master/docs/en/hardware-related/hardware-design.rst)은 3.6 V를 안내하며 무전원 특성은 별도로 제시하지 않는다.
- **사례와 한계** [XREG-010 보드의 S3 설계 설명](https://docs.xengineering.net/hardware/digital-inputs/#esp32-s3-internal-protection-specifications)은 접지 방향 스냅백 보호를 언급한다. 인용한 포럼 원문과 S3 제조사 자료에서 해당 구조를 독립 확인하지 못했고 전원 방향 경로의 유무도 알 수 없다. [2020년 ESP32 개발보드의 무전원 사례](https://electronics.stackexchange.com/questions/517344/what-happens-to-esp32-module-io-pins-when-it-is-connected-to-ground-but-not-to-p)에서는 외부 신호가 약 3 V에서 1 V로 내려갔다. S3의 보호 다이오드나 해당 전원선의 전류를 직접 측정한 결과는 아니다.
- **일반론과 설계 판단** [TI SLAA689B 2쪽](https://www.ti.com/lit/an/slaa689b/slaa689b.pdf#page=2)은 전원 방향 보호 다이오드를 통한 역급전과 무전원에서의 적용 제한을 설명한다. [ST AN4899 Rev 4 12쪽 그림 2](https://www.st.com/resource/en/application_note/an4899-stm32-microcontroller-gpio-hardware-settings-and-low-power-consumption-stmicroelectronics.pdf#page=12)와 [TI SPMA053 4쪽 §3.1.4](https://www.ti.com/lit/an/spma053/spma053.pdf#page=4)는 전원 방향 보호 다이오드 없이 정전기를 보호하는 핀도 보여 준다. 두 구조 모두 S3에 그대로 대입하지 않는다. 배터리형 직결 시제품에서 주 전원 차단 전후 GPIO1과 주 전원 전압을 함께 측정하고 분압기에서 빠지는 전류를 계산한다. 보호 구조나 부품 선택에 대한 추가 확정은 없다.
- **분압기에서 전달 가능한 정상상태 전력** 4.2 V, R15·R16 명목값에서 분압기 출력의 부하 전력은 V핀 × (0.9767 V − V핀) / 76.74 kΩ이다. V핀이 약 0.488 V일 때 최대 3.11 µW다. 이 경로의 지속 전류로 인한 보호소자 과열 위험은 낮다고 판단한다. 무전원 핀의 허용 정격을 판정한 결과는 아니다. 차단 직전 C17 100 nF가 0.977 V로 충전된 경우 저장 에너지는 약 47.7 nJ이며 방전 순간의 전류는 이 전력 계산에 포함하지 않았다.

<a id="c42-product-design-cost"></a>
#### C42 · 이후 개정 공통 원칙과 경기정 배터리 전압 측정

- **사용자 결정** 제품을 설계할 때 실제 사용 조건과 위험에 맞춰 회로를 단순화한다. 추가 기능의 효과와 부품·실장 비용, 면적, 조립과 검증 난이도, 수리 부담과 추가 고장 지점을 함께 판단한다. [업데이트 목록](pending-changes.md#c42-product-design-cost)에 공통 원칙으로 기록했다.
- **적용 판단** [경기정 배터리 측정](#c42-vbat-no-u5)은 U5를 제거하고 별도 차단 소자 없이 분압 직결을 먼저 시험한다. 전원 차단과 재기동, 측정 정확도, 대기 전류, 정격을 확인하고 필요할 때만 대안을 비교한다. 현행 기판이나 실장표를 변경하지 않는다.

<a id="c42-j13-u25-dnp"></a>
#### C42 · J13 Qwiic 정전기 보호 U25의 기본 미실장 근거

- **원문과 적용 사례** [ST USBLC6-2 DS4260 Rev 7 1~2쪽](../sources/support-circuits-2026-12-06/USBLC6-2.pdf#page=1), [C38 설계 검토](C38/standards-review.md), [C42 조립표 24쪽](C42/C42-hand-assembly.pdf#page=24)과 54쪽, 경기정·코치보트 네 실장표를 대조했다. U25는 J13의 UI_SDA와 UI_SCL에 병렬로 붙는 선택 정전기 보호소자다. 두 신호는 U25를 비워도 U1·U15·U30과 연결된다.
- **기존 판단** 밀폐 케이스 내부 개발 포트로 사용하는 조건에서 네 구성 모두 U25 미실장이다. J13 자체는 조립표 27단계 대상이다. 사용자가 외부에서 접근하는 포트로 바꾸면 U25 실장과 실제 케이블 방전 시험을 검토한다. 이번에는 미실장 이유만 확인했으며 변경 결정은 없다.
- **후속 사용자 결정** J13을 외부 인터페이스로 사용하거나 케이스 밖에서 케이블을 탈착할 일이 없으므로 [다음 개정에서 U25 삭제](pending-changes.md#c42-remove-u25)를 확정했다. 회로도와 PCB에서 U25만 제거하고 내부 개발용 J13과 공유 I²C 배선은 유지한다. 현행 C42의 U25 미실장 지침은 그대로다.

<a id="c42-piezo-two-gpio-review"></a>
#### C42 · 부저 드라이버 간소화 검토

- **현행** [4장](../preview/main-circuits.pdf#page=4)과 C42 코치보트 실장표에서 GPIO45 한 개가 U3을 구동한다. R127·R130 실장으로 1배다. [Diodes DS41667 Rev 4-2 4~5쪽](../sources/antenna-c16/Diodes_PAM8904E_DS41667_Rev4-2.pdf#page=5) 및 [Mallory PT-2040PQ Rev F 1쪽](../sources/selected-parts-2026-12-06/PT-2040PQ-revF.pdf#page=1) 기준 BZ1은 외부 구동식이며 공진 4 kHz ±500 Hz, 25 nF ±30%, 정격 5 Vpp에서 10 cm 음압 최소 90 dB이다.
- **원문과 적용 사례** [ESP32-S3 TRM v1.8 477쪽 §6.5.2](https://documentation.espressif.com/esp32-s3_technical_reference_manual_en.pdf#page=477)는 한 주변장치 출력을 여러 핀에 동시에 보내고 핀별로 반전할 수 있음을 명시한다. [Murata 그림 3](https://www.murata.com/en-eu/products/sound/library/basic/circuit)은 두 출력 역상 구동을, [외부 구동 FAQ](https://www.murata.com/en-global/support/faqs/sound/diaphragm/char/sch0001)는 직렬 전류 제한과 지속 직류 방지를 안내한다.
- **판단** D1 REC를 U15 예비 P06으로 옮겨 확보한 GPIO42와 GPIO45에 동일 PWM을 서로 반대 위상으로 내보내면 3.4 V 전원에서 이상적인 차동 전압은 6.8 Vpp다. U3·C12~15·R127~130 없이 현재 1배와 유사한 구동을 목표로 한다. 2·3배 승압 기능과 I²C 오류 시 REC 독립 표시는 잃는다. R11·R12는 현행 U15 예비 포트의 풀다운이다. 직렬저항과 피에조의 과도 전류·역기전력, 무음 시 양단 동전위, [GPIO45 부트 설정 32~34쪽](../sources/ui-can-2026-12-06/ESP32-S3.pdf#page=32), 실제 케이스 안 음압을 확인해야 한다.
- **사용자 요청 범위** 간소화 가능성 검토다. 핀 재배정과 부품 변경은 미확정이며 현행 설계와 조립표는 유지한다.
- **부저 직렬저항과 GPIO 구동 전류** [ESP32-S3 TRM v1.8 494쪽](https://www.espressif.com/sites/default/files/documentation/esp32-s3_technical_reference_manual_en.pdf#page=494)에서 GPIO42·45의 리셋 후 구동 세기 설정은 모두 DRV=2(약 20 mA)다. [데이터시트 v2.2 65쪽 표 5-4](../sources/ui-can-2026-12-06/ESP32-S3.pdf#page=65)의 소스 40 mA·싱크 28 mA는 3.3 V, 25 °C, DRV=3 조건의 전형값이다. 두 자료의 값 모두 절대최대 허용 전류가 아니다.
- **계산과 판단** 부저 양단에 각각 470 Ω을 직렬로 넣는 시험안을 검토했다. 3.4 V 전원에서 두 출력을 동시에 반전할 때, 피에조를 커패시터로 근사하면 전압 변화량 6.8 V ÷ 940 Ω ≈ 7.23 mA다. 한 핀이 공급하고 다른 핀이 같은 전류를 흡수한다. 25 nF 기준 시정수 23.5 µs, 4 kHz의 반주기 125 µs다. PT-2040PQ의 1.5 mA는 정격 5 Vpp에서의 소비전류이고 25 nF는 120 Hz 측정값이다. 전류 구동 여유는 있어 보이나 공진 시 전류·역기전력 및 음압은 별도 실측한다. 저항값과 배선 변경은 확정하지 않았다.

<a id="c42-buzzer-2x-10k"></a>
#### C42 · U3 배율 선택 저항 정정

- **원문** [PAM8904E DS41667 Rev 4-2 2~5쪽](../sources/antenna-c16/Diodes_PAM8904E_DS41667_Rev4-2.pdf#page=4)에서 EN1·EN2는 모드 선택 입력이다. HIGH는 VIN의 50% 이상, LOW는 0.4 V 이하다. 3.0 V, 25 °C, 두 EN과 DIN이 HIGH일 때 IIH2 최대 5 µA다. LOW 입력 전류의 별도 한계는 표에 없다. [제조사 평가보드 2쪽](../sources/selected-parts-2026-12-06/PAM8904E-EVB-guide.pdf#page=2)는 점퍼 또는 외부 신호로 설정한다.
- **정정과 판단** 0 Ω만 사용해야 한다는 답을 정정한다. 구동 전류는 VIN에서 공급하며 모드 선택 핀은 논리 전압으로 제어한다. C42에서 2배는 R127·R130을 비우고 R128로 EN1을 전원에, R129로 EN2를 접지에 연결한다. 0 Ω은 표준 점퍼이며 다른 저항으로도 전압 조건을 만족할 수 있다. 예를 들어 10 kΩ 풀업에서 5 µA 가정 시 전압 강하는 0.05 V다. 3.4 V에서는 EN1 ≥ 1.7 V, EN2 ≤ 0.4 V를 확인한다. 실장표의 기본 1배와 부품값 변경은 확정하지 않았다.
- **후속 사용자 결정 · 시제품 부저 2배·10 kΩ** 이번 코치보트 시제품은 R128(EN1 풀업)과 R129(EN2 풀다운)에 각각 10 kΩ을 적용하고 R127·R130은 비운다. 조립표 26쪽의 기본 1배 구성과 구분한다. 실장 및 동작 확인 전이며 3.4 V에서 EN1 ≥ 1.7 V, EN2 ≤ 0.4 V를 확인한다. 회로 원본과 기본 실장표 변경 지시는 없다.

<a id="c42-buzzer-alternatives"></a>
#### C42 · 부저 음압 비교와 외부 승압 회로 간소화 검토

- **원문** [Mallory PT-2040PQ Rev F 1쪽](../sources/selected-parts-2026-12-06/PT-2040PQ-revF.pdf#page=1)은 5 Vpp에서 10 cm 최소 90 dB, [PUI AI-3035-TWT-3V-R Rev F 1~2쪽](https://api.puiaudio.com/filename/AI-3035-TWT-3V-R.pdf#page=1)은 DC 3 V에서 10 cm 최소 100 dBA, 최대 9 mA, 3.5 kHz ±500 Hz 연속음이다. [Diodes PAM8904E DS41667 Rev 4-2 4~5쪽](../sources/antenna-c16/Diodes_PAM8904E_DS41667_Rev4-2.pdf#page=4)은 부하 조건에 따른 승압 출력을 제시한다.
- **적용 사례** [HobbyKing BX100](https://hobbyking.com/en_us/hobbykingtm-bx100-1-8s-twin-buzzer-lipo-life-li-ion-voltage-checker-black.html)의 피에조 2개 합산 최대 100 dB 표기는 측정 거리가 없어 직접 비교하지 않는다. [Same Sky 공진 구동 그림 5](https://www.digikey.co.uk/en/articles/design-techniques-to-increase-a-piezo-transducer-buzzer-audio-output)는 코일과 피에조로 특정 주파수에서 승압하는 방식이다. 주파수와 부품 편차에 따라 이득이 달라진다.
- **계산과 설계 판단** [CUI Buzzer Basics 6쪽](https://media.digikey.com/pdf/Application%20Notes/CUI%20Application%20Notes/Buzzer_Basics.pdf#page=6)의 전압 2배당 약 6 dB 근사를 썼다. 3.4 V에 U3 2배 차동 구동의 이상값은 13.6 Vpp이다. 같은 주파수·파형·거리에서 음압이 전압에 비례한다고 보면 90 + 20 log₁₀(13.6/5) ≈ 98.7 dB다. 정격 하한에서 출발한 예시 계산이며 실제 보장치가 아니다. 드라이버 손실, 부저 편차, 가중치, 케이스가 달라 우열은 동일 거리·가중치로 비교한다.
- **대안과 사용자 결정 범위** 단일 경고음이면 GPIO45로 N채널 MOSFET을 켜서 3.4 V 능동 부저를 구동할 수 있다. 반복 패턴은 바꾸되 음높이는 고정된다. 지름 30 mm라 기존 22 mm 자리와 기구 적합성을 다시 확인한다. 대안 비교 요청이며 교체 결정은 없다. 이번 시제품의 [2배 시험안](#c42-buzzer-2x-10k)을 유지한다.

<a id="c42-vario-piezo"></a>
#### C42 · 고도 알림음용 수동 부저와 구동 방식 구분

- **원문과 정정** [Mallory PT-2040PQ Rev F 1쪽](../sources/selected-parts-2026-12-06/PT-2040PQ-revF.pdf#page=1) 및 [Same Sky의 부저 구조 설명](https://www.arrow.com/en/resources/articles/2021/01/buzzer-basics-technologies-tones-and-drive-circuits.html)에 따라 외부에서 주파수를 인가하는 수동형과 소리를 만드는 압전식·전자기식은 별도 구분이다. C42 BZ1은 수동 압전식으로 자석을 구동에 쓰지 않는다. [BNO08X v1.17 38쪽](../sources/selected-parts-2026-12-06/BNO08X-v1.17.pdf#page=38)의 스피커·자석에 의한 방위 오차는 전자기식 대안의 검토 사항이다.
- **적용 사례** [BlueFlyVario v10 제작자 설명](https://blueflyvario.blogspot.com/2015/05/using-external-speaker.html)은 3.0~3.3 V에서 트랜지스터로 전자기식 소자를 구동하고 연속음에 최대 70 mA를 보고한다. [ESP8266 바리오의 압전식 제안](https://github.com/har-in-air/ESP8266_MPU9250_MS5611_VARIO)은 반전 소자 두 개를 써서 양단을 역상으로 구동한다. 두 사례 모두 현재 BZ1의 음압 측정 근거로 쓰지 않는다.
- **설계 판단과 사용자 요청** 기존 사양서의 고도 안내처럼 음높이를 바꾸는 목적을 유지한다. 앞서 검토한 두 GPIO 역상 구동은 최대 6.8 Vpp가 이상값이다. 현재 2배 대비 같은 조건에서 약 6 dB 감소하는 단순 근사다. 케이스 장착 상태에서 같은 음역을 재생해 판단한다. 이번 요청은 구동 간소화 탐색이며 자석이 있는 부품으로 변경하거나 회로를 바꾸는 결정은 없다.

<a id="c42-current-adc-speed"></a>
#### C42 · 전류 측정 대역폭과 U5B

- **원문** [TI INA190-Q1 SBOS871A 5쪽](https://www.ti.com/lit/ds/symlink/ina190-q1.pdf#page=5)의 A2 소신호 대역폭은 10 pF 부하에서 전형 37 kHz, 전류 계단 입력에 대한 1% 정착 시간 전형 30 µs다. [Microchip MCP6042 DS20001669E 3쪽](https://ww1.microchip.com/downloads/en/DeviceDoc/20001669e.pdf#page=3)은 GBWP 전형 14 kHz, 출력 변화율 전형 3 V/ms다. 각 수치는 제조사 시험 조건이며 보드 실측값은 아니다.
- **적용 이력** [C35 경기정 7장](C35/Race_I2C.pdf#page=7)에서 U29를 넣을 때 U5B는 충전 입력을 감지했다. [C36](C36/README.md#L64)부터 U5B는 미사용 팔로워다. C42 경기정·코치보트 실장표와 네트리스트에서 R117 20 mΩ 양단 → U29 INA190A2(50 V/V) → TP13과 같은 출력 → R118 499 Ω → GPIO10, C87 100 nF 접지를 확인했다. 코치보트는 U5 자체를 비운다.
- **설계 판단** 변환비 1 V/A에서 1 A 변화에 해당하는 1 V를 U5B가 따라가려면 변화율만으로 약 333 µs가 필요해 빠른 측정에 불리하다. 현행 RC 단독의 시정수는 49.9 µs, 차단 주파수 약 3.19 kHz, 계단 입력에 대한 1% 정착 시간 약 230 µs다. C87을 10 nF로 바꾼 비교안에서는 각각 4.99 µs, 31.9 kHz, 약 23 µs다. 전체 신호 대역폭은 증폭기와 ADC 동작을 포함해 측정해야 한다. TP13과 GPIO10에서 동일 펄스에 대한 피크와 잡음을 비교하고 ADC 샘플링 주기와 앨리어싱을 확인한다.
- **사용자 요청 범위** 빠른 전류 변화 측정이 선정 목적이라고 확인했다. C87 변경은 비교 제안이며 회로와 실장표를 유지한다.

<a id="c35-current-selection-history"></a>
#### C35 · 전류 센서 선정 대화 재확인

- **원문과 사용자 요구** 2026-12-14 ‘경기정 모듈 부품 구성 확정’ 대화. 08:06 소비전류와 IMU 보정 용도를 제안했고 08:23 빠른 전류 변화 대응을 요구했다. 08:56 비용을 줄이기 위해 외부 측정만 하는 안을 제시했으나 13:24 사용자가 실제 운항 중 전류·IMU 동시 기록이 필요하다고 명시했다.
- **당시 검토와 사용자 결정** 13:27 당시 펌웨어의 ADC 전체 연속 표본 상한을 83.33 kS/s로 보고 INA293의 전체 대역폭 활용에는 외부 계측기가 필요하다고 설명했다. 13:32 사용자가 내장 ADC 속도에 맞는 저소비전류 센서를 요청했다. INA186A2와 INA190A2의 동작 전류와 대역폭이 비슷하고 작은 전류에서는 INA190A2가 오프셋 측면에서 유리하다고 비교한 뒤, 사용자가 13:35 INA190A2, 13:45 Q1형을 선택했다. 15:44 배터리용 MCP6002를 MCP6042로 바꿨다. 전류 측정 속도 요구를 철회한 기록은 없다.
- **적용과 판단** [C35 7장](C35/Race_I2C.pdf#page=7), [검증 계획](C35/README.md#L60), [TI SBOS871A 5쪽](https://www.ti.com/lit/ds/symlink/ina190-q1.pdf#page=5)을 대조했다. ADC는 채널당 20 kS/s로 시험을 시작하고 IMU와 시간축을 공유한다. 빠른 피크는 필터 앞 TP13에서 비교한다. 기존 RC의 정확한 값이 특정 펄스 폭에 맞춰 정해졌다는 근거는 확인되지 않았다. 이 표본율에서 나이퀴스트 주파수는 10 kHz로, 앞서 언급한 10 nF 비교안은 31.9 kHz까지 통과대역이 넓어져 앨리어싱을 검토해야 한다. C87 변경 결정은 없다.

<a id="c42-vbat-direct-rc-trial"></a>
#### C42 · 경기정 배터리 ADC 버퍼 생략 시 분압 및 필터 시험값

- **원문** [ESP32-S3 v2.2 66쪽 표 5-5·5-6](../sources/ui-can-2026-12-06/ESP32-S3.pdf#page=66)에서 보정 후 유효 범위는 ATTEN0 0~850 mV, ATTEN1 0~1100 mV다. [ESP-IDF v6.1.1 ADC 감쇠](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/adc/index.html#adc-attenuation), [보정과 잡음 대책](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/adc/adc_calibration.html#minimize-noise)은 입력 100 nF와 여러 표본 평균을 검토한다.
- **적용 대상** [7장](../preview/main-circuits.pdf#page=7), [경기정](C42/main-Race_I2C.csv) 및 [코치보트](C42/main-Coach_I2C.csv) 실장표와 네트리스트를 대조했다. 경기정에서 R72 미실장, U5 미실장 상태로 전원을 분리하고 빈 U5.3(BAT_DIV)과 U5.2(VBAT_BUF)를 임시 연결하는 시험안이다. VBAT → R15 330 kΩ → 분압점(R16 100 kΩ으로 접지) → R21 1 kΩ → GPIO1(C17 100 nF로 접지). R15·R16은 0.1% 유지, C19·C20은 생략한다. 코치보트는 R72 경유 CAN RX를 사용하므로 적용하지 않는다.
- **계산과 설계 판단** 4.2 V에서 무부하 0.9767 V와 약 9.77 µA다. 배터리 단독 시험은 2.5 dB 감쇠에서 보정 전압에 4.3을 곱한다. (330 kΩ ∥ 100 kΩ + 직렬 1 kΩ) × 100 nF의 명목 시정수는 7.77 ms다. 초기 계단 입력 후 0.1%까지 약 54 ms이므로 60 ms 이후부터 비교한다. 이 시간은 매 변환마다 기다리는 시간이 아니며 부품 공차와 ADC의 반복 샘플링 부하는 별도다. [채널당 20 kS/s 계획](C35/README.md#L66)에서 두 채널을 번갈아 읽으면 높은 분압 저항 때문에 오차가 생길 수 있다. 완충·저전압에서 단독 저속과 전류 채널 동시 기록을 배터리 실측값에 비교하고, 주전원 차단 시 GPIO1 잔류 전압과 재기동을 확인한다.
- **사용자 결정과 범위** 다음 개정의 버퍼 삭제 결정은 유지한다. 위 수동소자 값과 임시 점퍼는 이번 질의에 대한 시험 제안이다. 현재 회로 및 조립표의 변경 지시가 아니다.
- **후속 사용자 결정 · 이번 경기정 시제품** U5 MCP6042의 유니티 게인 버퍼를 이번 실장에서도 생략한다. [조립표 24R](C42/C42-hand-assembly.html)의 기본 U5 실장과 구분한다. 위 분압 직결 시험 구성을 적용하고, 빈 U5 2번과 3번만 잇는다. 1번은 VBAT_BUF, 4번은 GND이므로 1번과 4번을 잇지 않는다. 코치보트는 U5 자리 점퍼 없이 기존 CAN RX 구성을 쓴다. 실장 및 측정 완료를 뜻하지 않는다.
- **기존 시험기와 C42 구분** 기존 lora-range-test/firmware-idf/main/app_main.cpp 232~247·2578~2584행은 정상 루프에서 약 1초마다 2 ms 간격으로 보정된 단발 변환을 16회 시도해 성공분을 평균하고, 이전 표시값 80%와 새 값 20%를 합친다. firmware-rak/include/board_rak.h 209~211행의 분압비 0.6은 구형 시험기용이다. 경기정 C42의 명목 분압비는 100/430이므로 보정된 핀 전압에 4.3을 곱한다. [채널당 20 kS/s](C35/README.md#L66)는 검증 계획이며 기존 시험기의 동작 주기가 아니다. 일정 전압에서 멀티미터와 대조하고 교대 측정 영향도 분리해 본다. 펌웨어 변경 및 새 기판 측정 전이다.

<a id="c42-u15-io-review"></a>
#### C42 · U15 실사용 입출력과 소형 패키지 검토

- **원문** [TI TCA9535 SCPS201F 1·3쪽](../sources/ui-can-2026-12-06/TCA9535.pdf#page=1)에서 현재 PW 24핀은 리드 포함 7.8 × 6.4 mm이며 RTW(WQFN)와 RGE(VQFN)는 4 × 4 mm다. [TI TCA9534 SCPS197D 1쪽](https://www.ti.com/lit/ds/symlink/tca9534.pdf#page=1)은 8포트 TSSOP 16핀, [TI TCA6408A SCPS192E 1·3~4쪽](https://www.ti.com/lit/ds/symlink/tca6408a.pdf#page=1)은 8포트 VQFN 3 × 3 mm 또는 UQFN 2.6 × 1.8 mm를 제공한다.
- **적용 현황** [U15 핀표](module-pinmap.md#L157), C42 넷리스트 및 [경기정](C42/main-Race_I2C.csv)·[코치보트](C42/main-Coach_I2C.csv) 대조. P00~02 표시등 3개, P10·11 리셋 2개, P16 전류 측정 활성화 1개가 공통이다. 경기정은 P04·05 충전 입력 2개를 추가로 써서 총 8개, 코치보트는 두 입력의 고정 상태를 제외하면 총 6개다. P03·12~15·17은 J12 확장용, P06·07은 예비다.
- **설계 판단** 확장 6개와 예비 2개를 전부 없애면 8포트로 줄이고 R11·12·47·54·55·56·57·84를 줄일 수 있다. 경기정은 추가 포트가 남지 않아 앞서 검토한 D1을 P06에 옮기는 안과 병행할 수 없다. 16포트 유지 시 같은 칩의 QFN을 검토한다. 패키지 변경은 풋프린트와 핀 재배선이 필요하며 8포트 대안은 주소, 전원, 기동 상태, 표시등 구동 및 펌웨어 레지스터를 다시 확인한다.
- **사용자 요청 범위** 사용 수와 소형화 가능성 확인이다. 포트 삭제·부품 변경은 결정하지 않았다.

<a id="c42-u15-qwiic-8bit"></a>
#### C42 · U15 축소 시 8포트 개발 보드 사례

- **공개 원문과 적용 사례** [SparkFun Qwiic GPIO 회로도 1쪽 U3](https://cdn.sparkfun.com/assets/2/e/4/6/c/SparkFun_Qwiic_GPIO_Schematic.pdf#page=1)와 [제품 설명](https://www.sparkfun.com/sparkfun-qwiic-gpio.html)은 TI TCA9534다. [Adafruit PCF8574 보드 설명, Overview](https://learn.adafruit.com/adafruit-pcf8574)는 약한 풀업과 LOW 구동을 사용하며 LED 양극을 전원에 저항으로 연결한다. 비교한 두 제품에서 TCA6408A 채택은 확인되지 않았다.
- **판단과 요청 범위** C42 D2~D4는 U15에서 470 Ω을 거쳐 LED 양극을 구동하고 음극은 GND다. 현행 점등 방식을 유지하려면 TCA9534를 먼저 비교한다. 사용 사례 조사이며 U15 교체나 핀 변경은 결정하지 않았다.
- **출력 방식 비교** [TI TCA9534 SCPS197D 6쪽](https://www.ti.com/lit/ds/symlink/tca9534.pdf#page=6)은 P 포트가 8 mA를 공급할 때의 HIGH 전압을 규정한다. D2~D4의 HIGH 점등 배선 유지에 유리하다. [Adafruit PCF8574 안내](https://learn.adafruit.com/adafruit-pcf8574)에서 HIGH는 약한 풀업이므로 LED 양극을 전원에 저항으로 연결하고 LOW로 켠다. [TI TCA6408A SCPS192E 1·4쪽](https://www.ti.com/lit/ds/symlink/tca6408a.pdf#page=4)은 버스와 포트 전원을 분리해 전압 변환을 지원하고 외부 리셋 입력이 있다. 기존 U15와 같은 단일 전압으로 사용할 때는 이 전압 변환 기능이 필요하지 않다. 부품 선정은 미확정이다.
- **충전 입력 보호 검토** [TI TCA9534 SCPS197D 5~6쪽](https://www.ti.com/lit/ds/symlink/tca9534.pdf#page=5)에서 P0~P7은 동작 중 5.5 V까지 입력할 수 있다. 입력 절대최대 6 V, 입출력 클램프 절대최대 ±20 mA, VIK 최솟값 −1.2 V(−18 mA), HBM ±2 kV, CDM ±1 kV는 TCA9535와 같다. SCL·SDA의 권장 입력 상한은 VCC다. 전원 0 V에서 Ioff는 별도 명시되지 않았다. 경기정 CHRG의 직렬 100 kΩ 시험안은 5 V 기준 유입 전류 상한 50 µA이며 전원 차단 시험은 별도다. U15 교체 결정은 없다.
- **패키지 근거** [TI TCA9534 SCPS197D 1·3쪽](https://www.ti.com/lit/ds/symlink/tca9534.pdf#page=1)과 [TI TCA9534PWR 제품 정보](https://www.ti.com/product/TCA9534/part-details/TCA9534PWR), [TI TCA9535 SCPS201F 1쪽](../sources/ui-can-2026-12-06/TCA9535.pdf#page=1)을 대조했다. PW 외형은 다리 포함 7.8 × 6.4 mm에서 5.0 × 6.4 mm로 짧아진다. 외형 면적 기준 약 36% 감소한다.
- **후속 사용자 결정** [경기정·코치보트의 다음 개정 U15](pending-changes.md#c42-u15-tca9534)는 **TI TCA9534, TSSOP-16(PW), 8개 입출력**으로 확정했다. 주문 기준 품번은 TCA9534PWR이다. 핀 배정과 배선 및 펌웨어 변경은 후속 작업이다. 현재 C42의 TCA9535PWR(TSSOP-24), 기판, 실장표와 펌웨어는 유지한다.

<a id="c42-u28-p04-ioff"></a>
#### C42 · 경기정 U28과 U15 P04의 충전 상태 입력

- **원문** [TI TCA9535 SCPS201F 5~7·17쪽](../sources/ui-can-2026-12-06/TCA9535.pdf#page=5). 동작 중 P04는 5.5 V까지 입력할 수 있다. 입력 절대최대는 6 V다. VIK 시험은 음전류 −18 mA, 전원 1.65~5.5 V 조건이다. IIOK ±20 mA는 절대최대이며 양의 입력에서 전원으로 향하는 다이오드의 유무나 무전원 누설을 명시하지 않는다. [TI SN74LVC1G34 SCES519O 6·10쪽](../sources/usb-bias-sense-c22/sn74lvc1g34.pdf#page=6)은 VCC=0 V, 입력 또는 출력 5.5 V에서 Ioff 최대 ±10 µA를 규정한다. [UMW TP4054 2025년 5월판 3·11쪽](https://www.umw-ic.com/static/pdf/eb3610588054f57e6e6a0d4a4c0d470b.pdf#page=3)의 CHRG는 충전 중 LOW, 충전 완료 시 고임피던스인 오픈드레인이다.
- **적용** C42 넷리스트와 [경기정](C42/main-Race_I2C.csv)·[코치보트](C42/main-Coach_I2C.csv) 대조. 경기정은 VEXT_CHG에서 R60 10 kΩ과 D12·R28 1 kΩ 두 경로가 U7.1과 U28.2에 닿고 U28.4가 U15.8(P04)에 연결된다. R106은 비운다. 코치보트는 U28을 비우고 R106으로 P04를 접지 쪽에 고정한다.
- **설계 판단** 경기정의 논리 레벨 변환에는 U28이 필수적이지 않다. P04는 입력 전용으로 유지하고 P05가 LOW일 때만 읽는다. 단순 미실장 시 신호가 끊긴다. 저비용 시험 후보는 U28 대신 입력과 출력 사이에 10 kΩ 직렬 저항을 넣는 방식이다. VEXT_CHG 5 V와 명목 저항 기준 해당 경로의 정상상태 전류 상한은 0.5 mA다. 실제 역급전 전류는 미측정이다. 충전 완료 후 외부 전원 유지 상태에서 주 전원 차단 시 잔류 전압과 재기동, 충전 중·완료 판독을 확인한다.
- **사용자 요청 범위** 입력 보호와 버퍼 필요성 조사다. 삭제나 대체는 미결이다.

- **전기 특성 추가 대조** [TI SCPS201F 5·7·16쪽](../sources/ui-can-2026-12-06/TCA9535.pdf#page=5). VIK 최솟값 −1.2 V는 II=−18 mA, VCC=1.65~5.5 V에서의 음전압 클램프 시험이다. P 포트 누설은 입력이 VCC일 때 최대 +1 µA, GND일 때 한계 −1 µA다. HBM ±2 kV·CDM ±1 kV는 정전기 시험이다. [TI TCA9535 SCPM040 IBIS 모델](https://www.ti.com/lit/zip/scpm040) Rev 1.0, 2016-11-16의 PW 8번 P04는 io 모델을 쓴다. io_3p3의 GND Clamp 및 POWER Clamp 표에서 전원 3.3 V·핀 5 V 부근 양의 입력에 따른 급격한 도통은 보이지 않는다. 이 표는 등가 동작 모델이며 내부 다이오드 실물의 회로도가 아니다. 모델 주석의 Rpullup은 데이터시트 16쪽의 내부 풀업 제거 설명과 차이가 있고 전원 0 V 모델도 없어 직류 역급전량 산정에는 쓰지 않았다. U28 삭제 결정 없음.

- **직렬 저항 시험안** [UMW TP4054 2025년 5월판 6·11쪽](https://www.umw-ic.com/static/pdf/eb3610588054f57e6e6a0d4a4c0d470b.pdf#page=6)에서 CHRG는 5 mA일 때 0.35 V이며 충전 종료 시 고임피던스다. 경기정 C42 앞면 USB 아래 기준, 중심 간격이 약 2.77 mm인 U28 패드 2(왼쪽 가운데)와 4(오른쪽 아래) 사이에 10 kΩ을 넣고 U28·C85·R106을 비우는 대안이다. R60·D12·R28은 유지한다. 신호 입력 전류가 1 µA라면 직렬 전압 강하는 10 mV다. 입력 5 V에서의 누설 보증값은 아니다.
- **산정 조건** VEXT_CHG=5 V에서 충전 완료 시 P04가 고임피던스이면 약 5 V에 접근한다. 주 전원 차단 시 가상의 P04 클램프 0.3 V와 D12 순방향 강하 1.8 V를 적용해 (5−V₂)/10k + (5−1.8−V₂)/1k = (V₂−0.3)/10k를 풀면 V₂≈3.11 V, 직렬 저항 양단 약 2.81 V, 입력 방향 약 0.28 mA다. 클램프 유무와 두 전압은 실측값이 아니다. 명목 10 kΩ에 5 V 전부가 걸리는 상한은 0.5 mA다. 배선도와 예상치 검토만 진행했고 설계·실장 변경은 미결이다.
- **충전 표시 D12 영향** 위의 C42 경기정과 동일한 5 V 가정에서 D12와 R28은 U28 대체 직렬 저항의 앞쪽에서 분기한다. 충전 중 CHRG를 0.35 V로 가정하면 D12 전류는 (5−1.8−0.35)/1k ≈ 2.85 mA다. 완충 후 P04가 고임피던스이면 D12는 꺼진다. 주 전원 차단 때 P04가 0.3 V에 잡히는 가정에서는 R60으로 약 189 µA, D12·R28로 약 92 µA가 흘러 희미하게 켜질 수 있다. [Lite-On LTST-C190KRKT DS-22-99-0151 5쪽](https://optoelectronics.liteon.com/upload/download/DS-22-99-0151/LTST-C190KRKT.PDF#page=5)의 전압 정격은 20 mA 시험값이며 위 1.8 V는 저전류 가정이다. 전류와 밝기는 실측 전이다. 직렬 저항을 100 kΩ으로 높이면 동일한 가정에서 LED 가지에 걸리는 전압이 약 0.43 V로 줄어든다. 저항 변경은 미결이다.
- **100 kΩ 직렬 판독 검토** [TI TCA9535 SCPS201F 6~7쪽](../sources/ui-can-2026-12-06/TCA9535.pdf#page=6) 및 위 UMW 자료 기준. 경기정 R106 미실장, U15 P04 입력, VCC 3.4 V에서 LOW 기준 ≤1.02 V, HIGH 기준 ≥2.38 V다. VEXT_CHG 5 V에서 각 방향 불리한 누설 1 µA를 예로 들면 충전 중 0.35+0.10=0.45 V, 완충 후 R60을 포함해 5−0.11=4.89 V로 정적 판독이 예상된다. 1 µA는 데이터시트의 입력 0 V 또는 VCC 시험 수치여서 실제 5 V 입력 보증치는 아니다. 완충 시 R60만으로도 문턱까지 허용되는 총 전류는 약 23.8 µA다. 사용자 질문에 따른 계산이며 실장 변경 결정은 없다.
- **후속 사용자 결정** [경기정 U28을 100 kΩ 직렬저항으로 대체하는 안](pending-changes.md#c42-u28-100k-series)을 다음 개정 목록에 등록한다. 현행 회로도와 실장표는 유지하며, 위 계산값은 실측 전이다.

<a id="c42-red-led-comparison"></a>
#### C42 · 적색 상태등과 충전등의 정면 밝기 비교

- **원문** [Kingbright APTD1608LSURCK DSAO7433 V.6A 1~2쪽](../sources/led-c40/APTD1608LSURCK.pdf#page=1)은 반치 전각 60°이고 광도 시험은 2 mA다. [Lite-On LTST-C190KRKT DS-22-99-0151 5쪽](https://optoelectronics.liteon.com/upload/download/DS-22-99-0151/LTST-C190KRKT.PDF#page=5)은 반치 전각 130°이고 광도 시험은 20 mA다. 두 표의 광도 수치를 그대로 나눈 값은 실제 밝기 비율로 쓸 수 없다.
- **적용·판단** [경기정 실장표](C42/main-Race_I2C.csv)와 C42 넷리스트에서 D1~D4는 Kingbright와 470 Ω 조합이다. 출력 전압 3.4 V와 LED 전압 1.75 V를 가정하면 약 3.51 mA다. 실제 출력 강하와 LED 동작점은 다를 수 있다. D12는 Lite-On에 R28 1 kΩ을 사용하며 위 조건에서 약 2.85 mA다. 모두 적색이지만 충전등은 빛이 더 넓게 퍼져 정면에서 상대적으로 어둡게 보일 가능성이 높다. 실측 전이며 [D20 전원등은 시제품 미실장](#c42-power-led-open)이다.
- **사용자 요청 범위** 상대 밝기 비교다. 저항과 LED 변경은 결정하지 않았다.
- **사용자 정정 · 동일 LED 실물 기준** 사용자가 실제 조립에는 D1~D4와 D12에 같은 적색 LED를 쓴다고 확인했다. 위 품번과 배광 차이는 설계 실장표에 한정하며 이번 실물 밝기 비교에서는 제외한다. 공통 Vf=1.8 V, 상태등 출력 3.4 V, 충전부 VEXT_CHG=5 V, CHRG LOW=0.35 V 가정에서 상태등 각 470 Ω은 3.40 mA, 충전등 R28 1 kΩ은 2.85 mA로 약 16% 적다. 시감 밝기 차이는 이 비율로 단정할 수 없다. 전류를 맞추면 837 Ω, 근접한 820 Ω은 약 3.48 mA다. 실제 전압과 광도는 미측정이며 품번 확정·저항 변경 지시는 없다.
- **후속 사용자 결정** 이번 경기정 시제품은 충전 표시등 D12의 직렬저항 R28에 1 kΩ을 실장한다. [다음 개정에서 R28을 820 Ω으로 변경](pending-changes.md#c42-r28-820)해 같은 적색 LED를 쓰는 D1~D4와 밝기 차이를 줄인다. 현행 회로도와 실장표는 유지한다.

<a id="c42-d9-band"></a>
#### C42 · 경기정 D9의 극성 표시

- **원문** [onsemi MBR140SFT1/D Rev. 7, 2023년 4월, 1쪽](../sources/tp4054-rak19007-20261208/mbr140sf.pdf#page=1). MBR140SFT1G의 L4F는 소자 코드, M은 날짜 코드다. 작은 점은 무연 패키지 표시이며 도면의 두 위치 중 어디든 올 수 있다. 몸체 끝을 가로지르는 띠가 캐소드다.
- **적용** [경기정 실장표](C42/main-Race_I2C.csv), C42 넷리스트와 B.Cu·B.SilkS 대조. 뒷면을 바라보고 USB 입구를 아래로 두면 D9 오른쪽 1번(K)은 VEXT_CHG, 왼쪽 2번(A)은 J6.1 SOLAR_5V다. 띠를 오른쪽 실크의 막힌 변에 맞춘다. [코치보트](C42/main-Coach_I2C.csv)는 미실장이다.
- **사용자 요청 범위** 조립 방향 확인이며 설계나 실장값 변경은 없다.


<a id="c42-bz1-polarity"></a>
### C42 · BZ1 압전 부저 방향

- **제조사 원문** [Mallory PT-2040PQ Rev F 1쪽](../sources/selected-parts-2026-12-06/PT-2040PQ-revF.pdf#page=1)의 외형도에는 극성 지정이 없다. [Diodes PAM8904E DS41667 Rev. 4-2 2쪽](../sources/antenna-c16/Diodes_PAM8904E_DS41667_Rev4-2.pdf#page=2)에서 U-QFN의 VO2는 6번 양의 출력, VO1은 7번 음의 출력이다.
- **현물 적용 기준** [4장](../preview/main-circuits.pdf#page=4)과 [C42 PCB](../../sailing_device_main.kicad_pcb)에서 앞면을 보고 USB 입구를 아래에 두면 BZ1의 오른쪽 원형 패드 2가 U3 VO2, 왼쪽 사각 패드 1이 U3 VO1에 연결된다. 경기정과 코치보트 I²C 실장표 모두 PT-2040PQ다.
- **조립 판단** 이 부저 하나를 양단 교번 구동하므로 두 다리를 바꿔 꽂아도 된다. 부품에 플러스 표시가 있으면 오른쪽 원형 패드에 맞춘다. 어느 쪽도 접지에 연결하지 않는다. 실장 방향 질의에 대한 기록이며 설계 변경은 없다.


<a id="c42-sensor-test-20261227"></a>
### C42 · 2026-12-27 · 첫 조립 보드 센서 통신 시험

- **원문과 연결** [Bosch BST-BMP581-DS004-13](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp581-ds004.pdf) 46~49쪽 및 §7.1, [CEVA 1000-3927 v1.17](../sources/selected-parts-2026-12-06/BNO08X-v1.17.pdf) 13~15·22~24·43쪽, [Telit 1VV0301705 Rev.5 13쪽](../sources/Telit_r5_p13_pinmap.jpg), [C42 핀맵](module-pinmap.md)과 실장표를 대조했다. U10 TX → U12.13 → R109 → U1.6(GPIO44). U2와 U30은 서로 다른 I²C 버스다.
- **실측** [03-bmp581](../../../esp32-test/03-bmp581/main/bmp581.c)에서 U15 0x20은 ACK, U30 0x46과 대체 주소 0x47은 연속 NACK였다. 첫 코드의 0xF8은 읽기 성공 여부를 분리하지 않아 식별값에서 제외했다. [04-bno086](../../../esp32-test/04-bno086/main/bno086.c)에서 0x4A·0x4B와 대조 주소 0x55까지 ACK로 표시됐고 SHTP 제품 정보 응답은 없었다. 두 신호선 확인 결과가 시도에 따라 달라 단락이나 납땜 상태를 확정할 수 없다. 이상 시 입력으로 복귀하도록 했다.
- **GNSS 수신** [05-gnss](../../../esp32-test/05-gnss/main/gnss.c)에서 115200 bps, 8N1로 수신했다. 완전히 기록된 연속 네 구간에서 NMEA 체크섬 일치 14+21+14+14=63건, 불일치 0건. GGA 품질 0, 사용 위성 0, RMC V. 송신 명령이나 설정 변경 없이 모듈에서 MCU로 오는 통신만 확인했다.
- **판단과 요청 범위** 표시등 네 개를 켜 두고 개별 기능을 시험했다. GNSS 위치 결정 및 안테나 성능은 미검증이며 보드나 실장값 변경은 없다.


### C42 · 2026-12-27 · 부저 시험과 경기정 충전 표시

- **원문과 연결** [Mallory PT-2040PQ Rev F 1쪽](../sources/selected-parts-2026-12-06/PT-2040PQ-revF.pdf#page=1), [PAM8904E DS41667 Rev 4-2 2~5쪽](../sources/antenna-c16/Diodes_PAM8904E_DS41667_Rev4-2.pdf#page=4), C42 U1.23 GPIO45 → U3 DIN → BZ1. [UMW TP4054 2025년 5월판 11쪽](https://www.umw-ic.com/static/pdf/eb3610588054f57e6e6a0d4a4c0d470b.pdf#page=11)과 경기정 실장표에서 R27은 3.3 kΩ, VEXT_CHG → D12 → R28 → U7.1이다.
- **실제 시험과 정정** 최초 부저 코드는 초기화하지 않은 페이드 기능에 의존해 재시작했다. 기본 듀티 설정과 갱신을 분리한 뒤 4 kHz 두 번의 소리를 사용자가 확인했다. 3~5 kHz와 2~4 kHz를 각 1초, 최종 [1~4 kHz](../../../esp32-test/06-buzzer/main/buzzer.c)를 2초 동안 한 번 출력했다. MCU 핀 상태 변화와 종료 후 LOW를 확인했다. 실제 음압 및 승압 배율은 미측정이다.
- **사용자 확인과 판단** 사용자는 경기정으로 조립했고 부저 시험은 통과로 판단했다. 녹화등만 1초 주기로 점멸하도록 요청했다. D12는 독립적인 충전 표시다. 충전 중 켜지고 충전 종료 시 꺼지며 배터리 미연결 시 점멸할 수 있다. 약 300 mA는 설정값이며 이 보드의 충전 전류 실측은 하지 않았다.
- **U7 전류 상한** [UMW TP4054 2025년 5월판 4·10~11쪽](https://www.umw-ic.com/static/pdf/eb3610588054f57e6e6a0d4a4c0d470b.pdf#page=10)은 방열을 고려한 PCB에서 약 500 mA까지 충전 가능하다고 명시한다. 11쪽 설정표의 600 mA는 4쪽 BAT 핀 최대 정격에도 해당한다. C42 경기정의 R27 3.3 kΩ 설정은 약 300 mA다. 칩 사양 질의이며 설정 변경이나 더 높은 전류에서의 열 검증은 하지 않았다.
- **경기정 충전 진단 · R27 실장 여부 재확인** USB 연결 중 충전등이 꺼져 있고 입력 전류 증가가 없었다. 사용자는 처음에 R27 미실장을 의심했으나 이후 3.3 kΩ을 납땜했다고 정정했다. 경기정 실장표의 3.3 kΩ은 R27 한 곳이다. 실물 접속과 충전 불량 원인은 미확정이다. [UMW TP4054 2025년 5월판 3쪽](https://www.umw-ic.com/static/pdf/eb3610588054f57e6e6a0d4a4c0d470b.pdf#page=3)의 PROG 설명에 따르면 C42 U7 5번과 GND 사이에 R27(3.3 kΩ 1% 0603)이 없으면 충전이 정지한다. 앞의 약 300 mA는 R27 실장 시 설정값이다. 실장 후 충전은 아직 확인하지 않았다. 배터리 단독 기동과는 다른 기능이다.
- **R27 이전 값 및 주문표 정정** [C13 검토](review-c13.md#L172)와 초기 회로의 TopPower TP4054에서 2.7 kΩ은 약 298 mA다. C30 저장본부터 C42까지 확인한 UMW TP4054와 3.3 kΩ은 약 303 mA다. 구버전 주문표에 P2.70KHCT-ND, 후속 주문표에 P3.30KHCT-ND가 모두 있어 한 판본으로 실제 구입품을 단정할 수 없다. [UMW 2025년 5월판 3·10~11쪽](https://www.umw-ic.com/static/pdf/eb3610588054f57e6e6a0d4a4c0d470b.pdf#page=3)의 명목 1 V 식에서 2.7 kΩ은 약 370 mA다. 실물 U7 제조사와 전류 미확인, 대체값 문의이며 회로 변경 결정은 없다.

<a id="c42-r27-charge-2k7"></a>
### C42 · 2026-12-27 · 경기정 R27 변경 확정

- **사용자 결정** 앞선 대체값 문의 이후 경기정 R27을 2.7 kΩ으로 바꾸기로 확정했다. [다음 개정 목록](pending-changes.md#c42-r27-charge-2k7)에 등록했다. 현행 회로도와 실장표는 유지한다.
- **근거와 적용 범위** [UMW TP4054 2025년 5월판 3·10~11쪽](https://www.umw-ic.com/static/pdf/eb3610588054f57e6e6a0d4a4c0d470b.pdf#page=3)의 명목 1 V 식으로 3.3 kΩ은 약 303 mA, 2.7 kΩ은 약 370 mA다. 현재 실물의 장착 여부와 충전 전류는 미확인이다. 코치보트에는 충전 회로를 실장하지 않는다.

<a id="c42-r33-en-300k"></a>
### C42 · 경기정 U8 EN 분압 변경 결정

- **사용자 결정** 다음 개정에서 경기정 R33만 300 kΩ으로 바꾼다. R100 100 kΩ, C81 100 nF와 코치보트 설정은 유지한다. [다음 개정 목록](pending-changes.md#c42-r33-en-300k)에 등록했다. 현행 회로도·PCB·실장표는 유지한다.
- **원문과 현행 회로** [TI TPS63070 SLVSC58B, 2019년 3월 개정, 6쪽](../sources/support-circuits-2026-12-06/TPS63070.pdf#page=6)의 EN 상승 문턱은 0.77/0.80/0.83 V, 하강 문턱은 0.67/0.70/0.73 V다. [6장](../../sheets/main_power_adc.kicad_sch)과 [경기정 I²C](C42/main-Race_I2C.csv)·[UART](C42/main-Race_UART.csv)에서 R33 330 kΩ, R100 100 kΩ이다. SYS_RAW 문턱 전압은 EN 문턱 전압에 (1 + R33/R100)을 곱한 값이다.
- **시제품 관찰과 정정** 사용자는 배터리 약 3.486 V에서 단독 기동 실패와 USB로 기동한 뒤 배터리만으로 동작한 경우를 보고했다. 기존 기동 3.44 V와 차단 3.01 V는 전형값이며 실패 원인은 실측으로 확정하지 않았다. 기동 후에는 기동 문턱 아래에서도 승압할 수 있다. [워치독이 U27만 차단](C34/README.md)할 때 U8이 계속 켜져 있으면 U8의 기동 문턱이 다시 적용되지 않는다.
- **설계 판단** 배터리 단독 기동 범위를 넓힌다. 변경 후 전형값은 기동 3.20 V, 차단 2.80 V다. EN 문턱 편차만 적용하면 각각 3.08~3.32 V, 2.68~2.92 V다. 저항 오차와 EN 입력 전류, 전원 경로의 강하는 별도다. 2.80 V는 보장 하한이 아니다. 실제 팩 사양과 시제품의 차단 전압을 대조한다.

<a id="c42-sensors-retest-1"></a>
### C42 · 경기정 센서 재작업 후 통신 재시험

- **근거** [CEVA BNO08X 1000-3927 v1.17 22~24쪽](../sources/selected-parts-2026-12-06/BNO08X-v1.17.pdf#page=22)과 [Adafruit I²C 읽기 예제](https://github.com/adafruit/Adafruit_BNO08x/blob/master/src/Adafruit_BNO08x.cpp#L285-L349)에서 헤더를 먼저 읽고 이어서 전체 패킷을 받는 순서를 대조했다.
- **U2 BNO086** [04-bno086](../../../esp32-test/04-bno086/main/bno086.c)에서 0x4A만 응답하고 0x4B와 대조 주소 0x55는 응답하지 않았다. 첫 헤더 1C 01 00 00, 이어서 읽은 헤더 1C 81 00 01의 길이와 채널은 같으나 순번이 달랐다. 두 순번의 일치를 강제하지 않고 전체 프레임 길이, 채널과 보고서 종류를 확인했다. 유효 프레임 7개, 처리 오류 0건, 제품 정보 보고서 4건, 마지막 소프트웨어 부품 번호 10003606, 버전 1.10. 보고서 4건 수신 뒤 추가 요청을 생략했다. 통신 통과이며 실제 가속도와 자세 출력은 미시험이다.
- **U30 BMP581** [03-bmp581](../../../esp32-test/03-bmp581/main/bmp581.c)에서 5개 연속 온전한 기록에 U15 0x20 응답, U30 0x46·0x47 모두 무응답. [Bosch BST-BMP581-DS004-13 31쪽](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp581-ds004.pdf#page=31)에 따라 전원·CSB 및 로컬 접합은 확인 대상이다. 원인은 미확정이다.
- **판단** 재작업과 판독 코드 변경이 모두 있었으므로 최초 증상을 납땜 한 가지 원인으로 단정하지 않는다. 두 앱은 녹화등 D1 점멸, D2~D4 점등과 무선 비활성 상태로 각각 시험했다. 마지막 기록 앱은 04-bno086이다.

<a id="c42-adc-snapshot-1"></a>
### C42 · 경기정 전압·전류 ADC 첫 단발 시험

- **근거와 설정** [배터리 분압 및 필터 검토](#c42-vbat-direct-rc-trial)와 [전류 측정 회로](C35/README.md#L59), [C42 핀맵](module-pinmap.md)에 따라 [07-adc](../../../esp32-test/07-adc/main/adc.c)에서 ADC1 채널별 곡선 보정을 적용했다. GPIO1은 2.5 dB, GPIO10은 0 dB다. TCA9535 P16의 활성화와 레지스터 복원에 성공했다.
- **USB 연결 상태의 한 번의 측정** GPIO1 보정 평균 955.19 mV(32개, 943~963 mV), 4.3배 환산 약 4.107 V. GPIO10 보정 평균 86.52 mV(약 1초간 500개, 76~98 mV), R117 20 mΩ × INA190A2 50 V/V 기준 평균 약 86.5 mA다. 펌웨어 기록 검증 뒤 보드 재연결 과정의 일시적인 포트 오류 이후 동일한 측정 결과를 반복 수신했다.
- **범위** 전압은 BAT 단자 추정치이며 배터리 장착 여부와 멀티미터 실측은 미확인이다. 전류는 R117을 지나는 주 전원 부하로, USB 입력·배터리 충방전 전류와 다르다. D1 점멸, D2~D4 점등 설정, 무선 및 부저 미구동 상태다. 반복 출력은 별도 표본이 아니다.
- **배터리 연결 상태 정정 및 재시험** 사용자가 배터리를 뺀 상태라고 확인한 시점의 BAT 단자 환산값은 4.109 V, 주 전원 평균 전류는 86.32 mA였다. 앞선 약 4.11 V를 셀 전압으로 해석하지 않는다. USB를 유지하고 배터리를 연결한 뒤 같은 07-adc 시험판을 재시작했다. GPIO1 보정 평균 830.00 mV(32개)로 BAT 단자 환산값은 3.569 V, GPIO10으로 측정한 주 전원 전류는 평균 86.17 mA(약 1초간 500개, 76~96 mA)였다. 배터리 충전 전류는 측정하지 않았다.

<a id="c42-boot-test-frequency"></a>
### C42 · 경기정 부팅 통합 시험과 부저 저주파 범위

- **사용자 결정** 통과한 개별 시험을 다음 시험에서도 부팅 때 한 번씩 유지한다. 기존 독립 시험을 보존한다. 저음 시작점은 검토 단계다.
- **실기 결과** [08-selftest](../../../esp32-test/08-selftest/main/boot.c) 첫 실행에서 D1 점멸 카운터가 증가하고 U15의 출력 설정을 읽어 확인했다. GPIO45에서 1~4 kHz를 2초간 201단계로 구동한 후 LOW로 복귀했다. 사용자 설명으로 R128·130만 실장한 3배 설정이다. 실제 음압은 측정하지 않았다. BNO086 제품 정보 2건, 처리 오류 0건, GNSS 정상 문장 21건, 체크섬 오류 0건, 위치 미결정. BAT 단자 환산 4.1076 V(32회), 보드 평균 86.87 mA(500회). 이 부팅의 배터리 연결 여부는 미확인이다. BMP581은 0x46과 0x47 모두 무응답이다.
- **제조사 자료** [Mallory PT-2040PQ Rev F 1쪽](../sources/selected-parts-2026-12-06/PT-2040PQ-revF.pdf#page=1)은 공진 4 kHz ±500 Hz이며 120 Hz는 정전용량 측정 조건이다. [구판 Rev B 2쪽](https://www.farnell.com/datasheets/1916400.pdf#page=2)의 음압 곡선은 1 kHz부터 표시된다. [Diodes PAM8904E DS41667 Rev 4-2 1쪽](../sources/antenna-c16/Diodes_PAM8904E_DS41667_Rev4-2.pdf#page=1) 입력 범위는 20 Hz~300 kHz다.
- **판단** 그래프의 시작점과 구동기 입력 하한만으로 부저에서 실제로 들리는 가장 낮은 주파수를 정할 수 없다. 1 kHz 아래는 실제 청취로 판단한다.
- **후속 결정과 실기 결과** 사용자가 청감상 3배와 2배의 차이가 작아 2배 설정으로 복귀했다고 알렸다. [통합 시험 부저 코드](../../../esp32-test/08-selftest/main/buzzer.c)만 500 Hz에서 4 kHz까지 3초간 한 번 올리도록 변경했다. 재부팅 기록에서 GPIO45 PWM 301단계, 처음·중간·끝 500·2250·4000 Hz, 3000 ms, 종료 후 LOW를 확인했다. 음압 및 2배 구동 전압은 측정하지 않았다. BNO086 제품 응답 2건, GNSS 정상 문장 21건, BAT 단자 환산 4.1097 V, 보드 평균 77.99 mA, BMP581 두 주소 무응답이다.
- **부저 후속 시험** 사용자 요청으로 08-selftest의 최고음만 3 kHz로 낮췄다. 보드에서 처음·중간·끝 500·1750·3000 Hz, 301단계, 3000 ms, 종료 후 LOW를 확인했다. GPIO45 구동 기록이며 음압 측정은 하지 않았다.

<a id="c42-bmp581-i2c-local"></a>
### C42 · U30 방향과 별도 실장 연결 확인

- **제조사 원문** [Bosch BST-BMP581-DS004-13 31·38·46·48·68쪽](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp581-ds004.pdf#page=68). 68쪽 그림 29의 윗면 기준으로 1번 모서리가 왼쪽 위일 때 압력 포트는 오른쪽 위다. 46쪽 핀 설명 그림은 회전되어 있으므로 1번으로 맞춰 본다. 6번 CSB는 기동 시 VDDIO에 연결해야 한다. LOW가 되면 전원 재인가 전까지 I²C가 비활성화될 수 있다.
- **적용** [확장 시트](../../sheets/main_expansion.kicad_sch), [메인 PCB](../../sailing_device_main.kicad_pcb), [경기정 I²C 실장표](C42/main-Race_I2C.csv)를 대조했다. 앞면에서 USB를 아래로 두면 U30 삼각 실크는 왼쪽 위, C88은 위, C89는 왼쪽이다. 1·6·10은 +3V3, 2는 UI_SCL, 4는 UI_SDA, 3·5·7·8·9는 GND다. 미사용 INT는 비활성으로 둔다. R48·49는 공유 4.7 kΩ, C88·89는 각 100 nF이다. 별도 직렬 점퍼가 없다.
- **확인 범위** 기존 통합판을 재시작한 시험에서도 U15 출력 설정 읽기는 성공했으나 BMP581은 두 주소 모두 무응답이다. 실제 방향, 접합, 전원 전압은 실물 확인 전이다. 설계나 실장 변경 결정은 없다.


<a id="c42-bmp581-reseat-addr46"></a>
### C42 · U30 재실장 후 통신 복구와 측정 대기

- **원문** [Bosch BST-BMP581-DS004-13](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp581-ds004.pdf#page=25) 2쪽 동작 온도 −40~85 °C, 16쪽 강제 측정, 25~26·54쪽 내부 인터럽트 소스, 46쪽 접지된 INT 출력 비활성 조건, 51·58쪽 식별값과 NVM 상태.
- **실기 결과** 사용자가 U30을 다시 실장한 뒤 기존 [통합판](../../../esp32-test/08-selftest/main/bmp.c)의 부팅 결과를 USB로 읽었다. 0x46에서 ID 0x50, STATUS 0x02로 응답했다. 기존 두 주소 무응답은 재실장 전 결과다. 한 번의 부팅 기록이 반복 출력됐고 측정 과정에서 ESP_ERR_TIMEOUT이 반환됐다. 실제 온도와 기압은 확보하지 못했다.
- **판단** 현재 코드는 초기값 0인 INT_SOURCE의 drdy_data_reg_en을 설정하지 않고 완료 플래그를 기다린다. 구간별 오류 기록이 없어 시간 초과의 원인은 미확정이다. 냉각 후 INT_CONFIG.int_en은 0으로 유지하고 내부 완료 소스 설정 또는 강제 측정 뒤 대기 복귀와 데이터 레지스터 읽기를 검토한다. 열이나 납땜 불량으로 단정하지 않는다.
- **사용자 결정** 재실장 사실과 잔열을 알렸다. 회로 및 프로그램 변경은 하지 않았다.

<a id="c42-u10-telit-suffix-comparison"></a>
### C42 · U10 표준품과 잉여 재고 출하 사양 비교

- **원문과 적용** [경기정 실장표](C42/main-Race_I2C.csv)의 SE868SYD160T001000은 [Braemac 유통 사양](https://www.findchips.com/detail/SE868SYD160T001000/Telit)상 FW1.6.0-N115 L1+L5다. [XScomponents 판매자 라벨](https://xscomponents.com/wp-content/uploads/2023/03/ED4C1950-3B94-4FD6-B214-97D87FCDC9CB.jpg)의 SE868SYD110T003000은 FW1.1.0-N115 L1-DEFAULT다. 모두 웹 자료로 실물 펌웨어를 읽은 결과는 아니다.
- **적용 사례** [Swift SE868SY-D EVK 가이드](https://support.swiftnav.com/support/solutions/articles/44002527087-using-skylark-dx-with-telit-se868sy-d-receiver)에서 Skylark Dx 시험은 V50_130_N115_0104 이상을 요구한다. [Telit 제품 설명](https://www.telit.com/devices/se868sy-d/)에는 MSM4·MSM7 출력이 기재되어 있다.
- **판단과 사용자 결정** 기존 U10 선정을 유지한다. 저가품은 출하 당시 Swift 예제의 버전 조건을 충족하지 않는다. L1 기본 설정만으로 L5 지원 여부를 확정할 수 없다. 하드웨어 동일성, 펌웨어 교차 설치 및 실제 보정·원시 관측 출력은 미검증이다. 사용자는 차이 확인을 요청했고 대체 구매는 결정하지 않았다.


<a id="c42-bmp581-drdy-pass"></a>
### C42 · U30 BMP581 재실장 후 온도·기압 읽기 통과

- **원문** [Bosch BST-BMP581-DS004-13](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp581-ds004.pdf#page=25) 9~10쪽 환산, 16쪽 강제 측정, 25~26·54쪽 DRDY, 46쪽 미사용 INT 접지 조건.
- **적용** [통합판 bmp.c](../../../esp32-test/08-selftest/main/bmp.c)에서 INT_SOURCE(0x15)에 0x01을 써 내부 측정 완료 상태를 활성화했다. 실제 접지된 INT 출력은 비활성으로 유지했다. 무선 비활성, 기존 부팅 시험 유지. ESP32-S3 앱만 기록하고 해시 검증 후 재시작했다.
- **실측과 판단** 부팅 1회 측정에서 주소 0x46, ID 0x50, 센서 온도 23.22 °C, 현지 기압 1018.35 hPa. 재실장 이후 통신과 측정값 읽기 모두 통과했다. 앞선 시간 초과가 잔열 때문인지는 판단할 수 없다. 연속 측정과 절대 정확도 검증은 하지 않았다.
- **사용자 요청** 온도·기압을 읽어 달라는 요청으로 시험했다. 회로·실장 변경 없음.


<a id="c42-u7-absent-batt-pulse"></a>
### C42 · 경기정 U7 배터리 미연결 시 D12 점멸

- **제조사 원문** [UMW TP4054 2025년 5월판 11~12쪽](https://www.umw-ic.com/static/pdf/eb3610588054f57e6e6a0d4a4c0d470b.pdf#page=11). 입력 전원을 공급하고 배터리를 연결하지 않으면 CHRG가 펄스를 출력한다. BAT에 10 µF를 연결한 경우 점멸 주기는 약 0.5~2초다.
- **적용 사례** [경기정 실장표](C42/main-Race_I2C.csv)와 [충전 시트](../../sheets/main_battery.kicad_sch)의 U7 UMW TP4054, C24 10 µF, 충전등 D12. 사용자가 USB만 연결하고 배터리를 뽑았을 때 점멸을 관찰했다. 주기는 실측하지 않았다.
- **판단** 배터리를 빼면 점멸하는 동작은 해당 조건의 사양과 일치한다. USB 단독 보드 구동이 가능하고 무배터리 상태의 BAT 전압은 셀 전압을 의미하지 않는다. 소등만으로 완충을 확정할 수 없다.
- **사용자 결정** 동작 확인 요청으로 설계 변경은 없다.


<a id="c42-display-pps"></a>
### C42 · 경기정 디버그 OLED 및 D2 펄스 시험

- **원문** [Telit SE868SY-D HW User Guide 1VV0301705 Rev.1 23쪽 §5.3.3](https://atoma.spb.ru/sites/default/files/documents/telit_se868syd_hardware_design_guide_r1.pdf#page=23), [EVK User Guide 1VV0301700 Rev.0 13쪽 표 4-1](https://atoma.spb.ru/sites/default/files/documents/telit_se868sy_d_evk_user-guide_r0.pdf#page=13)의 DL102 사례, [CEVA BNO08X v1.17 40쪽 그림 4-1](../sources/selected-parts-2026-12-06/BNO08X-v1.17.pdf#page=40), [SH-2 회전 벡터](https://github.com/ceva-dsp/sh2/blob/main/sh2_SensorValue.c), [SparkFun LCD-23453 하드웨어 안내](https://docs.sparkfun.com/SparkFun_Qwiic_OLED_1.3in/hardware_overview/).
- **적용 사례** [C42 핀맵](module-pinmap.md), [경기정 실장표](C42/main-Race_I2C.csv), 기판과 회로도를 대조했다. U10.28 → U12.5/12 → GPIO41 입력, U15 P00 → R44 → D2 출력이다. [09-display](../../../esp32-test/common/bringup/boot.c)에서 부팅 시험 후 실제 상승 에지를 받아 짧은 입력도 보이도록 100 ms 점등한다. 확장칩 제어 지연이 있으므로 광학 시각 기준으로 쓰지 않는다.
- **검증** 화면 초기판에서 사용자가 숫자 표시와 방위 변화를 확인했다. 구분선 제거와 PPS 적용 후 앱 기록 해시 일치. OLED 0x3D 응답과 4 Hz 갱신, BNO086 제품 응답, BMP581 측정, ADC와 부저 PWM을 확인했다. 부팅 GNSS 21문장 정상, 오류 0, 위치 미확정. 초기 관측 3회에서 PPS 입력 준비 완료, 에지 0, 점멸 0, LED 오류 0. 모의 입력 두 번에 P00만 두 번 점멸하는 것을 다른 출력 조합 128개로 확인했다. 실외 PPS 점멸과 위치 획득 관계는 미확인이다.
- **설계 판단** PPS 수신과 유효 위치를 구분한다. 초기 시험은 보드 +Y(USB 반대쪽)를 사용했다. 이후 [세움 장착](#c42-display-upright)으로 변경했다. 부팅 직후 정확도 0의 방위는 신뢰하지 않는다. J13 실측 전압은 미확인이고 보드 명목 3.4 V는 OLED 안내 상한 3.3 V를 초과한다. 해당 연결은 디버그 사례다.
- **사용자 결정** 일곱 값 중 항법 세 값을 크게 유지하고 구분선을 없앴다. GPS 위치 유효 여부로 D2를 켜는 초기 제안 대신 실제 PPS에 연동한다. 회로도와 실장표는 유지했다.

<a id="c42-display-upright"></a>
### C42 · 경기정 세움 장착과 세 줄 화면

- **사용자 결정** 기본은 세움이다. GPS 안테나가 위, USB가 아래, 부저와 RAK가 있는 부품 면은 사용자를 향하고 뒤쪽이 선수다. 첫 줄에는 헤딩·힐·피치, 둘째 줄에는 COG·SOG, 마지막 줄에는 온도·기압을 표시한다. 전압과 전류는 OLED에서만 제외한다.
- **원문과 대조** [CEVA 1000-3927 v1.17 40쪽 §4 그림 4-1](../sources/selected-parts-2026-12-06/BNO08X-v1.17.pdf#page=40), [기판 U2](../../sailing_device_main.kicad_pcb), [경기정 실장표](C42/main-Race_I2C.csv), [기존 딩기 부호 규약](../../../dinghy/PROTOCOL.md). 부품 면에 실장된 BNO086의 +X는 우현, +Y는 위, −Z는 선수다.
- **적용** [09-display](../../../esp32-test/common/bringup/bno.c)에서 센서의 기본 축을 유지한다. 회전 벡터로 선수축을 수평면에 투영해 자북 기준 헤딩을 얻고 같은 회전에서 우현 하강을 힐 양수, 선수 들림을 피치 양수로 계산한다. 선수가 수직에서 약 5.7° 이내면 헤딩과 힐은 대시로 표시하고 피치는 유지한다. 자세 갱신이 1초 넘게 없으면 세 항목을 모두 숨긴다. 눕힘 모드 자동 전환이나 센서 영구 기록 변경은 없다.
- **검증** 기울기와 헤딩 22,680개 조합을 Q14로 모의 시험해 각도 오차 0.02° 미만을 확인했다. 화면 1,083개 조합에서 세 행 간격과 전압·전류 미표시를 확인했다. ESP32-S3에 기록 후 해시 일치, 0x3D OLED 갱신과 U2 응답을 확인했다. 부팅 후 피치 −85.2°에서 헤딩·힐은 무효, GNSS는 위치 미결정이었다. 모의 시험 오차는 실물 방위 정확도를 뜻하지 않는다. 실제 장착 후 방향과 영점, 자력계 정확도는 추가 확인한다.


<a id="c42-bno-guide"></a>
### C42 · 경기정 BNO086 부팅 보정 안내

- **관찰과 정정** 사용자가 야외에서 별도 자기 나침반과 COG가 비슷하고 화면상 헤딩만 약 150° 차이 났다고 보고했다. 이후 USB에서 본 평평한 자세의 회전 벡터 정확도는 4회 모두 0이었다. 야외 오차가 난 순간의 자력계 상태나 원인은 확인하지 못했다. 기존 시험판은 자북 회전 벡터를 사용하면서도 신뢰도가 낮은 값을 그대로 표시했다. 첫 방위를 빼는 코드가 없고 자동 보정 기능은 기본 활성화되므로, 보정값이 전혀 없었다거나 켤 때마다 영점이 재설정된다고 단정할 근거는 없다.
- **제조사 원문** [CEVA 1000-3927 v1.17 32, 38~39쪽](../sources/selected-parts-2026-12-06/BNO08X-v1.17.pdf#page=38), [보정 절차 1000-4044 v1.6 3~6쪽](https://cdn.sparkfun.com/assets/8/8/9/3/4/BNO08X-Sesnor-Calibration-Procedure.pdf#page=3), [SH-2 1000-3625 v1.9 52~54, 71~73쪽](https://www.ceva-ip.com/wp-content/uploads/SH-2-Reference-Manual.pdf#page=52). 보정 중 자기장 보고 주기는 20 ms이며 자력계 신뢰도가 2 또는 3일 때 저장한다. 가속도계와 자력계 동적 보정을 사용한다.
- **사용자 결정** 전원을 켜면 한글 화면과 부저로 동작을 하나씩 안내한다. 회전과 복귀의 방향과 각도를 표시하고 끝난 뒤 기존 세 줄 화면으로 넘어간다.
- **구현 판단** [동작 판정](../../../esp32-test/common/bringup/guide.c)은 자북 변화의 영향을 받지 않는 게임 회전 벡터를 사용한다. 정지 자세 네 개와 세 축의 왕복을 확인한 뒤 최신 자력계 상태가 0.8초 이상 중간 이상일 때에만 Save DCD를 한 번 요청한다. 명령 종류·시퀀스·상태까지 확인한다. [메인 화면](../../../esp32-test/common/bringup/bno.c)은 자북 회전 벡터와 자력계 상태를 각각 확인한다. 편각이나 고정 오프셋은 추가하지 않았다.
- **검증 범위** 호스트 모의 시험에서 축 구별, 왕복과 자세 유지, 신뢰도 부족, 정지된 데이터, 시간 초과를 확인했다. 첫 안내판의 ESP32-S3 기록 해시는 일치했다. 보정값 저장 및 전원 재투입 후 외부 나침반과의 방위 비교는 별도 실측이 필요하다. 회로와 실장표는 그대로다.


<a id="c42-epe"></a>
### C42 · 경기정 GNSS 수평 위치 오차 표시

- **사용자 결정** COG와 SOG 옆에 수신기가 추정한 위치 오차를 미터로 표시한다. HDOP를 미터로 환산하지 않는다.
- **근거와 정정** [Telit GNSS Software Extensions User Guide 1VV0301544 Rev. 7 11쪽 표 3](https://www.sensor360.org/files/uploads/pdf/587f5cb9344429373e565e45f6a1975c.pdf#page=11)은 SE868SY-D(V50)의 PTWSEPE 출력을 명시한다. [25~27쪽 §3.5](https://www.sensor360.org/files/uploads/pdf/587f5cb9344429373e565e45f6a1975c.pdf#page=25)에 따라 모듈 재시작 시 꺼지는 출력을 앱 시작 때 한 번 켜고, 응답 시각 다음의 EHPE(수평 위치 오차 추정, 1σ, m)를 읽는다. 제품표의 CEP50이나 고도 오차 EVPE와 별개의 값이다.
- **적용 경로** [C42 기판](../../sailing_device_main.kicad_pcb)과 [경기정 실장표](C42/main-Race_I2C.csv)를 대조했다. U1.7 GPIO43 → R105 → R108 → U12.11/6 → U10.11로 설정 명령을 보내며 응답은 기존 GPIO44로 받는다. J1에 외부 UART를 동시에 연결하지 않는다. U10 품번은 SE868SYD160T001000이다.
- **프로그램** [09-display](../../../esp32-test/common/bringup/gnss.c)는 체크섬, 유효 RMC와 시각 차이(인접 1초 이내), 2.5초 이내의 수신을 확인한다. 좌표와 UTC는 USB에 출력하지 않는다. 동작 모드·항법 주기·PPS 설정과 기판은 변경하지 않았다.
- **검증** 문서 예문, 손상된 체크섬, 무효 RMC, 자정 경계, 오래된 값, 빈 값과 오류 응답을 모의 검증했다. [수평 오차 단위 시험](../../../esp32-test/09-display/tests/epe_test.c)을 통과했고 ESP32-S3의 앱 기록 해시가 일치했다. 실기에서 텔릿 EPE 출력 설정 성공 응답(ack=1), 부팅 수신 61문장 체크섬 정상, 메인 화면 갱신을 확인했다. 당시 위치가 유효하지 않아 ACC 숫자는 미확인이다. 이 부팅에서 BNO086 자력계 상태 3과 Save DCD 명령 성공 응답, 저장 완료 뒤 메인 화면 전환을 확인했다. 보정 단계의 수신 오류 누계 52건과 메인 화면에서 힐·피치가 유효한데도 간헐적으로 헤딩이 빠진 현상은 따로 조사해야 한다.

<a id="c42-heading-validity"></a>
### C42 · 메인 화면 헤딩 표시 조건 정정

- **사용자 관찰** 기판을 세우고 힐이 0° 부근, 피치가 ±10° 이내일 때도 헤딩이 간헐적으로 사라졌다. 이전 USB 기록에는 힐 −2.3°, 피치 −4.6°, 회전 벡터 신뢰도 3에서 헤딩이 빠진 사례가 있다. 당시 자력계 단독 보고의 지연과 신뢰도 하락 중 어느 쪽인지 확인할 수 없다.
- **원문** [CEVA SH-2 1000-3625 v1.9 §6.5.18, 71~73쪽](https://www.ceva-ip.com/wp-content/uploads/SH-2-Reference-Manual.pdf#page=72). 자북 회전 벡터(0x05)의 상태와 12~13바이트의 추정 오차(Q12 라디안)를 같은 보고에서 읽는다. [보정 절차 1000-4044 v1.6 3~6쪽](https://cdn.sparkfun.com/assets/8/8/9/3/4/BNO08X-Sesnor-Calibration-Procedure.pdf#page=3)의 자력계 상태 확인은 보정과 저장에 유지한다.
- **구현 판단** 이전 메인 화면에서 자력계 단독 보고가 0.5초 넘게 없거나 상태가 2 미만일 때 헤딩을 지우던 조건을 제거했다. [자북 헤딩 계산](../../../esp32-test/common/bringup/heading.h)은 정상 회전 벡터의 신뢰도 2 이상과 추정 오차 180° 미만을 요구한다. 추정 오차 10° 이상에는 물결표를 붙인다. 이 경계는 시험판 표시 정책이다. 1초 초과 미갱신, 비정상 자세값, 수직에 가까운 선수 방향에 대한 차단은 유지했다. 보정 저장과 GNSS ACC 처리는 유지했다.
- **검증** [헤딩 시험](../../../esp32-test/09-display/tests/heading_test.c)과 보정·EPE 시험을 통과했다. 별도로 보고 처리 경로에 피치 −20°~20°, 자력계 상태 4종과 지연 3종을 조합한 492건을 입력해 유효 헤딩이 유지됨을 확인했다. 앱을 기록한 뒤 해시 일치와 보정 안내 진입을 확인했다. 이 모의 시험은 실제 자북 정확도를 측정하지 않는다.
- **수정판 실기 관찰** 보정 안내 이후 메인 화면의 USB 기록 6개 모두 헤딩이 유효했다. 피치 −19.6°~−1.1°, 회전 벡터 신뢰도 3, 추정 오차 4.8°~5.0°였다. 초당 1회 읽은 기록이며 모든 화면 갱신이나 외부 나침반 대비 정확도를 확인한 것은 아니다.

<a id="c42-coach-usb-lora-power"></a>
### C42 · 코치보트 USB 전원 LoRa 시험용 실장 검토

- **사용자 결정 정정** [외부 워치독은 경기정과 코치보트 모두 유지](#c42-watchdog-keep)한다. 이번 코치보드는 주 전원 전류 측정만 생략한다. 디버깅용 microSD와 부저는 실장한다. 배터리, 충전부와 배터리 측정 회로는 제외한다. 이번 검토는 회로도나 양산 실장표를 변경하지 않는다.
- **원문** [TI TPL5010 SNAS651A 4쪽](https://www.ti.com/lit/ds/symlink/tpl5010.pdf#page=4), [TPS22918 SLVSD76C 3·13쪽](https://www.ti.com/lit/ds/symlink/tps22918.pdf#page=3), [INA190-Q1 SBOS871A 3·27~28쪽](https://www.ti.com/lit/ds/symlink/ina190-q1.pdf#page=27). U26은 감시 출력으로 U27의 ON을 제어한다. U29는 R117 양단을 측정한다.
- **적용 사례** [회로도 5~7·9장](../preview/main-circuits.pdf#page=5), [실제 PCB](../../sailing_device_main.kicad_pcb), [코치보트 I²C 실장표](C42/main-Coach_I2C.csv), [손실장 안내 04C·05·12·16·44](C42/C42-hand-assembly.html)를 대조했다. USB J2 → D8 → D10과 NMEA J8 → F1 → D5 → U20 → D13은 SYS_RAW에서 합쳐진다. 이어서 U8 → 3V3_AON → U27 → 3V3_SW → R117 → +3V3 → U1.20·21로 공급한다. 코치보드 R33은 10 kΩ이고 R100·C81·Q6은 비운다.
- **시험용 판단** 05단계는 모두 유지한다. 16단계에서 U26·C82·R111·R112를 실장한다. DONE 검증까지 R114를 비워 두면 R113 10 kΩ이 U27.3을 HIGH로 유지한다. U29·C86과 12단계의 R118·C87은 생략할 수 있다. R117(1206, 20 mΩ, ERJ-8CWFR020V)은 반드시 연결한다. R83은 U15 P16 풀다운이므로 U15를 실장하고 P16을 입력으로 남길 때 유지한다. U15까지 비우면 R83도 생략 가능하다. 이번 코치보드는 전류 측정을 사용하지 않는다. R114를 비워 둔 동안은 외부 워치독으로 전원이 재시작되지 않는다. 전류 ADC 값을 유효값으로 표시하지 않는다. 이 부분 실장 구성의 실물 시험은 아직 남아 있다.
- **시제품 실장 구분** [코치보트 기본 실장표](C42/main-Coach_I2C.csv)와 PCB에서 microSD는 J9, R64~R68(각 10 kΩ), C55(100 nF), C56(10 µF)이다. 같은 20단계의 R54~R56은 J12 확장용이다. 부저는 BZ1·U3·C12~C15·R10과 [2배 설정](#c42-buzzer-2x-10k)의 R128·R129(각 10 kΩ)를 실장하고 R127·R130은 비운다. U5(MCP6042)는 점퍼 없이 비운다. 충전부를 뺄 때도 USB 전원용 03단계 D8·D10·R29·C23·C25·D11은 유지한다. microSD 기록과 LoRa 통신은 현재 무선 시험판에서 비활성이다.

<a id="c42-rlc-spacing"></a>
### C42 · 양산 실장 기준으로 앞뒷면 저항·인덕터·콘덴서 재배치

- **사용자 결정** 코치보드를 손으로 조립하면서 수동부품 사이에 여유가 큰 것을 확인했다. 다음 개정에서 메인보드 양면 전체의 저항·인덕터·콘덴서를 더 촘촘하게 재배치한다. 이번 손납땜은 기능 시험용이며, 다음 조립은 손납땜을 반복하지 않고 양산 실장으로 진행할 계획이다. [다음 개정 목록](pending-changes.md#c42-rlc-spacing)
- **원문과 적용 사례** [C42 PCB](../../sailing_device_main.kicad_pcb)의 앞면 패드 좌표·치수와 [코치보트 실장표](C42/main-Coach_I2C.csv)를 대조했다. 이웃한 패드 가장자리 간격은 R34·R35가 0.75 mm, C27·C28과 C30~C32가 각각 1.05 mm다.
- **설계 판단** 위 수치는 현행 배치의 예시다. 다음 배치에서 조립 업체의 실장 기준과 전기적 이격에 맞춰 간격을 정한다. 손납땜을 위해 확보했던 여유를 일괄 유지할 필요는 없다.

<a id="c42-series-470"></a>
### C42 · 470 Ω 통일 및 경기정·코치보트 GPS 필수 실장

- **원문** [C42 회로도 1장](../preview/main-circuits.pdf#page=1)과 [7장](../preview/main-circuits.pdf#page=7), C42의 경기정·코치보트 I²C 및 UART 실장표 네 종, [조립 가이드 12단계 15쪽](C42/C42-hand-assembly.pdf#page=15)과 [33단계 39쪽](C42/C42-hand-assembly.pdf#page=39)을 대조했다. [Panasonic ERJ-3EKF4700V 사양](https://industrial.panasonic.com/ww/products/pt/general-purpose-chip-resistors/models/ERJ3EKF4700V)은 0603, 470 Ω, ±1%, 0.1 W다. 제조사 웹판은 쪽수 없음.
- **적용 사례** 현행 실장표에서 R105·R110(UART), R118(전류 ADC 필터)은 499 Ω, R109(GNSS 수신)·R122(BOOT)는 1 kΩ, R121(녹화등)은 470 Ω이다. R108은 0 Ω, R2는 10 kΩ이다.
- **사용자 결정** 기존 499 Ω과 이전에 499 Ω으로 바꾸기로 한 자리 모두 470 Ω으로 통일한다. **경기정·코치보트 공통으로 GPS는 필수**다. I²C·UART 네 구성 모두 R105·R110과 R109에 470 Ω을 적용하고 R108은 0 Ω으로 둔다. 이번 코치보드에서만 R118·C87을 전류 측정부와 함께 생략한다. [다음 개정 목록](pending-changes.md#c42-series-470)
- **설계 판단** 경기정·코치보트 모두 12단계에서 전원을 분리하고 R108(0 Ω)과 R109(470 Ω)를 바로 실장한다. 33단계까지 비워 두는 기존 분리 시험 순서는 적용하지 않는다. J1 외부 UART 사용 전에는 두 저항을 모두 분리한다. R122의 470 Ω 변경은 다음 개정 대상이다. 기존 C42 CAD와 공식 실장표는 유지했다. 변경값의 실물 검증은 남아 있다.

<a id="assembly-omit-reasons"></a>
### 조립 안내 공통 · 미실장 사유 표시

- **사용자 결정** 실장도와 조립표에서 비우는 부품 옆에 그 이유를 적는다. [조립 안내 갱신](pending-changes.md#assembly-omit-reasons)
- **원문 및 적용 사례** [C42 회로도 7장](../preview/main-circuits.pdf#page=7), [조립 가이드 12단계 15쪽](C42/C42-hand-assembly.pdf#page=15), [코치보드 결정](#c42-series-470)을 대조했다. R118은 U29 출력과 전류 ADC 사이에 있고 C87은 ADC 입력과 접지 사이에 있다.
- **표시 기준** 이번 코치보드는 U29를 생략하므로 R118·C87 옆에 전류센서 출력 필터가 필요 없다고 표시한다. 전류센서를 실장하는 보드에는 이 안내를 적용하지 않는다.

<a id="c42-gnss-reset-option"></a>
### C42 · GPS 수신기 외부 리셋과 전원 인가

- **원문** [Telit SE868SY-D Hardware Design Guide, 1VV0301705 Rev. 5, 2021-12-15, 21쪽 §5.3.1](https://manualzz.com/doc/77923850/telit-wireless-solutions-se868sy-d-hw-design-manual)에서 전원 인가 시 내부 초기화가 이뤄지므로 nRESET을 연결하지 않아도 동작하고 디버깅용 연결은 권장한다. 외부 초기화는 RTC에 적용되지 않는다.
- **적용 사례** [C42 회로도 11장](../preview/main-circuits.pdf#page=11)과 코치보트 실장표에서 U15.13이 Q5의 게이트를 구동하고 R42(100 kΩ)가 게이트를 접지로 당긴다. Q5가 켜지면 U10.12와 TP6가 연결된 nRESET이 낮아진다.
- **설계 판단** GPS 단독 하드웨어 리셋이 필요하면 Q5와 R42를 유지한다. 이 기능을 쓰지 않으면 두 자리를 함께 비울 수 있다. Q5를 직결하지 않는다. 수신기 전원 필터 C37~C40과 GPS 본체는 유지한다.
- **사용자 결정** 외부 리셋 생략 여부는 미정이다. 기존 실장표와 설계는 유지한다.

<a id="c42-gnss-uart-reset"></a>
### C42 · GPS 리셋 핀 없이 UART로 재시작

- **원문** Telit GNSS Software Extensions User Guide, 1VV0301544 Rev. 7, 2021-10-26 [11쪽 표 3](https://www.sensor360.org/files/uploads/pdf/587f5cb9344429373e565e45f6a1975c.pdf#page=11)에서 SE868SY-D(V50)의 PTWSRESET 지원을 확인했다. [42~43쪽 §3.10, 표 23](https://www.sensor360.org/files/uploads/pdf/587f5cb9344429373e565e45f6a1975c.pdf#page=42)에 HOT·WARM·COLD·FACTORY가 있다. [25쪽 표 11](https://www.sensor360.org/files/uploads/pdf/587f5cb9344429373e565e45f6a1975c.pdf#page=25)에 따라 재시작 뒤에는 EPE 출력을 다시 활성화한다.
- **적용 사례** C42 무선 시험판이 사용하는 esp32-test/common/bringup/gnss.c에서 UART로 EPE 출력을 요청한다. 같은 경로로 핫 리셋 명령을 보낼 수 있다. 현재 시험판에는 이 리셋 명령을 넣지 않았고 실기 동작도 시험하지 않았다.
- **설계 판단** 명령 처리가 가능한 동안은 Q5 없이도 GPS만 재시작할 수 있다. 명령 처리 자체가 멎을 경우의 하드웨어 복구와는 구분한다.
- **사용자 결정** 리셋 방법을 문의했다. Q5·R42 실장 변경이나 펌웨어 수정은 확정하지 않았다.

<a id="c42-watchdog-keep"></a>
### C42 · 경기정과 코치보트 모두 외부 워치독 유지

- **사용자 결정** 멈췄을 때 사용자가 전원을 직접 껐다 켜는 일을 줄이기 위해 두 보드 모두 외부 워치독을 유지한다. [코치보드 시험안](#c42-coach-usb-lora-power)의 외부 워치독 생략은 철회했다. 이번 코치보드의 전류 측정 생략과 GPS 전용 리셋 Q5·R42 선택은 별개다.
- **원문** TI TPL5010 SNAS651A [6쪽](https://www.ti.com/lit/ds/symlink/tpl5010.pdf#page=6)·[9~10쪽](https://www.ti.com/lit/ds/symlink/tpl5010.pdf#page=9)·[14쪽](https://www.ti.com/lit/ds/symlink/tpl5010.pdf#page=14). R111 22 kΩ은 약 1분 주기다. 주기 내 유효한 DONE 상승 에지가 없으면 RSTn이 전형 320 ms 동안 LOW가 된다.
- **적용 사례** [C42 회로도 6장](../preview/main-circuits.pdf#page=6)과 7·11장, 현행 PCB와 [조립 안내](C42/C42-hand-assembly.html) 16·43·44단계. U26은 상시 전원으로 동작한다. R114가 연결되면 U27 출력과 R117 뒤의 주 전원, 그 전원을 쓰는 U1과 GPS용 U11이 함께 차단·재투입된다. U8과 상시 전원은 유지된다.
- **설계 판단** 16단계에서 U26·C82·R111·R112를 실장한다. 43단계에서 R114를 비운 채 GPIO9 DONE과 RSTn 동작을 검증한다. 기존 10-wireless 시험판에는 DONE 출력이 없다. 정상 운용과 절전 검증을 마친 뒤 44단계에서 전원을 분리하고 R114 0 Ω을 실장해 자동 복구를 시험한다. 실장·펌웨어 변경·복구 검증은 아직 확인되지 않았다.

#### C42 · 외부 스위치가 없는 장비의 복구 비용 검토

- **원문** TI의 [TPL5010DDCR](https://www.ti.com/product/TPL5010/part-details/TPL5010DDCR)과 [TPS22918](https://www.ti.com/product/TPS22918) 제품 사양은 모두 Catalog 등급이다. 워치독 시간과 출력은 위 SNAS651A 6·9·14쪽, 전원 스위치 동작은 [SLVSD76C 3·13쪽](https://www.ti.com/lit/ds/symlink/tps22918.pdf#page=13)을 따른다.
- **적용 사례** [Particle의 Tracker One 및 Tracker SoM 설명](https://docs.particle.io/firmware/best-practices/scheduling/)에서 외부 워치독을 포함하는 AM1805를 확인했다. C42와 같은 부품 조합이나 전원 재투입 경로를 사용했다는 근거는 아니다.
- **비용 근거** 40대분 공동 구매를 가정한 DigiKey 한국 25개 이상 구간의 공개 단가는 [U26](https://www.digikey.kr/ko/products/detail/texas-instruments/TPL5010DDCR/5119105) 934.84원, [U27](https://www.digikey.kr/ko/products/detail/texas-instruments/TPS22918DBVR/296-46278-1-ND/7033453) 515.64원이다. 두 IC만 합계 1,450.48원/대이며 실제 매입가나 주변 부품과 실장비를 포함한 견적은 아니다.
- **설계 판단** 물리 스위치를 달 수 있는지와 자동 복구 필요성을 구분한다. 위성 미수신과 GPS 통신 정지를 구분해야 한다. GPS만 응답하지 않아도 본체가 DONE을 계속 보내면 외부 워치독이 복구하지 않는다.
- **사용자 결정** 스위치 장착이 어렵다는 조건을 들었으며 기존 워치독 유지 결정에 변경은 없다.

<a id="c42-u12-uqfn"></a>
#### C42 · U12 GNSS 레벨 변환 칩 소형 패키지 비교

- **원문** [TI SN74AXC4T245 SCES877B, 2024년 4월, 1쪽](https://www.ti.com/lit/ds/symlink/sn74axc4t245.pdf#page=1)·[4쪽 표 4-1](https://www.ti.com/lit/ds/symlink/sn74axc4t245.pdf#page=4)·[주문 부록 첫 쪽](https://www.ti.com/lit/ds/symlink/sn74axc4t245.pdf#page=26). SN74AXC4T245PWR(TSSOP) 5 × 6.4 mm, SN74AXC4T245BQBR(WQFN) 3.5 × 2.5 mm, SN74AXC4T245RSVR(UQFN) 2.6 × 1.8 mm.
- **적용 사례** [코치보트 실장표](C42/main-Coach_I2C.csv)와 C42 PCB의 U12는 PW 16핀이다. TI 표기 외형 기준으로 BQB와 RSV는 각각 약 73%, 85% 작다. 실제 배선 면적은 별도다.
- **설계 판단** 두 후보 모두 패드와 배선을 바꿔야 한다. BQB는 PW와 신호 핀 번호가 같고 RSV는 다르다. 이번 보드에는 기존 PWR을 사용한다.
- **추가 원문** [TI SCES877B 5~7쪽 §5.1·5.4·5.5](https://www.ti.com/lit/ds/symlink/sn74axc4t245.pdf#page=5)와 [BQB0016A 외형 및 실장 도면 35~37쪽](https://www.ti.com/lit/ds/symlink/sn74axc4t245.pdf#page=35). PW·BQB·RSV 공통으로 연속 출력 ±50 mA, VCC 또는 GND 경로 ±100 mA는 절대 최대 정격이다. 출력 전압 보장 시험 조건도 패키지별 차등이 없다. 접합부에서 주변까지 열저항은 PW 126.9, BQB 73.0, RSV 130.1 °C/W다.
- **적용과 판단** BQB 중앙 노출 패드를 기판에 납땜하면 방열과 기계적 고정에 유리하다. 이 패키지에 더 높은 전류 정격이 적용되지는 않는다.
- **사용자 결정** 다음 개정의 GPS 신호 변환기 U12는 **TI SN74AXC4T245RSVR · UQFN-16 (RSV0016A) · 2.6 × 1.8 mm**로 확정했다. 사용자는 이 크기도 실장할 만하다고 판단했다. 실물 납땜 검증은 아직 하지 않았다. 현 C42는 SN74AXC4T245PWR(TSSOP-16)을 유지한다. [다음 개정 작업](pending-changes.md#c42-u12-uqfn)

<a id="c42-coach-lora-50cm"></a>
### C42 · 코치보트 외장 LoRa 연장선 구매 및 실장 기준 정정

- **사용자 확인** 알에프마트에서 50 cm 외부 연장선을 다시 구매했다. 케이스 외부 단자에서 선을 위로 빼고 그 끝에 긴 LoRa 안테나를 연결한다. 앞선 외함 직결안과 연장선 미사용 기록은 이번 코치보트에 적용하지 않는다. 구매 모델, 양끝 단자 형식과 수직 높이는 미확인이다.
- **실장 기준** [C42 공유 회로도 10쪽](../preview/main-circuits.pdf#page=10) 및 [코치 I²C 기본표](C42/main-Coach_I2C.csv) 대조. 코치보트의 Wi-Fi·BLE는 외장 J15로 사용하므로 기본표에서 R70을 비워 내장 경로를 끊고 R93에 0 Ω을 실장한다. LoRa는 R69 0 Ω, J10 사용, 같은 신호선인 J16 전선은 생략한다. GPS는 내장 AE1 유지.
- **사용자 정정** 케이스에 긴 지지대를 달아 LoRa 안테나를 받치는 안은 제외한다. 50 cm는 연장선 길이이며 출력할 지지대의 길이나 수직 이격 치수로 쓰지 않는다.
- **미확정 대안** 기존 마스트에 별도 소형 클램프와 짧은 안테나 받침을 고정한다. 실제 단자와 마스트 치수, 케이블 굽힘 여유, 출력 방향, 하중·수밀은 미검증이다. CAD와 기본 실장표는 변경하지 않았다.

<a id="c42-next-jlc-function-20261228"></a>
### 2026-12-28 · C42 코치보트 실장과 차기 기판 JLCPCB 기능 비교

- **사용자 결정** 차기 기판은 전면 재설계를 전제로 한다. 기존 핀 번호와 라이브러리 일치 여부는 후보 탈락 사유로 삼지 않는다. 필요한 전기적 기능과 조달 가능성을 먼저 비교하고 설계 변경은 별도 표시한다. 삭제 확정 부품은 대체 검색에서 제외한다. 보유한 RAK3112-9-SM-NI와 SE868SYD160T001000은 직접 실장한다. 자세 센서는 BNO086 선구매를 우선 검토한다. 주문이나 대체품 채택을 지시한 것은 아니다.
- **현행 적용** [코치 I²C 실장표](C42/main-Coach_I2C.csv)의 R62는 CAN_H와 CAN_L 사이의 120 Ω 종단 저항이다. 외부 종단이 양 끝에 있어 중복 종단 방지를 위해 미실장한다. D5는 기판 뒷면 USB 아래 기준 위쪽이 K다. D6는 Vishay SMBJ26CA-E3/52 양방향 보호소자로 극성이 없다. [Vishay 88392, 2024-01-09, 1~2쪽](../sources/review-c12/SMBJ.pdf#page=2)에서 양방향 표면 코드는 CE, 단방향 SMBJ26A는 ME다.
- **원문과 설계 판단** [TI INA190-Q1 SBOS871A 3~5쪽](https://www.ti.com/lit/ds/symlink/ina190-q1.pdf#page=5) 및 [INA190 SBOS863D 3~5쪽](https://www.ti.com/lit/ds/symlink/ina190.pdf#page=5)에서 A2 DDF 두 종류는 50 V/V, 이득 오차 최대 ±0.3%, ENABLE과 REF가 같다. 20 mΩ과 조합하면 1 V/A다. 자동차 인증이 필요 없는 경기정에서 일반형 INA190A2IDDFR을 제안한다. 영점과 절전 상태는 실물 확인 전이다. [TCA9534 SCPS197D 6쪽](https://www.ti.com/lit/ds/symlink/tca9534.pdf#page=6)은 3 V에서 8 mA 공급 시 VOH 최소 2.6 V다. 8포트 배정과 동시 점등 시험이 필요하다.
- **부저 적용** [PAM8904E DS41667 Rev 4-2 1쪽](../sources/antenna-c16/Diodes_PAM8904E_DS41667_Rev4-2.pdf#page=1) 구동 한도 47 nF와 [Murata JGB40-1600A 1~2쪽](https://www.murata.com/products/productdata/8801054195742/SPEC-PKM22EPPH4012-B0.pdf#page=1)의 12 nF ±30%를 대조했다. [Mallory PT-2040PQ Rev F 1쪽](../sources/selected-parts-2026-12-06/PT-2040PQ-revF.pdf#page=1)은 5 Vpp 90 dB, Murata는 3 Vpp 85 dB로 측정 조건이 다르다. 구동 주파수 선택은 유지할 수 있고 케이스에서 음압 비교가 필요하다.
- **RF 적용** [Unictron CB501F H2UJ4U1H2Q0100 Rev E 1·3·5쪽](https://www.unictron.com/wp-content/uploads/datasheet/H2UJ4U1H2Q0100.pdf#page=3)은 GPS L1·L5를 동시에 지원한다. 80 × 40 mm 평가판의 전형 효율은 각각 70%다. [Johanson A형 Rev 4 1~3쪽](https://www.johansontechnology.com/docs/3827/Antenna-2450AT18A0100001E-Rev4.0.pdf#page=3)은 2.4 GHz 대역에서 기존 B형과 정합값이 다르다. 두 후보 모두 기구 조립 상태의 실제 수신 성능은 미검증이다.
- **USB 정정** [HRO TYPE-C-31-M-12 2020-12-08 1쪽](https://datasheet.lcsc.com/datasheet/pdf/9e56b777c022540fcce7c7f67825f55e.pdf?productCode=C165948) 표에서 B6은 DP2, B7은 DN2다. 과거 메모의 핀 표 오기 주장은 적용하지 않는다.
- **조달 범위** JLCPCB 공개 조회 시점의 표시 재고와 선구매 가능 수량을 구분했다. 비교 엑셀은 최근 경기정 30대와 코치보트 별도 비교 5대 가정이다. 기존 총 제작 수량 결정 자체를 바꾸지 않는다. 회로도·PCB·실장표·펌웨어는 변경하지 않았다.

<a id="c42-next-j5-ph-smt"></a>
### 2026-12-28 · 경기정 차기 J5 배터리 단자 · PH 2핀 옆꽂이 표면실장

- **사용자 결정** 차기 경기정 J5는 중국산 PH 2.00 mm 2핀 옆꽂이 표면실장형을 사용한다. 관통형은 비교에서 제외한다. 대화에서 먼저 제시한 CJT A2001WR-S-2P를 잠정 1순위로 기록한다. 코치보트는 외부 전원을 사용해 J5를 비운다.
- **원문** [CJT A2001 Series 2018년 PDF 1·2·5쪽](https://cjt.com/upload/A2001.pdf#page=5), [JLCPCB C225233](https://jlcpcb.com/partdetail/225516-A2001WR_S2P/C225233), [JST PH 1~4쪽](https://www.jst.com/wp-content/uploads/2025/06/ePH.pdf). CJT 정격 2 A·100 V, 피치 2 mm. 2극 하우징 A2001H-2P와 A2001-TP 접점 2개가 제조사 지정 조합이다.
- **적용과 판단** [현재 경기정 실장표](C42/main-Race_I2C.csv)의 J5는 JST S2B-PH-SM4-TB(LF)(SN), 1번 VBAT·2번 GND다. 기존 PHR-2 하네스와 CJT 사이 교차 체결을 제조사가 명시한 근거는 확인하지 못했다. 실제 결합과 극성, 유지력, 최대 부하에서 접점 전압강하와 발열을 확인한다. 예비 후보는 FG PH-2AWT(C2763693), HCTL HC-PH-2AWT(C2845442)다. 현 C42 회로·실장표 변경이나 발주는 하지 않았다.

<a id="c42-next-u2-bno085"></a>
### 2026-12-28 · 차기 경기정·코치보트 U2 공통 대체 후보 BNO085

- **사용자 결정** BNO086을 유지하고 BNO085를 대체 후보에 추가한다. 기존 실장품이나 발주 수량 변경은 없다.
- **원문** [CEVA BNO08X 1000-3927 v1.17](../sources/selected-parts-2026-12-06/BNO08X-v1.17.pdf) 1~2쪽, 15쪽 §1.2.2.2, 37~39쪽 §3.1~3.4, 51~52쪽 그림 6-17·18. 두 모델 모두 28핀 배열, 자북 기준 회전 벡터, 동적 보정과 DCD 저장을 지원한다. 086에는 자이로 영점 보정을 위한 Interactive Calibration과 14비트 가속도 융합이 추가됐다. 빈 I²C 읽기에서 085는 클록을 잡고 기다리며 086은 길이 0을 돌려준다.
- **현재 적용 사례** [회로도 U2](../../sheets/main_imu.kicad_sch)와 C42 [경기정](C42/main-Race_I2C.csv)·[코치보트](C42/main-Coach_I2C.csv) 모두 BNO086이다. [무선 시험판이 공유하는 센서 코드](../../../esp32-test/common/bringup/bno.c)는 회전 벡터와 동적 보정 저장 명령을 사용한다. 086 전용 대화형 자이로 보정은 사용하지 않는다. 085 실물은 미검증이다.
- **설계 판단** [BNO085 C5189642](https://jlcpcb.com/partdetail/CEVA-BNO085/C5189642)는 [BNO086 C5264422](https://jlcpcb.com/partdetail/CEVA-BNO086/C5264422)의 수급·단가가 맞지 않을 때 먼저 검토한다. 조회 시 두 품번 모두 JLCPCB 표시 재고가 없었다. 채택 전 첫 읽기와 초기화 시 데이터 준비 신호를 확인하고, 전원 재인가 후 보정 복원 및 기준 나침반 대비 헤딩을 검증한다.

<a id="c42-u2-field-evidence"></a>
### 2026-12-28 · U2 적용 사례 추가 확인 · 드론 자세 제어와 선박 헤딩

- **기존 기록** 2026-09-15 [HDG·COG 전방위 기술 검토](</Users/hojunsong/Documents/ChatGPT/sailing analyzer/walk-heading-20260915/HDG-COG-전방위-기술검토.md>) §1은 PX4의 시각 정렬과 ArduPilot의 자기 간섭 보정을 검토했다. 두 비행 제어기의 BNO086 채택 근거로 쓰지 않는다.
- **드론** [Chris Shipman, SparkFun 미니 쿼드콥터 실험](https://community.sparkfun.com/t/bno086-imu-flight-controller-for-mini-quadcopter/60480)에서 ESP32와 BNO086의 Game Rotation Vector로 X·Y축 자세 제어를 시험했다. 제작자가 자력계와 Z축을 평가하지 않았다고 밝혔다. 자북 헤딩의 비교 시험이 아니다.
- **선박** [CyPilot](https://github.com/jft7/cypilot/tree/6611a537c9fec011531373b3f51b2ecaca961998)은 두 모델을 권장한다. [pilot_imu.py 24행](https://github.com/jft7/cypilot/blob/6611a537c9fec011531373b3f51b2ecaca961998/src/cypilot/devices/pilot_imu.py#L24)의 2021-09-25 개발자 평가는 BNO085가 가장 좋았다는 사용 소견이다. 동일 조건에서 086과 비교한 수치로 해석하지 않는다. [센서 드라이버 526~529행](https://github.com/jft7/cypilot/blob/6611a537c9fec011531373b3f51b2ecaca961998/src/cypilot/devices/cypilot_bno085.py#L526-L529)은 Rotation Vector를 요청하며, [boatimu.py 183~209행](https://github.com/jft7/cypilot/blob/6611a537c9fec011531373b3f51b2ecaca961998/src/cypilot/boatimu.py#L183-L209)은 장착축 정렬과 방위별 자차 보정을 적용한다. 공개 소스와 게시물은 쪽수 없음.
- **설계 판단** [현 시험판](../../../esp32-test/common/bringup/heading.h)은 고정 장착축으로 회전 벡터에서 자북 헤딩을 구한다. 방향별로 반복되는 잔차가 있는지 완성품에서 먼저 검사하는 것이 유용하다. 칩 선정 및 펌웨어 변경 결정은 없다.

<a id="c42-u2-bno085-reviews"></a>
### 2026-12-28 · U2 BNO085 독립 사용기 · 보정과 수상 운용

- **실선 적용 근거** [서호주대 Gangopadhyay, 2024-10-18, §5.4.2~5.4.3 그림 5.35, 68~69쪽](https://roblab.org/theses/2024-Hydrofoil-Gangopadhyay.pdf#page=69). 모형선을 부양시키지 않은 일반 주행에서 BNO085 자력계 기반 50 Hz 조타 제어를 시험했다. 제어기 조정 후 목표 방향을 더 가깝게 따라가며, 칩 단독의 절대 방위 오차는 따로 산정하지 않았다.
- **사용자 사례** [낚싯배 방향 추적 장치, 2026-08-18](https://github.com/ReinhardLenz/bno08x-quaternion-arduino-esp32/issues/1). ESP32와 BNO085 및 스테퍼 모터로 만든 시스템의 정지 성능은 양호했으나 파도와 저속 좌우 선회 이후 목표 방향에서 점차 벗어났다. 오차 발생 지점은 미분리 상태다. [Adafruit 사용자 paddy123, 2022-10-28](https://forums.adafruit.com/viewtopic.php?p=946080)은 기동 시 상대각처럼 보이는 문제를 센서 보정과 저장으로 해결했다고 보고했다. [여러 개의 BNO085를 비교한 lumex, 2022-07-31](https://forums.adafruit.com/viewtopic.php?p=935022)은 롤·피치의 개체 간 차이는 약 1°였지만 방위각은 불안정했다고 기록했다. 웹 게시물은 쪽수 없음.
- **설계 판단** 장착 후 보정·저장, 다른 방향에서 재부팅, 저속 좌우 선회 후 원방위 복귀, 기울기 변화 중 같은 방위 유지를 별도로 시험한다. [SailFrames](https://sailframes.com/)의 6축 힐·피치 처리와 GPS 진행 방향 표시는 자북 헤딩 검증 사례에서 제외한다. 085와 086의 직접 비교나 품번 변경 결정은 없다.

<a id="c42-coach-output-ohms"></a>
### C42 · 코치보트 첫 실장 후 USB 전원 과전류 의심

- **현물 관측(사용자 보고)** 벅부스트 단독 시험 C29 3.424 V. 이후 1차 실장을 마치고 USB-C 5 V 연결 시 약 2 A 표시, 전원 분리. C70 약 170~176 kΩ, C63 1 MΩ 초과, C84 0.3 Ω. 탐침 자체 저항과 C84 측정값의 지속 여부는 미확인이다. 실제 입력 전압·전류의 동시 실측과 고장 부품 확정은 아직이다.
- **원문 및 적용** [C42 회로도 5~7쪽](../preview/main-circuits.pdf#page=6), [패드 연결표](C42/pin-review/pads.csv), [TI TPS22918 SLVSD76C 3·13쪽](https://www.ti.com/lit/ds/symlink/tps22918.pdf#page=3), [Fluke 저항 측정법 웹판](https://www.fluke.com/en-gb/learn/blog/digital-multimeters/how-to-measure-resistance). C63은 U27 입력, C84는 출력이다. 전류 측정 칩을 생략한 코치보트의 R117(20 mΩ)은 3V3_SW와 +3V3 사이를 잇는다.
- **진단 판단** 출력 쪽 단락 의심으로 전원 재인가와 펌웨어 기록은 보류한다. 전원 및 외부 연결을 제거하고 잔류 전압 0 V 확인 후 탐침끼리 맞댄 값과 비교한다. 계속 낮으면 R117을 임시 분리해 앞면 USB 아래 기준 하단 패드 1(스위치 쪽)과 상단 패드 2(본체 쪽)를 각각 시스템 GND 기준으로 확인한다. 실장 기준 변경은 없다.
- **후속 실측과 판단** R117 분리 측정 안내 뒤 사용자는 위쪽 패드에서 접지까지 거의 0 Ω이라고 보고했다. 하단의 정확한 값과 분리 상태는 별도 확인 전이다. [현행 PCB](../../sailing_device_main.kicad_pcb)에서 위 패드 2는 +3V3으로 U1, U12, J9, J13 등에 연결된다. 이 공통 전원선의 단락이 의심된다. 뒷면 USB 아래 기준 U12 좌측 맨 아래 16번(+3V3)과 바로 위 15번(GND)은 육안으로 납 연결 여부를 확인할 후보이며 원인으로 확정하지 않았다. 전원 재인가 보류 유지.
- **추가 관찰** U12 확인 중 사용자가 0.3 Ω이 계속 보이며 U12 두 다리 사이에 눈으로 보이는 납 연결은 없다고 보고했다. 같은 전원망에서 반복 측정한 저항으로 U12 자체 고장을 특정할 수 없다. [현행 PCB](../../sailing_device_main.kicad_pcb)와 [U1 패드 연결표](C42/pin-review/pads.csv)에서 앞면 USB 아래 기준 RAK3112 윗줄 왼쪽부터 22번 GND, 21번 및 20번 +3V3이다. 22·21번 사이도 육안 점검 후보이며 고장이 확인된 위치는 아니다.
- **NMEA 관련 진단 범위** [C42 회로 9쪽](../preview/main-circuits.pdf#page=9), [현행 PCB](../../sailing_device_main.kicad_pcb), [TI ISO1044 SLLSFB0A 3·8쪽](https://www.ti.com/lit/ds/symlink/iso1044.pdf#page=3). R117 상단 +3V3에 U16.1, C51.1, R61.1이 연결되고 U16.4 및 C51.2는 시스템 GND다. 앞면 USB 아래 기준 U16 오른쪽 위가 1번이며 그 위의 R61 상단(+3V3)과 C51 상단(GND) 사이의 납 연결 여부를 확인할 수 있다. U17과 U20은 +3V3에 직접 연결되지 않는다. U16 부근의 불량 여부는 확인 전이다.
- **코치보트 U30 관찰** 사용자가 BMP581 실장 방향이 맞다고 확인했다. [기존 검토](#c42-bmp581-i2c-local)와 [PCB](../../sailing_device_main.kicad_pcb)에서 6–7번 및 10–9번은 각각 +3V3와 GND이며 패드 사이 간격은 0.20 mm다. C88·C89는 전원에 병렬이며 센서 전용 분리 점퍼가 없다. 패키지 아래 단락 여부는 미확인이다. [Bosch BST-BMP581-DS004-13 46·68·71쪽](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp581-ds004.pdf#page=71)은 수작업 탈거 시 오프셋 변화를 경고한다. 이전 경기정 재실장으로 통신이 복구된 사례와 이번 코치보트 전원 이상은 구별한다.
- **구역 분리 검토** [현행 PCB](../../sailing_device_main.kicad_pcb)의 +3V3 전체 패드 및 L3 전원면과 [실장표](C42/main-Coach_I2C.csv), [TI ISO1044 SLLSFB0A 3쪽](https://www.ti.com/lit/ds/symlink/iso1044.pdf#page=3)을 대조했다. R117 뒤에 주요 구역별 전원 직렬 점퍼가 없다. 무전원 상태에서 U16.1을 패드에서 분리하면 U16.4(GND1) 기준으로 칩 쪽과 나머지 전원면(R117.2)을 비교할 수 있다. C51과 R61은 기판 쪽에 남으며 U16.7은 다른 접지다. U12.16, U15.24, U4.5는 각각 해당 소자의 +3V3 핀이고 U11은 1번과 3번 모두 +3V3이다. 주변 콘덴서 및 신호 경로가 남으므로 핀 한 개를 분리한 결과를 구역 전체 분리나 고장 확정으로 보지 않는다. 시험 제안이며 현물 핀 분리 여부는 미확인이다.
- **사용자 지목 리플로우 3개 비교** [현행 C42 PCB](../../sailing_device_main.kicad_pcb)의 패드 중심 간격에서 마주보는 반폭을 뺀 동박 간극 기준이다. +3V3와 GND에 직접 연결한 U30.6–7 및 9–10은 각각 0.20 mm, U2.2–3은 0.25 mm다. U10.31–32는 0.55 mm이며 +1V8_GNSS와 GND이다. TP4·TP5에서 GPS 1.8 V 레일을 별도로 검사할 수 있다. U11 입력과 출력은 서로 다른 전원망이다. U30·U2 순은 3.3 V 직결과 배치에 따른 점검 제안이며 실제 불량이나 탈거 결정은 아니다.
- **RAK 주변 납볼과 무전원 탐색** 사용자는 U1 가장자리의 돌출된 납볼을 보고했다. 위치와 실제 두 패드 연결 여부는 미확인이다. [RAK3112 Pin Definition 웹판](https://docs.rakwireless.com/product-categories/wisduo/rak3112-module/datasheet/)과 [C42 기판](../../sailing_device_main.kicad_pcb)에서 U1.22는 접지, 21·20은 전원, 19는 GPIO42다. 윗줄 22–19번 저항은 뒷면 J1.2 및 R121.1 사이에서 대신 잴 수 있다. 이 검사로 19번 신호까지 단락됐는지 판단하되, 신호가 정상이더라도 전원-접지 단락을 배제할 수 없다. U1 앞면 전원 동박은 내층에 비아 2개로 연결된다. 비슷한 범위 확인용으로는 TP1(BNO 부트), R48.2·R49.2(공유 I²C), TP4(GNSS 전원)를 각각 시스템 접지 기준으로 확인할 수 있다. [Analog Devices 다층 전원면 단락 탐지 사례](https://www.analog.com/en/resources/technical-articles/locating-shorts-on-power-planes-of-multi-layer-pcbs.html)는 넓은 전원면의 일반 전압 측정 한계를 설명한다. 이번 현물에 외부 전류를 주입하거나 모듈을 재가열한 것으로 기록하지 않는다.
- **RAK 납볼 위치 정정** 사용자는 U1 왼쪽 아래에서 납볼이 보인다고 했다. [RAK3112 Pin Definition](https://docs.rakwireless.com/product-categories/wisduo/rak3112-module/datasheet/) 및 [C42 PCB](../../sailing_device_main.kicad_pcb) 앞면 USB 아래 기준 U1 왼쪽 끝 하단 35번과 아래 열 맨 왼쪽 36번은 모두 GND다. 37번은 LoRa RF, 38번은 GND다. 코너의 이웃한 패드끼리만 붙어서 +3V3와 GND가 직접 연결되는 구조는 아니다. 37번과 접지 납 연결은 별도 RF 이상 가능성이 있다. 실제 연결 패드·모듈 아래 상태는 미확인이므로 전원 단락 지점으로 확정하지 않는다.
- **U2 상하 실장 편차 검토** [CEVA BNO08X 1000-3927 v1.17 53쪽 그림 7-1, 54쪽 랜드](../sources/selected-parts-2026-12-06/BNO08X-v1.17.pdf#page=53), [C42 PCB](../../sailing_device_main.kicad_pcb). 앞면 USB 아래 기준 U2 왼쪽 변 상단 두 패드는 2번 GND와 3번 +3V3이다. 상하 피치 0.50 mm, 센서 단자 및 PCB 동박의 상하 폭 각 0.25 mm 기준으로 옆 패드와 가장 가까운 단자 사이 여유는 순수 상하 편차 0.10 mm에서 0.15 mm, 0.20 mm에서 0.05 mm다. 0.25 mm에서 공칭 경계가 맞닿는 기하이며 공차·납 퍼짐·회전, 다른 단자의 실제 접합 상태에 따라 단락 여부는 다르다. 실크 상하 중심선은 칩 중심에서 ±2.35 mm이므로 실크 안쪽과 칩 외곽 간 위아래 여백 차의 절반으로 편차를 대략 가늠할 수 있다. 실장 편차 실측과 원인 확정은 아니다.
- **U4 역실장 및 분리 시험** [ST DS4260 Rev 7 1·18쪽](../sources/support-circuits-2026-12-06/USBLC6-2.pdf#page=1), [버튼 회로](../../sheets/main_ui.kicad_sch), [PCB](../../sailing_device_main.kicad_pcb), [C42 코치 실장표](C42/main-Coach_I2C.csv). U4 USBLC6-2SC6은 뒷면 USB 아래 기준 위 3·2·1, 아래 4·5·6이며 중앙 위 GND, 중앙 아래 +3V3이다. 180° 역실장하면 칩 2번에서 5번으로 내부 보호 다이오드가 순방향 도통해 과전류와 소자 손상이 가능하다. UL26 인쇄는 90° 회전 가능하다. 무전원 0.3Ω만으로 역실장이나 손상을 확정할 수 없다. 역실장이 확인되면 U2 분리보다 전원 제거 후 U4 분리 전후의 R117.2 대 GND 저항 비교를 우선한다. 사용자가 코치보트 시제품에서 U4 방향이 잘못됐다고 확인했다. 사용자 실측으로 U4 제거 후 +3V3 대 GND 저항이 약 0.3Ω에서 약 9kΩ으로 상승했다. U4 자리에서 저저항 경로가 제거됐으며 역실장이 유력 원인이다. U4 자체 손상은 미확인이나 과전류 노출로 재사용하지 않고 새 부품을 권장한다. 교체 및 전원 재시험은 아직 확인하지 않았다.
- **무전원 9 kΩ과 절전 전류 구분** [Fluke 기판 저항 측정](https://www.fluke.com/en/learn/blog/digital-multimeters/how-to-measure-resistance)과 [Espressif ESP32-S3 절전 GPIO](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/system/sleep_modes.html) 웹 문서에 쪽수 없음. [C42 패드](C42/pin-review/pads.csv)와 [코치 실장표](C42/main-Coach_I2C.csv)에서 +3V3과 GND를 바로 잇는 외부 10 kΩ 단일 저항은 없다. 무전원 측정에는 IC 내부 경로도 포함되어 9 kΩ으로 절전 전류를 환산하지 않는다. SD R64~R68(각 10 kΩ)은 전원 3.4 V, 한 선이 0 V로 유지될 경우 그 한 개에 340 µA(하루 8.16 mAh), 양단 차가 0 V이면 0에 가깝다. 계산 예시이며 실제 신호 상태·딥슬립 전류는 미측정이다.
- **사용자 결정과 시험 범위** 공통 시험 코드에 빌드별 기능을 연결한다. [코치 시험 구성](../../../esp32-test/11-coach/main/plan.c)은 CAN 수신 전용, 버튼과 SD 읽기를 포함하고 경기정 ADC와 무선 송신은 제외한다. 빌드와 호스트 검사는 실물 작동 검증과 구분한다.
- **코치보트 USB 첫 기동 실측** 사용자는 R117 복구와 부저 소리를 확인했다. C42 11-coach를 내장 USB로 자동 다운로드하고 기록 검증 후 부팅했다. LED 확장기 TCA9535 래치 응답 성공, USB 진단에서 SD 초기화 시간 초과(카드 장착 미확인), CAN 수신 대기, 버튼 누름 0회, 화면 미검출이다. LoRa·Wi-Fi·BLE는 비활성. U4 교체 여부와 수리 후 입력전류는 미확인이다.
- **GPS 전원·리셋 실측 및 무음 진단** 사용자가 TP5 기준 TP4 1.795 V, TP6 1.793 V로 측정했다. [Telit 리셋 근거](https://manualzz.com/doc/77923850/telit-wireless-solutions-se868sy-d-hw-design-manual) Rev.5 §5.3.1 21쪽 및 [C42 패드](C42/pin-review/pads.csv)상 리셋선은 HIGH다. 실제 모듈 밑 납땜 여부는 별도다. 동일 보드에 내장 USB로 임시 무음 진단 앱만 기록·검증했다. UART RX GPIO44는 약한 풀다운에서도 HIGH, 부팅 검사와 이후 약 43초 시점까지 0바이트, 하강 에지 누적 3회, PPS 0회. U10.10 → TP7(R40 5.1 kΩ 풀업) → U12.4/13 → R109 → U1.6 경로에서 TP7 파형으로 구분할 수 있다. P1 입력 0x02, 방향 0xFF, 두 I²C 버스의 유휴 SDA/SCL 모두 HIGH, 반복 조회 시 U2(0x4A/4B) 및 U30(0x46/47) 무응답. 칩 손상 또는 실장 불량 확정 전이다.
- **코치보트 TP7 실측과 재실장 검토** 사용자가 TP7에서 1.8 V를 측정했고 스코프에서 반복 펄스를 관찰하지 못했다. [C42 패드](C42/pin-review/pads.csv)상 R40이 GNSS_TX_1V8을 풀업하므로 U10 송신 패드 접속·미접속은 이 측정만으로 판정하지 않는다. [Telit 1VV0301705 Rev.5 33쪽](https://manualzz.com/doc/77923850/telit-wireless-solutions-se868sy-d-hw-design-manual)은 U10 리플로 1회만 허용한다. [Bosch BST-BMP581-DS004-13 §8.4.2 71쪽](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp581-ds004.pdf#page=71)은 U30 리플로 후 접합 높이 최소 25 µm, 과인쇄 방지, 무연 조건 총 3회까지 시험을 명시한다. [U30 마스크](C42/U30-mask.png) 공통 개구와 개별 납 인쇄를 구분한다. 경기정 재실장 성공 사례를 코치보트 고장 확정으로 해석하지 않는다. 재작업 실행·방식 확정 전이다.
- **코치보트 후속 측정 · U23 빈자리와 센서 통신** 사용자 측정 U23.2 1.795 V. [Telit Rev.5 §5.3.2·표 23, 21·27쪽](https://manualzz.com/doc/77923850/telit-wireless-solutions-se868sy-d-hw-design-manual), [C42 패드](C42/pin-review/pads.csv)상 U10.26 LNA_EN과 U23.2 직결, 외부 풀업 없음. HIGH 범위에 들어가지만 U10.25·27은 모두 +1V8_GNSS여서 DC만으로 인접 패드와의 단락 여부나 정상 기동은 확정할 수 없다. 무음 진단 USB 후속 관측에서 BMP581 30.73→30.54 °C 및 1023.40→1023.39 hPa, BNO086 피치 −87.1→−87.0°가 갱신됐다. 초기 두 센서 무응답은 현재 상태와 구분한다. 자북 헤딩은 유효값이 없고 부팅 후 추가 UART 수신 0바이트, 유효 GNSS 문장·PPS 에지 모두 0. 변화의 원인 및 재작업 여부 미확인.
- **코치보트 U23.2–5 저항 · 두 센서 재납땜 정정** 사용자가 U23 빈자리 2번(LNA_EN_1V8, U10.26)과 5번(+1V8_GNSS, U10.25·27·32) 사이 36.4 Ω을 보고하고 단위를 Ω으로 재확인했다. [C42 패드](C42/pin-review/pads.csv), [Telit Rev.5 표 23 27쪽](https://manualzz.com/doc/77923850/telit-wireless-solutions-se868sy-d-hw-design-manual). 출력과 전원 간 기판 내 측정으로 접지에 대한 전원 저항이 아니다. 금속성 직결 가능성은 낮지만 이 값에 대한 정상 판정 규격은 확인되지 않았다. 사용자는 두 센서를 재납땜했다고 확인했다. 앞선 재작업 여부 미확인은 이 기록으로 정정하고 GPS 재작업 여부와 구분한다.
- **U10 재가열 검토 · 뒷면 위치 정정** 사용자는 기존 코치보트 GPS 모듈 재가열을 시도할 의사를 밝혔다. [C42 패드 좌표](C42/pin-review/pads.csv)와 실장표 SE868SYD160T001000의 10.95 mm 정사각 외형 기준으로 C38·39·40 외에 C42의 1번 패드(42.775, 26.25 mm)도 U10 맞은편에 겹친다. [ADI LGA 응용 노트 Rework 웹판](https://www.analog.com/en/resources/app-notes/power-module-land-grid-array-lga-packaging-and-its-applications.html)의 하부 대류 예열·상부 국소 열풍·양면 온도 감시, [TI SLUA271C 16쪽 표 6-1](https://www.ti.com/lit/an/slua271c/slua271c.pdf#page=16)의 기판 90 °C 예열은 다른 패키지의 재작업 참고 사례다. [Telit Rev.5 33쪽](https://manualzz.com/doc/77923850/telit-wireless-solutions-se868sy-d-hw-design-manual)의 1회 한도를 넘는 시제품 수리 검토이며 승인 프로파일, 사용 합금, 가열 실행·결과는 미확인이다.
- **코치보트 U10 외부 실장 합금 정정** 사용자가 최초 오븐 실장에 Sn63 유연납을 썼다고 확인했다. [AIM Sn63/Pb37 합금표 웹판](https://www.aimsolder.com/products/sn63-pb37-leaded-solder-alloy/)은 용융점 183 °C, 일반 피크 205~215 °C다. 이는 합금 참고값이다. 모듈 내부 합금, 뒷면 부품의 합금, 실측 온도와 사용 장비 설정은 확인되지 않았다. [Telit Rev.5 33쪽](https://manualzz.com/doc/77923850/telit-wireless-solutions-se868sy-d-hw-design-manual) 사용자 기판 실장 1회 제한은 유지되며 성공 여부는 미확인이다.
- **코치보트 GPS 양방향 통신 복구 · USB 재연결** 이전 기동에서 BMP581 센서 온도 75.63→50.78 °C, 그동안 UART 추가 수신 0바이트, 수신 하강 에지 0회였다. 이 온도는 GPS 접합부 온도가 아니다. 이후 사용자가 USB 재연결을 알렸고 같은 코치보트 무음 진단을 리셋 없이 읽었다. [GNSS 진단 기준](../../../esp32-test/common/bringup/gnss.c)으로 부팅 RX=OK 507바이트, 정상 16문장·오류 0, EPEtx=20 ack=1. 누적 정상 58→88→169→299, 오류 0. 실내 위치 미확정·위성 0·PPS 에지 0. BNO086 ID OK·오류 0, 피치 −85.3°, 자북 헤딩 미확인. BMP581 주소 0x46 ID 0x50, 온도 40.09 °C·기압 1023.26 hPa. LED 래치 응답, SD 카드 초기화 시간 초과(카드 유무 미확인), CAN 0프레임, 두 버튼 누름 0회, 화면 미검출. 부저는 앞선 기동에서 사용자 확인, 이번 무음 진단은 생략. LoRa 미시험. 사용자는 첫 오븐 실장 시 열량 부족을 의심했다. 접합부 온도·용융 시간·GPS 재작업 세부 조건 미측정으로 원인 확정과 구분한다.
- **코치보트 SD 미삽입 확인과 실내 후속 관측** 사용자가 현재 SD 카드 미삽입을 확인했다. 이번 CARD 시간 초과는 슬롯 불량으로 집계하지 않고 카드 장착 시험은 보류한다. [시험 코드](../../../esp32-test/common/modules/sd_read.c)는 부팅 시 카드 초기화와 첫 섹터 읽기만 수행한다. GNSS 정상 문장 1598개·오류 0, CAN 대기, 버튼 카운트 0/0. 피치 한 표본 미표시 후 −85.5°가 표시됐고 정확도 0이었다. [헤딩 표시 조건](../../../esp32-test/common/bringup/heading.h)상 기판을 눕힌 자세와 낮은 정확도에서는 자북 헤딩 표시를 판단하지 않는다.
- **코치보트 역할 · 사용자 확정** NMEA 2000 장비에서 들어온 데이터를 코치보트 보드가 블루투스로 태블릿에 전달하는 게이트웨이 역할이 필요하다. [코치 시험판](../../../esp32-test/11-coach/main/plan.c)은 BLE·Wi-Fi 비활성, [CAN 수신](../../../esp32-test/common/modules/coach_can.c)은 listen-only이다. [별도 무선 시험판](../../../esp32-test/README.md#10-wireless--c42-휴대폰시계-실시간-수신-시험)과 현재 코치보트 실행 상태는 구분한다. 태블릿 전송 형식·대상 PGN은 미정이며 코치보트의 무선 기능 동작과 실장 상태는 미검증이다. LoRa는 이번 시험에서 제외한다.
- **사용자 정정 · 코치보트 P39와 양쪽 표시 화면** 첫 수신 대상은 Airmar P39의 대수속력(STW)·수심·수온이다. 코치보트 보드가 NMEA 2000에서 받아 BLE로 내보내고 태블릿을 주 화면으로, 휴대폰도 실제 값 조회용으로 쓴다. 휴대폰을 연결 시험으로만 제한하지 않는다. Calypso 풍향·풍속은 배송 후로 구분한다. [P39/P79 사양서 rev M 2쪽](https://pronav.fi/wp-content/uploads/2024/05/p39s_p79s.pdf#page=2) PGN 128259·128267·130310/130311/130312, [Airmar M-0027 펌웨어 1.022 1쪽](https://assets-7484b3de52.cdn.insitecloud.net/d841e8ab94b8d84/M0027%20-%20NMEA2000%20Firmware%201.022.pdf) 수온 130311 기본 활성 사례. 사용자 실물의 세부 품번·펌웨어·실제 송신 PGN 미확인. 기존 GPS SOG와 별개로 처리하고 두 화면 동시 전송은 검증할 설계안이다. 현재 11-coach 판의 전송이나 앱 표시가 구현되었다는 뜻은 아니다.


### C42 · 2026-12-28 · 코치보트 NMEA 2000·BLE와 화면 없는 헤딩 보정 시험

- **사용자 정정** 우선 기존 휴대폰 앱으로 코치보트 검색·연결과 기본 데이터 수신을 확인한다. 주 수신기는 태블릿이며 P39 전용 표시와 코치·선수 모드, Calypso 입력은 이번 휴대폰 시험에 포함하지 않는다. 케이스 결선은 후속이다.
- **구현** [12-coach-ble](../../../esp32-test/12-coach-ble/main/plan.c)에서만 코치보트 CAN 수신과 BLE를 조합했다. 11-coach는 무선 없는 시험판으로 유지했다. [P39 디코더](../../../esp32-test/12-coach-ble/main/water.c)와 [시험 절차·전송 표](../../../esp32-test/README.md#12-coach-ble--코치보트-헤딩과-nmea-2000-수신-시험) 참조. 128259 대수속력, 128267 기준 수심·오프셋, 130310·130311·130312 해수 온도. Airmar M0027 펌웨어 1.022의 130311을 포함한다. CAN은 250 kbit/s 수신 전용이며 [ESP-IDF TWAI](https://docs.espressif.com/projects/esp-idf/en/latest/esp32s3/api-reference/peripherals/twai.html)의 listen-only는 ACK를 내보내지 않는다.
- **사용자 결정** 보정 전 긴 소리 한 번, D1→D2→D3→D4 순환, 완료 때 짧은 소리 한 번. 부저가 사용자를 보고 USB는 아래로 향한다. 헤딩 전용 LED는 없다. 보정 중 D1만 사용하는 초기 임시 방식과 전부 동시에 켜는 제안은 종료했다. 로라 무선은 끈 채 D3는 순환 표시에서만 켠다.
- **원문과 시험 기준** [CEVA BNO08X v1.17 38~40쪽 §3.1.6~3.4](../sources/selected-parts-2026-12-06/BNO08X-v1.17.pdf#page=38)에서 I²C 기본 가속도·자력계 동적 보정, 세 축 반 바퀴 왕복, DCD 저장을 구분한다. [완료 표시용 시험 기준](../../../esp32-test/common/bringup/compass_cue.h)은 회전 벡터 신뢰도 3과 추정 오차 10도 이하를 3초 유지하고, 최근 12회 중 마지막을 포함한 9회 이상 자력계 신뢰도 2 이상이다. 제조사 보증치가 아니다. 이번 코드에서 Save DCD를 명시적으로 호출하지 않았다. 화면 없이 ME_CAL 명령과 필드 보고 50Hz 요청을 적용했다. 표시 완료는 부팅당 한 번이고 이후 신뢰도가 변할 수 있다.
- **검증** 코치보트만 내장 USB로 앱 영역을 기록하고 검증했다. 09~12 네 빌드, 모의 CAN·수온·수심·속력·BLE 패킷·보정 표시 시험 통과. 보드에서 시작 2kHz 280ms와 완료 3kHz 90ms의 PWM 에지와 LOW 복귀 확인. 완료 후 한 표본은 자력계 3, 회전 벡터 3, 추정 오차 5.8도, BLE 연결 1, 기본 구독 1, 전송 실패 0건이었다. 자북과 비교한 실측 오차는 아니다. GPS 정상 문장 664개, 오류 0개, 실내 위치 미확정. 실제 P39 프레임·별도 수신 앱·실외 GPS는 아직 미검증이다.
- **남은 문제** BNO086 실시간 읽기에서 I²C 통신 오류와 초기 헤더 오류가 각각 0일 때도 첫 헤더와 본문 길이 또는 채널이 일치하지 않아 제외된 건수가 증가했다. 해당 순간 누계 1,645건. 기본 BLE 전송 누락과 구분한다. 앱에서 보이는 헤딩은 유효성 판정을 거친 값이며 연속 수신 품질과 전원 재투입 뒤 보정 상태는 추가 검증이 필요하다.

<a id="coach-only-gnss-backup"></a>
### 2026-12-28 · 코치보트 전용 · 다음 보드 GPS 백업 배터리

- **사용자 결정** 코치보트 외부 전원을 껐다 켤 때 GPS가 빨리 위치를 잡도록 GPS 전용 백업 배터리를 다음 보드에 반영한다. 본체 구동 배터리와 충전부 제외 결정은 유지한다. [코치보트 변경 예정 목록](pending-changes.md#coach-only-gnss-backup)
- **현행 실장과 배선** [코치보트 실장표](C42/main-Coach_I2C.csv)의 U10은 SE868SYD160T001000 표준형이다. [GNSS 회로](../../sheets/main_gnss.kicad_sch)와 [PCB 패드](C42/pin-review/pads.csv)에서 25·27·32번 모두 U11 출력 +1V8_GNSS에 연결되며 U12 전원과 공유한다.
- **원문** [Telit SE868SY-D Hardware Design Guide 1VV0301705 Rev.5, 12~16쪽, 표 6·8·9](https://manualzz.com/doc/77923850/telit-wireless-solutions-se868sy-d-hw-design-manual). 표준형에 독립 백업 입력이 없다. 세 전원 핀의 정상 범위는 1.71~1.89 V다. 표준형 Deep Sleep 70 µW는 모듈 사양이며 보드 실측이 아니다. 제조사는 Idle을 거쳐 절전으로 전환하도록 권장한다.
- **설계 검토** 1.8 V 전원 유지, 절전 명령을 보낼 시간 확보, 레벨 변환기와 레귤레이터의 역급전 방지를 검토한다. 갑작스런 전원 차단과 정상 종료를 나눠 RTC·위성 정보 유지 범위와 TTFF를 검증한다. 현 시제품의 회로·실장표·구매 목록은 변경하지 않았다.

<a id="coach-heading-start"></a>
### 2026-12-28 · 코치보트 기본 보정 절차와 SD 시험 준비

- **사용자 관찰** 실외에서 GPS 위치가 잡혔다. 걷기 시작할 때 침로 변화가 헤딩을 뒤따랐고 직진을 계속하자 두 값이 비슷해졌다. 이때 설치된 12번은 SD 읽기 전용이어서 수치 기록은 없다.
- **사용자 결정** [코치보트 기본 설정](../../../esp32-test/12-coach-ble/main/plan.c)과 [SD 기록 설정](../../../esp32-test/13-coach-log/main/plan.c)에 화면 없이 긴 시작음 한 번, 네 LED 순환, 짧은 완료음 한 번을 유지한다. [완료 조건](../../../esp32-test/common/bringup/compass_cue.h)은 회전 벡터 신뢰도 3, 추정 오차 10도 이하로 3초 이상, 최근 12회 중 마지막을 포함한 9회 이상 자력계 신뢰도 2 이상이다. 강제 저장은 하지 않는다. 기존 경기정 OLED 안내 시험 코드는 그대로 보존한다.
- **시험 구분** 09~13 빌드와 모의 기록·비교 시험을 통과했다. 기록용 펌웨어의 실제 업로드·카드 쓰기와 실외 로그 분석은 아직 하지 않았다.

<a id="race-heading-quick"></a>
### 2026-12-28 · 경기정 무선 시험과 간편 헤딩 보정

- **사용자 결정** 경기정에서도 코치보트의 화면 없는 간편 보정을 적용하고 SD 기록과 버튼 시험을 준비한다. 09-display의 자세별 보정과 명시적 저장 시험은 별도로 남긴다.
- **경기정 실측** 10-wireless의 경기정 앱 영역을 갱신하고 해시를 확인했다. ME_CAL 응답, 완료 이력, 완료음 PWM 전환 9회와 출력 LOW 복귀, OLED 갱신, BLE 광고, Wi-Fi AP와 전압·전류 표시를 확인했다. 이후 보드를 눕힌 상태에서는 헤딩을 표시하지 않았다. 보정 완료 이력이 이후의 모든 순간에 정확도를 보증하지 않는다.
- **경기정 기록 구성** [14-race-log](../../../esp32-test/14-race-log/main/plan.c)에서 공통 기록기를 사용한다. 부팅 자동 시작, J3 길게 누르면 정지·재시작, J4 누름은 구간 표시로 선택한 시험 설정이다. [기존 핀맵](module-pinmap.md)에서 J3·J4는 각각 GPIO2·21이다. 현장용 버튼 배정의 최종 확정과 구별한다.

<a id="coach-tablet-storage"></a>
### 코치보트 · SD 없이 BLE 중계와 태블릿 저장

- **사용자 결정** 코치보트는 SD 없이 동작한다. 등록 기기 정보·보정값·장비 설정은 내장 플래시에 유지하고, 장시간 항해 기록은 코치보트 태블릿이 맡는다. 경기정은 [14-race-log](../../../esp32-test/14-race-log/main/plan.c)의 독립 SD 기록을 유지한다.
- **근거** [RAK3112 제조사 사양](https://docs.rakwireless.com/product-categories/wisduo/rak3112-module/overview/)의 플래시는 16 MB다. [공통 파티션 표](../../../esp32-test/common/partitions.csv)와 코치보트 BLE 빌드의 파티션 바이너리에서 NVS 20 KiB, SPIFFS 3456 KiB를 확인했다. 할당량이며 잔여 공간은 측정하지 않았다. [ESP-IDF NVS](https://docs.espressif.com/projects/esp-idf/en/latest/esp32/api-reference/storage/nvs_flash.html)는 소량의 설정에 사용한다.
- **적용 범위** [12-coach-ble](../../../esp32-test/12-coach-ble/main/plan.c)에서는 SD 검사를 제외한다. 11번 실장 시험의 읽기와 13번 SD 기록 시험은 필요한 경우에만 별도로 선택한다. 기존 디버깅용 SD 실장 기록은 시제품 이력으로 남긴다. 현행 PCB·부품표와 파티션은 변경하지 않는다.
- **후속 검증** 기기 등록 제한, 설정 복원, 태블릿 기록과 연결 단절 구간 처리는 후속 작업이다. 현재 실시간 BLE 알림만으로 태블릿 저장을 확인할 수 없다.


## 2026-12-28 · C42 경기정 버튼과 USB 정비용 하부 버튼판 (Fit 03)

- **사용자 확인** 경기정 J3·J4로 연결하는 외장 버튼은 빨강 PB6B2HS3M2CAL00, 파랑은 같은 계열의 돌출형이다. [빨강 TE 2329328-7](https://www.te.com/en/product-2329328-7.html). [파랑 PB6B2HS7M2CAL00](https://www.mouser.com/en/ProductDetail/TE-Connectivity-Alcoswitch/PB6B2HS7M2CAL00?qs=55YtniHzbhBEISUI%2FISY4w%3D%3D)은 색상 코드로 대응시킨 후보이며 파랑 실물 각인과 좌우 기능은 미확인이다.
- **기구 근거** [TE C-2329328 Rev 2](https://datasheet.ersaelectronics.com/static/datasheets/te-connectivity-amp-connectors/te-connectivity-amp-connectors-pb7b2hs3m1cal00.pdf#page=2) 2/4 도면과 4/4 품번표. 패널 1.5–4.0 mm, D형 구멍 지름 13.60 (+0/−0.10) mm, 평면에서 맞은편까지 12.90 (+0.05/−0.03) mm. 2 mm 버튼판의 두 구멍에 동일 공칭 치수를 적용했다.
- **최종 정정 · Fit 03** 사용자가 버튼판을 풀어서 USB에 접근하도록 지정했다. 이전 Fit 02의 투명판 분리 방식은 폐기한다. 위쪽 투명판은 그대로 두고 아래 버튼판만 들어서 J2에 접근한다. 버튼 배선은 여유 길이를 남긴다. C42 Race_I2C 부저 및 D1–D4가 위로 보이고 가로 18650은 아래 받침에 놓인다. J9 카드는 기판 고정 전에 끼운다. 버튼판과 투명판은 직선으로 분리한다.
- **시제품 적용** 작업 폴더 output/race-enclosure/C42-Fit-03. 본체 112 × 138 × 25.2 mm, 상판 112 × 85 × 2 mm. 설계한 USB 이동 공간부터 고정 투명판까지 모델상 1.5 mm. 35가지 형상 조합의 겹침이 없었다. 실물 버튼·배터리팩·케이블, 안테나 고정과 충전단자 가공 및 실링은 미검증이다. 회로와 PCB는 그대로 유지했다.

## 2026-12-28 · C42 경기정 정사각형 테스트 케이스 (Fit 04)

- **사용자 결정** 실내 테스트용 120 × 120 mm 정사각형을 우선한다. 위 Fit 03의 길쭉한 외형과 본체에 남기는 배터리는 지난 안이다. 투명 윗판과 하부 버튼판이 직선으로 나뉘는 구조, 위 항목의 TE PB6 버튼 치수는 유지한다.
- **기구 적용** C42 Race_I2C, 작업 폴더 output/race-enclosure/C42-Fit-04. 본체 120 × 120 × 25.2 mm, R9. 투명판 120 × 82 × 2 mm. 아래판의 두 버튼 사이에 18650 팩을 가로로 묶는다. 전선 여유를 두고 아래판과 배터리를 함께 들어내면 투명판을 그대로 두고 USB J2에 접근한다. 고정띠와 바닥 여유 0.85 mm, 가정한 USB 탈착 공간과 투명판 간격 1 mm다.
- **모델 확인** 정지 및 USB 정비 조합 40건과 아래판 수직 분리 36건의 형상 간섭이 없었다. 보호팩 Ø19.5 × 73 mm, 고정띠 2.5 × 1.0 mm 가정이며 실물과 배선, 출력 공차는 검증 전이다. 회로 및 PCB 변경 없음.

## 2026-12-28 · C42 경기정 정사각형 테스트 케이스 M2 × 6 mm (Fit 05)

- **사용자 결정** 보유한 M2 × 6 mm 나사로 두 판과 기판 고정을 통일하고 인서트는 사용하지 않는다. 앞선 Fit 04와 달라진 것은 체결부다. 작업 폴더 output/race-enclosure/C42-Fit-05-M2. 120 × 120 × 25.2 mm 외형과 배터리를 포함한 아래판 분리 구조 유지.
- **근거** C42 PCB 원본 H1~H4의 비도금 드릴 Ø2.9 mm는 그대로 둔다. [Olympus Machining Tap Drill Chart, 2쪽 M2 × 0.4](https://www.olympusmachining.com/downloads/olympus-tap-drill-chart.pdf#page=2) 기준 절삭 탭 기초 구멍 Ø1.60 mm, 통과 구멍 Ø2.40 mm를 적용했다.
- **검토** 위판 4곳과 아래판 4곳은 4 mm, 기판 4곳은 STEP 기준 약 4.5 mm가 기둥에 들어간다. 입구 모따기 0.25 mm 포함. 나사 머리는 Ø3.8 × 1.4 mm 가정, 와셔 제외. 실물 나사와 탭 가공, 체결 강도는 시험편에서 확인할 항목이다. PCB와 전기 연결 변경 없음.

## 2026-12-28 · C42 경기정 임시 OLED 거치 (Fit 06, 와셔 제외)

- **사용자 결정** 투명판 없이 OLED가 본체 안쪽 부저 위로 오게 한다. 기존 우하단 나사 위치를 쓰고 그 위에 한 곳 추가한다. 5 cm Qwiic 선, M2 × 6 mm 사용. 마지막 요청으로 별도 와셔도 제외했다. 최종 출력본은 작업 폴더 output/race-enclosure/C42-Fit-06-OLED-no-washers/print/C42-OLED-2parts.3mf의 본체와 버튼판 두 개다.
- **근거** [SparkFun LCD-23453 공식 EAGLE](https://docs.sparkfun.com/SparkFun_Qwiic_OLED_1.3in/assets/board_files/SparkFun_Qwiic_OLED_1.3in.zip) Qwiic_OLED_1.3in.brd 2023-10-12, H1~H4 및 STAND-OFF, 홀 Ø3.302 mm, 중심 간격 30.48 × 31.75 mm. 케이스 좌상단 기준 x=114.5, y=44.25 및 76 mm. 받침은 기존보다 2.4 mm 높게 일체형으로 출력한다.
- **검토** 머리 Ø3.8 mm와 OLED 보드 1.6 mm를 가정했다. 10곳의 나사 길이에 여유가 있고, OLED 나사는 받침에 4.4 mm가 들어간다. 커넥터와 부저 사이 여유 약 0.64 mm는 형상 추정치다. 실제 나사 머리 걸림, 케이블 굴곡과 실물 조립은 미확인이다. 전기 회로 변경 없음.


## 2026-12-28 · C42 경기정 배터리 고정턱 보강과 버튼 너트 공간 (Fit 07)

- **사용자 결정** 배터리 양끝의 고정턱을 갈비 형태로 보강하고 양쪽 버튼 너트를 조일 공구 공간을 남긴다. Fit 06 와셔 제외 버전의 본체, OLED 거치, 나사와 버튼 위치 및 케이블 타이 통로를 유지했다. PCB 변경 없음.
- **근거** [TE Sealed Pushbutton Switches 0-2329328-1, 03-2018, 2쪽 Hardware](https://www.ic-components.cz/files/81/PB6B2HS2M1CAL00.pdf#page=2) PB6 계열 M12×0.75 너트 대변 14 mm. 버튼 구멍은 앞의 C-2329328 Rev 2 기준 유지. 공구 외경 22 mm는 설계 가정이다.
- **설계와 확인** output/race-enclosure/C42-Fit-07-Ribs/print/02-Buttons.stl 및 C42-OLED-Reinforced.3mf. 고정턱 중심부를 양쪽 모두 개방하고 1.8 mm 두께 삼각 보강대 4개를 팩 길이 방향으로 넣었다. Ø19.5 × 73 mm 팩 기준 양끝 각 0.6 mm 여유. 버튼판 단독 상태에서 버튼 중심에 맞춘 외경 22 mm 소켓을 수직으로 넣고 회전하면 반경 방향 여유는 CAD 0.8 mm, STL 약 0.796 mm다. 배선과 팩 장착 전에 체결한다. 이격 및 조립 조건 40건, 분리 경로 44건, 나사 위치 10건 형상 검사 통과. 실제 공구·조립 및 강도 검증 전.

<a id="coach-heading-check"></a>
### 2026-12-28 · C42 코치보트 헤딩 사전 검사

- **사용자 결정** 고정 설치하는 코치보트만 부팅 시 현재 신뢰도가 충분하면 보정 안내를 생략한다. 휴대폰 명령은 후속 작업이다. 경기정은 시작 즉시 안내하는 기존 방식을 유지한다.
- **근거** [CEVA BNO08X v1.17 38~40쪽과 기존 시험](#coach-heading-start). 센서 자체 동적 보정과 펌웨어의 ME_CAL 요청, 보정값 저장은 서로 다르다. 정지 여부는 판정 조건이 아니다.
- **구현** [판정 코드](../../../esp32-test/common/bringup/compass_cue.h)와 [센서 입력](../../../esp32-test/common/bringup/bno.c). 12·13·16 코치보트에서 먼저 센서 보고를 받는다. 헤딩 신뢰도 3, 추정 오차 10도 이하를 연속 3초 이상 유지하고 최근 12회 중 마지막 포함 9회 이상 자력계 신뢰도 2 이상이면 명령과 두 소리, 네 LED 순환을 생략한다. 6초 안에 미달하면 기존 안내를 시작하여 다시 판정한다. 6초는 초기 안정화와 표본 간격을 고려한 구현값이다. 저장 요청은 없다.
- **실기** 첫 구현에서는 센서 첫 보고부터 3초 내에 같은 길이의 연속 통과를 요구해 조금만 늦어도 안내가 나왔다. 모의 시험으로 재현 후 수정했고 16-coach-lora 한 대에만 기록·검증했다. 재부팅 후 검사 796 ms 시점부터 3011 ms 연속 유지해 3807 ms에 통과했다. 당시 두 신뢰도 모두 3, 보정 명령과 안내음 생략, LoRa 7건 연속 수신 및 BLE 구독 확인. 기존 헤더·본문 불일치 누계는 통과 당시 80건이었다. 실제 자북 방향 오차와 장착 후 재현성은 미확인이다.

<a id="field-heading-manual"></a>
### 2026-12-28 · C42 경기정과 코치보트의 공통 헤딩 보정 명령

- **사용자 결정** 코치보트에 이어 경기정도 아이폰 설정에서 사용자가 요청할 때 보정한다. 임무용 15·16번에서는 앞선 기동 안내 결정을 대체한다. 센서 자체 동적 보정은 별개다.
- **제조사 근거** [CEVA BNO08X v1.17 38~39쪽](../sources/selected-parts-2026-12-06/BNO08X-v1.17.pdf#page=38), [SH-2 v1.9 52~54쪽](https://www.ceva-ip.com/wp-content/uploads/SH-2-Reference-Manual.pdf#page=52). 전원 유지 리셋과 갑작스러운 전원 차단을 구분한다. 높은 신뢰도 자체로 과거 플래시 저장 시점을 확정할 수 없다.
- **설계 판단** [15·16번 공통 절차](../../../esp32-test/16-coach-lora/README.md). 부팅 시 명시적인 ME_CAL과 Save DCD 요청은 없다. 앱의 시작 요청을 받아 중력 방향이 60도 이상 달라진 뒤 기존 3초 판정을 적용한다. 60도와 2분 제한은 이번 구현의 선택이다. 저장 명령을 한 번 보내고 명령 번호, 순번과 성공 응답을 확인한 경우에만 완료음을 낸다. 보정 명령에만 별도 페어링을 요구하던 첫 구현은 센서 조회 중에 인증 창이 뜨고 실물 시작 요청이 전달되지 않아 사용자 결정으로 철회했다. 데이터 조회와 같은 연결에서 보정한다. 코치보트 수정판 쓰기와 검증이 끝났다. 기기 소유권 검증은 아직 없다.
- **검증** 양쪽 펌웨어 빌드와 기동·정지·움직임·저장 성공 및 실패·시간 초과 모의 시험 통과. 코치보트 업로드 검증 뒤 대기 상태, 보정 요청 0회, 신뢰도 3/3과 LoRa 10건 수신 확인. 완전 전원 차단 후 복원은 별도 시험 항목이다.

- **코치보트 실기 후속** 추가 페어링 조건을 제거한 뒤 아이폰의 첫 보정 요청을 접수했다. ME_CAL 응답 상태 0, 움직임 감지와 신뢰도 유지 후 Save DCD 명령 1회, 응답 상태 0을 확인했다. 시작부터 저장 확인까지 약 7.4초, 헤딩·자력계 신뢰도 모두 3, 보고된 추정 오차 올림 6도였다. 저장 응답 직후 완료음 1회, 보정 중 LoRa 수신 순번 연속과 BLE 구독 유지도 확인했다. 실제 자북 정확도 시험은 별도다.
- **경기정 실기 후속** 동일한 BLE 보정 명령을 지원하는 경기정 송신판을 기록하고 해시를 검증했다. 재시작 후 보정 요청 0회, 약 1초 간격으로 송신 30건 연속 성공. 이 구간에는 앱 접속이 없었고 헤딩 신뢰도 0으로 보정 저장·실제 헤딩 정확도는 미확인이다.
- **경기정 보정 후속** 아이폰에서 다시 시작한 2회차 보정에서 기울임 감지, 신뢰도 판정, Save DCD 응답(명령 6, 순번 3, 상태 0), 완료음 순서를 USB로 확인했다. 저장 시 헤딩 3·자력계 2, 직후 모두 3이고 보고된 추정 오차 올림은 6도였다. 최초 보정의 저장 결과와 완전 전원 차단 후 복원 여부는 별도로 확인하지 않았다.


<a id="next-main-width-80"></a>
### 2026-12-29 · 다음 개정 메인 PCB 폭 80 mm 결정

- **사용자 결정** 소형 듀얼밴드 GNSS 모듈과 현재 기판의 폭 축소 가능성을 비교한 뒤 사용자가 “80폭으로”라고 지정했다. 다음 개정 메인 PCB 좌우 폭을 80 mm로 정한다. 앞선 60~70 mm 제안과 50 mm 검토 가능성은 확정 치수나 검증된 최소 폭이 아니며 채택하지 않는다. 세로 길이·케이스 외폭·배터리 방향은 이번 결정에 포함하지 않는다.
- **현재 설계** [C42 README](C42/README.md)와 [메인 PCB](../../sailing_device_main.kicad_pcb)는 100 × 78 mm다. AE1은 GGBLA.125.A, U10은 SE868SYD160T001000이다. 현행 CAD와 실장표 변경 없이 차기 설계 조건으로 기록했다.
- **제조사 원문·적용 사례** [Taoglas GGBLA.125.A SPE-19-8-045-N](../sources/antenna-c16/Taoglas_GGBLA.125.A_RevN.pdf), 인쇄 3쪽 및 §10.1~10.4(30~31쪽), §10.25~10.28(42~43쪽). 권장 접지면은 80 × 40 mm다. 제조사는 정합망을 바꾸지 않고 폭 20~80 mm(깊이 40 mm 고정)와 80 × 40 / 60 × 30 / 50 × 25 mm 평가판을 비교했다. 크기를 줄이면 특히 L5 부근 효율이 저하되는 그래프를 확인했다. 이는 제조사 평가판 시험이며 우리 기판에서 측정한 결과가 아니다.
- **설계 판단과 미검증 범위** 폭 80 mm는 현행보다 20% 좁은 차기 설계 목표다. 제조사 권장 접지면의 긴 변과 같은 수치라는 이유만으로 수신 성능을 보장하지 않는다. 실제 접지 형상, 양면 재배치·배선, RF 정합, IMU와 전원부 간격, NMEA 절연 및 케이스 조립 후 시험으로 확인한다. 세로 길이는 아직 정하지 않았고 실배치·DRC·실측은 수행하지 않았다.

### 2026-12-29 · C42 경기정 U30 온도 변화와 기압 이상 보고

- **사용자 관찰** 외출 시 윗판 없이 뒤쪽 트레이만 썼다. 약 25 °C에서 3~4 °C 환경으로 이동했고 화면에서 950~920 hPa를 봤다. 케이스 전체가 밀폐됐다는 가정은 제외한다. HLG와 TXT에는 당시 기압과 온도가 없어 하락 및 실외 회복 시간을 확정할 수 없다.
- **원문** [Bosch BST-BMP581-DS004-13, 8~9·18·56~57·71쪽](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp581-ds004.pdf#page=9) 기압 1/64 Pa, 온도 계수 전형 ±0.5 Pa/K (−5~65 °C, 10 K 간격), 실장 및 탈거 시 영점 변화 가능. [Bosch BST-BMP5xy-HS000-00, 10~11쪽](https://www.bosch-sensortec.com/media/boschsensortec/downloads/handling_soldering_mounting_instructions/bst-bmp5xy-hs000.pdf#page=10)은 통기구 막힘, 액체, 직사광, 응력 및 초당 3 °C 초과 급변을 다룬다. 실내외 기온 차이만으로 칩의 변화율은 알 수 없다.
- **적용 사례** [동일 모델 사용자의 비교와 후속 답변](https://community.bosch-sensortec.com/mems-sensors-forum-jrmujtaw/post/bmp581-temperature-affecting-pressure-reading-IZ88J5EjQR6cIYC)에서 같은 코드와 새 센서로 온도 보상이 정상화됐다고 보고했다. 기존품 회복 시간과 고장 부위는 미확인이다.
- **현행 대조와 시험** [회로](../../sheets/main_expansion.kicad_sch)와 [PCB](../../sailing_device_main.kicad_pcb), [경기정 실장표](C42/main-Race_I2C.csv) 모두 앞면 U30 BMP581이다. [조립표](C42/C42-hand-assembly.html) 10단계는 냉각 후 임시 보호 덮개를 제거하도록 했다. [기압 코드](../../../esp32-test/common/bringup/bmp.c)에서 24비트 값을 6400으로 나눠 hPa를 얻는다. 모의 6개 입력(920.0·950.0·1018.2·999.9·1000.0·1018.0 hPa)에서 OLED 프레임과 무선 웹 표시가 일치했다. 귀환 뒤 경기정 USB 두 구간 51+130건은 25.15~25.25 °C 및 1017.83~1018.25 hPa, 두 값의 상관계수 약 0.90이다. 온도 범위가 매우 좁고 외부 대조계가 없어 인과와 실외 오차는 미확정이다.
- **판단과 미결 사항** 정상 상태 온도 계수로 보고된 변화폭을 설명하기 어렵다. 센서 자체의 통기구 잔여물·오염, 실장 응력, 소자 이상 여부를 구분하려면 비접촉 확대 관찰과 같은 장소의 대조 센서 비교가 유효하다. 막힘·불량은 미확정이다. 사용자 확인 없이 재실장, 보정값 적용, 회로 또는 펌웨어 변경을 하지 않았다.

## 2026-12-29 · C42 코치보트 · P39와 2대 연결, CAN 확인 응답

- **사용자 구성** P39와 코치보트만 연결한 시험망이다. 양 끝 실제 종단 수와 합성 저항, 센서 펌웨어 버전은 미확인이다.
- **원문** [TI SLLA486C §4, 5쪽](https://www.ti.com/lit/an/slla486c/slla486c.pdf#page=5)은 종단이 반사를 줄이며 우성에서 열성으로 복귀하는 방전 경로도 제공한다고 설명한다. [Actisense Rev.4 5·16쪽](https://actisense.com/wp-content/uploads/2021/08/Complete-Guide-to-NMEA-2000_Revision_4_2021.pdf#page=5)의 최소 2대 구성도 두 끝에 각 120 Ω을 둔다. [ESP-IDF TWAI](https://docs.espressif.com/projects/esp-idf/en/latest/esp32s3/api-reference/peripherals/twai.html) 수신 전용 모드에는 ACK가 없다. [Airmar P39 2쪽](https://pronav.fi/wp-content/uploads/2024/05/p39s_p79s.pdf#page=2)과 [M0027 1쪽](https://assets-7484b3de52.cdn.insitecloud.net/d841e8ab94b8d84/M0027%20-%20NMEA2000%20Firmware%201.022.pdf#page=1) 기준 PGN 128259·128267·130310·130311·130312를 확인했다.
- **대조와 구현** [회로](../../sheets/main_can.kicad_sch)·[PCB](../../sailing_device_main.kicad_pcb)·[코치 실장표](C42/main-Coach_I2C.csv)에서 GPIO38→R71→U16.2, U16.3→R72→GPIO1, J8.4 CANH, J8.5 CANL. 외부 양단 종단용 R62 미실장 구성이다. [코치 16번](../../../esp32-test/16-coach-lora/README.md)만 250 kbit/s 일반 모드로 변경해 유효 프레임에 하드웨어가 ACK할 수 있게 했다. 임의 PGN 전송은 구현하지 않았다. 기존 진단판은 수신 전용을 유지한다.
- **시험** 수신 전용에서 약 10.25초 동안 수신 0, 버스 오류 102,553 증가. 일반 모드 펌웨어 업로드와 검증 뒤에도 수신 0, RX 핀 변화와 비트 스터핑 오류 반복. 맥에서 BLE 물 정보 35회(읽기와 알림 합계) 모두 유효 비트 0. 측정값이 없어서 실제 ACK와 유효한 센서값 전달까지 검증되지 않았다. 종단 유무, 배선과 신호 상태를 구분해야 한다.
- **사용자 추가 확인** P39와 코치보트는 직결했고 외부 종단은 설치하지 않았다. 실제 H–L 합성 저항은 아직 측정 전이다. 양단 종단 적용 후 재시험 전까지 오류 원인은 미확정이다.

### 2026-12-29 · C42 코치보트 · P39 직결 종단과 패들휠 후속 실측

- **사용자 실측과 결정** 위의 측정 전 기록을 갱신한다. P39 직결 상태에서 J8.4–J8.5 합성 저항은 사용자 측정 28.67 kΩ에서 임시 종단 후 약 62 Ω으로 달라졌다. 실장 위치와 저항의 개별 정격은 독립 검증하지 않았다. 분기 보드 제작 후에는 임시 종단을 빼고 백본 양 끝에 각각 120 Ω을 둘 계획이다. 합성 저항만으로 한쪽 임시 종단과 양끝 종단의 파형이 같다고 판단하지 않는다. 회로 설계와 기본 실장표는 변경하지 않았다.
- **시험 결과** 동일한 CAN 일반 모드로 재기동한 뒤 패들휠 시험에서 확장 프레임 누계 402→717, 버스·읽기 오류 0건. 약 26.5초 동안 PGN 128259는 132건, 128267은 26건, 130311은 53건 증가했다. 수온은 130311에서 수신했다. 패들휠 정지 시 0 kn, 손 회전 중 USB 집계에서 최대 5.07 kn, 별도 짧은 맥 BLE 수신 구간에서는 약 3.48~4.39 kn이었다. 공기 중 일시적인 수심 숫자는 실제 수심을 검증한 결과가 아니다. 수중 속력 보정도 미확인이다.
- **앱 연동** 아이폰 앱에 NMEA 2000 탭을 추가했다. 맥에서 같은 수신 코드로 실물 BLE 알림과 읽기 30건을 해석한 결과 대수속력 0.00 kn, 수온 20.67~20.68 °C, 수심 미수신을 구분했다. 아이폰 설치 버전은 확인했다. 아이폰 실제 표시와 수중 수심은 별도 확인 사항이다.

### 2026-12-29 · C42 코치보트 · P39 정방향과 역방향, 여섯 PGN 확인

- **요청과 범위** 사용자가 패들휠의 정회전, 역회전을 차례로 알렸다. 해당 P39가 실제 방송하는 메시지를 코치보트에서 해석해 블루투스로 전달한다. 경기정과 LoRa 데이터 규격은 변경하지 않았다.
- **근거** [CANboat PGN 128259](https://canboat.github.io/canboat/canboat.html#pgn-128259)의 5번 필드는 방향 4비트이며 [128275](https://canboat.github.io/canboat/canboat.html#pgn-128275)는 거리 14바이트, [130316](https://canboat.github.io/canboat/canboat.html#pgn-130316)은 확장 수온, [126993](https://canboat.github.io/canboat/canboat.html#pgn-126993)은 상태 신호다. 2026-12-29 열람한 웹 문서이며 쪽수 대신 PGN별 표를 참조한다.
- **실측** 직결 장치 주소 35에서 825프레임 연속 확인. 128259 속력 356건 중 0 초과 210건 모두 방향 0xF. 구두로 구분한 두 구간의 최고 속력은 각각 3.69 kn, 6.78 kn이다. 128267 수심 72건, 130311 수온 143건, 128275 거리 216프레임에서 72건 조립, 130316 확장 수온 36건, 126993 상태 신호 2건을 확인했다. 손으로 돌리는 동안 누적 338→406 m, 구간 126→194 m다. 역회전에도 거리계가 증가했으며 실제 이동 거리로 해석하지 않는다.
- **판단과 확인** 속력 부호를 추정하지 않는다. 상태 신호는 수신해도 장치 상태 코드 자체는 미제공이다. 코치보트 16번 수정판 쓰기 검증 후 CAN 1,178프레임까지 읽기·버스 오류 0, 맥에서 아이폰과 같은 코드로 물 정보 177건과 패들휠 상세 176건을 확인했다. 아이폰 무선 설치 버전 20261229.2까지 확인했다. 아이폰 직접 표시와 수중 실측은 미확인이다.

### 2026-12-30 · C42 경기정 839C · BNO086 보정 저장과 센서 리셋 후 자력계 보정량 비교

- **제조사 근거** [CEVA BNO08X 1000-3927 v1.17 24·39쪽](../sources/selected-parts-2026-12-06/BNO08X-v1.17.pdf#page=39), [SH-2 1000-3625 v1.9 42~43·51~52·70~73쪽](https://www.ceva-ip.com/wp-content/uploads/SH-2-Reference-Manual.pdf#page=42). 동적 보정 기록은 FRS 0x1F1F다. 전원이 유지된 리셋에서는 RAM의 최근 보정 데이터가 FRS로 다시 저장될 수 있다. 명령 0x06의 성공 응답, FRS 읽기, 0x0F의 자력계 바이어스(Q4 µT), 0x05의 회전 벡터 신뢰도를 따로 확인했다.
- **사용자 시험과 펌웨어** 사용자가 15시 41분에 직접 보정했다. 경기정 15번 펌웨어에서 요청 승인과 15시 41분 59초 COMPASS DONE 로그를 확인했다. [저장 함수](../../../esp32-test/common/bringup/bno.c)와 [완료 판정](../../../esp32-test/common/bringup/coach_heading.h)상 저장 응답의 명령과 순번이 일치하고 상태가 0이어야 완료음이 난다. 이 실행에서 응답 패킷 원문은 기록하지 않았다. 첫 보드 리셋 직전 헤딩 323.9°, 회전 벡터 신뢰도 3, 자력계 2. 리셋 뒤 부팅 58.5초까지 유효한 자세를 받은 51회 모두 1·2, 헤딩 미출력.
- **실물 재검증** USB 전원 유지. 16시 1분 USB 로그를 열 때 재부팅이 관측됐다. 경기정 펌웨어를 교체하지 않고 ESP32-S3 RAM에서 진단했다. 첫 판독은 전송 오류가 있었고 두 번째 시도는 주소 확인에 실패했다. 마지막 시도에서 센서를 초기화한 뒤 보정 기록과 자력계 출력을 읽고, P11로 센서만 다시 리셋한 뒤 같은 검사를 반복했다. 양쪽 모두 초기화 성공, 통신 오류 0, 읽기 종료 상태 3. 두 기록 모두 65워드(260바이트)로 전부 일치했다. SHA-256 7712876e86b3fe0c92965b55a52d348c572d44daf135c191cc319504468b7888. 양쪽 첫 보고부터 바이어스 X +4.8125, Y −13.3125, Z +29.1875 µT였다. 각 12회 유효 표본에서 보정 전후 자기장 차이와 바이어스의 최대 차이는 0.0625 µT였다. 신뢰도는 회전 벡터 1, 자력계 2였다. 기존 경기정 앱 재기동과 BLE 구독을 확인했다.
- **판단과 한계** 자력계 바이어스는 리셋 직후부터 적용됐다. 최초 예비 판독과 최종 판독은 105바이트 차이가 있어 모든 시점의 보정 기록이 같았다고 볼 수 없다. 보정 직후의 전체 기록과 동일한지, 전원을 완전히 끊었을 때도 복원되는지, 헤딩 신뢰도가 낮아지는 원인은 미확정이다. 보정 저장·삭제 명령은 진단 중 보내지 않았다. 펌웨어와 회로는 변경하지 않았다.

### 2026-12-30 · 경기정 C42 839C 헤딩 신뢰도와 보조 헤딩 시험

- **제조사 근거** [CEVA 1000-3927 v1.17, 31~32·38~39·50쪽](https://www.ceva-ip.com/wp-content/uploads/BNO080_085-Datasheet.pdf#page=32). 0x05는 가속도·자이로·자력계를 융합하며 자력계로 방위 누적 오차를 줄인다. 0x09는 가속도와 자력계를 쓴다. 급회전이나 변하는 자기장에 더 취약하다. [SH-2 1000-3625 v1.9, 51~54·63·72~73쪽](https://www.ceva-ip.com/wp-content/uploads/SH-2-Reference-Manual.pdf#page=72). 신뢰도는 각 보고의 2비트 상태이고 예상 방위 오차는 별도 Q12 라디안 값이다. 이 문서에서 등급 전환식은 확인되지 않았다. 저장한 DCD와 현재 등급을 구분한다.
- **보정 절차** [CEVA 1000-4044 v1.6, 2~5쪽](https://www.ceva-ip.com/wp-content/uploads/BNO080-BNO085-Sesnor-Calibration-Procedure.pdf#page=3). 최종 조립체에서 자기장 환경을 고려하고 자력계 50 Hz 보고를 사용한다. 손에 든 기기를 전제로 하는 자이로 동적 보정과 정지 영점 보정은 별개다. [1000-4045 v1.3, 2쪽](https://www.ceva-ip.com/wp-content/uploads/BNO080-BNO085-Tare-Function-Usage-Guide.pdf#page=2)의 최초 설정 예는 8자 동작 후 주 회전 벡터의 예상 오차 10° 미만을 확인한다. 이는 상태 3의 공식 기준으로 제시되지 않았다. 이번 시험에서는 Tare를 보내지 않았다.
- **BNO085 사례** [Adafruit 사용 사례](https://forums.adafruit.com/viewtopic.php?t=212451)에서 0x05만 보면 정지 중 2, 동작 중 3이 관측됐고, [SparkFun 사례](https://community.sparkfun.com/t/inaccurate-heading-and-calibration-issues-with-bno085-imu/47544)에서는 전원 재인가마다 초기 헤딩이 달라졌다. 두 사용자의 현상만으로 839C의 원인을 특정할 수 없다. C42에는 BNO086을 유지했다.
- **관측과 해석** 앞선 리셋 시험에서 자력계 바이어스 복원을 확인했다. 15시 41분 39초부터 움직이면서 주 헤딩 신뢰도가 2에서 3으로 바뀌었다. 41초에 3과 예상 오차 5.5°가 나왔고 수동 보정 명령 접수는 44.935초였다. 정지 재시작에서는 처음부터 1이었다. 16시 26분 38초에는 보드를 움직일 때 주 방향 0.7°와 보조 방향 328.3°가 32.4° 벌어졌다. 단순히 움직일 때마다 등급이 회복된다고 볼 수 없다. 12월 29일 27분 시점은 사용자가 직접 보정했다. 그날의 원본 신뢰도와 예상 오차가 없어 동일 원인으로 단정할 수 없다.
- **자동보정 시험** USB 전원 유지, P11 센서 리셋 후 RAM 진단으로 ME_CAL 설정을 바꾸고 응답과 재조회를 확인했다. 정지 영점 보정은 유지하고 가속도·자이로·자력계 동적 보정을 각각 101, 100, 111, 110, 000, 101 순으로 구성했다. 매회 약 9.5초에 19회, 114회 모두 가속도 2, 자이로 3, 자력계 2, 주 헤딩 1이었다. 자이로 동적 보정을 켠 두 경우에는 예상 오차 증가가 작아졌으나 신뢰도는 1이었다. 짧은 정지 시험에서 단일 스위치로 해소되지 않았다. 이 실험은 저장·삭제 명령을 보내지 않았다.
- **펌웨어 변경** 수동 보정 명령에서 정지 영점 보정 P5를 유지하고 응답 R5도 확인한다. 경기정 15번은 주 벡터 2·3을 우선하고 1에서만 0x09를 검사한다. 자력계와 0x09 신뢰도 2 이상, 보조 예상 오차 25° 이하, 두 방향 차이와 연속 변화 10° 이내, 3개 안정 표본, 수신 350 ms 이내 조건을 둔다. 한 번 안정된 뒤 100 ms 안에 3° 이내의 새 유효값이 오면 재개할 수 있다. 무효값은 버린다. 이 수치는 자체 시험 기준이다. 보조값은 수동 보정 완료에 쓰지 않는다. 장비 화면에는 ~, USB 로그에는 출처와 양쪽 원본을 남긴다. 기존 BLE·LoRa·HLG의 헤딩 필드에는 출처 구분이 없다. 두 방식 모두 같은 자력계를 써서 공통 오차를 검출하지 못할 수 있다.
- **검증** 보조 보고 추가 후 1 ms 폴링에서 가속도 52.8 Hz가 관측돼 경기정의 주기를 4 ms로 바꾸고 첫 읽기를 88바이트로 늘렸다. 설치한 앱 파티션을 전부 읽어 1,163,072바이트 일치를 확인했다. SHA-256 d4fa1aedb70e11945e24da544ab42ddcf88f68490cda5da5a7c0ca656e92b2fc. USB 리셋 두 번 모두 수동 보정 없이 8.53초, 8.52초에 처음 표시됐다. 그때부터 1초 간격 51회와 77회 모두 보조 신뢰도 2, 주 신뢰도 1이었다. 두 번째 주 방향은 340.8° 그대로였고 예상 오차는 46.5°에서 64.7°로 증가했다. 보조 예상 오차 중앙값은 각각 20.0°, 20.1°였다. 실제 오차는 독립 기준으로 검증하지 않았다.
- **한계와 후속** 가속도·자이로는 두 시험 모두 약 95 Hz로 수신했다. 두 번째 시험에서 헤더 오류 1건과 조립 불일치 1건, 가속도와 자이로 순번 공백 각 1개가 남았다. 1초 표본의 헤딩 공백은 없었다. 무선 송신 로그와 패킷 테스트를 확인했다. 최종판 시험 중 BLE 연결 기기는 없었다. 실제 코치보트 수신, 앱 표시, SD 실기 기록, 전원 완전 차단 및 선상 정확도는 이번 결과에서 제외한다. 조립체를 고정한 뒤 실외에서 자북 기준과 대조하고 동일 조건의 정지·회전 시험을 반복한다. 코치보트 16번은 빌드만 했고 보조 헤딩 옵션을 켜지 않았다.

### 2026-12-30 · 경기정 C42 839C 헤딩 신뢰도와 부팅 순서 대조

- **제조사 근거** [CEVA BNO08X 1000-3927 v1.17, 13~15·23·37~39·43~44·47쪽](https://www.ceva-ip.com/wp-content/uploads/BNO080_085-Datasheet.pdf#page=43), [SH-2 1000-3625 v1.9, 50~55쪽](https://www.ceva-ip.com/wp-content/uploads/SH-2-Reference-Manual.pdf#page=51), [CEVA SH-2 호스트 코드](https://github.com/ceva-dsp/sh2/blob/main/sh2.c#L1769-L1778). NRST 제어는 허용된다. H_INTN 이후 처음에 채널 안내와 리셋 및 초기화 통지가 온다. 동적 보정 설정과 보정 데이터는 구별해야 한다. 전원 유지 리셋 시 센서가 최근 RAM 보정 데이터를 자체 저장할 수 있다. 별도 삭제 명령과 구분한다.
- **경기정 15번** 부팅 때 TCA9535 P11로 NRST 10 ms, 400 ms 대기 후 주소 확인, 초기 메시지 읽기, 제품 조회, 보고 설정. 준비와 초기화 성공을 명시적으로 확인하지 않고 제품 응답으로 판정한다. 출고 상태 초기화·DCD 삭제·저장·보정 시작·영점 명령은 일반 부팅에 없다. 설치 펌웨어 6회에서 최초 유효한 초 단위 출력은 모두 주 헤딩 등급 1, 예상 오차 46.5~46.6°였다. 정지 상태의 동일 센서에서 재시작 반복 전부터 등급이 1이었다.
- **임시 RAM 진단** 센서 리셋을 생략하고 호스트만 재시작한 구간에서 등급 1이 유지됐다. 조회 및 보고 재요청 때도 1이나 해당 구간 수신 오류 2건이 있어 별도로 본다. 지연 방식 센서 리셋 4회에서 주 헤딩 단독 및 복수 보고 모두 초기화 성공 후 1. 준비 신호에 맞춘 추가 비교 시험에서 초기 진단 2회는 메시지 순서·수신이 완전하지 않아 헤딩 비교에서 제외했다. 첫 안내를 한 번에 읽도록 진단 수신 길이를 늘린 뒤 4회 모두 H_INTN 115~122 ms, 안내·리셋·초기화 성공 확인 176~179 ms. 주 헤딩만 요청 2회, 제품 조회와 복수 보고 2회 모두 최초 0x05 신뢰도 1, 예상 오차 46.27°. 네 구간의 보고 50·40·50·40개 모두 1. 첫 출력의 각도는 실제 방위 오차가 아닌 센서의 오차 추정치다.
- **판단과 한계** 최초 15시 41분에는 움직이는 동안 수동 보정 시작 요청 3.64초 전에 이미 3이었으며 보정 완료 후 리셋 전까지 3을 유지했다. 3에서 리셋 후 1이 확인된 것은 한 차례다. 저등급에서 리셋을 반복한 시험만으로 고등급 소실을 반복 입증할 수 없다. 시작 순서만 바꾸어도 정지 상태의 초기 저등급은 재현된다. 외부 기준 방위와 대조하지 않아 실제 보정 정확도는 미확정이다. 부팅 순서 비교용 진단에서는 보정 저장·삭제·설정 명령을 보내지 않았고 설치 펌웨어와 회로 변경 없이 기존 프로그램 복귀를 확인했다.
- **추가 실측으로 정정** 16:58:21.786 앱 보정 요청 후 회전 중 주 등급 1→2→3. 16:58:46.683 완료. 16:58:49.671 보조 지자기 방향 2, 16:58:50.670 보조 방향 0과 예상 오차 180°, 자력계 자체는 2. 16:58:58.670 주 등급 2와 예상 오차 16.3°, 17:00:09.668 주 등급 1과 예상 오차 45.1° 및 표시 중단. 완료 후 약 12초와 83초다. 가동 시간과 보고 횟수가 계속 증가했으며 이 구간에 보드 재시작은 없었다. 센서가 보고한 방위 투영값은 정지 후 약 316.7°였고 기준 방향은 미측정이다. 연속 등급 저하는 재부팅 없이도 발생했다. 통신 순번 공백과 재조립 오류 카운터 증가도 관측했으며 단일 원인 미확정. 16시 58분 수동 보정은 앞선 부팅 시험과 별개로 앱에서 시작해 정상 저장 판정까지 진행됐다.

### 2026-12-30 · C42 경기정 839C 무선 8조합 비교

- **판정 근거** [CEVA 1000-3927 v1.17, 31~32·38·49쪽](https://www.ceva-ip.com/wp-content/uploads/BNO080_085-Datasheet.pdf#page=38) 그림 3-1의 상태 하위 두 비트에서 0은 신뢰 불가, 1은 낮음이다. 0x05와 0x03은 별도 등급이다. 펌웨어 heading.h는 정상 자세 보고의 상태 비트를 그대로 사용하며 만료 시 예상 오차를 비운다.
- **방식** 사용자 요청으로 839C 기존 프로그램을 백업하고 시험판을 잠시 적용했다. LoRa는 송수신 작업 중지 및 SX1262 수면, BLE는 광고 중지 및 연결 해제, Wi-Fi는 AP 중지 및 이벤트 확인이다. 통신 중지이며 회로 전원을 제거하는 시험은 아니다. 같은 부팅에서 전부 끔, LoRa, LoRa+BLE, BLE, BLE+Wi-Fi, 전부 켬, LoRa+Wi-Fi, Wi-Fi, 전부 끔 순서와 역순을 이어서 실행했다. 각 6초 중 초반 1초와 상태 불일치 표본을 제외하고 마지막 복귀용 전부 켬은 제외했다. 송신·연결·AP 상태를 대조했다. Wi-Fi는 AP 동작이며 부하 전송 시험은 없었다.
- **실측** 교체 전 마지막 주 등급 1, 자기장 등급 2, 주 예상 오차 77.9°. 시험판 재부팅 후 첫 1초 주기 유효 표본에서 주 보고 누계 10, 주 등급 0, 자기장 등급 1, 주 예상 오차 82.7°. 비교 구간 85개 헤딩 상태 표본이 전부 0/1, 보정 자기장 4,214개. 0.5초 구간 평균의 조합별 평균 65.99~66.18 µT, 전부 끔 66.09 µT, 전부 켬 66.05 µT. 측정 구간의 자세가 거의 일정했다. 명시적 재보정 없이 비교. 무선 조합에 따라 등급이 회복되거나 큰 자기장 변화가 반복되는 현상은 확인되지 않았다. 시험 시작 시 이미 주 등급 0이라 높은 등급에서의 저하 유발 여부와 순간 간섭은 미판정이다. 재부팅 직전과 직후를 무선 단독 차이로 해석하지 않는다.
- **복구** 경기정 원래 앱 영역 1,167,360바이트 백업과 복원 후 전체 재판독이 일치했다. 로라 6회 송신 오류 0, BLE 연결 및 구독 1, Wi-Fi AP 1, 기록 READY. 원래 펌웨어에서도 복구 후 주 등급 0과 자력계 1이 유지됐다. 수동 보정 저장과 비교할 방위 기준값이나 해당 시점의 자력계 바이어스는 측정하지 않았다.

### 2026-12-30 · 경기정 C42 839C 헤딩과 자이로 동적 보정, 실내 이동 비교

- **제조사 근거** [CEVA BNO08X 1000-3927 v1.17 32·37~39쪽](https://www.ceva-ip.com/wp-content/uploads/BNO080_085-Datasheet.pdf#page=32)에서 주 회전 벡터는 자북·중력 기준이고 자력계가 방위 드리프트를 보정한다. 동적 자이로 보정은 실제 움직임 조건에서 검증해야 한다. [SH-2 1000-3625 v1.9 52~54·67~73쪽](https://www.ceva-ip.com/wp-content/uploads/SH-2-Reference-Manual.pdf#page=71) 기준으로 이번에 기록한 자기장은 0x03 보정 보고다. 0x0F 미보정 보고와 바이어스는 미수집이다.
- **실기 비교** 사용자 요청으로 센서 리셋 없이 RAM에서 자이로 동적 보정 켬·끔·끔·켬을 각 120초 실행했다. 첫 켬 87초 부근에 사용자가 보드를 옮겨 정지 비교에서 제외했다. 이어진 세 구간 주 헤딩 각 999·989·997개가 모두 3등급, 평균 334.68°·334.77°·334.80°, 예상 오차 중앙값 9.06°·9.05°·3.34°였다. 주 헤딩 순번 누락은 없었고 첫 끔 직후 전환 경계에 다른 네 보고가 각 두 개 빠졌다. 옮기기 전후 자이로 회전을 반영한 수평 자기장 방향 변화 약 8.9°, 이동 후 25초 동안 주 헤딩 −3.13°, 자이로 적분 방위 변화 약 −0.01°. 국소 자기장과 내부 보정 변화를 분리하지 못했다.
- **모델 대조** [NOAA WMM2025](https://www.ncei.noaa.gov/products/world-magnetic-model) 서울 서부 예시 좌표에서 편각 −9.02°, 복각 54.67°, 수평 29.76 µT. 마지막 켬의 수평 35.11 µT와 복각 44.75°. [자북에서 진북으로 바꿀 때 편각을 더한다](https://www.ncei.noaa.gov/products/magnetic-declination). 사용자가 본 별도 컴퍼스 345°와 센서 약 335°가 둘 다 자북이면 동일 편각 적용으로 차이는 줄지 않는다. 동기화된 절대 방위는 확보하지 않았다.
- **복귀와 판단** 원래 설정 재조회 뒤 설치 펌웨어로 복귀했다. 17:36:27 주 헤딩 335.6° 1등급, 보조 334.6° 2등급 화면 선택. BLE 연결·구독, LoRa 송신 36회 오류 0, 기록 대기. 센서 저장·삭제 명령을 보내지 않았고 기본 설정과 표시 정책 변경은 결정하지 않았다. [분석과 원자료](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/monitor/1.0.12/heading-839C-20261230/heading-boot/gyro/result.md)

### 2026-12-30 · 경기정 C42 839C 헤딩 · 자력계 자동 보정과 하락 시점

- **제조사 근거** [CEVA SH-2 1000-3625 v1.9 53~54쪽](https://www.ceva-ip.com/wp-content/uploads/SH-2-Reference-Manual.pdf#page=53)의 ME Calibration 설정·조회, [71쪽](https://www.ceva-ip.com/wp-content/uploads/SH-2-Reference-Manual.pdf#page=71)의 0x0F 자력계 보고와 바이어스, [BNO08X 1000-3927 v1.17 31~32쪽](https://www.ceva-ip.com/wp-content/uploads/BNO080_085-Datasheet.pdf#page=32)의 자북 회전 벡터를 사용했다. 0x0F에는 연자성체 보정이 이미 적용된다. 0x0F에서 바이어스를 뺀 결과와 0x03을 순번과 시간으로 짝지은 20,748쌍의 축별 차이는 최대 0.0625 µT였다.
- **실기 측정** 첫 책상 위치에서 지자기 회전 벡터가 0등급으로 내려간 뒤 주 헤딩이 17시 42분 46.22초에 3에서 2로 하락했다. 그때 주 헤딩 350.39°, 직접 계산 316.13°, 자기장 64.45 µT는 약 10.8초 구간 평균이다. 하드 아이언 보정량의 다음 변화는 하락 12.845초 뒤였다. 상자에서 얻은 보정량으로 첫 위치 데이터를 다시 계산해도 주 헤딩과 33.71° 차이가 남았다.
- **설정 비교** 종이 상자 위에 놓고 자이로 동적 보정 끔·정지 중 보정 켬·가속도 보정 켬을 유지하면서 자력계 자동 보정만 끔·켬 각 120초 실행했다. 주 헤딩 수신 1,022건과 1,021건 모두 3등급이다. 번호 누락 2건과 3건은 제외했다. 방위 평균 341.13°와 340.96°, 자기장 47.65 µT와 47.64 µT, 보정량 9,921건 모두 동일했다. 후속 105초간 두 위치 왕복을 구분할 이동이 관측되지 않아 외부 간섭 요인 확정과 절대 정확도 검증은 보류했다.
- **판단과 복귀** 설정 변경만으로 하락을 재현하지 못했다. 자동 보정 설정을 복원해 재조회했고 저장·삭제 명령을 보내지 않았다. 진단 중 센서 리셋 0회, 읽기 오류 누계 31건이었다. 원래 펌웨어 부팅 때 센서가 초기화된 뒤 첫 유효 주 헤딩 341.1° 3등급, 17시 51분 43초 주 헤딩 341.2° 3등급, 화면 갱신 정상, BLE 구독 1대 송신 33건 누락 3건, LoRa 송신 118회 오류 0이었다. [측정과 분석](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/monitor/1.0.12/heading-839C-20261230/heading-boot/mag/result.md)

### 2026-12-30 · 경기정 C42 839C 헤딩 · 사용자 확인으로 실내 시험 위치 정정

- **실제 조건** 직전 시험 기록의 ‘책상’은 태블릿과 기타 장비 옆 바닥으로, ‘종이 상자’는 약 10cm 높이의 플라스틱 받침으로 정정한다. 사용자 설명에 따른 구분이며 높이와 장비별 거리는 따로 계측하지 않았다.
- **실측** 자동 보정이 켜진 구간끼리 비교했다. 바닥에 놓아 신뢰도가 떨어진 약 10.8초와 받침 위 약 2분의 평균 가속도 벡터 크기는 각각 10.102, 10.101 m/s²였다. 보정된 자기장 벡터 크기는 각각 64.45, 47.64 µT이며 주 헤딩과 직접 계산 방향 차이는 각각 34.27°, 0.02°였다. 17시 56분 16~20초 원래 펌웨어 재확인 5건에서 주 헤딩 340.9~341.1° 모두 3등급이었다.
- **판단** 두 위치 사이의 회전과 보정 이력도 달라 높이나 태블릿의 영향을 따로 확정할 수 없다. 다음에는 보드 위치·방향을 고정하고 태블릿만 멀리했다 되돌려 비교한다. 자동 보정 설정은 그대로 유지했다. [정정된 기록](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/monitor/1.0.12/heading-839C-20261230/heading-boot/mag/result.md)

### 2026-12-30 · 경기정 C42 839C 헤딩 · 장착 상태 보정 검토

- **사용 환경** 사용자는 배에 고정한 상태로 주변 장비의 자기장 영향을 반영하는 보정을 원한다.
- **제조사** [CEVA BNO08X 1000-3927 v1.17 37~39쪽](https://www.ceva-ip.com/wp-content/uploads/BNO080_085-Datasheet.pdf#page=37)에서 동작 중 자기장 왜곡을 추정·보상하며 자력계의 권장 보정은 세 축별 약 180° 왕복이다. [SH-2 1000-3625 v1.9 53~54쪽](https://www.ceva-ip.com/wp-content/uploads/SH-2-Reference-Manual.pdf#page=53)의 평면 옵션은 가속도계용이다. 선체 수평 선회만으로 BNO086의 3차원 자력계 보정을 완료한다는 근거는 확인되지 않았다.
- **선박 적용 예** [Garmin SteadyCast 설치설명서 2~3쪽](https://static.garmin.com/pumac/SteadyCast_Heading_Sensor_Install_EN.pdf#page=3)은 장착한 채 선회 보정과 선수 방향 정렬을 구분한다. [Raymarine Evolution 가이드](https://docs.raymarine.com/81402/en-US/latest/Compasslinearization-E987BA3E.html)는 여러 방위에서 독립적인 기준과 대조할 것을 권한다. 해당 제품의 성공 조건을 BNO086에 그대로 적용하지 않는다.
- **현행 구현과 검토안** 경기정·코치보트의 공통 [수동 보정](../../../esp32-test/common/bringup/coach_heading.h#L31)은 시작시 중력 방향 대비 60° 이상 기울어야 저장 판정을 시작한다. 수평 선회로 충족할 수 없다. 장착 상태에서 선회 중 방향별 편차를 측정하고 별도 기준 방위와 대조하여 재현되는 편차만 반영하는 절차를 검토한다. 움직이는 장비나 부하에 따라 변하는 간섭은 설치 위치 조정이 우선이다. 구현·실선 검증 전이다.

<a id="c42-heading-v2"></a>
### 2026-12-30 · C42 두 보드와 앱 1.0.13 · 헤딩 보정 구분

- **사용자 결정** 장착 후 보정을 우선 배치한다. 장착 전 헤딩 보정, 수동 방위 정렬을 각각 제공한다. 자동 편차표나 수동 정렬각을 ESP32에 저장하지 않는다. 기존 60° 기울임 조건과 별도 편차표 검토안은 이번 소스에 적용하지 않는다.
- **제조사** [CEVA 1000-4044 v1.6 본문 1~5쪽](https://www.ceva-ip.com/wp-content/uploads/BNO080-BNO085-Sesnor-Calibration-Procedure.pdf#page=2)은 최종 조립과 환경 변경 시 보정, 가속도계·자력계 동적 보정, 자기장 50 Hz와 2~3등급 확인 후 DCD 저장을 설명한다. [1000-3927 v1.17 37~42쪽](https://www.ceva-ip.com/wp-content/uploads/BNO080_085-Datasheet.pdf#page=37)과 [SH-2 1000-3625 v1.9 14~15, 40~43, 48~57쪽](https://www.ceva-ip.com/wp-content/uploads/SH-2-Reference-Manual.pdf#page=15)은 동적 보정과 방향 설정을 구별한다. [1000-4045 v1.3 1~4쪽](https://www.ceva-ip.com/wp-content/uploads/BNO080-BNO085-Tare-Function-Usage-Guide.pdf)은 영점 정렬 예시다. [문서별 적용 기준](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/lora-range-test/docs/imu/BNO086.md)
- **구현 판단** 장착 전에는 네 자세와 세 축 왕복, 장착 후에는 Game 회전 벡터로 순선회량 360°를 측정한다. 두 모드 모두 자력계 등급을 확인하고 사용자의 완료 요청으로 센서에 Save DCD를 보낸다. 수평 선회는 현장 시험용이다. CEVA의 세 축 권장 절차와 동등하다는 보장은 없다. Simple Calibration은 회전대용으로 기술돼 있다. 수동 정렬은 사용자 확인 후 +Y축 회전으로 변환해 BNO086의 0x2D3E만 쓰고 전체를 재조회한다. 재시작 후 적용한다.
- **검증 범위** C42 경기정·코치보트 펌웨어와 iOS·Android 앱 빌드 및 모의 동작 시험 통과. 기존 실물의 보정 성공 이력은 이전 시험판에 해당한다. 새 버전의 실물 장착 후 보정, 재시작, 수동 정렬 부호와 방위 정확도는 미검증이다. 회로·PCB·실장 변경 없음.

<a id="c42-heading-v3"></a>
## C42 BNO086 · 장착 전 3단계와 장착 후 자력계 단독 보정 · 2026-12-30

- **사용자 결정** C42 경기정 15번과 코치보트 16번에서 장착 전에는 가속도계, 자이로, 자력계를 차례대로 확인한다. 장착 후 선회 중에는 자력계 보정만 켠다. 수동 방위 정렬은 별도다.
- **제조사** [CEVA 1000-4044 v1.6 §2.2, 본문 2~4쪽](https://www.ceva-ip.com/wp-content/uploads/BNO080-BNO085-Sesnor-Calibration-Procedure.pdf#page=3)은 가속도계 4~6자세 각 1초, 자이로 바닥 정지 2~3초, 자력계 세 축별 180° 왕복과 자기장 상태 2 또는 3, Save DCD를 안내한다. [1000-3927 v1.17, 33~34쪽과 37~38쪽](https://www.ceva-ip.com/wp-content/uploads/BNO080_085-Datasheet.pdf#page=33), [SH-2 1000-3625 v1.9, 51~53쪽과 77~78쪽](https://www.ceva-ip.com/wp-content/uploads/SH-2-Reference-Manual.pdf#page=78)에 따르면 0x13의 바닥 정지 상태 1은 손에 들고 있는 안정 상태 3과 구분된다. ME 설정 0x07의 다섯 항목은 저장 0x06과 구분한다.
- **1.0.14 구현** 1.0.13의 마지막 가속도계 자세와 자이로 시간을 합산하던 조건을 폐기했다. 세 단계의 통과를 펌웨어가 관리한다. 가속도계와 자이로 각각 2등급 이상, 바닥 정지 분류와 함께 3초간 연속 자세 유지, 자력계 2등급 이상 0.8초 유지가 프로젝트의 추가 확인 조건이다. 자이로 영점 보정 자체의 완료 신호로 해석하지 않는다. 장착 전 설정 1·0·1·0·1, 장착 후 0·0·1·0·0을 재조회하고 종료 시 원래 설정을 복원한 뒤 다시 확인한다. 수평 360°는 현장 시험 조건이다. 사용자 완료 요청으로 센서가 최신 DCD 전체를 저장한다. 보드 메모리에 정렬값을 쓰지 않는다.
- **검증** 펌웨어 2종과 iOS·Android 빌드, 모의 센서의 단계 순서와 중단·정지·오래된 보고 차단, ME 설정 32가지 복원과 응답 실패, 앱의 양쪽 역할·저장 제한 및 구버전 호환을 확인했다. 실물 업데이트 및 장착 후 방위 검증은 남아 있다. 회로·실장 변경은 없다.

<a id="c42-heading-839c-v3"></a>
## C42 경기정 839C 실물 · 장착 전 보정 1회 · 2026-12-30

- 아이폰 16 Pro(12301906)와 안드로이드 mdt865(14)에서 세일링 모니터 1.0.14 설치를 확인했다. 코치보트는 이번에 변경하지 않았다.
- 경기정은 앱 영역을 백업하고 활성 app0에 단계별 USB 출력이 추가된 펌웨어를 적용했다. 플래시 검증이 일치했다. 사용자 동작 1회에서 가속도계 네 자세 각 1.017, 1.021, 1.038, 1.026초, 마지막 3등급을 확인했다. 자이로는 On Table과 3등급, 연속 3.014초 후 통과했다. 세 축의 왕복 6동작 모두 확인했다.
- 19시 22분 21초 저장 대기 중 주 헤딩 3등급, 자력계 0등급에서 저장 가능 표시가 해제됐다. 자력계 3등급 회복 후 사용자의 완료 요청을 받았다. 19시 22분 25초 Save DCD 명령 6, 순번 3, 응답 0과 저장 확인 상태 3을 읽었다. ME 설정은 전후 모두 21로 같았다. [단계 원본](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/monitor/1.0.14/verify-839C/checkpoints.log)
- 장착 후 자력계 단독 설정에서 원래 설정으로의 실제 변경, 전원 재인가 후 DCD 복원, 정지 도중 고의로 들어 올리는 경우와 절대 방위 오차는 이번 시험에서 검증하지 않았다.

<a id="c42-heading-mounted-839c-v3"></a>
## C42 경기정 839C · 장착 후 보정 결과 조회 · 2026-12-30

- **사용자 결정** 장착 후 자력계 보정은 한 방향 360° 선회를 유지한다. 장착 자세 자동 인식은 추가하지 않는다. 앱 1.0.15에서 세 보정 버튼은 장착 전, 장착 후, 수동 순으로 같은 크기의 한 줄에 두었다.
- **제조사 근거** [CEVA SH-2 1000-3625 v1.9 §6.4.5, 51쪽](https://www.ceva-ip.com/wp-content/uploads/SH-2-Reference-Manual.pdf#page=52)은 저장 응답 0을 성공으로 정의한다. §6.5.17, 70~71쪽의 0x0F는 고정 자기장 편향을 축별로 보고한다.
- **실물** 19시 42분에 마지막 결과 한 건(모드 2, 처리 번호 8)을 BLE로 세 번 읽었다. 선회량 360°, 저장 성공 상태 3, 고정 편향 크기 33.8 µT, 최초 대비 변화량 0.0 µT, 벡터 변화 비트 0이었다. USB 수집 전에 끝나서 선회 중간값과 명령 응답 원본은 확인하지 못했다. [결과와 원본](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/monitor/1.0.15/verify-839C/result.md)
- **판단** 센서 저장 성공은 확인했다. 철제 마스트 영향의 신규 학습, 연철 보정 계수 변경, 실제 방위 정확도, 전원 재인가 후 복원은 미검증이다. 이번 조회에서 보드와 앱은 수정하지 않았다.

<a id="raceboat-rb01"></a>
## 2026-12-30 · 경기정 전용 Raceboat RB01 회로도

- **사용자 결정** 기존 KiCad 폴더에 경기정 전용 프로젝트를 추가하고 NMEA 2000 전체를 제외한다. 회로도를 먼저 만들며 PCB 제작은 후속이다. [12장과 검토표](raceboat/README.md) · [보류와 시험](pending-changes.md#raceboat-rb01)
- **비교 기준** C42 메인 회로도 5ca0afd7, PCB 9457184d, 기존 경기정 I²C·UART 구성 및 각 시제품 정정 기록. C43 폴더의 메인·하위 회로도는 바이트 대조에서 C42와 같았다. 새 파일과 하위 11장을 분리하고 기존 심벌은 그대로 유지했다. 이전 코치 전용 구성과 경기정 손실장 임시 점퍼는 이월하지 않았다.
- **U15 원문** [TI TCA9534 SCPS197D 3, 5~6, 19~20쪽과 PDF 40쪽](../sources/raceboat/tca9534.pdf#page=3). TCA9534PWR은 PW0016A를 사용한다. 3.3 V에서 보수적으로 P 포트 LOW ≤0.66 V, HIGH ≥2.31 V로 검토한다. 동작 중 입력 상한 5.5 V와 전원 차단 시 특성을 구분한다. 누설 규격은 시험 전압 조건이 있어 무전원 Ioff로 해석할 수 없다.
- **U15 적용** P0~P2는 상태등, P3은 GNSS 리셋, P4·P5는 충전·외부 전원 입력, P6은 BNO 리셋, P7은 전류 측정으로 배정했다. 8포트 선택은 사용자 결정이며 세부 핀 배정은 RB01 설계다. 이전 U15 8번 P04 지시는 새 U15 9번 P4로 정정한다. R131은 U7.1과 U15.9 사이 100 kΩ이다. R60·Q8·R82는 유지하며 R106은 삭제했다. 3.3 V가 꺼진 상태의 역급전, 전원 복구와 충전 표시를 실물로 검증한다.
- **U12 원문과 적용** [TI SN74AXC4T245 SCES877B 표 4-1, PDF 4쪽](../sources/raceboat/sn74axc4t245.pdf#page=4) · [RSV0016A 4220314/C, PDF 32쪽](../sources/raceboat/sn74axc4t245.pdf#page=32). RSV 핀 3/2는 VCCA/VCCB, 4/5는 HIGH/LOW, 1·16은 LOW다. 6→15, 7→14, 13→8과 미사용 9 NC·12 GND를 대조했다. 0.4 mm 피치 전용 랜드와 새 심벌을 연결했다. 기존 PW 부품의 핀 번호를 재사용하지 않는다.
- **J5 원문과 잠정 적용** [CJT A2001 Series 2018 PDF 1~3, 5쪽의 WR-S 도면](../sources/raceboat/A2001.pdf#page=5)과 [C225233 공개 부품 데이터](https://easyeda.com/api/products/C225233/components?version=6.4.19.5)를 대조했다. 신호 패드 1.0 × 3.5 mm, 피치 2 mm, 고정 패드 1.5 × 3.4 mm다. 공개 부품의 고정단 두 곳은 라이브러리에서 비전기 MP로 유지했다. 접속 방향이 도면 아래일 때 기판 부품면 기준 왼쪽 1번 VBAT, 오른쪽 2번 GND로 설계했다. 기존 PHR-2 교차 체결·극성·외형은 실물 미검증이다. [기존 결정](#c42-next-j5-ph-smt)
- **저항과 전원** R33은 [Panasonic ERA-3KEB3003V](https://industrial.panasonic.com/ww/products/pt/high-precision-chip-resistors/models/ERA3KEB3003V), R27은 [ERJ-3EKF2701V](https://industrial.panasonic.com/ww/products/pt/general-purpose-chip-resistors/models/ERJ3EKF2701V), R28은 [ERJ-3EKF8200V](https://industrial.panasonic.com/ww/products/pt/general-purpose-chip-resistors/models/ERJ3EKF8200V)를 설계 품번으로 잡았다. 명목값은 기존 결정이다. [충전 전류의 UMW 2025년 5월판 3·10~11쪽](https://www.umw-ic.com/static/pdf/eb3610588054f57e6e6a0d4a4c0d470b.pdf#page=3) 기준 약 370 mA, [EN 분압](#c42-r33-en-300k)은 3.20/2.80 V 전형치다. R34·35와 C71은 기본 도면값을 유지했다. 실제 발주·실장·측정값은 별도다.
- **검사** [기존 대비 삭제·추가 및 U12·U15 핀 매핑](../reports/raceboat/verification.json), [연결표](../reports/raceboat/connections.csv), [ERC](../reports/raceboat/erc.json). 기존 249개에서 48개 삭제·1개 추가, 202개 참조, 604개 핀, 의도한 연결 대비 차이 0, ERC 0건. 펌웨어·실기·PCB 검증을 포함하지 않는다.
- **라이브러리 대조** [TI INA190-Q1 SBOS871A 표 5-1, 3쪽](https://www.ti.com/lit/ds/symlink/ina190-q1.pdf#page=3)에서 DDF 6번은 내부 미접속이다. 새 U29 심벌의 6번 타입을 NC로 정하고 프로젝트 지침대로 번호와 ×를 보인다. U7·U29는 공용 원본의 핀 번호를 유지하면서 기호와 전원 핀 위치를 정리했다. CJT 랜드는 프로젝트 내부 JST PH의 공통 치수를 CJT 도면과 대조해 별도 이름으로 정리했고 기존 JST 3D 참조는 제거했다. 외부 CAD 모델은 가져오지 않았다. [부품 규칙 검사 결과와 예외](raceboat/README.md#rb01-klc).

<a id="c42-rak3112-ocp"></a>
## 2026-12-30 · C42 경기정과 코치보트의 RAK3112 RF 스위치 및 송신 전류 제한

- **사용자 관측** 경기정 VSWR 1.8은 전원 전후 동일, 코치 1.12. 측정면, 모듈 분리 여부, 당시 출력 설정과 실제 전도 전력은 미확인이다. VSWR만으로 전원 잡음, 급전 손실이나 방사 효율을 판단할 수 없다.
- **회로** [C42 패드](C42/pin-review/pads.csv)와 [경기정 실장표](C42/main-Race_I2C.csv), [RF 시트](../../sheets/main_service_options.kicad_sch)에서 U1 RAK3112-9-SM-NI의 29번은 NC, 내부 GPIO4는 ANT_SW 전원이다. 37번 RF_LORA → R69 0 Ω → J10과 J16 공통 신호이며 C57·58은 기본 개방이다. [RAK 데이터시트 웹판](https://docs.rakwireless.com/product-categories/wisduo/rak3112-module/datasheet/)의 Block Diagram, Internal Connections, Pin Definition과 Minimal Schematic 및 [FCC 공개 자료 목록](https://fccid.io/2AF6B-3112)에서 스위치 품번과 내부 정합 소자값까지 표시한 상세 회로는 확인하지 못했다.
- **제조사와 구현 예** [RAK 기술지원 답변](https://forum.rakwireless.com/t/rak3112-and-radiolib/16676/2) 및 [RAK P2P 예제 124행](https://github.com/RAKWireless/WisBlock/blob/d589095bdd383a4068feec8b6ff13e00366c1efe/examples/RAK3112/communications/LoRa/RAK3112_P2P-PingPong/RAK3112_P2P-PingPong.ino#L124)의 [드라이버 425–440행](https://github.com/beegee-tokyo/SX126x-Arduino/blob/7ca3000496ca5364dfa4014c0a5bc5de18743079/src/boards/mcu/board.cpp#L425-L440)에서 DIO2 자동 전환과 GPIO4 스위치 전원을 구별한다. TXEN 별도 할당 없음. DIO3 TCXO 전압은 포럼 예시 1.6 V, [RAK 핀 정의 72–81행](https://github.com/RAKWireless/WisBlock/blob/d589095bdd383a4068feec8b6ff13e00366c1efe/examples/RAK3112/IDE-Patches/Arduino/WisDuo_RAK3112/pins_arduino.h#L72-L81) 1.8 V다. 우리 코드는 후자와 일치한다.
- **전류 제한** Semtech DS.SX1261-2.W.APP Rev 2.2 (2024-12) [18쪽 표 3-6](https://w2.electrodragon.com/Chip-dat/SemTech-dat/SX1262-dat/DS_SX1261_2%20V2-2.pdf#page=18), [34쪽 표 5-2](https://w2.electrodragon.com/Chip-dat/SemTech-dat/SX1262-dat/DS_SX1261_2%20V2-2.pdf#page=34), [86쪽 표 13-32](https://w2.electrodragon.com/Chip-dat/SemTech-dat/SX1262-dat/DS_SX1261_2%20V2-2.pdf#page=86). SX1262의 OCP 0x08E7은 기동 시 0x18(60 mA), SetPaConfig에서 SX1262 선택 후 0x38(140 mA)이다. RAK 예제의 [SX126x-Arduino 송신 설정](https://github.com/beegee-tokyo/SX126x-Arduino/blob/7ca3000496ca5364dfa4014c0a5bc5de18743079/src/radio/sx126x/sx126x.cpp#L503-L523)은 0x38을 쓴다. 코드 주석의 전류와 차이가 있어 제조사 표의 단위로 해석했다.
- **빌드 대조** 1.0.16 경기정 84ca2d5d와 코치 dfad9532(SHA-256 앞 8자리)의 빌드와 배포 파일이 각각 일치하며 [839C 기록](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/monitor/1.0.16/verify-839C/flash.log)에서 경기정 설치 해시가 일치했다. [공통 코드](../../../esp32-test/common/lora/radio.cpp#L140)와 빌드 ELF에서 GPIO4 HIGH와 DIO2 활성화를 확인했다. RadioLib 7.7.1은 [초기화 54행](https://github.com/jgromes/RadioLib/blob/7.7.1/src/modules/SX126x/SX126x.cpp#L54)에서 60 mA를 설정하고 [출력 변경 723–738행](https://github.com/jgromes/RadioLib/blob/7.7.1/src/modules/SX126x/SX126x_config.cpp#L723-L738)에서 PA 설정 뒤 이전 OCP를 복원한다. C42에서 별도 상향 코드는 없다. 실기 레지스터 값은 읽지 않았다.
- **판단과 미확인 사항** [RadioLib #829 타 기기 보고](https://github.com/jgromes/RadioLib/discussions/829)에서 +22 dBm 요청 시 60 mA에서 16–17 dBm, 140 mA에서 21.5 dBm이 보고됐다. 경기정 고출력 저하의 후보로만 본다. 기본 +8 dBm의 장애나 코치 수신 감도 저하를 설명하는 근거는 없다. 검증 시 동일 보드·전원·주파수·부하에서 0x08E7을 읽고, 50 Ω 정합 감쇠기를 거쳐 +8 및 +22 dBm의 송신 중 전도 전력과 전원 강하를 비교한다. J16 선은 J10 측정 시 분리한다. 보드 설정 변경 결정 및 RF 실측 없음.

<a id="rb01-p1"></a>
## 2026-12-30 · 경기정 RB01 P1 · 윗면 실장 및 내장 안테나 전용화

- **사용자 결정** 경기정 PCB는 75 × 75 mm, 모든 부품 윗면 실장으로 변경한다. 이전 폭 80 mm·양면 검토안은 이 보드에서 대체한다. C42의 GPS 상단 중앙, BLE 왼쪽 위와 LoRa 왼쪽 가장자리 배치를 따른다. BLE·GPS 외장 U.FL은 제외한다. 코치보트와 C42 원본은 유지한다.
- **회로 정정** 기존 RB01 9장의 Wi-Fi/BLE J15·R93과 10장의 GPS J14·R81을 제거했다. 외장으로 향하던 두 분기 배선과 전용 네트 규칙도 삭제했다. R70과 R43은 내장 급전 직렬 0 Ω으로 유지했다. R43 뒤 네트는 GNSS_RF_FEED다. LoRa는 J10 U.FL 한 개와 J16 직납 패드를 유지하며 동시에 안테나를 연결하지 않는다. [회로도 9~10장](raceboat/raceboat.pdf#page=9) · [실장별 수량](raceboat/parts.csv)
- **안테나 근거** [Taoglas GGBLA.125.A SPE-19-8-045-N §7.6~7.7, 인쇄 25~26쪽](../sources/antenna-c16/Taoglas_GGBLA.125.A_RevN.pdf#page=26)은 15 × 9.8 mm 구리 제한과 가장자리 중앙 배치를 제시한다. 설계는 C42의 15 × 10.3 mm 영역을 X 30~45 mm에 옮겼다. [Johanson 2450AT18B0100001E Rev.5 3쪽](../sources/antenna-c16/Johanson_2450AT18B0100001E_Rev5.pdf#page=3)과 기존 보드의 왼쪽 위 배치를 대조했다. [평가판 비교](#next-main-width-80)의 80 × 40 mm 성능을 75 × 75 mm로 환산하지 않는다. 50 Ω 목표와 최종 케이스 성능은 실측 전이다.
- **부품과 선로** [Hirose DM3D-SF EDC3-156814 Rev.3, PDF 3쪽](../sources/connectors-2026-12-08/Hirose_DM3D-SF.pdf#page=3)의 부품면 도면에 맞춰 J9를 윗면 0°로 놓고 하단 출입 공간을 확보했다. [기존 SD 검토](C38/routing-16/README.md)와 달리 SD_SCK가 층을 전환하지 않는다. C21은 U1 옆 +3V3–GND에 둔다. [TI TPS63070 SLVSC58B §11, 32쪽](../sources/support-circuits-2026-12-06/TPS63070.pdf#page=32), [C42 보완 기록의 Würth 74438356015 Rev.003.002 1쪽 및 Telit 1VV0301705 Rev.5 25~26쪽](C42/dfm-fix/README.md)을 반영해 전원 루프와 L1 하부 제한, GNSS 입력 직선과 접지 비아를 유지했다.
- **검증 범위** [배치 검토와 좌표](raceboat/placement.md). 198개 참조, 기판 197개 풋프린트, 157개 네트다. 12장 ERC와 회로도·PCB 불일치 0건, 미배선 251건 외 DRC 위반 0건이다. 고정홀은 임시 위치다. 신규 기판의 실물 동작, RF 성능과 케이스 조립은 검증 전이고 제작은 보류한다.
- **J1 사용자 결정 및 설계 선택** [기존 2.54 mm 정비 패드](j1-service-pads.md)를 경기정에 한해 축소했다. [새 접점](../../libs/sailing_device_reference.pretty/ServicePads_2x03_P1.27mm_D0.8mm.kicad_mod)은 자체 도형으로 1.27 mm 피치, 0.80 mm 접점 6개를 택했다. 배치 여유 포함 면적은 32.66 → 10.80 mm²다. 1번은 전압 감지용이다. 정비 전 R108·109 분리 조건과 신호 순서는 [12장](raceboat/raceboat.pdf#page=12)에 유지했다. 기존 지그와 호환되지 않아 접점 접근성은 검증 전이다.
- **U12와 J5 기구 보완** [TI SN74AXC4T245 SCES877B 표 4-1, 4쪽 및 RSV0016A 4220314/C PDF 31~32쪽](../sources/raceboat/sn74axc4t245.pdf#page=31)과 [CJT A2001 Series WR-S PDF 5쪽](../sources/raceboat/A2001.pdf#page=5)을 대조했다. [U12](raceboat/raceboat.pdf#page=11)는 3번 VCCA 1.8 V, 2번 VCCB 3.3 V, GNSS TX·RX·PPS를 변환한다. 기존 랜드는 유지했다. [간이 외형 생성 원본](../../libs/3dmodels/source/build_rb01_envelopes.py)에서 U12는 1.8 × 2.6 mm, 높이 최대 0.55 mm, J5 하우징은 8 × 7.65 × 5.50 mm로 모델링했다. 핀을 포함한 J5 전체 깊이는 모델 기준 8.65 mm다. J5의 보호 팩 극성과 PHR-2 체결 적합성은 미확인이다.
- **버튼 커넥터 검토, 미적용** [JST GH 3쪽](../sources/connectors-2026-12-08/JST_GH.pdf#page=3)의 SM02B-GHS-TB 두 개를 SM04B-GHS-TB 한 개로 통합하면 몸체 폭은 5.75 × 2 → 8.25 mm, 프로젝트 풋프린트의 F.CrtYd 폭 합계는 6.96 × 2 → 9.46 mm다. 두 단자 사이 여유를 제외해도 4.46 mm 절약한다. 두 스위치의 신호와 접지선을 모두 유지할 수 있다. GHR-04V-S로 배선을 바꿔야 하므로 이번 CAD와 부품표에는 기존 J3·J4를 유지했다.

<a id="rb01-p2"></a>
## 2026-12-30 · 경기정 RB01 P2 · 전류 및 기압 측정 삭제와 번호 재부여

- **사용자 결정** 전류센서와 BMP581을 완전히 삭제한다. 버튼 단자는 4핀 한 개로 통합하고 홀은 두 곳으로 줄인다. 전 참조를 다시 매기고 선택 실장 부품을 포함한 모든 기판 자리에 실크를 넣는다. C42와 코치보트의 회로, 제조 자료와 실장 이력은 그대로 둔다. [이전·현재 번호](raceboat/references.csv)
- **전원 변경** P1 U29 INA190A2, R117 20 mΩ, R118, R83, C86, C87, TP13과 CURRENT_ADC·CURRENT_EN을 삭제했다. P2 [6장](raceboat/raceboat.pdf#page=6) U10.6이 +3V3을 직접 구동한다. U10 전원 차단과 QOD 경로, [7장](raceboat/raceboat.pdf#page=7) GPIO1 분압·충전 상태는 유지한다. P1 U30 BMP581과 전용 C88·C89 및 해당 배치 규칙을 제거했다. [8장](raceboat/raceboat.pdf#page=8)의 J6 내부 Qwiic과 U4 UI 버스는 유지한다. GPIO10과 U4 P7은 NC다. 부품 교체나 펌웨어 적용은 없었다.
- **제조사 원문과 적용** [JST GH 도면 3쪽](../sources/connectors-2026-12-08/JST_GH.pdf#page=3)과 기존 프로젝트의 GH 4핀 풋프린트를 대조했다. P1의 검토안을 채택해 [3장](raceboat/raceboat.pdf#page=3)에 SM04B-GHS-TB(LF)(SN) 한 개를 사용한다. P1 J3 1·2번은 P2 J2 1·2번, P1 J4 1·2번은 J2 3·4번으로 연결한다. 양쪽 접지를 유지한다. 새 하우징은 GHR-04V-S다. 두 배치 영역 폭 합계 13.92 mm에서 9.46 mm로 4.46 mm를 확보했다.
- **실크 기준** [한샘디지텍 작업사양 §3 Marking](https://www.hsdgt.com/order/information.html)은 높이 0.8 mm 이상, 식자 폭·간격 0.125 mm 이상, SMD 패드와 0.1 mm 이상이다. [JLCPCB의 2026-12-08 개정 사양 §1·2](https://jlcpcb.com/blog/character-design-specifications)는 일반 인쇄 높이 1.0 mm·획 0.15 mm, 고정밀 높이 0.8 mm·획 0.10 mm다. [KiCad KLC F5.1](https://klc.kicad.org/footprint/f5/f5.1/)의 일반 관행과 제조사 공정별 한계를 구분했다. C42는 높이 1.00 mm·획 0.15 mm였다. 이번 P2는 한샘디지텍 식자 기준에 맞춰 참조번호 높이 0.84 mm·획 0.13 mm, KiCad 실크 간격 설정 0.15 mm를 사용한다. JLCPCB 일반 인쇄로 옮길 때는 재검토한다. 공유 라이브러리의 기호 외곽선은 유지했다.
- **기구 판단** P1 H1과 H4를 선택해 P2 H1 (3.90, 26.00) mm, H2 (71.10, 70.60) mm로 배치했다. Ø2.9 mm 비도금 홀, Ø7 mm 체결 공간이다. J2와 H2의 배치 경계 사이 좌우 여유는 0.37 mm다. 플러그·공구 간섭과 USB·SD 쪽 지지는 외함과 검토해야 한다.
- **검사** [검증 결과](raceboat/placement-checks.json)에서 184개 자리 전부 윗면, 참조번호는 앞 140개·뒤 44개다. 실크 SVG와 마스크 개구를 제외한 Gerber 사이에 글자 7,409획의 좌표 차이가 없었다. ERC 및 회로도와 PCB 불일치 0건, 미배선 외 DRC 위반 0건이다. [두 구성의 실장표](raceboat/README.md)와 핀을 대조했다. 미배선 214건이며 실물 검증 전이다. 제작 보류.

<a id="rb01-p3"></a>
## 2026-12-30 · 경기정 RB01 P3 · 회로도 연결과 배치 검토

- **사용자 결정** 앞면에 참조번호를 표시하고 뒷면 실크를 없앤다. 같은 장에서 연결을 도선과 분기점으로 읽도록 하고 안테나, 전원 및 모듈별 배치를 다시 검토한다. 기존 75 × 75 mm, 4층, 윗면 실장, 내장 GNSS·BLE, LoRa J7/J8 한 쪽만 사용, 전류 센서와 BMP581 제외는 유지한다. R37·R38은 470 kΩ과 150 kΩ, C44는 3.9 pF다. C42 시험용 대체값과 부품 번호를 사용하지 않는다.
- **회로도와 실크** [12장 PDF](raceboat/raceboat.pdf) 중 1~8장과 10~11장에서 도선 87구간 순증. 5장의 두 입력과 Q1·충전기 분기, 6장의 SYS_RAW·3V3_AON, 10장의 U12·U11 및 바이패스·시험점 연결을 직접 그렸다. 전역 전원·접지 및 장 간 라벨은 유지하고 [장별 핀 검색표](raceboat/signals.md)를 추가했다. P2와 563개 핀의 소속 네트가 같다. H1·H2는 경기정 전용 앞면 원만 남긴 풋프린트로 분리했다. 기존 홀과 C42는 그대로다. [P2 인쇄 사양](#rb01-p2) 유지. 앞 184개, 뒤 0개. 앞면 문자 6,269획이 솔더마스크 개구를 제외한 Gerber와 일치한다. 뒷면 양각 인쇄 도형 0개.

### 안테나와 GNSS

- **원문** [Taoglas GGBLA.125.A SPE-19-8-045-N §7, 인쇄 20쪽](../sources/antenna-c16/Taoglas_GGBLA.125.A_RevN.pdf#page=21), [§7.6·7.7, 인쇄 25~26쪽](../sources/antenna-c16/Taoglas_GGBLA.125.A_RevN.pdf#page=26), [§10.1, 인쇄 30쪽](../sources/antenna-c16/Taoglas_GGBLA.125.A_RevN.pdf#page=31). 긴 변 중앙, 전층 구리 제한 15 × 9.8 mm, 기판 가장자리 최소 여유 0.1 mm, 제한 영역 둘레 GND 비아, 50 Ω 급전과 π 정합이다. 최적 성능 권장 기준 80 × 40 mm와 달리 RB01은 75 × 75 mm다. 면적만으로 동등하다고 판단하지 않는다.
- **P3 적용** [윗면 동박 비교](raceboat/gnss-l1.png). AE1 중심 X=37.5 mm. 가장자리에서부터 폭 15 mm, 깊이 10.3 mm에 전층 구리 제한을 유지했다. 윗면에는 필요한 안테나 랜드와 급전 도체가 있다. GNSS 급전 양옆 접지 폭을 확보하고 모서리로 좁아지던 부분을 정리했다. 직렬 소자 R58·R60·C44·C56 패드 틈을 파고들던 접지 영역을 막았다. FTE2·3의 분리된 조정 경로를 유지했다. C56.2 → U11.8은 3.755 mm 직선이다.
- **모듈 원문** [Telit SE868SY-D Hardware Design Guide 1VV0301705 Rev.5, 17~18쪽과 §7.2.3, 25~26쪽](https://manualzz.com/doc/77923850/telit-wireless-solutions-se868sy-d-hw-design-manual). 급전선 가까이의 양측 접지와 비아 간격 2 mm 기준을 적용했다. 왼쪽 11개와 오른쪽 12개 열의 연속 비아 최대 중심 거리는 2.00과 1.75 mm다. 같은 층에 급전 신호 비아는 없다. C51·52·53과 U11.25·27·32의 패드 중심 거리는 각각 5.59 → 3.63, 5.03 → 3.63, 6.02 → 3.85 mm다. 전원선은 0.40 mm로 직접 연결했다. 이 거리는 제조사 한계가 아닌 배치 비교값이다.
- **무선과 선행 이슈** [Johanson 2450AT18B0100001E Rev.5, 3쪽](../sources/antenna-c16/Johanson_2450AT18B0100001E_Rev5.pdf#page=3), [RAK3112 제조사 랜드](../sources/selected-parts-2026-12-06/pcb_footprint.png), [RAK 데이터시트](https://docs.rakwireless.com/product-categories/wisduo/rak3112-module/datasheet/). AE2 왼쪽 위 6.6 × 6.5 mm 제한과 R55·C46·L2·L3를 유지하고 R55 틈의 접지 돌출을 막았다. U1.15와 U1.37의 RF 배치, R54의 틈과 C42의 LoRa 급전 경로 유지. RF 13개 네트는 모두 앞면, 신호 비아 0개다. 0.30 mm 폭과 0.20 mm 접지 간격은 [기존 적층 가정](C38/routing-10/README.md) 기준이다. FTE 두 도체 폭은 0.40 mm. 완성 케이스에서 정합과 감도, LoRa 송신·수신을 따로 검증한다.

### 전원과 모듈

- **전원 변환** [TPS63070 SLVSC58B §11, 32쪽](../sources/support-circuits-2026-12-06/TPS63070.pdf#page=32)과 [C42 검토](C42/dfm-fix/README.md). U8 입력·출력 커패시터, 짧은 전력 루프와 R37·R38 피드백 배치를 보존했다. U8.5와 R37.2의 중심 거리 2.66 mm. L1 본체 4.30 mm 사각 안에 비아를 두지 않았다. 완성 후에는 전력·제어 귀환 전류와 발열, 유효 용량을 검토한다.
- **전원 스위치** [TPS22918 §11, 21쪽](https://www.ti.com/lit/ds/symlink/tps22918.pdf#page=21), [TPL5010, 18쪽](https://www.ti.com/lit/ds/symlink/tpl5010.pdf#page=18). U10 입력 앞 3V3_AON의 가는 구간을 0.8 mm로 넓히고 C33·C37, U9의 C35와 DELAY 저항 근접 배치를 유지했다. R46은 DONE을 검증할 때까지 개방한다. 션트는 없고 U10.6과 +3V3이 직결된다.
- **충전 및 ADC** [UMW TP4054 2025년 5월판 3·10~12쪽](https://www.umw-ic.com/static/pdf/eb3610588054f57e6e6a0d4a4c0d470b.pdf#page=3). U6 VCC와 BAT에 C21·C22를 연결했다. PROG 쪽으로 R31 방향을 바꾸고 U6 GND 구리를 보강했다. R31 2.7 kΩ, 명목 약 370 mA. 전원·충전 중 발열과 충전 종료, CHRG 펄스, 전압 입력 역급전은 실물 검증 전이다. GPIO1 필터 C38을 U1.26으로 옮겨 패드 중심 거리 14.93 → 2.525 mm. R48의 VBAT 분기는 미배선이다.
- **1.8 V** [TPS7A20 SBVS338H §7.4, 31쪽](../sources/TI_TPS7A20.pdf#page=31), [SN74AXC4T245 SCES877B §8.4, 23쪽](../sources/raceboat/sn74axc4t245.pdf#page=23). U12의 C48·49는 전원 핀과 각각 1.76 mm 거리다. U12 접지 구리 보강, U13.3·2 쪽의 C57·58은 각각 1.61·1.59 mm. 1.8 V와 3.3 V 전원은 분리한다.
- **자세와 I/O** [CEVA BNO08X 1000-3927 v1.17, 11쪽 그림 1-7](../sources/selected-parts-2026-12-06/BNO08X-v1.17.pdf#page=11)과 [54쪽 그림 7-2](../sources/selected-parts-2026-12-06/BNO08X-v1.17.pdf#page=54), [TCA9534 SCPS197D §11, 29쪽](../sources/raceboat/tca9534.pdf#page=29). U2와 Y1 위치 유지. C7·C9와 전원, C12·C13의 접지를 연결했다. U2 아래 L2 GND 유지. U4 주소 000과 C16 전원·접지 연결. 장착 금속·충전 전류·부저 영향은 실측 대상이다.
- **보호·오디오·SD** [ST USBLC6-2 DS4260 Rev.7 §2.3, 6쪽](../sources/support-circuits-2026-12-06/USBLC6-2.pdf#page=6), [GCT USB4105 B4 1쪽](../sources/usb-bias-sense-c22/usb4105.pdf#page=1), [Hirose DM3D-SF Rev.3, 3쪽](../sources/connectors-2026-12-08/Hirose_DM3D-SF.pdf#page=3), [Diodes PAM8904E DS41667 Rev.4-2 5~6쪽](../sources/antenna-c16/Diodes_PAM8904E_DS41667_Rev4-2.pdf#page=5). U7 회전과 C24 배치 조정 후 J3의 두 방향 D±, CC와 보호 전원, 접지 경로를 연결했다. USB 신호는 J3~U7에서 앞면으로 이어진다. 주 차동선 0.30/0.21 mm 목표와 커넥터 탈출 구간의 별도 허용치 유지. U7 이후는 미배선이다. J1 카드 출입 공간과 앞면 SCK 63.75 mm 유지. U5 EP와 5번은 GND, 피에조는 차동 구동한다.

### 검증 및 보류

P3 당시 검사 · ERC 0건, 회로도와 PCB 불일치 0건, 미배선 외 DRC 위반 0건이다. **미배선 92건으로 제작 보류.** [전원·RF 위치 고정 비교](raceboat/placement-options.md)는 별도 사본에서 검사했으며 P3에 적용하지 않았다.

<a id="rb01-p4"></a>
## 2026-12-30 · 경기정 RB01 P4 · 모듈 간 배선과 RF 기생 성분

- **사용자 결정** 전원과 RF의 위치를 유지하고 모듈 안의 부품은 모아서 배치한다. 모듈 사이에 선로가 지나갈 여유를 둔다. 저속선의 교차는 자유롭게 하고 주기적으로 전환하는 신호와 RF의 간섭을 우선 확인한다. 0603에 문제가 있으면 제조사 권장품으로 검토한다.
- **근거와 적용** [TI SCAA082A §1.4, 8쪽](https://www.ti.com/lit/an/scaa082a/scaa082a.pdf#page=8)의 평행 배선 결합 및 [Espressif ESP32-S3 PCB Layout Design, RF·USB 절, 웹판](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/pcb-layout-design.html#usb)의 길이 일치, 비아 최소화, 연속 기준면, 90 Ω ±10% 지침을 참고했다. [P4 실제 경로와 RAK3112 회전 대안](raceboat/placement.md). USB의 U1~U7 구간은 양면 전환 없이 각 42.30 mm다. SD는 SPI를 사용한다. 충전 감지선이 SD·USB를 가로지르는 12곳은 서로 다른 층이다. 직교를 전 저속선에 강제하지 않는다. 실제 임피던스, 외층 GND 보강, 기준면 전환과 실기 시험이 남았다.
- **안테나 평가판** [Taoglas SPE-19-8-045-N §7.2, 인쇄 22쪽](../sources/antenna-c16/Taoglas_GGBLA.125.A_RevN.pdf#page=23)과 [Johanson 36S0021A Rev 5.0, 3쪽](../sources/antenna-c16/Johanson_2450AT18B0100001E_Rev5.pdf#page=3)의 0402 적용 사례를 대조했다. [분기 길이, 계산법과 제조사 대체 품번](raceboat/rf-review.md). J8 직납 사용 시 J7에 남는 1.45 mm 갈래와 C45·C54·C55 미실장 분기가 우선 검토 대상이다. C42·C43은 본선 패드다. 개방 분기 계산은 패드와 단자 부하를 제외했다.
- **부품 근거** [Murata GRM·GQM V79, S2P 직렬 25 °C·0 V](https://www.murata.com/tool/data/sparameterdata/sparameter-mlcc), [Coilcraft 1605-1, 1쪽](https://www.coilcraft.com/getmedia/f3d98f97-cbe2-41fa-b3a9-518f674e881e/0603dc.pdf), [Coilcraft 158, 1~2쪽](https://www.coilcraft.com/getmedia/9c0c540c-1001-4706-a81a-e45fbfd579ca/spice_0603dc.pdf). L1에서 C44의 리액턴스가 Taoglas 예시와 약 0.009 Ω 차이다. C56은 L1에서 유도성이며 단품 직렬 삽입손실은 0.033 dB로 계산했다. L2와 L3의 전형 자기공진은 11.4 GHz와 9.3 GHz다. 이 수치는 제조사 소자 모델과 사양에 따른다. 0 Ω의 개별 RF 모델 및 조립 상태의 성능은 미확정이다.
- **설계 판단** U1 방향과 RF 구성, 0603 및 실장 선택 유지. 0402 일괄 변경 근거가 충분하지 않다. 조립품 평가 전이다. [검사](raceboat/placement-checks.json)에서 P3 회로 연결 유지, 앞면 참조 184개·뒷면 인쇄 0개, ERC·회로도 불일치 및 미배선 외 DRC 위반 0건. **미배선은 92 → 78건이며 제작 보류.**


<a id="rb01-p5"></a>
## 2026-12-30 · 경기정 RB01 P5 · 뒷면 부저와 윗면 배선

- **사용자 결정** 경기정의 BZ1은 뒷면에 끼워 마지막에 손납땜한다. 뒷면에 두는 유일한 부품이다. 부저 바로 아래는 배선에 사용한다. U11을 위로, U2를 아래로 옮겨 우측 상단에 로고와 글씨를 넣는다. C42는 유지한다.
- **제조사 근거** [Mallory PT-2040PQ Rev F 1쪽](../sources/selected-parts-2026-12-06/PT-2040PQ-revF.pdf#page=1)의 지름 22 ±0.5 mm, 몸체 7 ±0.5 mm, 받침 1.5 ±0.3 mm, 핀 간격 10 ±0.5 mm, 리드 Ø0.8 mm, 손납땜 350 ±20 °C에서 5초 이내를 확인했다. [PAM8904E DS41667 Rev.4-2 1쪽 및 5~6쪽](../sources/antenna-c16/Diodes_PAM8904E_DS41667_Rev4-2.pdf#page=1)과 회로도 4장의 VO1·VO2를 대조했다. 두 핀 모두 구동 출력이다.
- **설계 적용** BZ1 전용 풋프린트로 뒤 실크를 없애고 자동 실장 좌표에서 제외했다. 두 핀 위치와 Ø1.2 mm 드릴, 2.2 mm 패드는 이전과 같다. 회로도와 두 실장표에는 유지했다. BZ1.1과 C18 배치 경계 사이 1.50 mm, 부저와 우측 기판 끝 사이 공칭 1.10 mm다. 최대 치수 합 9.3 mm에 조립 여유와 음향 공간이 추가로 필요하다. 케이스와 배터리 간섭 및 리드 공차는 기구 검토와 실물 확인 전이다.
- **배선과 배치** U5는 (51.45, 51.75)다. U5의 국부 배선과 BZ1 두 출력을 연결했다. U1.23의 구동 신호는 미배선이다. USB 옆 D7과 R27·R29의 배치 경계 간 X 방향 여유는 2.17 → 5.62 mm다. U4와 J6 사이 UI 버스는 앞면에서 부저 핀 사이를 지난다. UI와 부저 패드 사이 최소 1.55 mm다. [배선 그림](raceboat/routes-p5.png)
- **안테나와 센서** [Telit SE868SY-D 1VV0301705 Rev.5, 17~18쪽과 §7.2.3, 25~26쪽](https://manualzz.com/doc/77923850/telit-wireless-solutions-se868sy-d-hw-design-manual)의 급전부 양측 비아 간격과 [CEVA BNO08X 1000-3927 v1.17, 11쪽 그림 1-7](../sources/selected-parts-2026-12-06/BNO08X-v1.17.pdf#page=11)의 주변 부품 배치를 기준으로 P3의 검토를 이어갔다. U11과 주변 회로를 1.5 mm 위로 옮겨 R58~R60 급전과 1.8 V 영역을 조정했다. C56.2~U11.8 직선 3.755 mm와 양쪽 비아 최대 피치 2.00·1.75 mm를 유지했다. U2와 주변 18개를 5.5 mm 아래로 옮기고 C42의 10 mm 정사각 FETM 로고를 앞면에 복사했다. RF 성능과 장착 상태의 자기 간섭은 실측 전이다.
- **검증** [P5 검사](raceboat/placement-checks.json). 좌표 변경 48개와 BZ1 면 변경 1개. 회로도 핀 563개 연결 변화 0건. 윗면 실크 참조 184개, 뒷면 실크와 페이스트 출력 0개. ERC·회로도 불일치·미배선 이외 DRC 위반 0건. **미배선 78 → 51건으로 제작 보류.**


<a id="rb01-p6"></a>
## 2026-12-31 · RB01 W70 소형 배치와 P6

- **사용자 결정** 폭 70 mm 검토에 고정홀을 제외하고 U1과 부저는 왼쪽으로, GNSS는 가로 중앙에 둔다. BLE·LoRa 회로를 모으고 J9 확대, R1 이동, LED와 저항 평행 배치, U5 주위 밀집 배치와 수동소자 중심 정렬을 반영한다. 전원 및 RF는 전기적 요구를 우선한다. 뒷면은 BZ1만 허용한다.
- **근거** [P5 회로·기구 원문 근거](#rb01-p5)와 [RF 검토](raceboat/rf-review.md)를 유지한다. [Diodes PAM8904E DS41667 Rev.4-2 1쪽 및 5~6쪽](../sources/antenna-c16/Diodes_PAM8904E_DS41667_Rev4-2.pdf#page=1) 및 경기정 회로 4장에 따라 펌프 두 쌍, VOUT, 전원 입력과 출력 두 개를 구분했다. 손납땜 부저는 [Mallory PT-2040PQ Rev F 1쪽](../sources/selected-parts-2026-12-06/PT-2040PQ-revF.pdf#page=1) 기준. U13은 동일한 RSV0016A 랜드, J9는 기존 프로젝트의 ServicePads_2x03_P2.54mm_D1.5mm를 사용한다.
- **설계 판단** 0603 단축 1.65 mm와 장축 3.20 mm, 0805 단축 2.10 mm는 이번 배치에서 선택한 중심 간격이다. RF 소자와 전원 루프, 크리스털, USB 직렬 저항은 그 간격을 강제하지 않는다. W70의 R1은 MCU_RESET_N 풀업으로 U13 위에 두고 C4는 U1.17 인근에 유지했다. R1과 U13은 전기적으로 연결되지 않는다. U13과 U1의 배치 경계 여유는 0.10 → 0.45 mm다. 정비 패드 6번으로 가는 리셋과 U13의 신호 일부는 미배선이다.
- **적용 비교** W70 정렬 전후 U5 및 C17~C20·R26~R30의 배치 경계 외접 직사각형은 14.61 × 10.23 → 9.21 × 10.23 mm, 네 펌프 배선 합은 23.284 → 21.843 mm다. CP1·CP2는 길어지고 CN1·CN2는 짧아졌다. 루프 면적이나 방사량의 측정치는 없다. L3의 VEXT_CHG 두 구간은 총 8.047 mm이고 L2의 접지는 유지했다. J7과 J8은 동시에 안테나를 연결하지 않는다.
- **검증** [W70 검사](../../raceboat-w70/checks.json)와 [P6 검사](raceboat/placement-checks.json). 전기 핀 561개의 네트 차이 0, 두 안 모두 ERC·회로도 대조·미배선 외 DRC 위반 0. W70 윗면 참조 182개, 뒷면 실크·페이스트 0. P6는 P5의 외곽·홀·회로를 보존하고 44개 배치를 변경했다. 두 판본 모두 부분 배선이며 실제 제작·검증 전이다.

<a id="c42-920-dipole-ufl"></a>
## 2026-12-31 · C42 J10에 직접 체결하는 920 MHz 내장 다이폴 후보

- **기존 보드와 적용 사례** C42 PCB 9457184d, [패드](C42/pin-review/pads.csv), [경기정 실장표](C42/main-Race_I2C.csv), [코치 실장표](C42/main-Coach_I2C.csv)에서 RAK3112 U1.37 → R69 0 Ω → J10 U.FL-R-SMT-1(80)과 J16 공통 신호를 확인했다. J10 사용 시 J16 선은 제거한다. C57·C58은 기본 개방이다. [RAK3112 제조사 RF 항목](https://docs.rakwireless.com/product-categories/wisduo/rak3112-module/datasheet/)은 50 Ω 선로를 요구한다. RB01과 별도 검토다.
- **제조사 원문** [Molex PS-2067640100 Rev B 2·4·5·7쪽](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/productspecificationpdf/206/206764/2067640100-PS.pdf) 206764-0100은 902~928 MHz 포함, 87.4 × 12.4 mm, 100 mm 케이블, U.FL 호환 평형 다이폴이다. 제조사 2 mm PC/ABS 시험편의 최대 이득은 1.2 dBi다. [Ezurio FlexDIPOLE 2024년 8월판 1쪽](https://connectivity-staging.s3.us-east-2.amazonaws.com/2024-08/EZ-ANT-DS-FlexDIPOLE%200824.pdf#page=1)의 EFH8631A3S-10MHF1은 75.8 × 13.75 mm, MHF1(U.FL) 100 mm, 902~928 MHz 최대 2.4 dBi다. 제조사가 급전부 DC 단락이라고 명시한다. C42의 외부 직렬 R69는 DC를 차단하지 않는다. RAK 내부 DC 차단 여부는 미확인이다.
- **설계 판단** [동축선과 평형 급전 설명, 웹판 그림 1](https://www.antenna-theory.com/definitions/balun.php)에서 일반 동축선은 실드 외면의 공통모드 전류를 자동 차단하지 않는다. 동축 급전용 완제품에 별도 보드 발룬을 기본 추가하지 않는다. 두 제품에 발룬이 내장됐다고 단정하지 않는다. 우선 시험 후보는 Molex다. 플라스틱 케이스를 닫고 배터리·기판·동축 위치에 따른 정합과 실제 수신율을 확인한다. Ezurio는 DC 단락 허용 여부부터 확인한다.
- **사용자 요청 및 상태** 직결 후보와 동축선의 역할을 조사했다. 제품 선정·구매·보드 변경·실물 시험은 미확정이다.


<a id="c42-dipole-application"></a>
## 2026-12-31 · C42 J10과 900 MHz 다이폴 사용 사례 및 측벽 배치 근거 보완

- **제조사 자료** [RAK3112/3312 설명서 15쪽](https://device.report/m/7832e2194e96a0b3e6a0b868cd5fa565f1db6b1e8e5d99d0e9677572118056fb_optim.pdf#page=15) 및 [FCC ID 2AF6B-3112 목록](https://fccid.io/2AF6B-3112)에서 LoRa용 50 Ω 다이폴 81800V294·81800V296, 최대 2.37 dBi와 915 MHz 다이폴 자료를 확인했다. C42 NI형 호스트 PCB와 특정 안테나 조합의 실측 근거는 아니다.
- **직결과 배치** [Molex AS-2067640100 Rev B, 2019-10-23, 2·13~20쪽](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/applicationspecificationspdf/206/206764/2067640100-AS.pdf?inline=#page=13)은 동축을 포함한 완제품을 호스트 PCB에 직접 연결하도록 설명한다. 206764-0100의 100 mm 케이블 기준 920 MHz 효율 예시는 72.35%다. 플라스틱 벽에 접착하고 케이블은 안테나 패턴에서 5 mm 이상 분리한다. 90 × 90 mm 접지면과의 평행·수직 시험에서 권장한 최소 간격은 20 mm다. 내장 발룬 명시나 별도 외부 발룬 요구는 확인되지 않았다. 50 Ω 정합과 실드 외면 전류 억제는 별개다.
- **적용 사례** [Cysca WS4LVL, Nemko 454338-3TRFWL 9쪽](https://fcc.report/FCC-ID/2A2IF-WS4LVL/7346829.pdf#page=9)은 902~928 MHz 2-GFSK 센서에 Molex 206764-0100을 명시한다. [LoRa MER 4주차, Shore base 및 DIY Dipole Antenna](https://community.element14.com/products/arduino/arduino-projects/b/blog/posts/lora-mer-week-4-boat-afloat-and-new-antenna)는 보트와 통신하는 육상 기지국에 915 MHz U.FL 동축 급전 다이폴을 장착했다. [SparkFun LoRaSerial 915 MHz 제품 구성](https://www.sparkfun.com/sparkfun-loraserial-kit-915mhz-enclosed.html)은 외장 반파장 2 dBi 다이폴이다.
- **설계 판단** [한국정보기술학회지 20권 2호, 2022, 105~116쪽, 그림 2·10·16·32](https://ki-it.com/_PR/view/?aidx=32247&bidx=2859)에서 PCB 옆 인쇄 슬리브 다이폴의 915 MHz 수평 이득은 보정 전 −2.14~+3.85 dBi다. CST 시뮬레이션으로, 앞서 확인 중에 실측이라고 소개한 표현을 정정한다. C42는 측벽 세로 부착을 시험 후보로 두고 밀폐 상태의 방향별 수신율로 판단한다.
- **사용자 요청과 상태** 비슷한 사용 사례 조사다. 안테나 확정, 회로·실장·펌웨어 변경, 해상 시험은 하지 않았다.

<a id="c42-monopole-feed"></a>
## 2026-12-31 · C42 싱글엔디드 급전 근거와 내장 모노폴 비교

- **제조사 원문** [Molex AS-2067640100 Rev B 2~8·14쪽](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/applicationspecificationspdf/206/206764/2067640100-AS.pdf?inline=#page=2)과 [2067640100 도면 A1 1쪽](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/206/206764/2067640100_sd.pdf?inline=)은 호스트 PCB 직결용 U.FL 동축 하나와 100 mm 케이블, 2 mm PC/ABS 시험편, E5071C의 50 Ω 임피던스 측정 및 별도 OTA 시험을 명시한다. [J10 규격](https://www.hirose.com/product/p/CL0331-0472-2-80) 및 [C42 패드](C42/pin-review/pads.csv) 기준 1번 RF와 2번 GND로 연결하는 싱글엔디드 포트에 맞는 인터페이스다. Molex가 C42나 RAK3112를 사용했다거나 발룬 내장 여부, 시험 지그의 부가 회로 유무를 명시한 근거는 없다.
- **비교** [Molex AS-2111400100 Rev A 2·6·14~19쪽](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/applicationspecificationspdf/211/211140/2111400100-000.pdf#page=6)과 [PS-2111400100 Rev A 2·4~5쪽](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/productspecificationpdf/211/211140/2111400100-001.pdf#page=2)에서 2111400100은 38 × 10 mm 모노폴, U.FL 호환 100 mm, 902~928 MHz 대역 평균 총효율 60% 초과, 최대 1 dBi, 접지면 최소 권장 간격 5 mm다. 922.55 MHz 단일 주파수 값은 아니다. [Taoglas HA.31.A SPE-16-8-017-E 1~4·18·23쪽](https://www.taoglas.com/datasheets/HA.31.A.pdf#page=4)은 PCB 실장형이며 제조사 정합 보드에서 915 MHz 직각 장착 시 2.09 dBi·68.94%, 평행 장착 시 0.05 dBi·46.73%다. C42에 그대로 적용할 수치가 아니다.
- **설계 판단과 사용자 요청** 현재 C42 측벽 접착형은 J10에 2111400100을 시험 후보로 둔다. J16 선은 제거한다. [기존 J16 비교 방법](C38/rf-review-e916421/README.md)에 따라 동일 조건에서 개별 안테나를 비교한다. 이번 요청은 연결 근거와 후보 조사이며 선정·회로 변경·실측은 하지 않았다.

<a id="c42-rak3112-37-dc"></a>
## 2026-12-31 · C42 U1.37 RF_LoRa와 Ezurio EFH8631A3S-10MHF1의 DC 조건

- **제조사 자료** [RAK3112 데이터시트 웹판 Figure 1, Pin Definition 36~38 및 표 아래 경고](https://docs.rakwireless.com/product-categories/wisduo/rak3112-module/datasheet/)에서 NO-IPEX형은 단일 37번 신호와 GND 귀환, 50 Ω RF 배선을 사용한다. [제조사 최소 회로도](../sources/support-circuits-2026-12-06/RAK3112-minimal-schematic.png)는 모듈 외부 연결도다. 37번 내부 직렬 커패시터 유무나 DC 접지 안테나 허용 여부는 확인되지 않았다. [FCC 2AF6B-3112 제출물, 2026-03-09](https://fccid.io/2AF6B-3112)는 회로도 메타데이터만 공개한다. 미확인을 DC 차단 부품이 없다는 증거로 쓰지 않는다.
- **적용 사례** [Ezurio FlexDIPOLE 2024-08판 1쪽 각주](https://connectivity-staging.s3.us-east-2.amazonaws.com/2024-08/EZ-ANT-DS-FlexDIPOLE%200824.pdf#page=1) 및 [제품표](https://www.ezurio.com/product/868-915-mhz-flexdipole)에서 EFH8631A3S-10MHF1은 50 Ω MHF1(U.FL) 100 mm이고 급전점은 DC 단락이다. 무선기에서 요구할 때 AC 결합 또는 DC 차단을 확보한다. 50 Ω 싱글엔디드 RF 인터페이스 호환과 DC 단락 허용은 별개다.
- **C42 설계 판단** [패드](C42/pin-review/pads.csv), [경기정](C42/main-Race_I2C.csv) 및 [코치](C42/main-Coach_I2C.csv) 기본 실장 기준 U1.37 → R69 0 Ω → J10.1, J10.2는 GND다. C57·C58은 병렬 미실장 자리다. C42 외부에 직렬 DC 차단은 없다. RAK의 37번 송수신 DC 단락 허용 답변 전에는 Ezurio 직결 송신을 확정하지 않는다. 차단이 필요하면 [직렬 차단 원리, Mini-Circuits 그림 2](https://blog.minicircuits.com/rf-microwave-bias-tee-basics/)에 따라 R69 자리에 922.55 MHz용 RF 커패시터를 검토하고 정합 및 손실을 확인한다. 발룬은 별개 기능이다.
- **사용자 요청과 상태** 내부 DC 차단 및 싱글엔디드 연결 여부 확인 요청. 부품값과 보드 변경 결정 없음. 실물 측정과 제조사 직접 회신은 없다.

<a id="rb01-w70-r1"></a>
## 2026-12-31 · 경기정 RB01 W70 R1의 4층 배선과 전원면 검토

- **사용자 요청** 70 × 75 mm에서 나머지 38건 연결 및 네 층 확인. L3 우측의 얇은 동박, 중앙을 둘러싼 전원면과 RF 방사 가능성을 검토했다. [PCB](../../raceboat-w70/raceboat.kicad_pcb) · [L3 구분도](../../raceboat-w70/power.png) · [배선 결과](../../raceboat-w70/checks.json)
- **제조사 지침** [TI SWRA367A §3.3~3.5, 4~5쪽](https://www.ti.com/lit/an/swra367a/swra367a.pdf#page=4)의 L1 RF·L2 접지·L3 전원·L4 접지와 신호 구성, [SBAA405B 25쪽 그림 10-5](https://www.ti.com/lit/an/sbaa405b/sbaa405b.pdf#page=25)의 기준면 분할, [ADI AN-0971 그림 2·3](https://www.analog.com/en/resources/app-notes/an-0971.html)의 전원면 가장자리 방사를 대조했다. 이 자료들에서 중앙 전원 영역을 둘러싼 도형 자체를 금지하는 규칙은 확인하지 못했다.
- **설계 판단** L3 외곽 접지 우측의 직선부를 약 0.5에서 2.3~4.3 mm로 넓혀 기존 상태등 GND 비아 4개와 연결했다. U12가 공급하는 1.8 V 면과 U10의 3.3 V 면 경계를 조정했다. L4의 GNSS·정비 UART는 경계 통과를 피했고 부저 PWM도 LoRa 급전선 아래를 피했다. L4의 별도 접지 채움은 검토 대상으로 남겼다.
- **계산과 적용 사례** [RF 검토의 문헌과 조건](../../raceboat-w70/rf-review.md)을 참조한다. 3.3 V 동박의 2차원 무부하 근사로 두 번째 모드가 약 934 MHz였다. 상단 1 mm 절개 가상안에서도 약 936 MHz여서 절개를 적용하지 않았다. 실제 부품·다른 층과의 결합·잡음원 영향이 포함되지 않는다. C42 통신 불량 원인이나 W70 실측 결과로 해석하지 않는다.
- **검사** W70 R1의 KiCad 10.0.8 ERC·미배선·회로도 대조·DRC 위반 각각 0건. 배치 중심과 실장면 유지, R67·R72만 180° 회전. 실장·전원·방사·기구는 검증 전이다. 75 mm P6와 기존 C42 CAD는 수정하지 않았다.

### C42 J10 무전원 저항 측정의 범위

- **측정 근거** [Fluke 233 사용자 설명서 PDF 27쪽](https://media.fluke.com/c967a2c9-42e3-43de-a945-b10800c16718_original%20file.pdf#page=27)은 전원을 분리하고 저항을 재며, 프로브 사이의 모든 경로가 반영된다고 설명한다. [TI SWRA726, 2022-03, 13쪽 그림 4-4](https://www.ti.com/lit/an/swra726/swra726.pdf#page=13)는 직렬 커패시터와 접지 방향 인덕터가 공존하는 정합망의 예다. RAK3112의 내부 회로라고 해석하지 않는다.
- **적용과 판단** [C42 패드](C42/pin-review/pads.csv)에서 빈 J16 신호 패드와 J10 바깥쪽 GND 납땜부는 J10의 중심 신호와 접지를 대신해 측정할 수 있다. 무전원·외부 안테나 분리 상태의 낮은 저항은 DC 경로 존재만, OL은 해당 범위에서 도통 미검출만 뜻한다. [RAK3112 데이터시트 Internal Connections](https://docs.rakwireless.com/product-categories/wisduo/rak3112-module/datasheet/)의 ANT_SW 전원 상태도 송수신 때와 다르므로 이 측정으로 직렬 차단 유무나 DC 단락 안테나 사용 가능 여부를 확정하지 않는다.
- **사용자 요청** 멀티미터 판별 가능성 검토다. 실측 및 변경 없음.

### C42 송신 중 안테나 포트의 DC 전압을 확인하는 방법

- **원문과 적용** [Keithley Low Level Measurements Handbook 웹판 §3.2.5](https://www.tek.com/en/documents/product-article/keithley-low-level-measurements-handbook---eighth-edition)는 RF 유입 및 입력 정류에 따른 DC 오차를 설명한다. [Fluke 87V MAX 설명서 PDF 35쪽](https://media.fluke.com/d6882a66-83b2-4309-9ea7-b10800c2b791_original%20file.pdf#page=35)은 짧은 변화의 검출이 계기 응답 시간에 의존하는 예다. 사용 계기가 해당 기종이라는 의미는 없다.
- **검토 결론** [C42 패드](C42/pin-review/pads.csv)에서 J16은 별도 DC 측정점이 아니라 J10.1과 같은 RF 노드다. 송신 중 프로브 직결은 정합 변화와 DC 오차 우려가 있다. [Mini-Circuits 그림 2 웹판](https://blog.minicircuits.com/rf-microwave-bias-tee-basics/)을 응용하면 922.55 MHz 및 실제 송신 전력을 지원하는 50 Ω 수동 바이어스 티의 RF+DC에 J10을 연결하고 RF에는 정격 50 Ω 더미로드를 단다. J16 선을 제거하고 외부 DC 주입 없이 DC 포트와 GND 사이를 확인한다. 짧은 송신은 시간 분해능이 충분한 계기로 확인한다. 0 V 관측만으로 모듈 내부 차단 소자나 DC 단락 허용 여부를 확정할 수 없다.
- **사용자 제안** 전원 인가 후 송신 중 DC 전압 측정 가능성을 검토했다. 실제 측정 또는 회로 변경 없음.

### RB01 W70 R1 · 4층 RF 예제와 L4 접지 시험

- **사용자 요청** 도넛 모양의 3.3 V 면과 실제 제조사 레이아웃 비교. W70 원본과 C42 설계 변경 없음.
- **원문·적용 사례** [Semtech AN1200.40 Rev 1.1, 10~12쪽](https://cdn-reichelt.de/documents/datenblatt/A200/SX1262REFERENCE.pdf#page=10)의 SX1262 E428V03A는 L3 제어 배선, L4 접지다. [TI SWRA629A Rev A, 11~13쪽](https://www.ti.com/lit/an/swra629a/swra629a.pdf#page=12)는 L3 전원과 L4 신호를 배선한 뒤 빈 곳에 접지를 넣는다. [ST AN5407 Rev 4, 25~28쪽](https://www.st.com/resource/en/application_note/an5407-optimized-rf-board-layout-for-stm32wl-series-stmicroelectronics.pdf#page=27)은 전원면 외곽에 접지를 두고 층간 접지 비아를 분산한다.
- **설계 판단** [비교와 검토 그림](../../raceboat-w70/layout-guides.md) 참조. 1.8 V 영역 위 L4 신호 다섯 개를 고려해 일괄 축소나 3.3 V 절개는 보류한다. 기존 배선에 L4 접지만 채운 사본에서 채움 다각형 면적 약 74.6%, 15구역 중 5곳은 접지 비아 1개다. KiCad 10.0.8 사본 DRC·미연결·회로도 불일치 각 0건. 추가 비아·배선 변경·RF 실측은 하지 않았다.

<a id="fit07-dipole-jig"></a>
## 2026-12-31 · C42 Fit 07 경기정 다이폴 측면 부착 시험안

- **사용자 요청** Molex와 Ezurio의 동축 배선 및 측면 부착 방법이다. [실제 크기 도면](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/race-enclosure/C42-Fit-07-Dipole/C42-Fit07-Guide.pdf)과 [별도 지그 및 조립도](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/race-enclosure/C42-Fit-07-Dipole/C42-Fit07-Dipole.zip)는 검토안이다. C42와 Fit 07 원본 및 실장표의 변경은 없다.
- **제조사 원문** [Molex 2067640100 도면 A1 1쪽](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/206/206764/2067640100_sd.pdf?inline=)은 L1 93.3, L2 100 mm다. [AS-2067640100 Rev B 13·15~20쪽](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/applicationspecificationspdf/206/206764/2067640100-AS.pdf?inline=#page=13)에서 케이블과 패턴은 5 mm 이상, 평가 접지면에서 20 mm 이상 권장이다. [Ezurio 2024-08 1~2쪽](https://connectivity-staging.s3.us-east-2.amazonaws.com/2024-08/EZ-ANT-DS-FlexDIPOLE%200824.pdf#page=2)에서 중앙 출선과 직류 단락을 확인했다. [Hirose U.FL 2025-08 취급 주의 1](../sources/expansion-selection-20261208/hirose-ufl.pdf) 기준 축 방향으로 체결한다.
- **적용 판단** C42 PCB 9457184d와 Fit 07 CAD를 대조했다. J10 중심은 기판 좌상단에서 (4.70,39.575), 케이스에서 (14.70,44.575) mm다. J16은 같은 신호이므로 선을 제거한다. 내벽과 기판 거리는 10−2.4=7.6 mm이며 나사 기둥이 필름과 간섭한다. 세워 쓰는 실내 테스트에는 왼쪽 외면에 비금속 100 × 21 × 14 mm 받침 양끝을 접착하고 90 mm 평면에 필름 하나를 부착한다. 필름에서 기판까지 약 22 mm다. 중앙 선은 열린 앞면으로 나오며 임시 지지 후 U자로 되돌린다. 실제 방수 덮개의 패킹을 넘겨 배선하지 않는다.
- **검증 범위** 받침 STL 단일 폐곡면 및 STEP 유효 솔리드를 확인했다. Fit 07 본체와 받침, 두 후보의 개별 필름 외곽에 공칭 간섭 없음. 급전점 이외의 선을 지름 1.3 mm로 가정한 배선 예시에서 CAD 부품과의 여유를 점검했다. 케이블 허용 굽힘과 플러그 공차·접착·실물 장착·수밀·고주파 성능은 미검증이다. Ezurio는 직류 조건을 확인한 후 송신한다.

<a id="w70-r1-fpc-concept"></a>
## 2026-12-31 · RB01 W70 R1 소형 내장 안테나 검토

- **사용자 정정** 현재 검토 대상은 70 × 75 mm 경기정 기판이다. C42 100 × 78 mm와 Fit 07 케이스용 외부 받침 및 J10·J16 표기를 W70에 사용하지 않는다. 사용자가 확정한 것은 기판 크기이며 안테나·케이스 선택은 미확정이다.
- **실제 회로** [W70 R1](../../raceboat-w70/README.md) PCB 4c893a84, [좌표표](../../raceboat-w70/placement.csv) 및 [경기정 I²C 표](../../raceboat-w70/Race_I2C.csv)를 확인했다. U1.37 → R54 0 Ω → J7 U.FL 중심 (3.65,39.545) 또는 J8 직납 패드 (1.5,36.6) 택일이다. J7 플러그를 쓰면 같은 신호인 J8 전선은 비운다. C42·C43은 정합 전이라 미실장한다.
- **근거와 제안** [Molex PS-2111400100 Rev A 2·4~5쪽](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/productspecificationpdf/211/211140/2111400100-001.pdf#page=2), [AS-2111400100 Rev A 14~18쪽](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/applicationspecificationspdf/211/211140/2111400100-000.pdf#page=17)에서 38 × 10 mm 모노폴, 케이블 100 mm, 접지면 권장 이격 5 mm, 케이블은 필름 모서리로부터 5 mm 이상 띄운다. [배치 그림](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/race-enclosure/RB01-W70-antenna/W70-compact.png)은 기판 상단을 Y=0으로 좌측 내벽 Y=12~50에 부착한다. 기판 70, 왼쪽 6, 오른쪽 1, 양쪽 벽 각 1.5로 시험 단면의 외폭 80 mm를 가정했다. 윗면 쪽에 두고 선을 아래로 뺀다. 이 간격은 206764 다이폴의 권장값과 다르다.
- **검토 한계** I²C 실장 STEP으로 동축선 Ø1.13 mm의 예시 경로를 확인했다. 플러그 체결부 반경 4.2 mm를 제외한 선 중심 표본에서 보드 표면과의 외피 간격은 약 1.3 mm 이상이다. 틀과 선은 배치 예시다. 실제 플러그·배터리·하네스·고정부 및 방수·RF 성능은 검증 전이다. 보드·실장표 변경 없음.

### W70 소형 모노폴의 부착 조건과 구매 기록

- **적용 근거** [2026-12-17 구매표 5번](/Users/hojunsong/Downloads/2026-12-17T065351.csv)의 WM25681-ND 2개는 Molex 2111400100이다. [보관 사양서 PS-2111400100 2쪽](/Users/hojunsong/Downloads/2111400100-001.pdf#page=2)에서 모노폴 38 × 10 × 0.1 mm, 동축 100 mm를 대조했다. 개별 시험기의 장착 사진으로 확인한 품번은 아니다.
- **제조사 지침과 설계 판단** [AS-2111400100 Rev A 13~19쪽](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/applicationspecificationspdf/211/211140/2111400100-000.pdf#page=13)은 매끈하고 깨끗한 플라스틱 벽에 부착하고 금속면 부착을 금한다. 필름 가장자리에서 케이블을 5 mm 이상 떨어뜨리는 조건과 90 × 90 mm 시험 접지면의 최소 권장 이격 5 mm는 다른 항목이다. W70 안의 왼쪽 벽 간격 6 mm와 선을 아래로 6 mm 뺀 후 돌리는 경로는 배치 제안이다. 사용자 질문은 설치 원칙 확인이다. 실장 확정 또는 통신 성능 실측은 없다.


<a id="rb01-w70-r2"></a>
## 2026-12-31 · 경기정 RB01 W70 R2 전원과 접지 비아

- **사용자 결정** RF 제조사 예제를 참고해 W70을 개선하고 비아 배치 원칙 및 BNO_INT_N의 경계 통과 필요성을 재검토한다. 간격과 개수는 이번 설계 판단이다.
- [TI Precision Labs, Crosstalk on PCB Layouts, 공개 PDF 20쪽](https://www.ti.com/content/dam/videos/external-videos/en-us/9/3816841626001/6307563213112.mp4/subassets/crosstalk-on-pcb-layouts-presentation-quiz.pdf#page=20)는 접지되지 않은 동박을 피하고 가늘게 뻗은 끝을 비아로 연결하는 예를 든다. [ST AN5407 Rev 4 §11.6~7, 27~28쪽](https://www.st.com/resource/en/application_note/an5407-optimized-rf-board-layout-for-stm32wl-series-stmicroelectronics.pdf#page=28)은 전원면 바깥에 접지를 두고 외곽 비아 간격을 기판 내 파장의 1/10 이내로 권한다. STM32WL 예제다.
- [TI SLLA414A 2026년 1월 개정, 8쪽 그림 3-6~8](https://www.ti.com/lit/an/slla414a/slla414a.pdf#page=8)은 기준면 분할을 피하고 같은 전위의 접지면을 비아로 잇도록 한다. 서로 다른 전원·접지 사이의 고주파 귀환에는 커패시터 경로를 검토한다. 고속 인터페이스 지침을 귀환 경로 판단에 참고했다.
- [CEVA BNO08X v1.17 §6.5.4 그림 6-10, 48쪽](https://www.ceva-ip.com/wp-content/uploads/BNO080_085-Datasheet.pdf#page=48)은 I²C에서 H_INTN으로 호스트에 데이터 준비를 알리는 동작을 설명한다. [C42 경기정 설정](/Users/hojunsong/Desktop/SailingAnalyzer/esp32-test/15-race-lora/main/plan.c#L29)과 [인터럽트 및 보고 주기 설정](/Users/hojunsong/Desktop/SailingAnalyzer/esp32-test/common/bringup/bno.c#L543)을 대조했다.
- **실제 적용** [R2 기판](../../raceboat-w70/raceboat.kicad_pcb)에서 L2 연속 접지를 유지하고 L3 3.3 V를 분기했다. L4 시험에서 비아가 하나인 다섯 조각 중 세 곳을 보강하고 두 곳의 채움을 제거했다. 외곽 포함 접지 비아 98개, LED_GPIO42 전환 2개 추가. 접지 동박 12곳 모두 L2에 2개 이상으로 연결. 여유 있는 외곽의 목표 4.5 mm, 안테나·로고·배터리 인입 등은 예외다. [비아 위치](../../raceboat-w70/ground.png) · [검토 근거](../../raceboat-w70/rf-review.md)
- **신호** C42는 가속도와 자이로를 각각 100 Hz로 요청한다. W70의 실측 에지 및 빈도는 미확인이다. BNO_INT_N의 기존 신호 비아 6개를 유지하고 L4의 SYS_RAW 경계 2회 통과를 해소했다. 인접한 BUZZ_PWM·BNO_SCL을 조정했다. 두 버튼 입력의 경계 통과는 남겼다.
- **검증** KiCad 10.0.8 ERC·DRC·미배선·회로도 불일치 0건. R1 대비 561핀 네트, 실장면과 부품 위치·각도, RF·USB·SD의 배선 형상 유지. [검사 결과](../../raceboat-w70/checks.json). 실측 전으로 제작 보류. [이전 R1 자료](../reports/raceboat-w70-r1-before-r2.zip)

<a id="rb01-w70-r2-left-ground"></a>
### 2026-12-31 · 경기정 RB01 W70 R2 왼쪽 접지 연결

- **사용자 결정** GNSS 아래 L3 접지를 넓히고 L4 왼쪽 저속선을 모은다. 필요한 우회는 허용하고 차동선 등 민감한 배선의 규칙은 지킨다. [변경 전후](../../raceboat-w70/ground-detail.png) · [4층 동박](../../raceboat-w70/layers.png)
- **근거** [Taoglas GGBLA.125.A SPE-19-8-045-N §7.6~7.7, 인쇄 25~26쪽](../sources/antenna-c16/Taoglas_GGBLA.125.A_RevN.pdf#page=26)의 안테나 전층 구리 제한과 둘레 접지 비아 배치를 대조했다. [TI SLLA414A 8쪽 그림 3-6~8](https://www.ti.com/lit/an/slla414a/slla414a.pdf#page=8)에서 신호 기준면의 연속성을 참고했다. 아래 선 위치와 폭은 이 보드의 설계 결과다.
- **설계** 최초 R2 93c0d27c 대비 L3 3.3 V 면의 윗경계와 인접 GND, L4 SVC_BOOT_N·MCU_RESET_N·BUZZ_PWM·PANEL_BUTTON_N·VBAT 측정 분기만 조정했다. 전원 비아 아래 L4 X=12.10의 접지는 1.109 → 2.109 mm, X=8.70의 BOOT와 부저 신호 비아 사이는 접지 채움 없음 → 1.059 mm, GNSS 제한 영역 아래 L3 X=39.10은 0.7445 → 2.4945 mm다. 세로 단면 기준이다.
- **확인** L4 접지 면 12 → 10개, 각 2~250개 비아로 L2와 연결. 가장 큰 한 면은 3,169.24 → 3,663.28 mm², 전체는 3,902.56 → 3,900.34 mm²다. 최초 R2의 L1·L2·비아 455개·부품·RF·USB·SD 형상과 규칙은 유지했다. KiCad 10.0.8 ERC·DRC·미배선·회로도 불일치 모두 0건. [검사](../../raceboat-w70/checks.json) · [전원면 계산 갱신](../../raceboat-w70/rf-review.md). 버튼·VBAT 측정선의 기준면 전환은 남아 있다. 방사·수신·실부하 검증 전으로 제작 보류.

<a id="rb01-w70-r2-power-ground"></a>
### 2026-12-31 · RB01 W70 R2 접지·전원 선폭 및 비아

- **사용자 요청** [접지 패드 연결부 확대](#c42-pad-ground-via)를 전원까지 포함해 W70에서 확인하고 적용한다. 초기 28f85bc5 기준 전원·접지 비아 356개 중 339개는 신호 비아와 같은 0.60 / 0.30 mm, 나머지도 홀 0.30이었다. C42와 75 mm판은 이번 변경 범위에서 제외했다.
- **설계 선택** [기본값과 실배선 수량](../../raceboat-w70/README.md) · [구간별 전후 치수·이유](../../raceboat-w70/power-ground.csv). GND·분기 0.40, 주 전원·스위칭 0.80, 두 전원 계열과 GND 기본 비아 0.80 / 0.40 mm를 선택했다. 폭은 GND 123구간, 전원 137구간을 넓혔다. 비아는 GND 85개와 전원 57개를 확대했다. 외경과 홀 모두 확대 128개, 외경만 10개, 홀만 4개다. RF 주변, 접지 보강용, 인접 패드·배선과 간격이 좁은 위치, C37.2의 접지 비아 등 214개는 원래 크기를 유지한다.
- **근거** [제작 기준 §1·5](https://www.hsdgt.com/order/information.html)와 기존 [W70 사용자 규칙](../../raceboat-w70/raceboat.kicad_dru)의 비아 드릴–SMD 간격 0.15/0.20, 프로젝트 최소 링 0.15, 홀 사이 0.45를 유지했다. 규격 수치와 설계 선택을 구분한다. [직전 RF 참고 문서](#rb01-w70-r2-left-ground)와 같이 급전·정합·USB·SD 배선을 보존했다. L3 주 전원 3 mm 폭 검사 통과, L4 접지 10곳마다 L2 연결 비아 최소 2개. X 12.10의 L4 접지 세로 폭은 전원 비아 확대로 2.109 → 2.009 mm다.
- **검증** ec03d2e7, KiCad 10.0.8 회로도 ERC·DRC·미배선·회로도 불일치 0건. 드릴 출력에서 455개 비아 위치·지름 일치, 드릴–문자 간격 최소 0.1518 mm. [검사](../../raceboat-w70/checks.json) · [전원면과 접지](../../raceboat-w70/rf-review.md). 양면 텐팅 실현 여부, 실부하 전압 강하와 발열, RF 및 기구 검증은 남아 있다. 제작 보류.

<a id="rb01-w70-r2-dfm"></a>
### 2026-12-31 · RB01 W70 R2 한샘 일반 공정과 조립 검토

- **자료** [한샘디지텍 작업사양 §1·2·3·5·6](https://www.hsdgt.com/order/information.html), [SMT 견적 안내 2022-07-26](https://www.hsdgt.com/customer/sources.html?bmain=view&search=%26page%3D1&uid=27), [GCT USB4105 관통부 인쇄 예](https://gct.co/news/pin-in-paste)는 웹판이다. [GCT USB4105 B4 1쪽](../sources/usb-bias-sense-c22/usb4105.pdf#page=1)과 한샘 일반 장공 선택 이력을 유지했다. [Diodes DS41667 Rev 4-2 9쪽](../sources/antenna-c16/Diodes_PAM8904E_DS41667_Rev4-2.pdf#page=9), [TI SLUA271C 2023-12 개정 11쪽](https://www.ti.com/lit/an/slua271c/slua271c.pdf#page=11), [RSV0016A 4220314/C 33쪽](../sources/raceboat/sn74axc4t245.pdf#page=33), [TPS63070 RNM 41쪽](../sources/support-circuits-2026-12-06/TPS63070.pdf#page=41)을 대조했다.
- **사용자 요청** 한샘 제작 규칙 충족 여부를 확인하고 조립에 주의가 필요한 부분을 줄인다. W70에만 반영했다. 75 mm판, C42와 공용 부품은 유지했다.
- **확인 및 수정** [공정별 검토](../../raceboat-w70/dfm.md). 최초 DRC가 통과한 PCB에서 장공 포함 최소 드릴 간격이 0.3315 mm였다. J3 양쪽 접지, Q2와 U11 근처 전환 비아를 옮겼다. 홀 간격은 최소 0.4578, 비아 홀과 마스크 개구는 0.1509, 납 인쇄는 0.1590이다. 0.45 및 0.15는 프로젝트 조립 여유다. 실크와 개구 사이 최소 약 0.1375, 마스크 댐 0.1400. J5 극성 추가. J3 신호선과 SD·RF의 배선 형상, 455개 비아의 외경·드릴과 부품 배치, 561개 핀 네트를 유지했다. KiCad 10.0.8 ERC·DRC·미연결·회로도 대조 위반은 모두 0건이다.
- **설계 판단** U5 중앙 패드의 페이스트만 65.6%로 줄였다. U13은 TI 0.125 mm 판 예에서 면적비 0.623이므로 전사 조건을 확인한다. KiCad 기본 F.Paste에는 두 구성 모두 미실장 자리가 남아서 [전용 출력](../../raceboat-w70/prepare-assembly.py)에서 I²C 22개, UART 28개 개구를 제외하고 [검증](../../raceboat-w70/assembly-review/review.json)했다. 배터리 하네스, J3 탭, 마스크·텐팅, 스텐실과 패널 공정, 열·RF 실측은 미확정이다. 제작 보류.

<a id="rb01-w70-r2-u13-pad-links"></a>
### RB01 W70 R2 · U13 인접 패드 연결 검토

- **근거** TI [SN74AXC4T245 SCES877B, 2024-04](../sources/raceboat/sn74axc4t245.pdf#page=4) 4–5쪽 RSV 핀, 20쪽 표 7-1, 23쪽 §8.4, 첨부 RSV0016A 4220314/C 2020-02 PDF 32–33쪽. TI는 짧은 배선과 가까운 바이패스를 권장한다. 23쪽 그림은 PW 예시다. [Altium DFM Guidebook 웹판, 그림 24–26](https://resources.altium.com/p/dfm-guidebook)은 열 균형을 위해 패드별로 짧게 빼서 합치는 일반 지침을 제시한다. RSV 전용 금지 규정으로 해석하지 않는다.
- **적용** W70 PCB f702483489ea, Race_I2C·Race_UART 모두 실장. 10·11번 GND와 미사용 입력 12번(2DIR=L), 활성화용 1·16번 GND, 3번 VCCA와 4번 1DIR의 1.8 V 연결이다. 2번 3.3 V는 분리돼 있다. 전면 거버에서 U13 마스크와 페이스트 개구는 각 16개, 해당 연결부 개구 간격은 모두 0.20 mm다.
- **판단** 11번은 폭 0.20 mm 패드에서 폭 0.50 mm로 바로 접지 비아에 연결되고 양쪽 패드로도 이어져 열이 빠지는 경로가 다르다. 조립성 검토 시 패드별 인출 후 외측에서 합치는 형태와 비교할 부분이다. 납땜 불량 실측 또는 사용자 변경 확정은 없으며 회로와 PCB는 유지했다.

<a id="rb01-w70-r2-pad-exits"></a>
### W70 R2 · 인접 핀 인출 변경과 U13 아래 비아 확인

- **사용자 결정** [U13 검토](#rb01-w70-r2-u13-pad-links)의 패드별 인출을 적용하고 다른 부품도 검토한다. [회로도 3·6·11장](../../raceboat-w70/raceboat.pdf)과 I²C·UART 두 실장표를 대조했다.
- **원문** [TI SCES877B, 2024-04, 4·20·23쪽 및 RSV0016A 4220314/C, PDF 31–33쪽](../sources/raceboat/sn74axc4t245.pdf#page=31), [TI TCA9534 SCPS197D, 2017-10, 4·29쪽](../sources/raceboat/tca9534.pdf#page=4), [ST USBLC6-2 DS4260 Rev 7, 6쪽 그림 6](../sources/support-circuits-2026-12-06/USBLC6-2.pdf#page=6)과 [한샘디지텍 작업사양 웹판 §2](https://www.hsdgt.com/order/information.html). U4는 주소 입력 A0~A2를 GND에 고정한다. 개별 인출 형상과 선폭은 프로젝트 선택이다.
- **적용** f7024834 → e4ae1720. [전후 동박](../../raceboat-w70/pad-routing.png) · [검사](../../raceboat-w70/checks.json). 182개 부품의 패드 레코드 581개와 같은 네트 인접 연결을 검토했다. U13·U4 가로·대각 직결 6곳을 패드 밖에서 합쳤다. U4.16과 C16.1의 이중 경로, C34.2와 R40.2의 중복 접지 연결을 정리했다. 윗면 GND·+3V3·+1V8_GNSS만 변경했다. 455개 비아와 신호선, 층 2~4, 마스크와 페이스트 형상은 유지했다. 두 구성 스텐실 재검사, ERC·DRC·미배선·회로도 불일치 0건이다.
- **U13 아래** 기준점 (26.30, 18.75) GNSS_TX_1V8 관통 비아는 외경 0.60, 홀 0.30 mm다. 중앙 노출 패드가 없는 RSV에서 가장 가까운 윗면 마스크·페이스트 개구와 홀 가장자리의 거리는 공칭 0.3701 mm, 동박 링 기준 0.2201 mm다. 양면 마스크 개구가 없고 홀 충전은 지정하지 않았다. 텐팅 완전성은 실물 확인 전이다. 현 경로를 유지하고 제작 보류를 유지한다.

<a id="rb01-w70-r2-u13-right-review"></a>
### W70 R2 · U13.6 비아 오른쪽 인출 가능성 검토

- **사용자 질문** U13 밑 비아를 오른쪽으로 뺄 수 있는지 확인했다. [인출 변경본](#rb01-w70-r2-pad-exits) e4ae1720이 현재 PCB다. 393daacf는 별도 검토 사본으로 본판과 제작 자료에 적용하지 않았다.
- **원문과 적용 범위** [TI SCES877B, 2024-04, 4·23쪽 및 RSV0016A 4220314/C, PDF 31–33쪽](../sources/raceboat/sn74axc4t245.pdf#page=31). 중앙 노출 패드가 없으며 U13.6 신호 비아의 몸체 아래 배치를 요구하지 않는다. [W70 조립 검토](../../raceboat-w70/dfm.md)의 홀과 마스크·페이스트 개구 사이 0.15 mm는 프로젝트 기준이다.
- **사본 검사** 기판 좌상단 기준 mm. GNSS_TX_1V8 비아를 (26.30, 18.75)에서 (27.97, 18.95)로 이동했다. PPS (28.37, 17.70), RX (27.10, 17.70), 5번 GND (27.85, 19.95)도 조정했다. 455개 비아의 지름과 홀 크기, 부품 위치와 패드, RF 배선은 유지했다. TX는 L4에서 RX 비아를 우회해 뒷면 4.562 mm, 전체 4.549 mm 증가했다. 이동한 홀 가장자리와 윗면 마스크·페이스트 개구 사이 공칭 간격은 TX 0.370→0.420, RX 0.250→0.200 mm다. KiCad 10.0.8에서 영역 재채움 후 ERC·DRC·미배선·회로도 불일치 각 0건, 두 실장 구성의 거버·드릴·인쇄 개구 검사를 통과했다.
- **판단** 오른쪽 인출이 가능하다. 현 배선은 TX와 RX를 L4에서 교차 없이 짧게 인출할 수 있다. 사본은 칩 바로 아래 홀을 없애는 대신 RX 패드 여유가 줄어든다. 실제 조립 수율 차이는 미확인이다.

<a id="rb01-w70-r2-u13-applied"></a>
### W70 R2 · U13.6 비아 오른쪽 인출 적용

- **사용자 결정** [검토안](#rb01-w70-r2-u13-right-review)을 [본판](../../raceboat-w70/raceboat.kicad_pcb)에 적용했다. e4ae1720 → 168d2540. TI SCES877B 2024-04 4·23쪽과 [RSV0016A 4220314/C 도면, PDF 31–33쪽](../sources/raceboat/sn74axc4t245.pdf#page=31)을 대조했다. 인출 방향은 프로젝트 선택이다.
- **변경** [U13.6 TX 비아](../../raceboat-w70/u13-via.png)를 오른쪽으로 빼고 PPS·RX·5번 GND 비아를 재배치했다. 검토안 393daacf와 동박 및 홀은 같다. PPS 비아 홀에서 C55 글자까지의 간격이 0.0092 mm로 줄어 실크만 X 29.05에서 29.40으로 옮겼다. 전체 홀과 참조 문자의 최소 간격은 비아 기준 0.1518 mm다.
- **검증** [검사 결과](../../raceboat-w70/checks.json) · [조립 검토](../../raceboat-w70/dfm.md#u13-right). TX·RX 홀부터 개구까지 0.420·0.200 mm. L4 접지 10곳에 각각 2~250개 비아가 연결된다. 비아 455개, 부품 위치와 패드, 561핀 네트, RF·USB·SD 배선 유지. KiCad 10.0.8에서 ERC·DRC·미배선·회로도 불일치 각 0건이며 I²C·UART 조립 자료를 다시 검증했다. 실제 생산·RF·기구 시험은 남아 있다.

<a id="c42-9225-cw-proposal"></a>
### C42 · 922.50 MHz 연속파 유선 측정 펌웨어 검토

- **근거** [Semtech SX1261/2 Rev. 2.2, 79쪽 §13.1.9 표 13-13](https://w2.electrodragon.com/Chip-dat/SemTech-dat/SX1262-dat/DS_SX1261_2%20V2-2.pdf#page=79)의 SetTxContinuousWave(0xD1)는 다음 모드 명령까지 지속한다. [RadioLib 7.7.1 SX126x.cpp 322~335행](https://github.com/jgromes/RadioLib/blob/7.7.1/src/modules/SX126x/SX126x.cpp#L322-L335) transmitDirect는 이 명령을 쓴다. [HackRF One 제조사 웹판 Maximum input power](https://hackrf.readthedocs.io/en/latest/hackrf_one.html#maximum-input-power)는 입력 −5 dBm 초과 시 손상 가능성을 명시한다. [HackRF 프로젝트 #1539](https://github.com/greatscottgadgets/hackrf/issues/1539)의 교정과 중심 주파수 이격 권고를 참고했다.
- **기존 구성** [C42 연결표](C42/pin-review/connections.csv) 19~20행 및 main-Race_I2C.csv의 U1.37 → R69 → J10 경로다. J16은 J10과 같은 노드이므로 별도 선을 달지 않는다. esp32-test/15-race-lora는 기동 후 패킷 송신, common/lora/radio.cpp 135~150행은 GPIO4 HIGH, DIO2 RF 스위치, TCXO 1.8 V와 922.5 MHz를 설정한다.
- **제안과 한계** 전원 인가 전 J10에서 50 Ω 동축과 50 dB 고정 감쇠기를 거쳐 수신 전용 HackRF에 연결한다. 별도 시험 펌웨어는 초기화 시 무송신, USB 명령 후 짧은 CW, 보드 자체 종료 타이머와 정지 실패 시 SX1262 리셋, 마지막에 실제 15번 패킷 비교를 제안한다. 교정 전에는 상대 변화만 확인한다. 사용자 요청은 시험 방법 검토이며 코드 변경·다운로드·실기 송신·교정은 하지 않았다.

<a id="c42-cw17-usb-build"></a>
### C42 · 17번 유선 CW 측정 펌웨어 · 버튼 없는 시험 보드

- **사용자 정정** 현재 보드에는 버튼이 없다. 15번을 보존하고 [17-lora-cw](../../../esp32-test/17-lora-cw/README.md) 기본 빌드는 USB 명령만 받는다. 부팅·연결은 무송신이다. 버튼 실장용은 별도 빌드 옵션이다.
- **적용** 앞 항목의 SX1262 및 RadioLib 근거와 C42 핀을 사용했다. [LoRa Scope 분석부](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/lora-range-test/tools/LoRaScope/Analysis.swift)는 3906프레임 초과 신호를 버린다. test는 400 ms 5개, sweep은 60∼180 ms로 구분한 7단계 3회전, cw는 최대 3초 단일 톤이다. 정지 명령 및 USB 호스트 연결 소실 시 취소하고 송신 종료 확인 실패와 시간 초과 시 리셋을 유지한다.
- **검증 단계** ESP-IDF 6.1 USB 및 선택형 버튼 빌드 성공. 기본 이미지 체크섬·해시 유효, 기존 15번 파일 26개의 SHA-256 동일. 모의 입력에서 정지·USB 분리와 오류 잠금 확인, LoRa Scope에 합성 신호를 넣어 각각 5/5개와 105/105개 검출했다. 보드 기록·전파 발생·실제 출력 교정·버튼 실동작은 이 단계에서 실시하지 않았다.

### C42 경기정 839C · 17번 USB 전용 시험 펌웨어 기록

- 사용자 요청으로 ESP32-S3 839C의 기존 [15번 앱 복원본](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/C42-839C-before-17.5RoRs5/839C-original-app.bin) 1,170,784바이트를 저장하고 이미지 검사 합계와 해시를 검증했다. 파티션 표 일치와 app0 활성 상태를 확인하고 0x10000에 17번 c42_lora_cw 201,968바이트를 썼다. 부트로더, NVS, OTA 선택, SD는 변경하지 않았다. 기록 검증 성공. 바이너리 SHA-256 b2adc25e8e518fcf4316d875f7bcda7ba2ef63cd5f8e68f21e1fc132fed2e343.
- 재부팅 뒤 USB 무응답이 있었다. USB 처리 변경판은 장치 접속 단계에서 실패해 기록되지 않았다. 839C만 USB 버스 리셋한 뒤 status로 CW17 IDLE OFF 922500000 Hz USB ONLY 응답을 두 번 확인했고 포트를 다시 열어 두 번 더 확인했다. 최종 소스 재빌드 해시도 기록본과 동일했다. 무응답 원인은 미확정이다. 이번 검증에서 송신을 시작하지 않았다. 실출력과 HackRF 측정은 미실시다.

### C42 경기정 839C · 17번 0 dBm 설정 첫 비교 기준

- 사용자 확인으로 J10과 HackRF 사이 50 dB 감쇠. 922.50 MHz, LoRa Scope 250 kHz, 8 MS/s, LNA·VGA 0, AMP·Bias-T 끔. test 0을 두 차례 실행했다. 첫 시험은 수신 창과 동기가 확인되지 않아 수신 판정에서 제외했다. 재측정에서 보드의 400 ms 5회 송신과 OFF DONE, IDLE OFF를 확인했다.
- 수신 5개 모두 검출. 시작 초 13.948, 14.604, 15.260, 15.916, 16.572. 평균 dBFS −40.70, −40.70, −40.70, −40.71, −40.72. 길이 400.51∼400.64 ms, 후반 변화 −0.02∼0.00 dB, 버스트 내 클리핑 표시 없음. 중앙값 −40.70 dBFS를 앱 비교 기준으로 지정했다. 0 dBm은 설정값이며 기준 신호원 교정 전이라 절대 송신 출력은 미확정이다.

### C42 경기정 839C · 17번 4 dBm 설정 비교

- 0 dBm 기준을 유지했다. LoRa Scope 922.50 MHz / 250 kHz, 외부 감쇠기 표시 50 dB, LNA·VGA 0, AMP 및 Bias-T 끔. USB test 4로 400 ms 5회 송신 후 OFF DONE, IDLE OFF 확인. 수신 5/5, 길이 400.64~400.77 ms, 버스트 클리핑 표시 없음. 평균 전력은 시간순 −30.86, −30.87, −30.87, −30.87, −30.86 dBFS다.
- 수신 중앙값 −30.87 dBFS, 0 dBm 기준 −40.70 dBFS 대비 앱의 반올림 전 차이 표시는 +9.84 dB다. 설정 변화 +4 dB와 5.84 dB 차이가 난다. 이전 시험과 실제 감쇠 경로가 같았는지 및 송수신 선형성 검증 전이라 송신 출력 오류나 절대 dBm으로 판정하지 않는다.

### C42 경기정 839C · 17번 8 dBm 설정 비교

- 922.50 MHz, LoRa Scope 250 kHz, 감쇠기 50 dB, LNA·VGA 0, AMP·Bias-T 끔. USB test 8로 400 ms 5회 송신 후 OFF DONE, IDLE OFF 확인. 수신 5/5, 길이 400.64~400.77 ms, 각 버스트 클리핑 표시 없음. 시간순 평균 −33.40, −33.41, −33.42, −33.42, −33.42 dBFS다.
- 중앙값 −33.42 dBFS. 앱은 0 dBm 기준 대비 +7.29 dB를 표시했고, 4 dBm 측정 때보다 2.55 dB 낮다. 17번 main/radio.cpp 131행이 호출하는 [RadioLib 7.7.1 SX1262.cpp 192~205행](https://github.com/jgromes/RadioLib/blob/7.7.1/src/modules/SX126x/SX1262.cpp#L192-L205)은 PA 최적화를 기본 적용한다. 같은 파일 19·23·27행에서 0/4/8 dBm 순으로 (paDutyCycle,hpMax,paVal)은 (2,1,11), (1,1,22), (4,2,13)이다. 설정 조합의 영향은 미확정이다. 같은 수신 세션에서 4→8→4 재현 여부를 먼저 확인한다. 추가 송신이나 펌웨어 수정은 하지 않았다.

### C42 경기정 839C · 17번 12 dBm 설정 비교

- LoRa Scope 922.50 MHz / 250 kHz, 감쇠기 50 dB, LNA·VGA 0, AMP·Bias-T 끔. USB test 12로 400 ms 5회 송신 후 OFF DONE, IDLE OFF 확인. 5/5 검출, 400.64~400.77 ms, 클리핑 표시 없음. 시간순 평균 −25.30, −25.31, −25.31, −25.32, −25.33 dBFS다.
- 중앙값 −25.31 dBFS, 0 dBm 설정 대비 앱 표시 +15.39 dB, 8 dBm 측정 대비 +8.11 dB다. 8→12 dBm 설정 증가량보다 4.11 dB 더 증가했다. 상대 수신값이며 절대 출력과 편차의 원인은 미확정이다.

### C42 경기정 839C · 17번 16 dBm 설정 비교

- LoRa Scope 922.50 MHz / 250 kHz, 감쇠기 50 dB, LNA·VGA 0, AMP·Bias-T 끔. USB test 16으로 400 ms 5회 송신 후 OFF DONE, IDLE OFF 확인. 5/5 검출, 400.64~400.77 ms, 버스트별 클리핑 표시 없음. 시간순 평균 −23.79, −23.79, −23.80, −23.80, −23.81 dBFS다.
- 중앙값 −23.80 dBFS, 0 dBm 설정 대비 앱 표시 +16.91 dB, 12 dBm 측정 대비 +1.51 dB다. 12→16 dBm 설정 변화보다 2.49 dB 작다. 미교정 상대 수신값이므로 실제 송신 출력과 편차 원인은 미확정이다.

### C42 경기정 839C · 17번 20 dBm 설정 비교

- LoRa Scope 922.50 MHz / 250 kHz, 감쇠기 50 dB, LNA·VGA 0, AMP·Bias-T 끔. USB test 20으로 400 ms 5회 송신 후 OFF DONE과 IDLE OFF 확인. 5/5 검출, 400.64~400.77 ms, 각 버스트 후반 변화 −0.01 dB, 클리핑 표시 없음. 시간순 평균 −28.68, −28.69, −28.69, −28.69, −28.70 dBFS다.
- 수신 중앙값 −28.69 dBFS, 0 dBm 설정 대비 앱 표시 +12.02 dB다. 16 dBm의 −23.80 dBFS 대비 4.89 dB 낮다. 설정을 4 dB 높였을 때 기대한 변화와 8.89 dB 차이가 난다. 서로 다른 수신 세션의 미교정 상대값이다. 단일 세션에서 16→20→16 재현 확인 전에는 원인을 특정할 수 없다.

### 2026-12-31 C42 경기정 839C · 17번 CW 7단계 단일 수신 실측

- LoRa Scope 한 번 수신 30.1초. 922.50 MHz / 250 kHz, 8 MS/s, 감쇠 50 dB, LNA·VGA 0, AMP·Bias-T 끔. 0/4/8/12/16/20/22 dBm 순으로 USB test 각 5회, 35/35 검출, 클리핑 표시 없음. 앱의 송신 설정 기록은 0으로 고정된 메모이며 실제 단계는 USB ON 시간과 대조했다. 앱 전체 중앙값은 단계별 값으로 쓰지 않는다.
- 1~34번은 400.51~400.77 ms. 35번은 301.70 ms에서 끊겨 제외했다. 마지막 ON 후 약 304 ms에 IDLE OFF가 왔고 OFF DONE은 오지 않았다. 대기 시간 만료 후 stop 응답과 status IDLE OFF를 재확인했다. 보드 타임스탬프는 연속이며 중단 원인은 미확정이다.
- 유효 5/5/5/5/5/5/4개 평균 전력의 중앙값은 각각 −40.70 / −30.90 / −33.48 / −25.38 / −23.84 / −28.74 / −28.855 dBFS다. 별도 수신 측정과 0~20 dBm에서 0.07 dB 이내로 일치한다. 4→8에서 −2.58 dB, 16→20에서 −4.90 dB가 한 수신 내에서도 재현된다. 수신 재시작만으로는 설명되지 않는다. 미교정 상대 측정이므로 절대 송신 출력과 원인은 확정하지 않는다.
- 근거는 /Users/hojunsong/Documents/ChatGPT/sailing analyzer/output/C42-839C-35.P8NhqK/board.log, bursts-35.csv(앱 화면 전사), summary.csv. 17-lora-cw/main/radio.cpp의 rf.setOutputPower(dbm)은 RadioLib 7.7.1 SX1262.cpp의 PA 최적화 표를 사용한다. 후속 비교 후보이며 펌웨어 변경 없음.

### 2026-12-31 C42 경기정 839C · 17번 CW와 15번 거리 시험의 SX1262 전류 제한 검토

- **제조사** [Semtech SX1261/2 DS.SX1261-2.W.APP Rev 2.2, 2024-12, 18쪽 표 3-6](https://w2.electrodragon.com/Chip-dat/SemTech-dat/SX1262-dat/DS_SX1261_2%20V2-2.pdf#page=18) 기준 868/915 MHz, 3.3 V 전형 송신 소비전류는 +22 dBm 118 mA, +20 dBm 102 mA(해당 출력 최적 설정 시 84 mA)다. [34쪽 표 5-2](https://w2.electrodragon.com/Chip-dat/SemTech-dat/SX1262-dat/DS_SX1261_2%20V2-2.pdf#page=34)는 0x08E7의 리셋값 0x18(60 mA), SX1262용 SetPaConfig 직후 0x38(140 mA)와 전류 제한에 따른 출력 저하를 설명한다. C42의 실측 전류가 아니다.
- **코드·실제 빌드** 17번 송신 기록 해시와 일치하는 빌드의 SX126x::begin(0x4200ba48)은 setCurrentLimit(60.0)을 호출한다. RadioLib 7.7.1 SX126x.cpp 54행, SX126x_config.cpp 150~160·723~738행에서 SetPaConfig 이전에 읽은 전류 제한을 SetTxParams 후 복원한다. 17번 main/radio.cpp 및 15번 common/lora/radio.cpp에 별도 상향이 없다. 839C-original-app.bin의 c42_race_lora에서도 같은 초기화(0x42049310), 60.0 상수, OCP 쓰기(0x4204a6b8), 보존·복원(0x4204b178)과 동일한 PA 표 64바이트를 확인했다. 실제 레지스터는 미확인이다.
- **비교 근거** [RadioLib #489](https://github.com/jgromes/RadioLib/discussions/489)에서 다른 SX1262 모듈의 고출력 거리 저하에 140 mA가 제안됐고 사용자가 개선을 보고했다. LoRa Scope Analysis.swift와 Spectrum.c에 합성 CW 7단계(8 MS/s, +19.53 kHz, −40.70~−18.70 dBFS)를 입력했을 때 평균이 순서대로 증가했고 목표와의 차이는 최대 0.19 dB였다. 수신 하드웨어는 이 시험에 포함하지 않았다.
- **판단과 다음 시험** 고출력 역전은 OCP 60 mA를 먼저 의심한다. 4→8 dBm은 PA 표 조합이 (1,1,22)에서 (4,2,13)으로 바뀌어 별도 검증한다. 17번에서만 PA 표를 유지하고 OCP 읽기·140 mA 설정·출력 변경 후 읽기를 비교한 다음 필요 시 같은 제한에서 PA 표 사용 여부만 비교한다. 이번 확인은 진단이며 추가 송신·코드 수정·기록용 펌웨어 교체는 하지 않았다.

### 2026-12-31 C42 839C · 송신 명령 독립 검토와 이전 전류표 해석 정정

- **정정** [Semtech DS.SX1261-2.W.APP Rev 2.2 18쪽 표 3-6](https://w2.electrodragon.com/Chip-dat/SemTech-dat/SX1262-dat/DS_SX1261_2%20V2-2.pdf#page=18)에서 +14/+17/+20 dBm의 45/58/84 mA는 각 최적 설정에 종속한다. +22 dBm용 조건에서는 같은 출력이 각각 90/95/102 mA다. 이들 전형값으로 C42의 한계가 16~17 dBm이라고 단정할 수 없다. [34쪽 표 5-2](https://w2.electrodragon.com/Chip-dat/SemTech-dat/SX1262-dat/DS_SX1261_2%20V2-2.pdf#page=34)의 OCP 재설정, 71쪽 레지스터, 79쪽 CW, 81~82쪽 PA, 89쪽 SetTxParams, 110쪽 TX clamp 대조. 140 mA는 OCP 설정값이며 전류 실측값이 아니다.
- **기준 구현** [Semtech LoRaMac-node](https://github.com/Lora-net/LoRaMac-node/blob/master/src/radio/sx126x/sx126x.c#L552-L569)와 [RAK3112 예제 의존 드라이버](https://github.com/beegee-tokyo/SX126x-Arduino/blob/7ca3000496ca5364dfa4014c0a5bc5de18743079/src/radio/sx126x/sx126x.cpp#L503-L523)는 SX1262에서 PA (4,7,0,1) 고정, 후자는 0x08E7에 0x38을 쓴다. [Semtech SWL2001 예제 표](https://github.com/Lora-net/SWL2001/blob/master/lbm_examples/radio_hal/sx126x_pa_pwr_cfg.h#L258-L451)는 가변 PA다. 보드 보정 전 paDutyCycle/hpMax/TxPower 기준 C42 +4의 1/1/22는 SWL2001 +7 행이고 +8의 4/2/13은 표에 없다. C42 전도 출력이 +7이라는 뜻은 아니다. +20은 SWL2001과 같고 데이터시트 표 13-21은 hpMax 5로 다르다. +22는 4/7/22로 세 기준과 같다.
- **검증** 15번 839C 백업 84ca2d5d 및 17번 b2adc25e의 PA 64바이트가 일치한다. [C42 연결표](C42/pin-review/connections.csv) 19~20행, RF 시트와 경기정 BOM에서 회로상 U1.37 → R69 → J10/J16을 확인했다. [RAK 핀 정의](https://github.com/RAKWireless/WisBlock/blob/d589095bdd383a4068feec8b6ff13e00366c1efe/examples/RAK3112/IDE-Patches/Arduino/WisDuo_RAK3112/pins_arduino.h#L72-L81)와 SPI·DIO2·DIO3 1.8 V가 일치한다. 17번의 라이브러리 호출을 PC에서 재현했다. 0x39A80000은 922.5 MHz, 0x08D8은 초기값 C8 가정 시 DE가 된다. 7단계 × 3조합 명령 검사 통과. 기존 +22에서 95 04 07 00 01 → 8E 16 04 → 0D 08 E7 18 → D1이다. 가상 칩에서 0x38 쓰기를 거부하자 setCurrentLimit(140)은 0을 반환하고 읽은 값은 0x18이었다. 17번 ELF 0x4200c793~0x4200c796과 RadioLib 7.7.1 SX126x_commands.cpp 148~151행, Module.cpp 157~170행에서 쓰기 오류 전달이 누락된다. 실제 기기의 쓰기 실패를 뜻하지 않는다.
- **판단** 기존 명령에서 +22로 고정해 OCP만 60→140→60 mA로 바꾸고 매번 송신 직전 0x08E7 직접 읽기와 SPI 상태 확인 후 비교한다. 동일 전원·경로·감쇠·게인에서 변화가 없으면 3.3 V 강하와 측정계 선형성을 확인한다. 저출력 역전은 OCP 고정 후 PA 조합 별도 비교 대상이다. 15번 기본 +8 dBm에서의 거리 한계와 17번 마지막 잘린 버스트 원인은 미확정. 실기 연결·송신·펌웨어 변경 없음. /Users/hojunsong/Documents/ChatGPT/sailing analyzer/output/C42-839C-35.P8NhqK/review/ 에 기존 실측값 대조표와 모의 기록을 보존했다.

### 2026-12-31 C42 839C · 야외 +8 dBm 300 m 관측과 +4 dBm 역전 재해석

- **사용자 관측** 경기정 15번 +8 dBm으로 야외에서 300 m. 시험 지형, 실제 높이·방향, 그 지점의 송신 완료 여부, RSSI·SNR, 수신 분모·거리별 지속 시간은 확인하지 못했다. 300 m가 물리적 한계라는 결론은 유보한다. common/lora/radio.cpp 180~203행에 채널 점유로 송신을 건너뛰는 경로가 있고 link.c 98~114·164~185행에는 수신과 송신 진단이 분리되어 있다.
- **수치 대조** 17번 922.50 MHz 단일 세션의 0→4 / 0→8 증가량은 +9.80 / +7.22 dB. [외부 SX1262 원시 로그 11건](https://github.com/radiolib-org/power-tests/tree/main/logs/measure_sx1262)에서 PA 조합 2/1/11, 1/1/22, 4/2/13의 출력 중앙값은 0.98, 4.75, 8.55 dBm이고 0 대비 +3.77, +7.57 dB다. +8 조합의 외부 전류 중앙값은 44.16 mA. [측정 코드](https://github.com/radiolib-org/power-tests/blob/main/src/measure.cpp)는 140 mA 요청, 측정 주파수는 로그에 명시되지 않았다. C42의 출력이나 소비전류로 환산할 수 없다. 비교 파일은 /Users/hojunsong/Documents/ChatGPT/sailing analyzer/output/C42-839C-35.P8NhqK/review/SX1262-other-board.csv.
- **판단** 0 기준 외부와 차이는 +4에서 +6.03 dB, +8에서 −0.35 dB다. +8 저하 단정보다 +4 상대 과대와 전체 기준 오차를 먼저 점검한다. [ITU-R P.525-5, 2024, 자유공간 감쇠](https://www.itu.int/dms_pubrec/itu-r/rec/p/R-REC-P.525-5-202411-I%21%21PDF-E.pdf#page=5) 기준 300 m에서 81.3 dB 손실. 실제 전도 +8, 양단 0 dBi, 기타 손실 0 가정이면 −73.3 dBm이다. [RAK3112 제품 사양 웹판](https://docs.rakwireless.com/product-categories/wisduo/rak3112-module/datasheet/)의 SF7 BW250 감도 −121 dBm과 비교하는 이상 조건이다. 거리에 따른 실제 수신 성능을 보장하지 않는다. 기존 기록 재분석만 했으며 추가 송신과 펌웨어 변경은 없다.

## 2026-12-31 · C42 839C · 17번 직접 SPI 대조 실측

- **요청과 범위** 사용자가 RadioLib 없이 경기정에 기록하고 LoRa Scope로 시험하도록 요청했다. 별도 esp32-test/17-lora-cw-direct를 839C 앱 파티션에만 쓰고 179264바이트 전체 대조 완료. 기존 15, 17 소스와 이전 17번 앱 백업을 보존했다. 시험 완료 후 IDLE OFF, err=0000 확인. 15번 배포 변경 결정은 없다.
- **근거** [Semtech DS.SX1261-2.W.APP Rev 2.2](https://w2.electrodragon.com/Chip-dat/SemTech-dat/SX1262-dat/DS_SX1261_2%20V2-2.pdf#page=34) 34쪽 표 5-2, 71·79·81~82·89·104·110쪽. [LoRaMac-node 고정 PA](https://github.com/Lora-net/LoRaMac-node/blob/master/src/radio/sx126x/sx126x.c#L552-L569), [SWL2001 +7, +8 행](https://github.com/Lora-net/SWL2001/blob/master/lbm_examples/radio_hal/sx126x_pa_pwr_cfg.h#L357-L367) 파일 blob 11aa567e38429b44016913e246461ce19155c3a0. 예제 출력은 C42의 교정값으로 간주하지 않는다.
- **실측** 922.50 MHz, J10, 사용자 확인 50 dB 감쇠, HackRF One 고정 이득. 순서를 순환한 2회 170개(연속파 130, 15와 같은 PHY의 13바이트 LoRa 진단 패킷 40) 일치. 각 송신 직전 0x08E7 확인. 같은 PA 표에서 60→140 mA로 OCP만 변경하면 20/22 요청의 CW는 +8.77/+9.36 dB, 8 요청의 LoRa는 +0.004 dB다. 1차에서 기존 조합 4→8의 CW는 −2.55 dB, PA 4/7 고정은 +3.93 dB. +8 요청에 4/2/13·60 mA 대신 2/1/22·140 mA를 썼을 때 LoRa 신호가 1차 +3.53, 2차 +3.54 dB 강했다.
- **판단과 한계** 기존 조합을 직접 넣어도 역전이 재현된다. 고출력 저하는 OCP에 민감했고 +8은 PA 조합에 민감했다. 0x08E7 실측은 새 직접 제어 앱에만 해당한다. 기존 앱의 레지스터 값은 코드와 바이너리 분석에 근거한다. 절대 dBm, 공급전류, 수신 복호율과 야외 300 m 원인은 확정하지 않는다. [결과·방법](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/C42-839C-direct.Oy3g5c/README.md).

### 2026-12-31 · C42 839C · RAK3112 출력 해석과 J10 조건부 환산

- **근거** [RAK3112 데이터시트 웹판 RF Characteristics](https://docs.rakwireless.com/product-categories/wisduo/rak3112-module/datasheet/)의 +22 dBm은 설정 가능한 최대값이다. [Semtech DS.SX1261-2.W.APP Rev 2.2, 22쪽 표 3-9](https://w2.electrodragon.com/Chip-dat/SemTech-dat/SX1262-dat/DS_SX1261_2%20V2-2.pdf#page=22)는 최고 단계 +22를 전형값으로 제시한다. TXACC 단계 정확도를 J10의 절대출력 보증으로 해석하지 않는다. [HackRF 제조사 프로젝트 답변 #1539](https://github.com/greatscottgadgets/hackrf/issues/1539)는 ADC 기준 레벨의 절대 환산에 교정이 필요하다고 설명한다.
- **기존 데이터 재분석** 동일한 수신 경로와 선형 응답을 가정한다. 고출력 기준은 17-direct B의 22 요청 CW 4/7/22, 140 mA, −19.34615 dBFS이고 최초 60 mA 결과가 아니다. A의 8 요청 LoRa는 −33.38942 dBFS, D는 −29.84423 dBFS라서 J10 기준값에서 각각 14.04327, 10.49808 dB 낮다. A의 8 요청 CW도 14.01308 dB 낮다. 1차 5개 회차의 A LoRa와 B 22 CW 차이는 −14.082~−14.054 dB. 고정 PA C의 0→4/8/12/16 증가량은 +4.17/8.10/11.94/16.02 dB였다.
- **판단** B 22 요청이 실제 J10에서 +22라면 A +7.96, D +11.50 dBm으로 추정한다. +20이라면 A +5.96, D +9.50이다. 가정별 예시이며 통계적 오차 구간이 아니다. 모듈, R69와 J10까지의 고정 손실, 측정계의 고정 오차는 상대차로 분리되지 않는다. 전도 교정 또는 같은 경로의 정상 대조 기판으로 확인하기 전에는 모듈 불량, 절대출력, 300 m의 원인과 D 채택을 확정하지 않는다. [가정별 계산표](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/C42-839C-direct.Oy3g5c/J10-scenarios.csv). 추가 송신과 펌웨어 변경 없음.

### 2026-12-31 · C42 839C · RadioLib 최적화 표의 적용 범위

- **표의 출처** [RadioLib 개발 기록 #1628](https://github.com/jgromes/RadioLib/issues/1628)과 [7.7.1 SX1262.cpp 6~42행](https://github.com/jgromes/RadioLib/blob/7.7.1/src/modules/SX126x/SX1262.cpp#L6-L42). 목표 송신 출력별 소비전류를 줄이려는 실험 기반 표다. 4와 8 요청은 paDutyCycle/hpMax/paVal 순으로 1/1/22와 4/2/13이다. [192~205행](https://github.com/jgromes/RadioLib/blob/7.7.1/src/modules/SX126x/SX1262.cpp#L192-L205)의 기본 호출은 표를 사용하며 두 번째 인수 false는 4/7 고정이다. 15번 보관본과 기존 17번의 64바이트를 다시 대조했다.
- **비교** [공개 SX1262 로그](https://github.com/radiolib-org/power-tests/tree/main/logs/measure_sx1262) 11건의 중앙값 차이는 4→8에서 +3.80 dB. C42 839C의 17-direct 1차 CW는 60 mA 기존 표 −2.55 dB, 140 mA 기존 표 −2.56 dB, 140 mA 고정 PA +3.93 dB다. 우리 조건에서 이 두 행의 상대 출력 순서가 뒤집힌다. 절대 오차의 귀속, 보드 간 편차 및 주파수 의존성은 미확정이다. 전류 제한 변경은 별도 변수다. 15번 수정·추가 송신 없이 기존 기록만 비교했다.

### 2026-12-31 · C42 839C · RAK3112의 PA 1,280개 조합과 주 전원 전류

- **사용자 요청** 기존 17번 계열 시험에서 PA 조합별 전력과 소비전류를 함께 측정하고 펌웨어에서 값 또는 수신을 거를 가능성을 검토했다. 별도 esp32-test/17-lora-pa만 839C의 앱 영역에 기록·대조했다. 15번과 기존 17번 보존, NVS 변경 없음. 기존 tx_race 출력 키 없음. 과거 야외 시험 때의 설정은 확정하지 않는다.
- **제조사·실장** [Semtech DS.SX1261-2.W.APP Rev 2.2](https://w2.electrodragon.com/Chip-dat/SemTech-dat/SX1262-dat/DS_SX1261_2%20V2-2.pdf#page=81) 34, 81~82, 89쪽. Duty 0~4, hpMax 0~7, Power −9~22, deviceSel 0, paLut 1 고정. PA 부하에 따라 전력과 고조파가 달라진다. [TI INA190-Q1 SBOS871A](https://www.ti.com/lit/ds/symlink/ina190-q1.pdf#page=3) 3·27~28쪽, [경기정 BOM](C42/main-Race_I2C.csv), 기존 07-adc 확인. R117 20 mΩ×U29 A2 50 V/V, GPIO10, P16. 보드 전체 주 전원을 ADC 보정 후 1 mV/mA로 환산했다. 외부 전류계 교정 없음. 코치보트 미실장 조건을 전용하지 않는다.
- **검증** 922.50 MHz, J10, 감쇠 50 dB, HackRF 고정 이득, OCP 140 mA. 각 설정의 대기와 송신 중 192회씩 읽었다. CW 정방향·역방향 총 2,560건에 잡음 여유와 반복성 기준을 적용해 1,109개를 남겼다. 171개×7회 LoRa와 4개×24회 별도 대조. 중단된 초기 두 세션은 제외했다. 보완판의 USB 연결 감지 중단 12건은 대기 후 재측정했다. 본시험 정상 4,002건은 기준 CW 149건 포함, 최종 IDLE OFF. [측정·데이터·한계](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/C42-839C-PA.H4vCXq/README.md).
- **결과** 기존 8의 조합 4/2/13 대비 3/1/20은 별도 24회에서 신호 +0.234 dB, 주 전원 TX 중앙값 203.85→184.32 mA, 송신 증가분 중앙값 45.49→27.19 mA. 2/1/22는 +3.54 dB 및 24.96 mA 증가로 동일 출력 비교 범위를 벗어난다. 절대 전도 출력·고조파·다른 보드·거리 검증이 남았다. 15번 양산 적용을 결정하지 않았다.
- **펌웨어** common/lora/field_power.c, field_power.h, radio.cpp 143~222, field_nav.h, monitor.h, race_geo.h의 처리 조건을 대조했다. 0~3,000m 소프트웨어 거리 시험은 3,001/3,001개 통과. 채널 점유, 복호·ID·형식 거부, GPS 정체나 갱신 지연에 따른 거리 표시 중단은 구분해야 한다. 당시 양쪽 로그 없이 300 m 관측의 원인을 특정하지 않는다.

### 2026-12-31 · 839C 패킷 내부 전력과 J10 기준 보정

- **재분석** 17-lora-pa의 holdout/fft.f32와 board.csv에서 각 패킷의 약 2~6 ms와 20~24 ms 대역 전력을 선형 평균 후 비교했다. 4/2/13, OCP 140 mA 24건의 후반 변화 중앙값 −0.017 dB, 최저 −0.029 dB. 송신 증가 전류 43.53 및 60.44 mA인 두 건은 −33.532 및 −33.519 dBFS였다. R117이 측정하는 주 전원 부하로 절대 RF 출력을 역산할 수 없다. 전류 표본은 약 2.13~14.15 ms에 집중되어 있고 전원 전압 순간 변동은 측정하지 않았다. 현행 15번 common/modules/race_adc.c 93~114행의 40표본×2ms와 race_store.c 90행의 1Hz ENV 기록은 송신 동기 측정이 아니다. [96건 재분석](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/C42-839C-PA.H4vCXq/calibration/839C-burst-check.csv)
- **보정 방법 제안** [HackRF 제조사 입력 한계 −5 dBm](https://hackrf.readthedocs.io/en/latest/hackrf_one.html#maximum-input-power), [Ettus UHD 4.0.0.0 오프라인 수신 보정 원리](https://files.ettus.com/manual_archive/v4.0.0.0/html/page_power.html), LoRa Scope Analysis.swift 69~81행과 README 대조. J10을 대체한 교정 기준 신호로 동일 감쇠 경로와 수신 설정에서 비교한다. [수동 보정 계산기](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/C42-839C-PA.H4vCXq/calibration/J10.html). 이번 작업은 저장 자료 재검토와 계산기 확인에 한정했다. 실물 교정 및 추가 송신 없음.

### 2026-12-31 · C42 배터리 송신 전원과 코치보트 감도 확인 방법

- **근거** [RAK3112 제조사 웹 사양](https://docs.rakwireless.com/product-categories/wisduo/rak3112-module/datasheet/)의 Operating Conditions 및 수신 감도 항목은 VDD 3.0~3.6 V, SF7/BW250 kHz에서 −121 dBm이다. C42의 실제 감도는 별도 측정이 필요하다. [Semtech DS.SX1261-2.W.APP Rev 2.2 §13.5.4 p.102](https://w2.electrodragon.com/Chip-dat/SemTech-dat/SX1262-dat/DS_SX1261_2%20V2-2.pdf#page=102)에서 수신 모드 GetRssiInst를 확인했다. RadioLib 7.7.1 SX126x.cpp의 getRSSI(false)에 해당한다. common/lora/radio.cpp 179~222행에서 15번 채널 점유 검사와 16번 패킷 RSSI를 구분했다.
- **측정안** [C42 실제 패드 좌표](C42/pin-review/pads.csv)에서 경기정 C3.1 모듈 공급 전압과 C87.1 주 전원 전류센서 출력을 각각 2번 GND 기준으로 동시 관찰한다. J5.1 VBAT, C29.1 3V3_AON 및 J1.1 +3V3는 비교 지점이다. 충전과 USB를 분리하고 15번의 정상 패킷을 사용한다. 현행 17-lora-pa는 USB 연결이 필요하고 버전 0 시험 프레임은 16번에 유효한 위치 패킷으로 들어가지 않는다. [측정점 방향](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/C42-839C-PA.H4vCXq/calibration/C42-probes.html)
- **수신 측정안** 코치보트 J10을 50 Ω 종단하고 송신 없이 수신 중 RSSI를 부하별 비교한다. 감도 시험은 양쪽 J10 사이에 차폐된 가변 감쇠 경로를 두고 실제 송신 완료 수와 기한 내 고유 수신 수를 대조한다. +8 dBm이 실출력이라고 가정할 때 −121 dBm 입력을 만들려면 케이블 포함 129 dB 손실이 필요하다. 해당 출력과 감도는 이번 측정 결과가 아니다. 현행 16번에 무신호 기록은 없으며 보드나 펌웨어를 변경하지 않았다.

### 2026-12-31 · C42 코치보트 18번 수신 진단판

- **시험 해석** 839C의 [USB 전원 17-lora-pa 결과](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/C42-839C-PA.H4vCXq/calibration/839C-burst-check.csv) 중 4/2/13 설정 24개의 앞쪽 2~6 ms 대비 20~24 ms 차이는 −0.02877~+0.01569 dB, 중앙값 −0.01739 dB다. 이 조건에서 패킷 후반의 뚜렷한 출력 저하는 관측되지 않았다. 첫 2 ms의 과도 현상·절대 dBm·배터리 단독 공급은 이 수치로 판정하지 않는다.
- **근거** [Semtech DS.SX1261-2.W.APP Rev 2.2](https://w2.electrodragon.com/Chip-dat/SemTech-dat/SX1262-dat/DS_SX1261_2%20V2-2.pdf#page=101) 62, 101~103, 106, 111쪽의 RX 이득, GetRxBufferStatus, GetPacketStatus, GetRssiInst, GetStats, CRC 및 표준 IQ 설정을 확인했다. [코치보트 설계표](C42/main-Coach_I2C.csv)·[패드](C42/pin-review/pads.csv), 16번 radio.cpp, 17-lora-pa 진단 패턴을 대조했다.
- **구현과 한계** [18-coach-rx](../../../esp32-test/18-coach-rx/README.md)는 사용자 요청으로 별도 제작했다. 타이밍·단계·광고 전력은 진단용 선택이다. LoRa 수신 전용, GNSS UART 읽기와 CAN 수동 수신, 명시적으로 실행하는 BLE 광고를 구분한다. 무신호 시험과 실제 TxDone 기준 수신 집계는 별도다. ESP-IDF 6.1 빌드, 호스트 모의 시험과 이미지 검증을 완료했다. 실기 업로드·신호 측정·감도 검증 전이다.

### 2026-12-31 · 83C4 코치보트 18번 업로드와 안테나 연결 실측

- **사용자 조건 및 실기 확인** USB 연결, 기존 안테나 유지. SAIL-COACH-83C4 및 C42 COACH-LORA 출력과 MAC을 확인했다. [16번 앱 백업](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/C42-RX18/83C4-antenna/before18/83C4-coach16.bin) 이미지 검증 후 0x10000의 앱만 18번으로 교체했다. 461,248바이트 전체 읽기 비교, 기존 NVS·파티션 표·OTA 선택 동일 확인. 839C는 변경하지 않았다.
- **실측** 922.50 MHz, BW 250 kHz, SF7 CR 4/7, Boosted RX, BLE 초기화 및 광고 꺼짐. BASE 60초씩 2회, 각 29,999건. 순간 RSSI 중앙값 두 번 모두 −106 dBm, P95 −104 dBm, 최댓값 −100 / −103 dBm. 프리앰블, RxDone, CRC 오류, 기기 오류 모두 0. USB 호스트 연결 감지값 전환 4 / 2회, 최대 표본 간격 2.755 / 2.768 ms. ESP-IDF 6.1 esp_driver_usb_serial_jtag/src/usb_serial_jtag_connection_monitor.c의 SOF 감지에 따른 상태이며 전압 측정값이 아니다. 두 회 모두 완료했다.
- **범위** [결과와 분포](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/C42-RX18/83C4-antenna/83C4-antenna.html) · [원시 집계](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/C42-RX18/83C4-antenna/83C4-antenna-data.zip). 안테나 포함 대역 내 RSSI다. 50 Ω 종단, 내부 잡음 분리, BLE 부하 비교, 유효 패킷 감도 시험은 아직 하지 않았다.

### 2026-12-31 · 83C4 코치보트 50 Ω 종단 및 기존 안테나와의 비교

- **사용자 조건과 측정** 사용자가 50 Ω 로드 장착 후 USB 재연결을 확인했다. 최초로 읽은 보관값은 앞선 안테나 2차 기록과 4개 파일 전체가 같아서 제외했다. 18번에서 새로 직접 시작한 60초씩 2회만 종단 조건으로 사용했다. 922.50 MHz, BW 250 kHz, SF7, CR 4/7, Boosted RX, BLE 비활성, USB 연결, 기본 부하. 두 회 모두 29,999개, RSSI 중앙값 −113 dBm, P95와 최대 −112 dBm. 프리앰블, RxDone, CRC 오류, 기기 오류 0. USB 호스트 감지 전환 각각 2회, 표본 최대 간격 각각 2.768 ms, 중단 없이 완료했다. 전압은 측정하지 않았다.
- **해석** 조건별 59,998개를 선형 전력으로 평균하면 안테나 −105.61 dBm, 종단 −113.02 dBm으로 안테나 쪽이 7.41 dB 높았다. 기기 내부 RSSI의 상대 비교다. 외부 전파와 보드에서 방사된 신호의 재유입, 절대 수신 감도 영향은 미분리다. [비교 그림](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/C42-RX18/83C4-load50/83C4-comparison.html) · [네 구간 집계와 히스토그램](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/C42-RX18/83C4-load50/83C4-comparison.zip)

### 2026-12-31 · 83C4 RX18 50 Ω 종단에서 BLE 광고와 GNSS UART 부하 대조

- **사용자 요청과 조건** 50 Ω 종단 장착 후 이어서 자동 시험했다. 83C4의 [18번](../../../esp32-test/18-coach-rx/README.md)을 그대로 사용했다. 922.50 MHz, BW 250 kHz, SF7, CR 4/7, Boosted RX, USB, 순간 RSSI 약 2 ms 간격. [측정 요약과 회차별 그래프](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/C42-RX18/83C4-loads/83C4-loads.html) · [상태 로그와 전체 분포](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/C42-RX18/83C4-loads/83C4-loads.zip)
- **선별 및 계산** BLE 10회 중 6회, GNSS UART·CAN 8회 중 4회 채택. USB 감지 전환 또는 그에 따른 자동 중단 8회는 제외하고 보존했다. 총 유효 시간 107초, 기준 포함 53,466표본. 각 구간의 동작을 중간에 재확인했다. 동작과 앞뒤 기준의 순간 RSSI를 각각 선형 전력으로 환산해 평균을 비교했다. BLE 광고 0 dBm 설정, 100 ms 간격의 17초 합계에서 기준 −113.0299, 동작 −113.0329 dBm. 각 회차 변화 −0.045~+0.0492 dB. GNSS UART 읽기 14초 22,216바이트에서 −0.0111 dB, CAN 수신 대기 −0.0106 dB. 각 조건 중앙값 −113 dBm, P99 −112 dBm. 숫자는 계산값이며 절대 측정 정밀도를 나타내지 않는다.
- **범위** 종단 상태에서 광고와 UART 처리로 인한 지속적인 잡음 상승은 관측하지 못했다. GNSS 전원은 유지했다. CAN 유효 입력은 0프레임으로 트래픽 부하는 미검증이다. BLE 실연결, 2 ms보다 짧은 신호, 안테나를 통한 재유입과 패킷 감도는 별도 확인이 필요하다. 종료 시 83C4 대기 상태에서 광고 꺼짐과 오류 없음 확인. 펌웨어 변경과 LoRa 송신은 없었다.

### 2026-12-31 · 83C4 코치보트 LoRa·BLE 안테나 인접 평행 배치와 50 Ω 대조

- **사용자 확인과 시험** 사진과 설명에서 두 외장 안테나가 같은 면에 가깝게 평행 설치된 상태를 확인했다. 간격은 미측정이다. 코치보트 83C4에서 18번 펌웨어 그대로 사용. USB 연결, 922.50 MHz, BW 250 kHz, SF7, CR 4/7, Boosted RX, 약 2 ms 간격. BLE 초기화 전 각 입력 60초 × 2, 59,998표본씩. 안테나 재연결 후 평균 −104.85 dBm, 중앙값 −107, P95 −101, 최대 −96 dBm, 프리앰블 2회, 수신 완료 0회. 앞선 50 Ω 평균 −113.02 dBm 대비 +8.17 dB. 처음 안테나를 연결했을 때는 +7.41 dB. 동시 측정이 아니며 선형 전력 평균을 사용했다.
- **광고 비교** 50 Ω와 길이를 맞춰 BLE 광고 11회 중 6회, GNSS UART·CAN 9회 중 4회를 채택했다. USB 감지 변화, 무선 활동 표시, 중단 등을 포함한 제외 회차도 저장했다. 기준 포함 107초, 53,466표본. BLE 초기화를 유지하고 광고 끔 → 켬 → 끔 상태를 각 단계에서 확인했다. 0 dBm 설정, 100 ms 간격, 비연결 광고 17초의 평균 −105.5204 dBm, 앞뒤 기준 34초 −105.6545 dBm, 변화 +0.1341 dB. 회차별 −0.20~+0.39 dB, 앞뒤 기준의 절대 차이 중앙값 0.35 dB. 프리앰블이 나온 완주 2회도 포함하면 8회에서 −0.0203 dB. 50 Ω의 광고 변화 −0.0030 dB. 안테나 연결 시 GNSS UART 읽기 22,428바이트에서 −0.34 dB, CAN 수신 대기 −0.05 dB, CAN 입력 0프레임.
- **판단 범위** 이 배치에서 BLE 광고에 따른 지속적인 LoRa 채널 전력 상승은 관찰되지 않았다. 안테나 입력과 종단의 차이는 BLE 초기화 전에도 있었다. 간격 자체의 영향과 주변 전파·기기 방사 재유입은 분리되지 않았다. BLE 연결 중 데이터 전송, 짧은 간섭 및 약신호 패킷 수신 감도는 미검증이다. 종료 시 83C4 대기, 광고 꺼짐, 오류 없음. [비교 그래프](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/C42-RX18/83C4-ant-loads/83C4-antenna-vs-load.html) · [기록과 분포](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/C42-RX18/83C4-ant-loads/83C4-antenna-vs-load.zip)

### 2026-12-31 · 83C4 수신 이득과 16번 실기 백업의 패킷 길이 정정

- **제조사 근거** [Semtech SX1261/2 DS.SX1261-2.W.APP Rev 2.2, 62쪽 표 9-3](https://w2.electrodragon.com/Chip-dat/SemTech-dat/SX1262-dat/DS_SX1261_2%20V2-2.pdf#page=62)에서 0x08AC의 기본 절전 이득은 0x94, Boosted는 0x96이다. [41쪽 §6.1.3.2](https://w2.electrodragon.com/Chip-dat/SemTech-dat/SX1262-dat/DS_SX1261_2%20V2-2.pdf#page=41)는 암시적 헤더에서 양측 길이·부호율·CRC 일치를 요구한다. [RAK3112 RF Characteristics](https://docs.rakwireless.com/product-categories/wisduo/rak3112-module/datasheet/)의 SF7 BW250 감도 −121 dBm은 모듈 사양이다.
- **보드와 이득** [18번 진단](../../../esp32-test/18-coach-rx/main/radio.cpp#L128)은 초기화 때 0x08AC에 0x96을 쓰고 다시 읽어 확인한다. 불일치 시 측정을 시작할 수 없으며 83C4에서 측정 완료를 확인했다. [기존 16번 실기 백업](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/C42-RX18/83C4-antenna/before18/83C4-coach16.bin) SHA256 617af3e70776a5469cb9a9b57dd46f8d123674c9cda65249c5a006b85fc37320, 12월 28일 빌드. 0x4201671C에서 두 인자 true로 0x4203B26C를 호출하며 0x4203B27F에서 0x96을 선택하고 0x4203B291에서 0x08AC를 지정한다. RadioLib 7.7.1의 SX126x_config.cpp 399행과 SX126x_commands.cpp 148행에 대응한다. 16번에는 해당 설정값의 읽기 대조가 없어 현장 적용값은 미확인이다. 600fff4의 −65 dBm 조건은 송신 전 채널 검사에만 쓴다.
- **정정 및 한계** 18번 README의 16번과 동일하다는 설명은 최신 소스의 고정 13바이트에만 적용된다. 83C4의 기존 16번은 0x42016723에서 9바이트를 설정하며 내장 출력 문자열도 implicit=9다. [경기정 839C의 17번 교체 전 15번 백업](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/C42-839C-before-17.5RoRs5/839C-original-app.bin)은 12월 30일 빌드로 1.0.16 배포 파일 및 빌드 이미지와 일치하며 0x4201D5CB에서 13바이트를 지정한다. 이 두 백업을 한 쌍으로 복원하면 호환되지 않는다. 당시 야외 시험의 양쪽 버전과 시점은 확인되지 않아 그 결과의 원인으로 단정하지 않는다. 실기 감도는 약신호 패킷 시험 전이다. 이번 확인에서는 펌웨어 변경과 송신이 없었다.

### 2026-12-31 · 야외 시험의 9바이트 송수신 조합 재확인

- **정정** 사용자는 정상 구간에서 경기정 데이터가 계속 수신됐다고 확인했다. 직전 기록에서 서로 다른 시점의 백업본을 비교했다. 추가로 발견한 12월 30일 15시 21분 경기정 업데이트 전 백업은 12월 29일 02시 11분 빌드이며 고정 9바이트다. 코치보트 83C4의 18번 설치 전 백업도 9바이트다. [두 보드 공통 설정 600fff4](https://github.com/fetmkr/SailingAnalyzer/blob/600fff4eb79b82968a9d514e88cd8fe6e1a284fa/esp32-test/common/lora/radio.cpp#L144-L150)와 [17624a3의 길이](https://github.com/fetmkr/SailingAnalyzer/blob/17624a389b25d04bf94ea2739501cab6eba67e0e/esp32-test/common/lora/field_link.h#L6)가 모두 9바이트이고 두 커밋의 race9.h도 동일하다.
- **시점과 범위** 839C의 12월 30일 19시 15분 백업은 이미 13바이트이며 19시 51분 설치 검증된 13바이트판은 17번 설치 직전 백업과 일치한다. [후속 소스의 호환성 안내](https://github.com/fetmkr/SailingAnalyzer/blob/baf971ac16adfeaf12dbb2a137f1b173b450b82f/esp32-test/16-coach-lora/README.md#L5). 정상 수신한 야외 시험에는 이전 9바이트 쌍이 부합한다. 같은 설정으로 근거리 정상 후 수신이 끊긴 현상의 원인에서 고정 길이 불일치를 제외한다. 백업 시각을 야외 시험 시각으로 간주하지 않는다. [검증 내역과 이미지별 설정](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/C42-RX18/field-version-check/README.md). 장치 변경 없음.

### 2026-12-31 · 코치보트 감도 시험용 감쇠기 수량 정정

- **사용자 확인** 기존 장비는 최대 70 dB, 추가 장비 표기는 50V10 1724다. 앞선 50 dB는 시험 당시 설정으로 계산한다. 별도의 고정 50 dB 장비가 있다는 근거로 중복 합산하지 않는다.
- **사양과 제안** [Alan Industries V Series 사양서 2쪽](https://www.n5ese.com/Alan_50V70_50V10_Rotary_Atten_2GHz.pdf#page=2)의 50V10 표준형은 50 Ω, 0~10 dB, 1 dB 간격이다. 합계 최대 명목 80 dB다. +8 dBm 가정과 [RAK3112 SF7 BW250 명시 감도](https://docs.rakwireless.com/product-categories/wisduo/rak3112-module/datasheet/) −121 dBm을 바탕으로 목표 총손실은 약 129 dB다. 추가 60 dB 고정 감쇠와 기존 장비 60 dB, 미세 조절 9 dB로 접근할 수 있다. 케이블·어댑터 손실, 누설, 송신 전력과 감쇠량 교정은 별도다. 미구매·미측정 상태다.

### 2026-12-31 · C42 구형 9바이트 수신 중단과 재접근 시 자동 복구

- **사용자 확인** 가까이 돌아오면 전원을 재인가하지 않고 바로 수신이 복구됐다. 고정 길이 불일치 및 항상 재시작해야 풀리는 정지 현상으로는 이 관찰을 설명하기 어렵다.
- **컴퓨터 검증** [당시 송신 코드](https://github.com/fetmkr/SailingAnalyzer/blob/17624a389b25d04bf94ea2739501cab6eba67e0e/esp32-test/common/lora/radio.cpp#L165-L190)와 [코치 수신 집계](https://github.com/fetmkr/SailingAnalyzer/blob/600fff4eb79b82968a9d514e88cd8fe6e1a284fa/esp32-test/common/lora/monitor.h#L25-L85), 앱 저장소 31c54b9의 JS·Swift를 대조했다. 공통 원점과 정상 복조를 가정한 8방향 0~600 m 4,808건은 모두 표시값 일치. GPS 미확정 등 4건도 패킷은 집계했다. 60개 정상 후 7개 누락과 1개 복구 시 8초 공백이 순번 모호로 처리되어 61/61을 재현했다. 긴 공백은 누적 수신율에서 보이지 않을 수 있다. [상세 조건·로그·현장 분기](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/C42-RX18/field-version-check/check9/README.md)
- **구분** 9바이트판의 평상시 D3는 경기정 송신 함수 성공과 코치 유효 패킷 수락을 각각 표시한다. 17·18번과 다르다. [Semtech 시험 안내의 수신부 절](https://blog.semtech.com/expert-series-testing-devices-featuring-lora-how-to)에서 50 Ω 송신 종단으로 만든 약신호를 이용한 비교 방법을 확인했다. 절대 감도 측정으로 해석하지 않는다. 새 송신과 펌웨어 변경은 없었다.

### 2026-12-31 · C42 12월 29일 해상 시험 · 코치보트 앱 원본 기록에 따른 정정

- **조건 및 원본** 사용자 확인으로 해상 가시거리, 경기정 안테나 수면 위 1 m, 코치 2.5 m다. 태블릿 Sailing Monitor 12월 29일 15시 03분 KST 기록 39분 20초를 복사했다. 7,445,816바이트, SHA-256 83738ce47bea2ce0afa4f0b27cdee1f660f899806739da30bae5e3e00c89062b 일치. [위치와 노트를 제외한 수신 기록 분석](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/monitor/coach-20261229-1503/C42-sea.html). 앱만 같은 서명으로 1.0.17까지 업데이트했다. 원래 설치일 유지와 최종 앱 해시를 확인했다. 두 보드의 펌웨어, 회로와 RF 설정은 변경하지 않았다.
- **관측** 이전의 약 300 m는 실용적으로 자주 끊긴 거리다. 수신 최대 표시 거리는 715 m, 300 m 이상 표본 11개다. 8,597개 BLE 수신 요약의 수신 누계가 1,226에서 2,392로 증가했다. 첫 수신과 마지막 수신 사이 2,343초에 증가분 1,166건으로 1 Hz 목표 대비 49.8%다. 15시 10분 43초 246 m에서 15시 24분 15초 715 m까지 수신 누계 1,650의 보고 2,870건, 최대 경과 811.9초다. 코치 이후 BLE 경로만의 장기 중단으로 볼 수 없다. 직전 SNR이 −5 dB 미만이면 90개 중 42개, 0 dB 이상이면 1,008개 중 4개에서 다음 순번 누락 또는 장기 공백이 있었다. 앱 −100 dBm 8건에서 SNR 중앙값은 −8.875 dB였다.
- **송신·표시 해석** [9바이트 송신](https://github.com/fetmkr/SailingAnalyzer/blob/17624a389b25d04bf94ea2739501cab6eba67e0e/esp32-test/common/lora/radio.cpp#L155-L192)에서 송신 완료 시만 순번 증가. [코치 집계](https://github.com/fetmkr/SailingAnalyzer/blob/600fff4eb79b82968a9d514e88cd8fe6e1a284fa/esp32-test/common/lora/monitor.h#L25-L85) 기준 42개 짧은 간격의 앱 예상 누계 증가와 경과 차이가 0.29초 이내로 일치했고 76건이 수신에서 빠졌다. 8초 이상 공백 7곳에서 1 Hz 기준 나머지 1,101건의 송신 여부는 판정 불가. [국내 USN 기술기준 8조 4항의 송신 전 신호감지 방식](https://www.law.go.kr/admRulLsInfoP.do?admRulSeq=2100000288352)에서 5 ms 이상, −65 dBm 이하를 규정한다. 경기정의 송신 전 감시값이며 코치의 수신 제한값과 구분한다. 당시 점유 횟수와 실제 출력은 미확인이다.
- **신호 해석** [Semtech DS.SX1261-2.W.APP Rev 2.2 101~102쪽 §13.5.3–4](https://w2.electrodragon.com/Chip-dat/SemTech-dat/SX1262-dat/DS_SX1261_2%20V2-2.pdf#page=101), [RadioLib 7.7.1 SX126x.cpp 635~650](https://github.com/jgromes/RadioLib/blob/7.7.1/src/modules/SX126x/SX126x.cpp#L635-L650)와 SX126x_commands.cpp 293~297 대조. 구판 앱은 SignalRssiPkt, 18번 패킷은 RssiPkt, 무신호 측정은 RssiInst다. 수신 후 표시값을 무신호 잡음으로 단정하지 않는다. 고이득 설정과 별개로 구판의 수신 루프에서는 resetAGC를 부르지 않는다. [RadioLib의 강한 대역 외 신호 보고](https://github.com/jgromes/RadioLib/wiki/Radio-Errata-Notes)는 해당 코치의 실증이 아니다. [수면 2경로 식 5](https://www.mdpi.com/2076-3417/9/3/443), 922.5 MHz, 출력 +8 dBm과 무손실 0 dBi 가정에서 200~300 m 미만 76개 수신 표본별 예측과 앱 값의 차이 중앙값은 약 18 dB. 송신·수신 안테나, 보트 설치, 수면, 현장 간섭 및 감도 원인은 미분리다.

### 2026-12-31 · C42 코치 16·18번 RSSI 구분과 해상 14 dB 해석 정정

- **원문** [Semtech SX1261/2 DS.SX1261-2.W.APP Rev 2.2, 2024-12, 101~102쪽 표 13-79~81](https://w2.electrodragon.com/Chip-dat/SemTech-dat/SX1262-dat/DS_SX1261_2%20V2-2.pdf#page=101) 및 [제조사 드라이버](https://github.com/Lora-net/sx126x_driver/blob/master/src/sx126x.c#L820-L840) 대조. 0x14의 상태 뒤 순서는 패킷 평균 RssiPkt, 부호 있는 SnrPkt, 역확산 후 추정 SignalRssiPkt이다. RSSI 두 항목은 각각 무부호 원시값 × −0.5 dBm, SNR은 부호 있는 8비트 × 0.25 dB다. 0x15의 RssiInst는 순간값이다.
- **실물 백업과 기록** 83C4 16번 9바이트 백업 617af3e7…에서 0x4201696b 및 0x42016972는 RSSI와 SNR을 별도로 읽는다. 0x4203ab00은 0x14의 3바이트를 순서대로 상위부터 조합하고 0x4203903f는 하위 8비트, 0x42038c17은 가운데 8비트를 사용한다. 600fff4 common/lora/monitor.h 47~48, 75~76행의 정수 dBm 반올림과 1/4 dB 전달, 안드로이드 1.0.10 APK 디코더 대조. 8,597개 BLE 보고 재생 및 RSSI·SNR 65,536가지 합성 조합에서 의도한 양자화 외 부호나 배율 차이 0건. 당시 SPI 원시값은 저장되지 않았다. 18번 main/radio.cpp 151~164행은 0x14의 첫 데이터 바이트를 패킷 RSSI로, 0x15를 무신호 관찰에 쓴다.
- **정정** 14.22 dB는 앱 RSSI −90 dBm 이하 160개 상태의 SignalRssiPkt 표시값 − SNR 중앙값 −90.625와 실내 안테나 2차 59,998개 무신호 RssiInst의 선형 전력 평균 −104.8466을 뺀 차이다. 같은 통계량, 시점, 장소 및 수신 조건이 아니다. 실제 잡음이 14 dB 상승하거나 25배가 됐다는 해석은 철회한다. 실내 안테나 1차 −105.6078 및 50 Ω 종단 −113.0164도 원본 히스토그램에서 재확인했다. 같은 수신기·전원·설치·실부하에서 경기정 송신을 끈 해상 RssiInst를 측정하기 전까지 미확인이다.
- **시험 제안** [Semtech 수신 비교 지침](https://blog.semtech.com/expert-series-testing-devices-featuring-lora-how-to)과 [ITU-R P.525-5 식 6](https://www.itu.int/dms_pubrec/itu-r/rec/p/R-REC-P.525-5-202411-I%21%21PDF-E.pdf#page=5) 참고. 송신기와 안테나 사이에 50 Ω 가변 감쇠기를 놓으면 약신호 비교가 가능하나 송신 전 감시도 같이 감쇠한다. 922.5 MHz, +8 dBm 가정, 2 m 자유공간, 0 dBi 양쪽, 70 dB 추가 시 약 −99.8 dBm이다. 감쇠 단계 추종 및 종단 대조로 우회 누설을 확인하고 절대 감도와 해상 거리 환산은 하지 않는다. 17번 PA판은 유선 전용이다. 이번 검토는 기록 대조와 계산만 수행했다. 코드·보드 변경 및 송신 없음.

<a id="c42-attenuation-fleet-v16"></a>
### 2026-12-31 · C42 원본 15번·16번, 1 m 안테나 감쇠 시험

- **사용자 조건과 정정** 839C 경기정 LoRa 송신측 감쇠기 → 안테나, 약 1 m 공중 경로 → 안테나 → 코치보트 83C4. 경기정과 코치보트 모두 BLE 광고 및 각 1대 연결, 아이폰과 mdt865에서 모의 GPS를 켜고 위치와 신호 표시를 사용자 확인했다. 모의 경로상 거리는 RF 거리가 아니다. 초기에 별도 9바이트 진단판 19·20번은 USB 상태 판정 중 기록과 송신이 각각 중단됐다. 이 표본을 원본 시험에서 제외한다. 그 중단을 운용판의 현장 장애 근거로 사용하지 않는다.
- **적용 판본** [15·16번 펌웨어 baf971a](https://github.com/fetmkr/SailingAnalyzer/tree/baf971ac16adfeaf12dbb2a137f1b173b450b82f/esp32-test)와 [Sailing Monitor 1.0.16 b497363](https://github.com/strongestweapon/lora-range-test/tree/b497363aef36210b66dc26347cf24d3b9c8c8a90/app). 빌드 소스 132개 대조, 양쪽 배포 바이너리 해시와 설치 후 읽은 앱 일치, 파티션표·NVS·OTA 쓰기 전후 일치. 아이폰은 설치 빌드 12301948 유지. 태블릿은 기존 1.0.17에서 강등이 거절되어 설치용 versionCode 17을 유지했다. 1.0.16 APK의 classes.dex와 assets 5개가 일치한다. 감쇠 단계는 USB 수동 청취로 기록했다.
- **설정과 해석** [무선 코드](https://github.com/fetmkr/SailingAnalyzer/blob/baf971ac16adfeaf12dbb2a137f1b173b450b82f/esp32-test/common/lora/radio.cpp#L140-L218)의 922.5 MHz, SF7, BW250, CR 4/7, 13바이트 암시적, CRC, 프리앰블 10, 송신 1 Hz와 25.728 ms. 기존 전력 저장값 없음, LoRa 기본 8 dBm, BLE 기본 9 dBm. [Semtech DS.SX1261-2.W.APP Rev 2.2 101~102쪽](https://w2.electrodragon.com/Chip-dat/SemTech-dat/SX1262-dat/DS_SX1261_2%20V2-2.pdf#page=101) 및 실제 RadioLib 7.7.1 getRSSI()의 신호 RSSI, getSNR()의 정상 패킷 SNR로 해석한다. RSSI 기준 절대 교정과 동시 배경 잡음 계측은 하지 않았다. 이 시험은 해상 9바이트판 재현과 다르다.

- **실측** 사용자가 각 다이얼 설정을 확인한 뒤 안정 구간의 처음 20건씩 집계했다. 원본 펌웨어는 자동 송신하며 20건을 초과한 로그는 최종 비교에서 제외했다. 순서는 30 → 50 → 70 → 60 → 40 dB다. 모의 위치가 유효하고 양쪽 BLE 연결·구독 상태를 확인한 구간에서 송신 완료 100건 중 코치보트 수신 100건을 양측 누계·3비트 순번·보고 시각으로 대조했다. 점유 보류, 누락 슬롯, 송신 오류, BLE 알림 실패 증가는 각 0건이다. RSSI 중앙값은 30 dB −31 dBm · 40 dB −44 dBm · 50 dB −50 dBm · 60 dB −47 dBm · 70 dB −48 dBm, 같은 순서 SNR 중앙값은 11 / 11.25 / 11.375 / 10.75 / 11.375 dB다. 최장 수신 간격은 1001 ms였다. 태블릿의 패킷별 표시 지연 측정은 하지 않았다.
- **판단** 50 dB에서 70 dB로 감쇠 표시가 20 dB 증가해도 수신 세기는 따라 내려가지 않았다. 시험 배치에서 안테나 외 우회 결합, 감쇠기 자체 및 배선·반사 기여는 미분리다. 절대 감도, 등가 거리 또는 해상 수신 중단 원인을 확정하지 않는다. 다음 대조는 전원을 끈 뒤 경기정 감쇠기 출력 안테나를 적합한 50 Ω 종단으로 교체하는 방법이다. 아직 수행하지 않았다. [시험 기록](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/C42-ATT-wHMFsW/field/logs-20261231-195000/report.html) · [송수신 쌍](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/C42-ATT-wHMFsW/field/logs-20261231-195000/packets.csv)
- **변환 재검토** 16번 빌드에 실제 포함된 RadioLib 7.7.1의 SX126x_commands.cpp 293~296행 및 SX126x.cpp 635~667행은 GetPacketStatus 세 번째 바이트 SignalRssiPkt에 −0.5를 곱하고 두 번째 SnrPkt에 부호를 적용해 4로 나눈다. monitor.h의 range_accept·range_encode를 앱 1.0.16 model.js의 decode(6)에 연결해 모의 GPS 표시를 켠 65,536개 합성 입력의 반올림과 부호·배율 일치를 확인했다. 실제 SPI 원시값 및 RF 경로는 이 검증 범위에 포함되지 않는다.

<a id="c42-power-40dB-839c"></a>
### 2026-12-31 · 40 dB 고정, 경기정 839C 출력 변경 대조

- **조건** 위 15번·16번 원본 및 Sailing Monitor 1.0.16을 유지했다. 사용자 확인으로 경기정 감쇠기 40 dB, 안테나 간 약 1 m, 양쪽 BLE 각 1대 연결 및 모의 GPS. 아이폰에서 경기정 LoRa만 8 → 0 → 8 dBm으로 변경했다. 0 dBm은 유효한 송신 설정이다.
- **실측** 전환 구간 제외, 각 20건씩 양쪽 USB 로그에서 순번과 누계를 대조했다. 경기정 916~935번은 RSSI 중앙값 −42 dBm, 979~998번은 −50 dBm, 1020~1039번은 −44 dBm이다. 총 60건 모두 수신했고 송신 오류·점유 보류·건너뜀·BLE 알림 실패 증가는 각 0건이다. [패킷별 기록](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/C42-ATT-wHMFsW/power/logs-20261231-200608/paired.csv) · [구간별 요약](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/C42-ATT-wHMFsW/power/logs-20261231-200608/measurements.csv)
- **해석** 8 dBm 두 구간 중앙값의 산술평균 대비 0 dBm 구간은 7 dB 낮다. 17번 유선 13바이트 시험의 [packet_summary.csv](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/C42-839C-PA.H4vCXq/packet_summary.csv)에서 15번의 RadioLib 7.7.1 PA 조합 4/2/13과 2/1/11 차이는 상대 7.335 dB였다. 이 결과는 출력 설정에 대한 상대 반응을 지지한다. 공중 수신이 감쇠기 경로인지 우회 경로인지, 절대 송신 출력, 수신 감도는 미확정이다. 사용자 확인으로 8 dBm 복귀, USB 수집 종료.

<a id="c42-839c-load40-1147"></a>
### 2026-12-31 · 839C 경기정 40 dB·50 Ω 종단 대조

- **시험 조건** 사용자가 50 Ω, 40 dB를 확인했다. 직전 요청대로 경기정의 감쇠기 출력에 안테나 대신 50 Ω 종단을 연결하고 코치보트 안테나와 약 1 m 배치 및 경기정 8 dBm 복귀 설정을 유지한 것으로 해석했다. 물리 경로와 부하 특성, 절대 출력은 별도 계측하지 않았다. 펌웨어 변경 없이 15·16번의 USB 로그를 읽었다.
- **실측** KST 20:10:01~20:10:21 기준 구간의 경기정 1147~1166번 송신 완료 20건과 코치보트 수신 20건이 누계·3비트 순번·시간별로 일치했다. RSSI 중앙값 −48 dBm, 범위 −50~−48 dBm, SNR 중앙값 11.25 dB. 송신 오류, 채널 점유 보류, 건너뛴 슬롯, 양쪽 BLE 알림 실패 증가는 각 0건이다. [20건 원본 대조](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/C42-ATT-wHMFsW/load40/logs-20261231-200959/40dB-1147.csv)
- **판단** 직전 8 dBm·40 dB 안테나 복귀 조건의 −44 dBm보다 4 dB 낮다. 종단에서도 정상 패킷이 계속 들어오는 경로가 있어 이 배치에서 감쇠기 다이얼만으로 수신 한계나 거리 환산은 곤란하다. RF 급전부, 케이블, USB 및 공통 접지, 종단과 감쇠기 기여는 미분리다. 특정 보드 결함이나 해상 장애 원인으로 확정하지 않는다.

<a id="c42-839c-direct-c58-plan"></a>
### 2026-12-31 · C42 경기정 839C · 케이블 제거 후 임시 종단 시험안

- **사용자 결정** 외부 케이블을 빼고 50 Ω을 납땜할 계획이다. 아래 위치는 시험 제안이다. 실물 작업 완료와 결과는 아직 확인 전이다.
- **프로젝트 근거** [C42 PCB](../../sailing_device_main.kicad_pcb), [RF 시트](../../sheets/main_service_options.kicad_sch), [패드 좌표](C42/pin-review/pads.csv), [경기정 기본 실장표](C42/main-Race_I2C.csv) 대조. 윗면, USB 아래 기준 C58.1 (6.55, 36.60) mm은 R69.2·J10.1·J16.1 공통 RF 노드이고 C58.2 (6.55, 35.05) mm는 GND다. R69 0 Ω 유지, C57과 J16은 비우고 J10 케이블·감쇠기·안테나를 분리한 채 C58 빈 자리 한 곳에 0603(1608) 49.9~50 Ω 칩저항으로 임시 종단한다. 양쪽 BLE 안테나는 유지한다.
- **원문과 한계** [RAK3112 데이터시트 웹판 RF 배선 지침](https://docs.rakwireless.com/product-categories/wisduo/rak3112-module/datasheet/)은 50 Ω 선로를 지정한다. [Vishay 53014, 2026-07-03, 1쪽](https://www.vishay.com/docs/53014/ch.pdf#page=1)의 CH0603 50 Ω 0.4 W는 RF용 부품 예시다. 실제 사용 저항은 미확인이다. 15번의 +8 dBm 설정으로 20건 비교 예정이며 922.5 MHz 정합은 미측정이다. J10·J16 기판 패턴, USB 및 접지 경로가 남으므로 이 시험만으로 누설 위치를 확정하지 않는다.

<a id="c42-839c-direct-c58-201635"></a>
### 2026-12-31 · C42 경기정 839C · C58에 50 Ω 종단 후 수신 대조

- **시험 조건** 사용자가 C58에 50 Ω을 납땜하고 USB 재연결을 확인했다. 위 시험안대로 경기정 외부 LoRa 케이블과 감쇠기를 분리하고 기존 8 dBm 설정을 유지한 것으로 해석했다. 재기동 후 송신 출력값과 실제 RF 출력, 위치·자세, 부하 정합은 별도 확인하지 않았다. 15·16번 펌웨어 그대로 양쪽 USB를 읽었다.
- **실측** KST 20:16:35.791~20:16:55.789, 20슬롯. 경기정 송신 20~39번과 코치보트 83C4 수신 1378~1397번이 시간대와 3비트 순번으로 모두 일치했다. RSSI 중앙값 −84 dBm(−92~−79), SNR 중앙값 10.75 dB(10~12.25), 수신 간격 998~1002 ms. 송신 오류·보류·슬롯 누락·수신 거부 0건, 양쪽 BLE 구독 유지, 알림 실패 증가 0건. [20건 대조 파일](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/C42-ATT-wHMFsW/directload/logs-20261231-201635/0dB-20.csv)에서 0dB는 외부 감쇠기 없음으로 표기했다.
- **판단** 직전 감쇠기 40 dB 및 50 Ω 종단 대비 RSSI 중앙값이 36 dB 내려갔다. 앞 10건 −88.5 dBm, 뒤 10건 −82 dBm으로 구간 내 변동이 있다. 이전과 달리 전부 fix=0으로 유효한 경기정 위치는 없었지만 LoRa 수신은 20/20이었다. 케이블·감쇠기 등 외부 배치의 영향을 의심하되 특정 경로나 해상 장애 원인은 확정하지 않는다.

<a id="c42-839c-battery-c58-201843"></a>
### 2026-12-31 · C42 경기정 839C · C58 50 Ω 유지, 경기정 USB 분리

- **조건** 사용자 요청에 따라 경기정은 배터리 전원으로 두고 코치보트 83C4 USB만 읽었다. 시작·종료 때 839C가 USB 목록에 없었다. 경기정 실제 출력·송신 누계·BLE 상태와 배치 변화는 확인하지 않았다.
- **실측** KST 20:18:43.890~20:19:02.890 코치보트의 완전한 [수신 20건](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/C42-ATT-wHMFsW/battery/logs-20261231-201843/coach20.csv). 첫 줄에 붙은 이전 1398번 부분 문자열은 제외했다. 1487~1506번, 순번과 예상 누계 연속, 수신 간격 999~1001 ms, RSSI 중앙값 −78 dBm(−79~−77), SNR 중앙값 10.75 dB(10~12.5), fix=1 20건. 코치 BLE 구독 유지, 알림 실패 증가 0건.
- **해석** USB 연결 시 −84 dBm보다 중앙값이 6 dB 높다. 이전 fix=0과 위치 데이터 상태도 다르다. 경기정 USB가 없어도 수신됐으므로 USB가 유일한 전달 경로일 수 없다. 배터리 효과·누설 위치는 미확정이다.

<a id="c42-839c-pin37-joint"></a>
### 2026-12-31 · C42 839C U1.37 접합 의심과 C58 종단 해석

- **사용자 관찰** 경기정 RAK3112 가장자리 37번 납땜이 조금 떠 보인다고 했다. 접합 불량이나 동박 박리는 아직 확인되지 않았다. 직전 두 시험의 C58 50 Ω은 기판에 붙인 저항값이다. 37번 모듈 단자에서 부하까지의 연결, 실장 상태의 RF 임피던스, 수리 여부는 별도 확인이 필요하다.
- **원문과 적용** [RAK3112 데이터시트 웹판 Internal Connections, Pin Definition 36~38, RF 배선 지침](https://docs.rakwireless.com/product-categories/wisduo/rak3112-module/datasheet/)과 [제조사 랜드](../sources/selected-parts-2026-12-06/pcb_footprint.png). 37번은 NO-IPEX형 LoRa 포트, 36·38번은 GND다. [제조사 기술지원 답변](https://forum.rakwireless.com/t/rak3112-and-radiolib/16676/2)과 [15·16 공통 초기화](../../../esp32-test/common/lora/radio.cpp#L138), [설정](../../../dinghy/firmware-rak/include/board_rak.h#L261)을 대조했다. GPIO4를 HIGH로 두고 DIO2 자동 전환을 켠다. 이 설정은 실물 스위치나 납땜 상태를 입증하지 않는다.
- **C42 확인** [PCB 9457184d](../../sailing_device_main.kicad_pcb)·[RF 회로](../../sheets/main_service_options.kicad_sch)·[경기정 표](C42/main-Race_I2C.csv)와 [제작 파일](../../SailingAnalyzer-C42-100x78-4L-fbaf7917.zip)의 F_Cu.gtl 및 In1_Cu.g1을 대조했다. 앞면 USB 아래에서 하단 2번째 단자 U1.37 → 빈 C57.1 → R69.1 오른쪽까지 폭 0.30 mm 앞면 직결, 비아 없이 중심선 약 5.79 mm. R69 0 Ω 경유 C58.1까지 패드 중심 간 거리 합산 약 8.91 mm. C58 이후 1.85 mm에서 J10과 J16으로 갈라지고 분기점에서 각 1.45, 2.20 mm다. L2 GND 채움은 RF 중심선 731개와 ±0.15 mm 좌표 오프셋 2924개 표본에 있다. U1.36·38과 C58.2에서 가까운 접지 비아까지 중심 간격 각 약 0.90 mm로 윗면 접지 동박이 이어진다. 실물 접합과 임피던스 검증은 별개다.
- **가정과 한계** [ITU-R P.525-5 (2024-11) 본문 3쪽 식 5~6](https://www.itu.int/dms_pubrec/itu-r/rec/p/R-REC-P.525-5-202411-I%21%21PDF-E.pdf#page=5)를 적용하면 1 m, 922.5 MHz, 수신 순이득 0 dBi, 자유공간에서 손실 31.75 dB다. −78 dBm을 설명하는 수신 방향 환산 EIRP는 −46.25 dBm(약 24 nW)이다. 거리·반사·이득·RSSI 보정과 실제 출력 미확인으로 방사 실측값이나 합격 기준이 아니다.
- **진단 제안** 전원 분리 후 모듈 자체 37번 측면 금속과 R69.1 또는 C57.1 사이를 측정한다. 이 구간은 50 Ω 부하의 앞단으로 탐침 단락 저항 수준이 예상된다. 기판 패드끼리만 재면 모듈 접합은 빠진다. 패드가 온전하고 접합 불량이 확인되면 해당 핀만 보수한 뒤 인접 GND와의 납다리 및 도통을 재검사한다. [반홀 납땜 예시](https://learn.sparkfun.com/tutorials/how-to-solder-castellated-mounting-holes/all). 수리 효과는 동일한 케이블과 감쇠기를 통한 J10 전도 출력 대조로 확인한다. DC 도통이나 종단 상태의 공중 RSSI 한 수치로 모듈 불량을 판정할 수 없다.

<a id="c42-83c4-12v-reception-hypothesis"></a>
### 2026-12-31 · C42 83C4 코치보트 12 V 급전과 해상 수신 공백 재검토

- **원문 및 회로** [TRACO TMR 6WI 2026-04-15, 1~3쪽](https://www.tracopower.com/products/tmr6wi.pdf#page=3), [제조사 보관본 2024-02-07 3쪽](../sources/review-c10/TMR6WI.pdf#page=3), [C42 5~7·9장](../preview/main-circuits.pdf#page=9), [PCB 9457184d](../../sailing_device_main.kicad_pcb), [코치 구성](C42/main-Coach_I2C.csv). J8.2 → F1 → D5 → U20 TMR 6-2411WI(입력 9~36 V, 절연 5 V) → D13 → SYS_RAW. USB는 D8·D10으로 별도 합류한다. 공통 U8 TPS63070 → U27 → R117 → +3V3 → U1.20/21. U17은 U16 버스 측 별도 5 V다. U20 입력에는 C53·C67이 있고 독립 직렬 초크가 없다. 제조사의 EN 55032 방출 수치는 외부 필터 조건이다. 절연 결합 정전용량은 100 kHz 1 V에서 최대 50 pF로 기재돼 있다. 이 수치와 방출 조건으로 922.5 MHz 감도 저하를 산출할 수 없다.
- **실측 재분석** [12월 29일 태블릿 기록 분석](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/monitor/coach-20261229-1503/C42-sea.html)의 원본과 [17624a3 P39 인코딩 115~136행](https://github.com/fetmkr/SailingAnalyzer/blob/17624a389b25d04bf94ea2739501cab6eba67e0e/esp32-test/16-coach-lora/main/p39.h#L115-L136)을 대조했다. 15:10:43.609~15:24:15.304 KST, LoRa 누계 1650의 BLE 보고 2870개에서 패킷 경과가 0.2→811.9초로 단조 증가했다. 이 동안 BLE 전체 16028개, 그중 P39 상세 보고 2856개, 주소 35, 상태 신호 순번 102~115, 상태 신호 경과 0~59초였다. 이는 센서 원본 프레임 건수와 다르다. 본체 전체 재부팅 가능성은 낮아 보인다. RF 부분의 잡음·전압 순간 변화나 경기정 송신 상태는 이 기록으로 확정할 수 없다.
- **한계와 제안** 기존 실내 18번은 USB 연결, BLE 초기화 전 50 Ω −113.02 dBm, 안테나 −105.61/−104.85 dBm(순간 RSSI의 선형 전력 평균). 12 V 단독 비교는 미실시다. 제안은 경기정 송신을 끄고 동일 위치에서 USB 보조배터리 단독, 보트에서 분리한 12 V 배터리 단독, 실제 선상 전원 순으로 [18번 자동 60초 수집](../../../esp32-test/18-coach-rx/README.md) 후 안테나와 50 Ω을 대조하는 것이다. NMEA 데이터선과 장비 동작 조건도 분리해 기록한다. USB 동시 공급은 피한다. 같은 약신호로 16번 실부하 패킷 수신까지 확인하기 전에는 원인으로 확정하지 않는다. 회로와 펌웨어 변경 없음.

<a id="c42-839c-body-observation"></a>
### 2026-12-31 · 839C 37번 납땜 의심 정정과 실내 인체 가림 관찰

- **사용자 확인** 경기정 보드의 37번 납땜에는 문제가 없었다. 앞선 접합 불량 의심은 해소된 것으로 기록한다. 재납땜을 전제하지 않는다. 사용자가 보트에서 떨어진 실내에서 50 Ω을 달았을 때 약 −80 dBm, 두 장치 사이에 섰을 때 약 −100 dBm을 관찰했다. 후자는 사용자 관찰이며 20건 USB 기록의 중앙값이 아니다. 가림 시 외장 안테나 연결 상태와 거리, 방향, SNR, 재현성은 별도로 확인하지 않았다.
- **해석** [C42 기판](../../sailing_device_main.kicad_pcb)에서 C58은 RF와 접지 사이에 연결되고 J10과 J16의 패턴은 계속 남는다. [Analog Devices ISM RF 배선 안내, 입출력 배선 항목](https://www.analog.com/en/resources/technical-articles/avoid-pclayout-gotchas-in-ismrf-products.html)와 [ITU-R P.525-5 식 5~6](https://www.itu.int/dms_pubrec/itu-r/rec/p/R-REC-P.525-5-202411-I%21%21PDF-E.pdf#page=5). −80 dBm은 수신 전력 10 pW, 922.5 MHz·1 m·수신 순이득 0 dBi·자유공간으로 환산하면 수신 방향 EIRP 약 15 nW다. 정합 부하의 목적과 차폐는 구별한다. 총방사 전력이나 실제 누설 위치를 측정한 수치가 아니다.
- **근거와 한계** [ITU-R P.1238-12 2023-08, 본문 23쪽](https://www.itu.int/rec/R-REC-P.1238-12-202308-S/en)은 고정된 실내 무선 링크에서 가림과 반사 경로 변화에 의한 변동을 설명한다. 약 20 dB는 이번 관찰값으로 922.5 MHz 인체 손실 상수로 쓰지 않는다. 공중 전달 경로에 민감한 관찰이며 모듈 불량이나 해상 원인으로 단정하지 않는다.

<a id="c42-839c-ant-clear-203353"></a>
### 2026-12-31 · C42 839C 기본 안테나 복구, 외부 감쇠기와 사람 가림 없이 배터리 단독

- **조건** 사용자가 C58의 50 Ω 제거, 원래 안테나 연결, 감쇠기 미사용, 경기정 배터리 단독과 가림 없는 조건을 확인했다. 앱에서 약 −42 dBm을 보았다. 코치보트 83C4 USB만 읽었다. 경기정 실출력·전송 누계와 정확한 배치·거리·안테나 방향은 따로 측정하지 않았다.
- **실측** KST 20:33:53.967~20:34:12.966 [코치보트 수신 20건](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/C42-ATT-wHMFsW/ant-clear/logs-20261231-203353/coach20.csv), 누계 2068~2087 및 3비트 순번 연속, 간격 999~1001 ms, RSSI 중앙값 −40.5 dBm(−51~−35), SNR 중앙값 11 dB(10.25~11.75). 3·14번째 −42 dBm. fix=1 20건, 코치 BLE 구독 유지, 알림 실패 증가와 수신 거부 0건.
- **판단** 배터리 C58 종단 시 −78 dBm보다 37.5 dB 높다. 이전 USB·40 dB·8 dBm 설정 안테나 시험 −42/−44 dBm 대비 1.5/3.5 dB 높다. 당시 동일 감쇠기 출력의 50 Ω 종단에서도 −48 dBm이었다. 당시 우회 경로와 현재 조건의 전원·배치 차이가 분리되지 않아 두 시험의 차이로 감쇠기 손실이나 안테나 이득을 정할 수 없다. 가림 조건은 이번 20건에 포함하지 않았다.

<a id="c42-839c-ant-body-203455"></a>
### 2026-12-31 · C42 839C 기본 안테나, 두 안테나 사이에 사람 1명

- **조건** 사용자가 두 안테나 사이에 서 있다고 확인했다. 직전 기본 안테나, C58 비움, 감쇠기 없음, 경기정 배터리 단독 배치를 유지한 것으로 해석했다. USB에서 코치보트 83C4만 관측했다.
- **실측** 접속 직후 다른 메시지와 합쳐진 첫 줄을 제외한 [완전한 수신 기록 20건](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/C42-ATT-wHMFsW/ant-body/logs-20261231-203455/coach20.csv). KST 20:34:56.965~20:35:15.965. 누계 2131~2150과 3비트 순번 연속, 간격 999~1001 ms. RSSI 중앙값 −45 dBm(−47~−42), SNR 중앙값 11.25 dB(10.50~11.75), 위치 유효 20건, 수신 거부 0건, BLE 구독 유지 및 알림 실패 증가 0건.
- **비교** [직전 가림 없음](#c42-839c-ant-clear-203353) 대비 RSSI 중앙값 −4.5 dB, SNR 중앙값 +0.25 dB. 앞선 C58 종단 당시 사용자 관찰과 조건이 다르다. 단일 비교로 인체 감쇠값을 고정하지 않으며, 경기정 실제 송신 누계는 별도 측정하지 않았다.

<a id="c42-839c-ant-budget-check"></a>
### 2026-12-31 · C42 839C 무가림 기준과 J10 LoRa 패킷 상대 출력 재대조

- **계산** [무가림 기록](#c42-839c-ant-clear-203353), [ITU-R P.525-5 본문 3쪽 식 5](https://www.itu.int/dms_pubrec/itu-r/rec/p/R-REC-P.525-5-202411-I%21%21PDF-E.pdf#page=5). 922.50 MHz, 1 m, 송신 +8 dBm, 양단 0 dBi, 무손실 자유공간 수신 기준 −23.75 dBm. 앱에 전달되는 신호 RSSI 중앙값 −40.5 dBm은 16.75 dB 낮다. 모두 송신부 손실로 가정하면 −8.75 dBm이지만 이는 역산 가정이며 송신 출력 실측값이 아니다.
- **별도 유선 시험 재분석** 17-lora-pa [패킷별 조합 요약](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/C42-839C-PA.H4vCXq/packet_summary.csv)에서 2/1/11 → 4/2/13 → 4/7/22의 중앙값 −40.857 → −33.548 → −19.492 dBFS, 단계 간 +7.309 및 +14.056 dB. 각 7건, OCP 140 mA. 15번 60 mA와는 다른 조건이며 17-direct에서 4/2/13만 OCP에 따른 차이 +0.004 dB를 확인했다. +8 설정만 이례적으로 16.75 dB 낮다는 근거는 부족하다. 공통 고정 손실, 배터리 조건과 실제 절대 전력은 검증하지 않았다.

<a id="c42-839c-different-tx-antennas"></a>
### 2026-12-31 · C42 839C 감쇠기 뒤 송신 안테나 구분 정정

- **사용자 확인** [감쇠기 뒤에 연결했던 안테나](#c42-power-40dB-839c)는 [감쇠기 없이 직결한 경기정 기본 안테나](#c42-839c-ant-clear-203353)와 다른 안테나다. 감쇠기 뒤 안테나의 품번·이득은 확인하지 않았다.
- **해석 정정** 40 dB 및 8 dBm 설정의 −42/−44 dBm과 기본 안테나 직결 시 −40.5 dBm은 송신 안테나, 케이블 경로와 전원 조건이 모두 다르다. 이 차이로 감쇠량·안테나 성능 차이·송신기 출력 손실을 추정하지 않는다. [40 dB 출력 종단](#c42-839c-load40-1147)에서도 −48 dBm을 수신했으므로 우회 경로도 미분리다. 기본 안테나 무가림 수치와 자유공간 가정의 차이 16.75 dB는 링크 전체에 대한 참고값이다. 기존 수신 기록과 J10 유선 상대 출력 데이터는 그대로 유지한다.

<a id="c42-839c-case-front-parallel"></a>
### 2026-12-31 · C42 839C 경기정 기본 안테나의 현재 부착면

- **사용자 확인** 현재 기본 LoRa 안테나는 케이스 앞면에 기판과 평행하게 붙어 있다. 필름과 PCB 간격, 접지면 중첩 정도와 필름 장축 방향은 미확인이다. 이전 돌출형과 측면 배치안은 현재 설치에 적용했다고 보지 않는다.
- **제조사 자료** 구매 기록상의 후보 [Molex 2111400100 AS Rev A 19~20쪽 §6.3](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/applicationspecificationspdf/211/211140/2111400100-000.pdf#page=19)는 90 × 90 mm 평행 접지면과의 거리 5·10·15·20 mm를 비교한다. 제조사 권장 최소 간격 5 mm는 해당 시험 배치 기준이다. 839C 실물의 정확한 품번은 별도 확인하지 않았다.
- **시험 제안** 필름과 수신 위치를 유지하고 분리 가능한 앞판이라면 배선 여유 내에서 본체를 뒤로 옮겨 간격 변화만 우선 대조한다. 5 cm는 이전 비교안이며 필수값이 아니다. 아직 위치 변경 후 측정 결과는 없다.

<a id="c42-839c-ant-side-204150"></a>
### 2026-12-31 · 839C 경기정 기본 LoRa 안테나 측면 이동 후 20건

- **조건** 사용자 확인으로 안테나를 측면으로 옮겼다. 기존 기본 안테나, 감쇠기 없이 경기정 배터리 단독, 무가림 상태 유지를 가정했다. 코치보트 83C4 USB만 감지했다. 필름 각도·기판 이격·정확한 거리·송신 출력 및 송신 누계는 독립 확인하지 않았다.
- **실측** 다른 메시지와 이어진 첫 줄을 제외하고 KST 20:41:51.353~20:42:10.352 [코치보트 수신 20건](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/C42-ATT-wHMFsW/ant-side/logs-20261231-204150/coach20.csv)을 대조했다. 수신 누계 2402~2421, 3비트 순번 연속, 수신 간격 19개 모두 1000 ms, RSSI 중앙값 −39 dBm(−39~−36), SNR 중앙값 11.00 dB(10.25~11.75). 위치 유효 20건, 수신 거부 0건, 코치 BLE 알림 실패 증가 0건.
- **비교** [앞면 무가림](#c42-839c-ant-clear-203353)보다 RSSI 중앙값 +1.5 dB, 관측 최솟값 +12 dB, 범위 폭 16→3 dB. SNR 중앙값은 같다. 실내 두 구간의 차이이므로 장착 위치만의 효과나 전방향 성능으로 확정하지 않는다.

<a id="c42-839c-ant-side-right90-204332"></a>
### 2026-12-31 · 839C 측면 안테나, 경기정 모듈 오른쪽 90° 회전

- **조건** 사용자가 오른쪽으로 90° 회전했다고 확인했다. 직전 측면 배치를 상대 0°로 두고 나머지 조건을 유지했다고 가정했다. 회전축·안테나 중심 위치·기울기·실제 송신 출력과 누계는 별도 확인하지 않았다. USB에서 코치보트 83C4만 감지했다.
- **실측** 연결 직후 0.35초를 제외한 KST 20:43:33.350~20:43:52.349 [코치보트 수신 20건](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/C42-ATT-wHMFsW/ant-side-right90/logs-20261231-204332/coach20.csv). 누계 2504~2523, 3비트 순번 연속, 수신 간격 999~1001 ms. RSSI 중앙값 −47.5 dBm(−51~−44), SNR 중앙값 11 dB(10.25~12.25), 위치 유효 20건, 수신 거부 0건, 코치 BLE 알림 실패 증가 0건.
- **비교** [회전 전 측면 기준](#c42-839c-ant-side-204150) 대비 RSSI 중앙값이 8.5 dB 낮았다. 두 구간의 RSSI 범위가 겹치지 않았으며 SNR 중앙값은 같았다. 실내 반사 및 위치 변화와 안테나 방향 효과는 분리되지 않았다.

<a id="c42-839c-ant-side-right180-204538"></a>
### 2026-12-31 · 839C 측면 안테나, 오른쪽 누적 180° 회전

- **조건** 사용자가 90°에서 오른쪽 90° 더 돌려 처음 기준 180°임을 확인했다. 배치와 전원 등 나머지 조건은 유지한 것으로 보았다. 코치보트 83C4 USB만 감지했다. 경기정 실제 송신 누계·출력, 회전축과 안테나 중심 위치는 독립 측정하지 않았다.
- **실측** 접속 직후 0.35초를 제외한 KST 20:45:39.346~20:45:58.346 [수신 20건](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/C42-ATT-wHMFsW/ant-side-right180/logs-20261231-204538/coach20.csv). 코치 누계 2630~2649, 3비트 순번 연속, 수신 간격 999~1001 ms. RSSI 중앙값 −40 dBm(−41~−39), SNR 중앙값 11 dB(10.25~12), 위치 유효 20건, 수신 거부 0건, 코치 BLE 알림 실패 증가 0건.
- **비교** [세 방향 비교](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/C42-ATT-wHMFsW/ant-side-right180/logs-20261231-204538/angles.csv). 180°에서 RSSI 중앙값이 90°보다 7.5 dB 높고 0°보다 1 dB 낮았다. 세 방향 모두 SNR 중앙값은 11 dB다. 실내의 해당 위치에서 관측한 차이로 방향별 안테나 이득은 확정하지 않는다.

<a id="c42-839c-ant-trial-204758"></a>
### 2026-12-31 · 839C 플렉스 안테나 상단 이동 제안 후의 관찰

- **조건** 경기정 플렉스 안테나를 케이스 밖으로 올리겠다는 말에 이은 사용자 관찰로 상단 배치를 추정했다. 실제 높이, 방향, 0° 복귀, 거리와 송신 출력은 별도로 확인하지 않았다. 코치보트 83C4 USB만 감지했다.
- **실측** 접속 직후 0.35초를 제외한 KST 20:48:00.343~20:48:19.342 [수신 20건](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/C42-ATT-wHMFsW/ant-top-trial/logs-20261231-204758/coach20.csv). 누계 2771~2790 및 3비트 순번 연속, 수신 간격 19개 모두 1000 ms. RSSI 중앙값 −41 dBm(−42~−39), SNR 중앙값 10.75 dB, 위치 유효 20건, 수신 거부 0건, 코치 BLE 알림 실패 증가 0건.
- **비교** [실내 배치별 기록](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/C42-ATT-wHMFsW/ant-top-trial/logs-20261231-204758/placements.csv). 가림 없는 앞면보다 0.5 dB, 측면 기준 0°보다 2 dB 낮다. 이 구간에서 수신 세기 개선은 보이지 않았다. 회전·위치와 실내 반사 효과를 분리하지 못해 장착 방식의 우열이나 송신 출력은 확정할 수 없다.

<a id="c42-839c-ant-rigid-205014"></a>
### 2026-12-31 · 839C 소형 경질 모노폴 대조

- **조건** 사용자가 종전 감쇠기 뒤에 사용한 작고 단단한 모노폴로 바꾸겠다고 하고 차이가 작다고 관찰했다. 소형 모노폴을 감쇠기 없이 연결한 것으로 해석했다. 실제 체결·케이블 구성·전원·출력·거리·자세와 송신 누계는 독립 확인하지 않았다. 코치보트 83C4만 USB에서 보였다.
- **실측** KST 20:50:15.461~20:50:34.460 [코치 수신 기록 20건](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/C42-ATT-wHMFsW/ant-rigid-trial/logs-20261231-205014/coach20.csv). 누계 2863~2882 및 3비트 순번 연속. 수신 간격 19개 모두 1000 ms, RSSI 중앙값 −42 dBm(−43~−41), SNR 중앙값 10.875 dB, 유효 위치 20건, 수신 거부 및 코치 BLE 알림 실패 증가 0건.
- **해석** [직전 플렉스 포함 비교](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/C42-ATT-wHMFsW/ant-rigid-trial/logs-20261231-205014/placements.csv)에서 플렉스 직전 구간보다 중앙값 1 dB 낮다. [기존 감쇠기 40 dB](#c42-power-40dB-839c) 조건과 비슷하나 [당시 출력 종단](#c42-839c-load40-1147)에서도 −48 dBm이었으며 케이블 경로와 배치가 달라 두 시험으로 감쇠기 삽입손실을 산출할 수 없다. 이 결과만으로 특정 안테나 불량, 송신 절대출력 및 코치보트 약신호 수신 감도는 판정할 수 없다.

<a id="c42-839c-j10-return-compare"></a>
### 2026-12-31 · C42 J10 접지 및 외부 경로 대조

- **회로와 제작 데이터** [C42 PCB 9457184d](../../sailing_device_main.kicad_pcb) 및 [제작 ZIP](../../SailingAnalyzer-C42-100x78-4L-fbaf7917.zip) F_Cu와 PTH 확인. J10.2 외피 패드 중심은 기판 좌상단 기준 (3.225,39.575), (6.175,39.575) mm다. 각각 (2.225,39.575), (7.175,39.575) mm의 접지 비아로 1 mm씩 연결된다. J10.1에는 J16.1로 이어지는 2.20 mm 분기가 남는다. 윗면 x=1~17, y=32~42 mm의 직선과 원호 배선은 LoRa와 GND뿐이다. [37번·L2 검토](#c42-839c-pin37-joint) 참조. 실물 J10 외피 납땜, 동축 차폐 도통, 922.5 MHz 임피던스 및 방사 위치는 미확인이다.
- **기존 시험 재검산** 각 20건 중앙값. USB 조건 40 dB 감쇠기 뒤에 안테나 −44, [외부 50 Ω](#c42-839c-load40-1147) −48, [외부 경로 제거·C58 50 Ω](#c42-839c-direct-c58-201635) −84 dBm. 배터리 조건 [C58 50 Ω](#c42-839c-battery-c58-201843) −78, [원래 안테나](#c42-839c-ant-clear-203353) −40.5 dBm. 배치와 부하가 함께 바뀌었으므로 36 dB를 케이블 자체 방사량으로 단정하지 않는다.
- **원문·해석** [TI SWRA370A 2025-12 개정 §8.1 p.30](https://www.ti.com/lit/an/swra370a/swra370a.pdf#page=30)에서는 수신 감도 시험의 감쇠기 우회 결합을 설명한다. [Lewallen, Baluns: What They Do And How They Do It, PDF p.1](https://www.arrl.org/files/file/History/History%20of%20QST%20Volume%201%20-%20Technology/AntComp1-Lewallen%281%29.pdf#page=1)은 동축 외피 바깥 전류의 방사를 설명한다. C42에서는 J10과 감쇠기 입력 사이 급전선·접지 경로가 후보이다. 아직 원인은 미확정이다.
- **미실시 제안** 전원을 끈 상태에서 839C J10에 같은 동축만 연결하고 감쇠기 앞이던 케이블 끝을 호환되는 50 Ω으로 종단한다. 안테나·감쇠기를 제외하고 83C4 배치와 두 보드 전원 조건을 유지해 20건씩 비교한다. 전원이 끊긴 839C에서 외피 양쪽과 기판 GND 사이 도통도 확인할 수 있다. 펌웨어, PCB 변경이나 새 실측 없음.

<a id="c42-839c-coax50-205840"></a>
### 2026-12-31 · 839C 동축 끝 50 Ω 직접 종단, 감쇠기 제거

- **조건** 사용자가 경기정 감쇠기를 제거하고 동축 끝에 50 Ω을 연결했다. USB에는 83C4만 보였다. 경기정 배터리 운용은 직전 맥락에 따른 추정이며 전원 종류, 실제 송신 출력과 누계, 배치·거리 및 커넥터 상태는 독립 확인하지 않았다.
- **실측** KST 20:58:41.448~20:59:00.448 [코치 수신 20건](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/C42-ATT-wHMFsW/coax-load/logs-20261231-205840/coach20.csv). 누계 168~187과 3비트 순번 연속, 간격 999~1001 ms, RSSI 중앙값 −76 dBm(−77~−75), SNR 중앙값 10.75 dB(10.25~11.5), 위치 유효 20건, 수신 거부 0, BLE 구독 유지·알림 누락 0. 코치 수신 누계는 직전 측정과 이어지지 않는다.
- **해석 정정** [각 20건 비교](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/C42-ATT-wHMFsW/coax-load/logs-20261231-205840/comparison.csv). [배터리 C58](#c42-839c-battery-c58-201843)보다 2 dB 높고, [경질 안테나 시험](#c42-839c-ant-rigid-205014)보다 34 dB, [40 dB 뒤 종단, USB](#c42-839c-load40-1147)보다 28 dB 낮다. 동축만으로 종전의 강한 우회 신호가 재현되지 않았다. 전원·장치 상태와 배치도 달라 감쇠기 자체의 결함 혹은 RF 경로 정상으로 단정하지 않는다. 후속 대조에서는 경기정 전원·두 장치 위치와 부하를 유지한 채 감쇠기 구성만 변경한다.

<a id="c42-839c-rak3112-stability"></a>
### 2026-12-31 · C42의 RAK3112 경로와 기존 송신 파형 재분석

- **제조사·사례** [RAK3112 자료의 RF Characteristics](https://docs.rakwireless.com/product-categories/wisduo/rak3112-module/datasheet/)는 KR920 지원 및 SF7 BW250 수신감도 −121 dBm을 제시한다. [제조사 포럼](https://forum.rakwireless.com/t/rak3112-and-radiolib/16676/2)과 [RAK 핀 정의 72~81행](https://github.com/RAKWireless/WisBlock/blob/d589095bdd383a4068feec8b6ff13e00366c1efe/examples/RAK3112/IDE-Patches/Arduino/WisDuo_RAK3112/pins_arduino.h#L72-L81) 기준 스위치 전원 GPIO4·DIO2 전환을 15/16과 대조했다. [미국 FCC ID 2AF6B-3112 등록 자료 2026-03-09](https://fccid.io/2AF6B-3112)는 902.3~914.9 MHz 71 mW 전도 출력 사례다. 같은 NI 실장, 922.50 MHz 출력 및 감도 시험으로 대입하지 않는다. 확인된 공개 자료에서 해당 모듈의 공통 RF 결함을 특정할 근거가 없다.
- **기존 유선 실측 재분석** 839C 17-direct의 A(4/2/13, OCP 60 mA) 두 회차 합계 10개 LoRa 패킷에서 후반−초반 −0.0237~+0.0037 dB, 중앙값 −0.0079 dB. 별도 17-PA holdout(4/2/13, 140 mA) [원본](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/C42-839C-PA.H4vCXq/holdout/fft.f32)과 joined.csv를 대조했다. 패킷마다 검출 시작 기준 2.048~24.576 ms의 잡음 차감 전력을 1.024 ms 단위로 비교했다. [24개 계산표](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/C42-ATT-wHMFsW/coax-load/839C-packet-power-review.csv)에서 각 패킷 안의 최대−최소 차이 최댓값 0.0804 dB, 양 끝 7.168 ms씩 평균한 후반−초반 중앙값 −0.0078 dB, 클리핑 0. 새 송신 없음. 시험 조건의 순간 급락은 보이지 않았다. 교정 전 절대 출력, 배터리 운용, 스위치·기판의 고정 손실이나 83C4 감도 판정은 별개다.
- **비교 조건** [구매표 1·4·5번](/Users/hojunsong/Downloads/2026-12-17T065351.csv)의 GCT CABLE 329 RF-100-A, Nearson SG1019NM-915, Molex 2111400100은 구매 기록이고 개별 시험품 표기는 미확인이다. [Nearson 외형 528 mm](https://www.digikey.fi/en/products/detail/nearson-inc/SG1019NM-915/7402746) 전체를 D로 둔 [Keysight 원거리 근사식 4쪽](https://www.keysight.com/content/dam/keysight/en/doc/gate/application-notes/Over-the-Air-Measurement-for-Imaging-Radar.pdf#page=4) 2D²/λ 값은 922.5 MHz에서 약 1.72 m다. 외형은 유효 방사부 치수와 다를 수 있다. 약 1 m 실내 RSSI만으로 안테나 또는 모듈의 손실을 산출하지 않는다. [Semtech 시험 지침](https://blog.semtech.com/expert-series-testing-devices-featuring-lora-how-to)은 기준 장비를 통한 송수신 분리 대조를 설명한다.

<a id="c42-air-1m-power-210732"></a>
### 2026-12-31 · C42 플렉스 안테나 1 m에서 경기정 LoRa 출력 설정 비교

- **사용자 조건** 839C 플렉스, 1 m, 감쇠기 없이 83C4 흰색 안테나 유지 조건. 사용자가 경기정 앱에서 0 → 4 → 8 → 0 → 8 dBm을 각각 확인했다. 첫 8에서 사람 이동, 마지막 8에서 위치 고정. USB에는 코치보트만 연결됐다. 별도의 송신 계수·전력계·정확한 안테나 자세·케이블 측정 없음. 수신 안테나 교체 시험은 사용자가 원하지 않아 하지 않았다.
- **코치 수신** 21:07:33~21:10:34 KST 중 설정별 20건. [그래프](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/C42-ATT-wHMFsW/air-power-1m/index.html) · [100개 수신 표본](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/C42-ATT-wHMFsW/air-power-1m/samples.csv). 각 구간 내 순번 연속, 간격 999~1001 ms, 수신 거부 및 BLE 드롭 0. 4 dBm 첫 줄에 과거 523번 불완전 문자열이 붙어 마지막 완전한 수신 544번부터 대조. 수신 중앙값과 범위는 차례로 −43(−44~−41), −39(−40~−39), −40(−48~−36), −46(−48~−44), −39(−39~−38) dBm이다.
- **판단** 사람 이동이 있던 세 번째 구간을 제외하고 마지막 0 → 8 구간의 수신 변화는 +7 dB. [17번 140 mA 유선 패킷](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/C42-839C-PA.H4vCXq/packet_summary.csv)의 2/1/11 → 4/2/13 변화 +7.309 dB와 유사하다. 첫 0 → 4는 +4 dB로 과거 유선 +9.854 dB와 달랐다. 0의 반복 편차 3 dB 및 전원·부하·실내 배치의 차이가 있어 4와 8의 실제 우열은 미확정이다. 고정 손실, RAK3112 내부 RF 스위치 삽입손실, J10 절대 출력, 수신감도는 미분리다. 사용자가 최종 8 dBm 복귀. 메인 코드와 펌웨어 변경 없음.

<a id="c42-839c-pa15-p39Zyt"></a>
### 2026-12-31 · C42 839C 경기정 15번 PA 표 및 140 mA 보호 적용

- **요청·구현** 17번 상대 전력 측정에서 고른 [9단계](../../../esp32-test/15-race-lora/main/race_pa.h)를 15번에 반영했다. 8은 종전 설정과 강도를 맞춘 별도 후보 3/1/20, 22는 저전류 후보 4/6/22다. [Semtech SX1261/2 Rev 2.2 p.34, 71, 81~82](https://w2.electrodragon.com/Chip-dat/SemTech-dat/SX1262-dat/DS_SX1261_2%20V2-2.pdf#page=34) 및 RadioLib 7.7.1 SX126x.cpp 54행, SX126x_config.cpp 723~739행을 대조했다. 60 mA를 되쓰는 경로를 우회해 부팅·출력 변경·복원 시 PA 명령 뒤 OCP 0x38을 쓰고 읽어 확인한다. [송신 직전](../../../esp32-test/common/lora/radio.cpp)에도 확인 실패 시 해당 송신을 건너뛴다. 보호 유지. 140 mA는 설정 한계이며 측정 소비전류가 아니다.
- **검증·설치** 앱 허용값 9개에서 모의 SPI 명령과 이전 실측표 일치. 60 mA 잔류·쓰기 실패·복구를 모의 검증했다. tests/run.sh, tests/run_hlg.sh 통과. 839C 원본 84ca2d5d를 백업하고 0x10000에 db20b95584cdf972d9867bad8a9d694265bf6886ac8e15997092a53bf46c74d1만 설치, 재읽기 및 파티션표·OTA·NVS 유지 확인. 83C4는 16번 그대로다. [설치 기록](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/C42-ATT-wHMFsW/pa15-p39Zyt/install.log)
- **관측** 21:17~21:20 USB 기록에서 사용자가 바꾼 설정을 읽었다. [양쪽 대조](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/C42-ATT-wHMFsW/pa15-p39Zyt/paired.csv)는 재부팅 이후 RX−TX=1054와 순번·보고 시각이 맞는 건만 채택했다. 모든 대조 건 OCP 0x38. [구간별 요약](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/C42-ATT-wHMFsW/pa15-p39Zyt/groups.csv) 중 22 설정 TX 154~164, 11건의 RSSI 중앙값 −26 dBm(−27~−26). 사용자 관찰 약 −24 dBm은 별도다. 이후 TX 165~172에서 설정 8 복귀를 확인했다. 20 설정은 양쪽이 맞는 1건뿐이다. 구간별 표본 수와 배치가 같지 않다. 50 Ω으로 바꿨는지는 미확인이다.
- **해석** [17번 유선 측정 대조](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/C42-ATT-wHMFsW/pa15-p39Zyt/previous-wired.csv) 8→22 후보 차이 +13.632 dB. 이는 이전 상대값이다. 15번에서 HackRF 시험을 반복하지 않았다. TX 절대전력·EIRP·수신기 감도와 스위치 고정 손실은 미확인이다. [Semtech 송수신 분리 시험법](https://blog.semtech.com/expert-series-testing-devices-featuring-lora-how-to)을 참고해 J10에서 교정된 패킷 전력과 922.5 MHz 경로 손실을 대조한다.

### C42 839C · 기존 8 dBm 설정과 공통 손실의 구별

- **비교 부품** [pSemi PE4259 DOC-03694-5, 2쪽](https://psemi.com/pdf/datasheets/pe4259ds.pdf#page=2)의 1 GHz, 3 V, 25 °C, 50 Ω 조건에서 선택 경로 삽입손실은 전형 0.35 dB, 최대 0.45 dB이며 격리도는 전형 30 dB다. 이는 동작 예시다. [RAK3112 웹 데이터시트](https://docs.rakwireless.com/product-categories/wisduo/rak3112-module/datasheet/)와 [제조사 답변](https://forum.rakwireless.com/t/rak3112-and-radiolib/16676/2)으로 GPIO4 전원과 DIO2 제어를 확인했다. RAK3112 내부 스위치의 품번과 손실값은 확인되지 않았다.
- **실측 해석** [17번 기존 설정 재현 자료](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/C42-839C-direct.Oy3g5c/README.md)에서 기존 8의 OCP 변경 효과는 LoRa +0.004 dB, CW 기준 기존 8과 140 mA의 22 간 차이는 14.01 dB다. 동일 손실은 차분에서 사라진다. 앞서 예로 든 15 dB는 가정이며 측정된 손실이 아니다. 정상 스위치의 삽입손실과 고장·전환 실패를 구분한다. J10 전도 절대 출력과 안테나 이후 경로는 별도로 확인한다. 코드·설계·실장 변경 없음.

### C42 · 코치보트 RSSI와 유선 비교, 전력 교정 기준

- **사용자 조건과 관측** 실물 감쇠기 다이얼 기준. [HackRF 수신 단계별 첫 20건](/Users/hojunsong/Documents/ChatGPT/sailing%20analyzer/output/C42-ATT-wHMFsW/hackrf-steps/sweep-summary.csv)에서 70/60/50/40 dB 순으로 −51.49/−43.345/−33.325/−23.41 dBFS였다. 앱 기록용 눈금은 70에 남았다. [코치보트 USB](</Users/hojunsong/Documents/ChatGPT/sailing analyzer/output/C42-ATT-wHMFsW/coach-wired/wired-comparison.csv>)에서 송신 설정/다이얼/중앙값은 8/60/−29, 8/70/−39, 0/70/−46이다. 사용자가 Android에서 확인한 0/50의 −28은 설정 변경 로그와도 일치하며 이 구간은 20건 고정 표본으로 세지 않았다. 0 설정에서 70→50 단계 차이는 코치 18 dB, 별도 8 설정의 HackRF 18.165 dB였다. 송신 설정값을 기준으로 한 유선 역산 차이는 평균 +23 dB다. 절대 감쇠량·RSSI·출력·우회 경로를 분리한 값이 아니다.
- **원문 대조·정정** [Semtech DS.SX1261-2.W.APP Rev 2.2, 32쪽 그림 4-9](https://w2.electrodragon.com/Chip-dat/SemTech-dat/SX1262-dat/DS_SX1261_2%20V2-2.pdf#page=32)의 0 설정은 그래프상 약 −1 dBm이다. [17번 기존 시험](</Users/hojunsong/Documents/ChatGPT/sailing analyzer/output/C42-839C-PA.H4vCXq/packet_summary.csv>)에서 C42의 0/1/12와 4/7/0의 차이는 약 0.04 dB다. 그래프값을 J10 실제 출력으로 가정할 때만 0 설정 두 점에서 평균 +24 dB가 나온다. 15쪽 표 3-2, 3-3에서 SX1262 RF 입력 동작 상한은 0 dBm, 절대최대는 +10 dBm이다. 62쪽 표 9-3과 101쪽 패킷 상태를 대조했다. 16번은 부스트, SignalRssiPkt, 18번은 RssiPkt와 RssiInst를 쓴다. [이전 20번의 30 dB 안테나 시험](</Users/hojunsong/Documents/ChatGPT/sailing analyzer/output/C42-ATT-wHMFsW/coach-wired/paired-RSSI-previous-RX20.csv>)에서 동일 패킷 41건의 SignalRssiPkt 환산값과 RssiPkt 환산값의 차이는 0 dB 15건, −1 dB 26건. 16번 배포본 dfad9532와 같은 빌드의 변환 코드 및 Android 1.0.16 디코더에 원시값 256종을 넣은 모의 시험에서 최대 반올림 차이 0.5 dB였다. 실제 수신기 절대 오차는 미확인이다.
- **판단** [Times LMR-400 2쪽](https://timesmicrowave.com/wp-content/uploads/2022/06/lmr-400-datasheet.pdf#page=2) 900 MHz 0.128 dB/m와 [Belden 8267 2쪽](https://catalog.belden.com/techdatam/8267.pdf#page=2) 1 GHz 0.262 dB/m는 예시다. 사용 케이블 품번 미확인. 케이블 손실은 수신 전력을 낮춘다. 1 m 무선과 70 dB 유선의 표시 일치만으로 안테나 불량이나 70 dB의 공중 손실을 단정하지 않는다. [Keysight 절대 레벨 시험](https://helpfiles.keysight.com/calsoft/N7813A/Help/Content/performance/absamp.htm)과 [NIST의 직류 대체법](https://www.nist.gov/publications/using-commercial-source-measure-units-traceable-rf-power-measurements)을 참고해 실제 측정 단자에서 전력을 확인한다. HackRF와 코치보트에 일괄 보정값을 적용하지 않았다. 이번 대조에서 펌웨어·앱 변경 없음.

### 2026-12-31 · C42 유선 시험 다이얼 정정과 코치보트 잡음 측정

- **사용자 정정** 직전 유선 비교에서 50 dB로 적은 조건의 다이얼이 실제 25 dB였다고 확인했다. 송신 0 dBm 설정에 코치보트 표시 −28 dBm이면 명목 계산 −25 dBm과의 차이는 −3 dB다. 앞 기록의 +23~24 dB를 RSSI 보정에 쓰지 않는다. 다른 다이얼 위치의 절대 감쇠량까지 일괄 정정하지 않는다.
- **제조사 근거** [Semtech DS.SX1261-2.W.APP Rev 2.2, §13.5.4, p.102](https://w2.electrodragon.com/Chip-dat/SemTech-dat/SX1262-dat/DS_SX1261_2%20V2-2.pdf#page=102). RX 중 GetRssiInst(0x15) 원시값 × −0.5 dBm으로 읽는다. 기존 SignalRssiPkt는 성공 패킷에 계속 쓴다.
- **구현과 시험 범위** [코치보트 16번](../../../esp32-test/16-coach-lora/README.md)과 세일링 모니터 1.0.18에 엔진 끔·켬 수동 비교를 넣었다. 922.5 MHz, BW 250 kHz, 수신 부스트를 유지하고 10초씩 읽는다. 10초와 표본 수, 패킷 검출 시 무효 처리는 프로젝트 결정이다. 빌드와 모의 입력 검증까지 마쳤다. 실기 설치 및 보트에서의 엔진 영향은 미검증이다.

### 2026-12-31 · 1초 훈련 기록과 10초 수동 측정 통합

- **사용자 결정** 수동 측정은 버튼 하나로 통일한다. 엔진 상태를 분류하지 않는다. 수신 중에도 패킷 부분만 제외한다. 1.0.19와 16번 변경분은 빌드만 하며, 앞서 설치한 1.0.18과 당시 16번은 실기에 유지한다.
- **프로젝트 적용** 앞 항목의 [Semtech Rev 2.2 p.102](https://w2.electrodragon.com/Chip-dat/SemTech-dat/SX1262-dat/DS_SX1261_2%20V2-2.pdf#page=102) 순간 RSSI를 공통 사용한다. 13바이트 25.728 ms 조건에서 DIO1 수신 이벤트 전 약 40 ms와 이후 6 ms 구간을 제외한다. 1초와 10초에 각각 최소 50개와 500개를 요구한다. 구간과 표본 수는 프로젝트 선택이며 수신기가 감지하지 못한 신호는 남을 수 있다.
- **검증 범위** 모의 수신에서는 구간에 걸친 패킷, 10초간 10회 수신, 별도 잡음 피크 유지와 표본 부족을 확인했다. 실기 측정과 엔진 영향은 미확인이다. [16번 동작 및 BLE 형식](../../../esp32-test/16-coach-lora/README.md)

### 2026-12-31 · 83C4 1초 잡음 통계 및 단일 측정 버튼 지원판 실기 설치

- **사용자 지시 갱신** 빌드만 하기로 한 뒤 코치보트, 안드로이드 태블릿, 아이폰 세 기기에 설치를 요청했다. 태블릿 1.0.19(19), 아이폰 1.0.19(12312258) 설치 후 버전을 확인했다. 경기정은 변경하지 않았다.
- **실기** 코치보트 83C4에서 기존 1.0.18 대응 이미지를 백업하고 일치 여부를 확인했다. 0x10000에 새 16번 574592바이트(SHA256 1acd0863952079014fee2f6693c7a754d2a5c4ca9f7e9fa85cc0e8434c8ec380)를 썼고 재검증까지 통과했다. NVS는 유지했다. [설치 및 부팅 기록](</Users/hojunsong/Documents/ChatGPT/sailing analyzer/output/monitor/1.0.19/deploy-83C4/boot.log>)에서 BLE 광고와 1001 ms 간격의 LoRa 패킷 두 개를 확인했다. 둘 다 패킷 RSSI −46 dBm이다. 앱과 연결된 상태의 잡음 통계 및 실기 파일 기록은 이번 확인 범위 밖이다.
