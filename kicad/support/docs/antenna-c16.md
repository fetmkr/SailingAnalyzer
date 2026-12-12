# C16 — 두 칩 안테나 선정·라이브러리·배치 (2026-12-10)

사용자 “둘 다 니 추천대로 하자. 라이브러리 만들고 배치…엑셀도 업데이트”를 반영했다. **GNSS Taoglas GGBLA.125.A / Wi-Fi·BLE Johanson 2450AT18B0100001E 확정**이다. 구매·조립·최종 정합 성능 확정은 아니다. 기존 TE/타오글라스 패치 라이브러리는 보존했다. 실제 CAD 위치는 Desktop/SailingAnalyzer/kicad이다.

## 배치와 급전

100×62mm, 4층 유지. 좌표는 PCB 좌상단 기준 mm.

|부품|위치|역할|
|---|---|---|
|AE2 Johanson|(2.6,1.7), 180°|왼쪽 위 2.4GHz 안테나; RF1, NC2(기계 납땜)|
|J15 U.FL|(15,4)|RAK WiFi MHF4에서 양 끝이 다른 MHF4↔U.FL 50Ω 케이블로 급전|
|U2 BNO086|(50,10), 유지|기존 상단 중앙. 아래 GND 유지|
|AE1 GGBLA.125.A|(91,1.95)|오른쪽 위 모서리용 제조사 패턴, RF1/FTE2/FTE3|
|U10 SE868SY-D|(75.75,20)|새 안테나 정합 영역과 겹치지 않도록 국부 이동|
|J14 U.FL|(96,28)|기존 외부 GNSS 안테나 선택 포트; 액티브 바이어스 검증 별도|

RAK3112 현 CAD는 MHF4형이다. 패드15/37은 여전히 NC이고 PCB 안테나를 패드15에 연결한 것이 아니다. J15의 케이블 길이·주문 품번·고정은 미정이다. LoRa는 기존 측벽 FPC/와이어 방향을 유지하며 이번에 추가 선정하지 않았다.

L2는 연속 시스템 GND와 NMEA 절연 GND, L3는 전원+GND. BNO 아래 구리를 비우지 않았다. 안테나 두 곳에만 전층 구리 제한을 추가했다. BLE 영역 (0,0)–(6.6,6.5), GNSS 영역 (84.2,0)–(100,10.45). F.Cu는 안테나/정합 동박만 허용하고 zone pour를 금지; 내층·뒷면에는 동박/패드/비아/선로를 금지한다. 이는 보드 rule area이며 부품 자체의 무조건적인 성능 보증이 아니다.

새 RF 선로는 아직 배선하지 않았다. 이동된 GNSS 부품과 새 안테나 영역에 걸린 기존 선로 및 연결이 끊긴 잔여 선로를 제거했다. 기존 1586개 트랙/비아 중 1348개(트랙1183/비아165)를 그대로 보존했으며, 보존한 선로의 net 변경은 없다. 위치 변경에 따라 미연결은 R1의113개에서185개로 늘었다. 설계 진행 중인 배치안이며 제조용 완성 보드가 아니다.

## 제조사 근거와 적용 범위

