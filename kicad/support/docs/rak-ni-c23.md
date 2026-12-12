# RAK3112-9-SM-NI RF 패드 전환 — C23 / 2026-12-10

사용자가 지정한 **RAK3112-9-SM-NI (No MHF)**로 실제 회로·보드·라이브러리·PL·핀맵·주문표를 맞췄다. 이전 MHF형/패드15·37 NC는 과거 기록이다. 생산 수량은 경기정35+코치5=40대, 모듈 주문41개(여분1개)다.

## 연결과 실장

| 경로 | 회로 | 기본 실장 |
|---|---|---|
| LoRa | U1.37 → LORA_RF → R69 0Ω → J10 U.FL | R69/J10 실장; C57/C58 0402 튜닝자리 DNP |
| Wi-Fi/BLE 내장 | U1.15 → WIFI_RF → R70 0Ω → C74/L3/L4 정합 → AE2 | R70/기존 정합/칩 안테나 실장 |
| Wi-Fi/BLE 외장 선택 | U1.15 → R93 0Ω → J15 U.FL | 기본 R93/J15 DNP. 선택 시 R70 제거 |

R70과 R93을 동시에 실장하지 않는다. J15는 MHF 케이블을 받아주는 입력이 아니라 외부 안테나 출력이다. MHF4 내부 케이블은 필요 없다. LoRa 측벽 안테나 케이블은 J10의 **U.FL** 상대 커넥터에 맞춰 선정하며 케이블 상세 MPN은 아직 미선정이다. GNSS J14와는 별개다. 기존 미실장 J11/C59/C60은 삭제했다.

## 라이브러리와 PCB

U1 전용 심볼 RAK3112-9-SM-NI와 로컬 RF형 풋프린트 RAKwireless_RAK3112_RF_15x23mm를 사용한다. 두 RF 핀은 passive이며 NC 표시를 제거했다. 기존 MHF 라이브러리는 보존한다. RF형과 기존형의 44개 패드 위치·치수 일치를 확인했고, U1 배치와 GPIO 연결은 유지했다. 기존 단순 STEP는 외곽 확인용이며 상세 기구 모델이 아니다.

J10과 선택 저항/LoRa 정합 자리를 보드에 추가했다. J10 위치는 보드 좌상단 기준(36.5,2.5)mm 앞면이다. 기본 LoRa 및 Wi-Fi/BLE RF 신호 경로를 연결했다. 기본 RF 경로의 미연결은 없으며, **선택 경로 R93→J15는 아직 미배선**이다. RF 폭0.30mm는 임시 배치값이다. 실제 제조 적층 두께/유전율로50Ω을 계산하고 GND stitching·최종 케이스 정합을 검증해야 한다.

BNO 위치, BNO 뒤 GND, L2 GND/L3 power+GND 및 NMEA 절연 구리 경계는 보존했다. RF 선로와 겹치던 기존 UART/BNO SCL의10개 트랙 조각은 제거하고 재배선 대상으로 남겼다. 전체 보드는 기존부터 배선 초안이며 이번 RF 연결이 전체 라우팅 완료를 뜻하지 않는다.

## 함께 반영한 승인 사항

[C22 상세](usb-bias-sense-c22.md)의 실제 USB-C J2/CC저항·기구치수, MCP6002 B 충전 입력 감지, TP4054 CHRG 상태입력, VBAT 이름, 외부 GNSS 액티브 안테나 바이어스티 DNP를 함께 반영했다. 기존 배터리 ADC와 코치보트 절연전원 구조를 유지한다. 충전 온도 보호는 사용자 지시대로 보류한다.

## 확인 결과

- 회로221개 참조번호 / PCB215개 풋프린트 /11장 모두A4, C23.
- 승인된 RF 핀 이외 C22 연결 그룹 보존, PCB의 모든 패드 네트와 회로 일치.
- PCB 간격·교차 등 DRC error0; warning37, 미연결255개는 남음.
- 기존 U3 PAM8904E EP13 미연결 ERC1건은 해결되지 않았음.
- 현재 PDF/보드/주문 목록과 확인 보고서는 support/preview 및 support/reports/rak-ni-c23에 보관.
- FigJam 웹 원본과 펌웨어는 수정하지 않았다. 로컬 RF 연결도는 이 폴더의 rf-paths-c23.svg다.

## 구매 자료

[RAK 공식 데이터시트](https://docs.rakwireless.com/product-categories/wisduo/rak3112-module/datasheet/)는 패드15 Wi-Fi/BLE, 패드37 LoRa를 No-IPEX형에서 사용하도록 명시한다. [공식 판매 설명](https://store.rakwireless.com/products/wisduo-lora-wifi-module-rak3112)과 대조했다.

[DigiKey NI 정확 품번](https://www.digikey.com/en/products/detail/rakwireless-technology-limited/RAK3112-9-SM-NI/27692072)은 4735-RAK3112-9-SM-NICT-ND이다. DigiKey 속성란 MHF4 표기는 제조사 옵션 설명과 불일치하므로 그 속성만으로 I형으로 변경하지 않는다. 기존 I형의 JLC C51883856 재고·DigiKey85개 수량은 NI형 조달 근거에서 철회했다. 발주 시 NI 품번과 No MHF 사양으로 확인한다. 다른 JLC 수량은 2026-12-10 조회 기록이며 실시간 재고 보장은 아니다.
