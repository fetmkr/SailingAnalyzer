# C15 · 버튼 직결과 GNSS PPS 재배정 · 2026-12-09

사용자 “버튼은 그렇게 바꾸자. USB로 개발하면 되니 이슈 없음. 배터리 온도는 아직 모르겠음, 간단한 솔루션 필요” 반영. 직전 미사용 입력 풀다운 승인도 적용했다. 배터리 온도 회로·충전기 교체와 Qwiic 추가 보호는 구현하지 않았다.

## 적용한 연결

| 기능 | ESP32 GPIO | RAK 패드 | 변경 |
|---|---:|---:|---|
| 버튼1 | 2 | 27 | J3/U4/R14/R13/C16 → MCU 직접 입력 |
| 버튼2 | 21 | 41 | J4/U4/R18/R17/C18 → MCU 직접 입력 |
| GNSS PPS | 41 | 18 | U14 출력. 기존GPIO21에서 이동 |
| 개발 USB | 19/20 | 2/3 | 기존J2/U21 연결 유지 |
| GNSS UART1 | 43/44 | 7/6 | 기존 핀·레벨변환 유지 |

버튼의 기존 ESD·직렬1k·100nF·10k풀업을 유지했다. U15 P04/P05에서 분리하고 INT(핀1)는 보이는 NC 표시를 붙였다. 버튼이 LOW로 눌리면 MCU가 직접 읽으며 두 RTC핀으로 EXT1 ANY_LOW wake를 사용할 수 있다. [ESP32-S3 공식 sleep 문서](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/system/sleep_modes.html), [RAK3112 핀표](https://docs.rakwireless.com/product-categories/wisduo/rak3112-module/datasheet/).

R60 10k는 기존 INT 풀업에서 P04 풀다운으로 재사용했다. R82/R83/R84 10k는 각각 P05/P16/P17을 GND로 정의한다. 기존 프로젝트 R_0603 Normal 풋프린트/심볼을 사용하며 라이브러리 치수는 변경하지 않았다. [TI TCA9535 RevF](https://www.ti.com/lit/ds/symlink/tca9535.pdf)의 미사용 포트 바이어스 지침을 따른다.

J12의8개 표면 패드는 유지한다. 3번은 **PPS_MON 관측 입력용**으로 바꾸고 R75 33Ω 기본DNP를 유지했다. GPIO41을 SPI 화면 SCK로 구동하면 PPS 출력과 충돌하므로 현재핀맵에서는 금지한다. 이잉크는 보류 상태이며 향후SPI 화면을 쓰려면 별도SCK 재배정이 필요하다. Qwiic OLED 연결9/40은 유지한다.

## USB와 펌웨어

기존Arduino 보드 정의는 USB CDC on boot/USB mode1, IDF는 `CONFIG_ESP_CONSOLE_USB_SERIAL_JTAG=y`다. GNSS는UART1 TX43/RX44였다. 평소USB 개발은 GNSS와 핀을 공유하지 않는다. J1.3/4는 GNSS가 연결된 관측용 패드이며 별도외부TX를 붙이는 독립 개발UART가 아니다. J1 BOOT/RESET 접근은 유지한다.

기존 시험기 펌웨어는 수정하지 않았다. 새PCB 포팅 때 버튼2/21·PPS41, EXT1 mask, 버튼디바운스와 SD종료 후 절전 처리를 적용해야 한다. 실제 deep-sleep wake·버스 장애·동시SD/RF 시험은 미완료다.

## 변경 범위와 검증

회로198개/PCB183개, 기존100×62mm·4층·기존180개 위치 유지, 새풀다운3개만U15근처 뒷면에 배치했다. 트랙·비아·구리채움0,11장 가로A4이며 활성시트리비전을C15로 통일했다.

`support/reports/review-c15/verification.json`은 변경대상 이외의 모든 연결 보존, PCB패드와회로 일치, 기존부품값·패키지·위치 보존, 버튼/PPS의 정확한망, ERC/DRC,11장A4,기존라이브러리/펌웨어/보류86파일 해시를 확인한다. 새간격·단락DRC0,미배선423. ERC는 기존PAM8904E EP13 미확인1건을 그대로 남긴다. 결과는 정적 검증이며 제작 승인이나 실기 검증이 아니다.

엑셀·PL·CSV·FigJam·기존연결도는 사용자 보류 지시로 갱신하지 않았다. 최신문서는module-pinmap.md/ui-can.md 및현재CAD/PDF다. 과거생성기는 현재배정을 덮어쓰므로 재실행하지 않는다.

## 남는 문제와 배터리 온도 후보

버튼은 UI/Qwiic 장애에서 독립했지만 LED·부저EN·BNO/GNSS reset은 U15/UI버스 상태에 영향을 받는다. R48/R49는 여전히QWIIC_3V3 풀업이므로 전원OFF 중U15 통신 불가다. 이번 변경이 그 전체장애격리를 해결했다고 표현하지 않는다. Qwiic 추가전류제한/ESD 확대는 사용자 의견에 따라 보류한다.

배터리 온도 방식은 아직 미정이다. 현재TP4054에는외장NTC 입력이 없다. 간단한 후보는 **TopPower TP4056 + 배터리표면NTC + 온도설정저항**이다. 온도감시로 충전을 멈추므로MCU GPIO/코드가 필요하지 않고 기존외장부하분담 구조를 활용할 가능성이 있다. 단, 핀호환교체가 아니며 새패키지·충전전류·입력전압여유·단선/단락·고온/저온임계공차를 다시 설계해야 한다. 고정온도수치나최종NTC품번은 정하지 않았다. 현재TP4054/파워패스 회로는 그대로다.

[TopPower TP4056 공식Rev2.3](https://www.toppwr.com/uploadfile/file/20241228/676f612b9f2dd.pdf)의 TEMP 동작과응용회로를 확인했다. TEMP를GND에묶으면온도감시를비활성화하므로 그러한기성모듈을온도보호완성품으로 취급하지 않는다. 온도센서를ESP32 내부온도로대체하는것도배터리온도검증을 대신하지 않는다.


## C15 엑셀·FigJam 동기화 · 2026-12-09

**2026-12-09 C15 문서 동기화 완료:** 사용자 요청으로 충전 온도 추가는 보류하고 **TP4054를 유지**했다. 현재 두 엑셀(통합 PL, 부품목록·전체핀맵)과 기존 FigJam 상세·미니멀·배치도를 C15에 맞췄다. 선정된 부품은 **확정**, 상세 품번이 남은 안테나·버튼·LED·배터리는 해당 미정 범위를 유지했다. PL82개 그룹에 현재 회로198개 참조가 중복·누락 없이 포함된다. 버튼 GPIO2/21 직결·PPS41, TMR6 절연5V→D13→SYS_RAW, MCP1792 CAN 전원·새 보호 부품, Qwiic·USB 보호·표면 패드를 반영했다. 기존 JLC 재고는12월8일 조회값이며 새 품번은 미조회다. FigJam 재열기/저장 확인 완료. CAD·라이브러리·기존 시험기 펌웨어는 변경하지 않았다. 아래 보류 표기는 각 과거 작업 시점의 이력이다.

검증 자료: `support/reports/c15-sync/workbook-verification.json`, `reference-coverage.json`. 기존 엑셀 서식·탭·고정창·비대상 셀을 보존했고, 두 파일의 수식/워크시트 순서 검사와 수정 영역 렌더 확인을 완료했다. FigJam 기존 이미지56-222도100×62mm/왼쪽CAN/183개로 교체해 저장 후 다시 확인했다.