- [Taoglas 공식 GGBLA.125.A Rev N](https://www.taoglas.com/datasheets/GGBLA.125.A.pdf), 78쪽. §11은 80×40mm 모서리 배치 reference; 오른쪽 배치를 유지할 근거다. 2024-11 Rev L에서 모서리 예제가 추가됐고 Rev M에서 clearance를 정정했다. 이전 Rev J만 보고 중앙 전용이라고 판단하면 안 된다. 제조사 u-blox 기반 평가 사례이며 Atlas의 동일 안테나 채택 증거는 아니다.
- [Johanson 공식 Rev5](https://www.johansontechnology.com/docs/3829/Antenna-2450AT18B0100001E-Rev5.0_uMmswfC.pdf). legacy 2450AT18B100(E)와 현 품번의 대응, 6.5×6.5mm 모서리 copper clearance, p3의 land/T network 사용. [Adafruit QT Py ESP32-S3 공개 PCB](https://github.com/adafruit/Adafruit-QT-Py-ESP32-S3-PCB)의 Johanson2450AT18B100 사용은 상용 개발보드 사례다. 해당 제품의 정합값·방사 성능을 우리 보드에 복사한 것이 아니다.

GNSS 중앙 RF land6.1×2.9mm, 양측 FTE land1.35×2.9mm/중심±4.625mm. 제조사 모서리용 copper extension은 paste/mask 없는 custom copper로 별도 표현했다. 본체는10×3.2×1.5mm. BLE 본체3.2×1.6×1.3mm, solder land0.8×1.6mm/중심±1.7mm, RF1/NC2 모두 표시. 두 STEP는 명목 외곽만 모델링했고 제조 공차·금속 끝단·내부 구조를 추측해 만들지 않았다.

**Taoglas 문서 차이:** §11.14 본문은14.6×9.8mm라고 쓰지만 치수 그림의 외곽은15.30/9.95mm 및 가장자리0.35mm를 나타낸다. 이번에는 치수 그림을 기준으로 예약하고 보드 가장자리 최소0.5mm를 맞추려고 안테나를0.15mm 안쪽으로 이동했다. 최종 reserved area15.8×10.45mm. 따라서 제조사 reference의 완전 동일 복제가 아니며, 동박 형상·기판 크기·케이스·실제 유전체를 포함해 RF 검증해야 한다.

## 정합회로 — 확정품과 초기값 구분

|경로|연결 순서와 값|
|---|---|
|GNSS corner|AE1 RF → C71 10pF → C73 47pF → GNSS_ANT_MATCHED → 기존R43 선택/수신기 경로. L2 3.9nH는 안테나측 shunt, C72 4.3pF는 두 C 사이 shunt. FTE2/3는 각각R85/R86 0Ω로 GND|
|WiFi/BLE|J15 RF → C74 1.2pF → T-node → L4 3.3nH → AE2 RF. T-node에서 L3 2.7nH → GND|

GNSS MPN은 Taoglas의 Murata reference, BLE MPN은 Johanson EVB reference를 기록했다. R85/86은 Yageo 범용0402 0Ω의 구현 선택이다. 인덕터 land/model은 공식 KiCad Inductor_SMD L_0402_1005Metric normal을 프로젝트 안에 복사했다. 범용 인덕터 모델은 실제 세 품번의 상세 형상 모델이 아니다.

기존 Telit 입력 DC block C49 27pF 및 C47/C48 DNP shunt는 유지했다. C71/C73과 C49를 모두 포함한 전체 경로를 최종 정합해야 한다. 단순히 제조사 값만 넣었다고 성능이 검증된 것이 아니다. RF 선로폭은 JLC 실제4층 stackup 확정 후 계산하고, 최종 케이스에서 VNA L1/L5/2.4GHz 정합·GNSS C/N0·LoRa/WiFi/Qi/SD 동시잡음·설치방향별 패턴을 확인한다.

## 검증 및 라이브러리 기준

회로209개/PCB195개. 11장 모두 A4/C16. 기존608개 핀의 연결은 AE1.1·C47.1·R43.1의 새 정합 분리 외에 보존했다. GPIO/버스/배터리·CAN 전기 회로는 유지했다. ERC는 기존 PAM EP13 1건. DRC error0, warning3(잔여 선로 끝2/부유1.8V동박1), 미연결185. 새 RF 정합은 무배선이다.

KLC 자동 검사 원문은 reports/antenna-c16/klc에 보관한다. 의도된 프로젝트 예외: NC도 보이라는 사용자 요구(S4.6), MPN 구매 필드(S6.2), 제조사 직사각형 land/안테나 copper extension에만 paste·mask 없음(F6.3), 프로젝트 상대 STEP 경로(F9.3). 검사 지적 자체를0이라고 보고하지 않는다. CERN 인증이나 공식 라이브러리 등재가 아니다.

두 엑셀은 확정 안테나, 패키지·수량·구매/데이터시트 링크, 초기 정합값과 J15 하네스를 갱신했다. JLC 카탈로그 존재와 현재 조립 재고는 구분하며 현재 수량 미확인은0개가 아니다. 과거 재고값은 기존 날짜를 유지했다. FigJam/펌웨어/GitHub push는 이번 범위에 포함하지 않았다.

첨부 리뷰2–7은 검토 의견만 기록했고 회로 미변경. 8번 U20/C54 Design_Note는 실제 TMR6/MCP1792 회로에 맞춰 정정했다. 세부 검토는 review-c16.md.
