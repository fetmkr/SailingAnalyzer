# RB01 W70 R1 · RF 제조사의 4층 기판 비교

**R1 검토 이력**　L2 접지는 유지한다. L3에서 3.3 V 면을 자르는 작업은 보류하고, 먼저 L4 배선의 귀환 경로와 접지 연결을 다듬는다. 이번 검토에서 원본 CAD는 변경하지 않았다.

이 문서의 비교 그림은 R1이다. 이후 R2에서 전원면을 다시 그리고 접지 비아를 추가했다. [R2 적용 결과](rf-review.md) · [R2 실배선 그림](ground.png)

## 제조사 도면에서 확인한 배치

| 원문과 도면 | 4층 기판의 구성 | W70에 적용할 점 |
|---|---|---|
| [Semtech SX1262 AN1200.40 Rev 1.1, §2.2.2, 10~12쪽 그림 7~9](https://cdn-reichelt.de/documents/datenblatt/A200/SX1262REFERENCE.pdf#page=10) | E428V03A는 L1 부품·RF, L2 RF 기준 접지, L3 제어 배선, L4 접지로 구성한다. | L1 급전선 아래 L2를 연속으로 유지한다. 이 예는 SX1262 단독 기판이다. RAK3112 내부 적층을 보여주지는 않는다. |
| [TI CC1352 SWRA629A Rev A, §2.2.4.3~5, 11~13쪽 그림 11~13](https://www.ti.com/lit/an/swra629a/swra629a.pdf#page=12) | L2는 RF 아래 접지, L3는 VDDS·VDDR과 나머지 접지, L4는 커넥터·디지털 신호와 나머지 접지다. 전원은 바이패스 커패시터 패드를 거쳐 부품 핀에 들어간다. | 뒷면 배선을 유지해야 하는 W70과 가장 비슷하다. 각 전원 영역의 폭과 경계는 W70의 부하와 배선에 맞춘다. |
| [ST AN5407 Rev 4, §11.3 그림 25, 25쪽](https://www.st.com/resource/en/application_note/an5407-optimized-rf-board-layout-for-stm32wl-series-stmicroelectronics.pdf#page=25) · [§11.6~7, 그림 28~31, 27~28쪽](https://www.st.com/resource/en/application_note/an5407-optimized-rf-board-layout-for-stm32wl-series-stmicroelectronics.pdf#page=27) | 전원면은 외곽 안쪽에서 끝낸다. 그 바깥을 접지로 감싸고, 외곽과 내부에서 각 층의 접지를 비아로 묶는다. 주요 전원은 분기해서 공급한다. | 그림 28의 예시는 L2 전원·L3 접지다. W70에서는 L2 접지를 그대로 두고 외곽 접지와 연결 방식만 참고한다. |
| [Espressif ESP32-S3 PCB Layout Design, General Guidelines](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/pcb-layout-design.html) · [RAK3112 데이터시트, RF 및 전원 설계](https://docs.rakwireless.com/product-categories/wisduo/rak3112-module/datasheet/) | Espressif는 L2를 접지 전용으로 권장한다. RAK는 안테나까지 50 Ω 선로, 전원 잡음과의 분리, 가까운 커넥터 배치를 다룬다. | 다른 칩의 예제 형상을 RAK 모듈의 필수 조건으로 해석하지 않는다. 두 웹 문서는 2026-12-31 확인본이다. |

## L3의 중앙 영역을 남기는 이유

![현재 L3와 선별한 L4 배선](l3-l4-review.png)

L3의 3.3 V는 U10.6에서 나와 U1·U12 등을 공급한다. U12.5의 1.8 V 출력이 중앙의 별도 영역을 공급한다. 3.3 V 동박이 1.8 V를 둘러싸도 전류가 그 둘레를 한 바퀴 흐른다고 볼 근거는 없다. 검토한 가이드에는 이 모양을 일률적으로 금지하는 규정이 없다. 잡음이 전원면과 접지면 사이에 공진을 일으키거나 가장자리에서 방사될 가능성은 있다. [기존 무부하 근사](rf-review.md)에서 절개 전후 두 번째 모드는 934 MHz와 936 MHz였다. 실제 방사량이나 수신 감도 개선 여부를 알려 주는 수치가 아니다.

L4와 L3 간격은 0.20 mm다. GNSS TX·RX·PPS 및 정비용 TX·RX 다섯 선이 현재 L3의 1.8 V 영역 안에 걸쳐 있다. 1.8 V 면을 줄이려면 신호 위치도 함께 검토한다. L4의 같은 층에 접지를 채워도 인접 기준면이 끊긴 곳의 귀환 경로까지 자동으로 해결되지는 않는다. [TI SBAA405B, 그림 10-5, 25쪽](https://www.ti.com/lit/an/sbaa405b/sbaa405b.pdf#page=25)

- 먼저 SD MOSI·MISO·CS가 L1과 L4를 오가는 곳에서 L2 GND와 L3 3.3 V 사이의 고주파 귀환 경로를 점검한다. [기존 표본 검사](rf-review.md)에서 전환 비아 9곳과 인근 바이패스 커패시터 중심 간 거리는 4.8~11.1 mm였다. 거리만으로 임피던스나 적합 여부를 판정하지 않는다.
- BNO_INT_N은 전원 경계를 두 번 지난다. 그림에 표시한 두 점은 왼쪽 위 기준 약 (17.75, 40.90), (19.86, 56.56) mm다. 두 버튼 입력도 경계를 지나며 실제 에지 속도에 따라 우선순위를 정한다.
- L3 외곽의 접지면은 하나로 연결돼 있고 접지 비아 47개가 이 면 안에 있다. 오른쪽 위 (69.4, 0.6) mm에서 이 면의 가장 가까운 접지 비아까지 평면 거리가 약 23.5 mm다. 비아 간격이나 허용 한계가 아니다. 이 모서리에서 상단 로고 동박과 안테나 제한 구역을 피해 비아를 보강할 수 있는지 검토한다.

## 기존 배선에 L4 접지만 추가한 시험

![현재 L4와 임시로 채운 L4](l4-review.png)

KiCad 10.0.8에서 원본 사본에 L4 GND 영역 한 개를 추가했다. 기존 L2와 같은 외곽 형상에 가장자리 여유 0.5 mm, 이격 0.25 mm, 최소 폭 0.40 mm를 시험 조건으로 썼다. [Taoglas GGBLA.125.A Rev N §7.6](../support/sources/antenna-c16/Taoglas_GGBLA.125.A_RevN.pdf#page=26)과 [Johanson 36S0021A Rev 5, 3쪽](../support/sources/antenna-c16/Johanson_2450AT18B0100001E_Rev5.pdf#page=3)을 참고한 기존 GNSS와 BLE 안테나의 동박 금지 영역을 유지했다. 풋프린트 패드 좌표와 연결, 선분·호·비아가 원본과 동일함을 대조했다.

- 채움 다각형의 합은 약 3,916 mm²로 기판 5,250 mm²의 74.6%다. 구멍 등의 면적을 별도 차감하지 않은 도형 기준이다. 접지 성능을 나타내는 백분율은 아니다.
- L4에서 구분되는 접지 동박 15곳 모두 기존 GND 비아를 통해 L2에 연결된다. 주황색 다섯 곳은 각각 비아가 하나다. 긴 부분은 반대쪽 끝에 비아를 더 넣거나 짧게 정리하는 안을 우선 검토한다. 단일 비아가 곧바로 설계 오류를 뜻하지는 않는다.
- 주황색 비아 중심은 왼쪽 위 기준 (13.25, 33.36), (18.05, 36.05), (26.08, 39.13), (24.60, 48.85), (34.70, 54.41) mm다.
- 사본에서 채움 갱신 후 DRC 위반·미연결·회로도 불일치 각각 0건이다. 전자파 방사와 수신 감도는 검증 전이다. 원본에는 별도의 L4 접지 채움이 없다.
