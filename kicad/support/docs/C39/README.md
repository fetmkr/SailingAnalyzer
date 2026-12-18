# C39 메인 보드 · 좌우 상태등과 전원

2026-12-18 · [배치도](led-placement.png) · [회로도 13장](../../preview/main-circuits.pdf#page=13) · [PCB 원본](../../../sailing_device_main.kicad_pcb) · [핀맵](../module-pinmap.md) · [부품 선정 근거](../circuit-evidence.md)

![메인 보드 앞면의 좌우 상태등](led-placement.png)

## 좌우 표시

앞면에서 안테나가 위로 오도록 놓는다. 좌우 쌍의 중심 간격은 95 mm, 상하 간격은 6.25 mm다. 케이스에 반대 방향으로 장착하면 펌웨어에서 방향을 맞춘다.

| RMT 순번 | 부품 | 위치 | 기판 좌상단 기준 X, Y (mm) |
|---|---|---|---|
| 0 | D1 | 왼쪽 아래 | 2.50, 18.50 |
| 1 | D2 | 왼쪽 위 | 2.50, 12.25 |
| 2 | D3 | 오른쪽 위 | 97.50, 12.25 |
| 3 | D4 | 오른쪽 아래 | 97.50, 18.50 |

한 프레임은 GRB 24비트 × 4개다. 왼쪽은 0·1번, 오른쪽은 2·3번을 켠다. P17은 네 개의 공통 전원이다. D1 또는 D2의 데이터 전달이 끊기면 오른쪽도 영향을 받는다. D20은 +3V3 표시를 유지하며 경기정 D12는 충전기가 직접 구동한다.

## 전원과 딥슬립

- [3장](../../preview/main-circuits.pdf#page=3) U15 P17(20번) → LED_PWR_EN → [13장](../../preview/main-circuits.pdf#page=13) U31.2. R84 10 kΩ 풀다운을 재사용한다. SYS_RAW에서 U31과 L6로 직접 분기한다. LED_5V는 U32·D1~D4 전용이다.
- [1장](../../preview/main-circuits.pdf#page=1) U1.19 GPIO42 → R121 100 Ω → U32.2. R123 100 kΩ은 U32 입력을 LOW로 잡는다. U32.1은 GND, U32.4 → R126 100 Ω → D1.3이다. 외부 디버그 CS 사용 시 R121 대신 R74를 넣고 전원은 끈다.
- [펌웨어 예제](c39_led_sleep.h)는 U15 주소 0x20의 읽기·쓰기 콜백을 받는다. 다른 U15 작업과 같은 락을 사용한다. P16 전류 센서 등의 비트는 보존하므로 해당 기능의 절전 전환은 별도로 처리한다. 기존 C38 GPIO 홀드 함수는 그대로 이용한다.
- 초기화 시 GPIO42를 LOW로 두고 0x03의 bit 7을 먼저 0으로 기록한 다음 0x07의 bit 7을 0으로 설정한다. 점등할 때 P17을 HIGH로 설정하고 LED_5V 안정 및 리셋 시간을 확보한 뒤 첫 프레임을 전송한다.
- 잠들기 전 소등 데이터 96비트 전송을 완료한다. RMT와 GNSS UART를 정리하고 I²C는 유지한 상태에서 `c39_prepare_sleep()`을 호출한다. GPIO42 LOW를 300 µs 유지하고 P17을 끈 뒤 출력 래치와 방향을 다시 읽는다. 실패하면 슬립을 중단하고 버스를 복구한다. 기상 시 GPIO 홀드를 해제하고 점등할 때만 P17을 켠다. 이 코드는 기존 시험기 펌웨어에 연결하거나 실기에서 실행하지 않았다.

## 조립과 구매

| BNO086 | 경기정 | 코치보트 |
|---|---|---|
| I²C | [경기정 I²C](main-Race_I2C.csv) | [코치보트 I²C](main-Coach_I2C.csv) |
| UART | [경기정 UART](main-Race_UART.csv) | [코치보트 UART](main-Coach_UART.csv) |

각 예시에는 변경 전 C38의 선택 상태를 유지하고 10개 참조를 더했다. 기본 회로도에는 선택 부품을 모두 표시한다. Q6와 D13은 동시에 장착하지 않는다. 경기정은 Q6·배터리·U5, 코치보트는 D13·J17·R71·R72를 쓴다. 코치보트에서는 U5·R21·C17을 뺀다. R114는 워치독 펌웨어 확인 전 개방한다. 별도 NMEA 보드는 이전 C36을 유지한다.

| 신규 품번 | 실장 위치 | 3대 필요 | 여유 포함 구매안 |
|---|---|---:|---:|
| [TPS61023DRLR](https://www.digikey.kr/en/products/detail/texas-instruments/TPS61023DRLR/11310629) | U31 | 3 | 4 |
| [SN74AHCT1G125DBVR](https://www.digikey.kr/en/products/detail/texas-instruments/SN74AHCT1G125DBVR/376028) | U32 | 3 | 5 |
| [74438357010](https://www.digikey.kr/ko/products/detail/w%C3%BCrth-elektronik/74438357010/6833535) | L6, 1 µH | 3 | 4 |
| [ERJ-3EKF7323V](https://www.digikey.com/en/products/detail/panasonic-industry/ERJ-3EKF7323V/196469) | R124, 732 kΩ | 3 | 10 |
| [ERJ-3EKF1000V](https://www.digikey.kr/en/products/detail/panasonic-electronic-components/ERJ-3EKF1000V/196074) | R126과 기존 R121, 100 Ω | 6 | 10 |

C95·C96·C97·C98·R125는 기존 주문분을 우선 사용한다. 주문 파일에서 계산한 잔량이므로 실물과 대조한다. D1~D4는 기존 WS2812B-2020-V6를 유지한다. 구매목록은 3대분 제안이며 주문은 실행하지 않았다.

## 배치와 검증

[승압부 앞면](boost.png) · [버퍼 뒷면을 앞면 기준으로 투영](buffer.png) · [선폭](main-net-widths.csv) · [층별 트랙 길이와 비아](route-lengths.csv) · [이전 C38 기록](../C38/README.md)

기존 238개 풋프린트 중 D1~4, C91~94, R121, R123만 이동했다. 메인 CAN_TX·CAN_RX 일부는 승압부를 돌아가게 했다. RF·USB·SD·IMU 신호 트랙과 비아는 유지했다. L2는 연속 GND다. 왼쪽 가장자리 L3에 폭 0.45 mm의 LED 전원선이 지나며 그 위를 가로지르는 다른 넷의 L4 트랙은 없다. L6 아래에는 다른 신호선이나 비아가 없다. SW는 앞면 5.17 mm, FB는 앞면 3.58 mm다. D2 → D3 데이터는 합계 107.17 mm에 비아 두 개다. 좌우 이격과 기존 배선 보존을 우선했다.

- [검증 결과](verification.txt) · [DRC](main-drc.json) · [ERC](main-erc.json) · [거버 검사](main-cam.txt) · [검토용 메인 거버와 드릴](CAM-main-review-only.zip)
- KiCad 10.0.8 메인 DRC 오류·경고, 미배선, 회로도 불일치, 비활성 검사는 모두 0건이다. ERC 오류 0건, 기존 교차 접속 경고 7건과 전역 레이블 경고 3건이 유지됐다. P17 제어는 모의 레지스터로만 검사했다.
- 관통 비아 328 → 349개, 모두 0.60/0.30 mm. [기존 검사기](../C38/routing-11/check_cam.py)의 마스크 댐·비아 구멍 간격 위반은 0건이다. 제조 검토 및 실측 전이다. U31과 L6의 3D 모델은 추가하지 않았다.

## 시제품 시험

1. U31의 고전류 경로는 U29 전류 측정과 U8 저전압 차단 앞에서 분기된다. 배터리 입력에서 총전류를 측정한다. 저전압과 워치독 리셋 중 +3V3, P17, LED_5V, 배터리 전류를 함께 확인한다.
2. 전원 인가, MCU 단독 리셋 및 딥슬립 전후의 오점등과 역급전을 검사한다. 최소 배터리 전압, USB, 포고 5 V 및 코치 유선 입력에서 U31 VIN·LED_5V를 확인한다. U31은 입력이 설정값보다 높을 때 통과 동작한다.
3. 네 개 백색 점등·무선 송신·SD 기록을 겹쳐 D1과 D4 전원 최저값 및 D3 입력 파형을 측정한다. GNSS 감도와 BNO086 헤딩을 승압 및 LED 작동 전후에 비교한다. 광학 시험 전류의 단순 합을 최대전류로 쓰지 않는다.
