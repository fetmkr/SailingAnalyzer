# RB01 W70 R2 · L3 전원면과 RF 검토

[전원별 그림](power.png) · [동박 네 층](layers.png) · [배선 검사와 계산값](checks.json) · [PCB](raceboat.kicad_pcb)

**L3의 3.3 V 면은 GNSS의 1.8 V 영역을 둘러싸던 오른쪽 위를 열고 외곽 접지를 안으로 연장했다.** L2는 연속 접지로 유지했다. R1의 U10.6 공급점과 U1·U12 접속 위치는 그대로다. L3의 3.3 V, 1.8 V, SYS_RAW, GND는 각각 하나로 이어져 있다. [전원별 L3](power.png) · [R1에서 검토한 제조사 예제](layout-guides.md)

![L4 인터럽트 경로와 GND 보강](ground.png)

## 접지 비아와 신호 전환

- 기존 비아 355개는 그대로다. R2는 접지 98개와 LED_GPIO42용 2개를 추가했다. 새 비아는 양면 텐팅을 설정한 외경 0.60 mm, 홀 0.30 mm 관통형이다. SMD 패드와 드릴 가장자리는 기본 0.15 mm 이상, 마스크 확장이 큰 패드는 0.20 mm 이상으로 검사했다. RF 신호용 비아는 0개다.
- R1 시험에서 한쪽만 연결된 다섯 조각 중 세 곳에 비아를 추가했다. 좌표는 위에서 본 기판 왼쪽 위 기준 (14.65, 32.50), (19.10, 41.00), (22.90, 44.75) mm다. (26.08, 39.13)과 (34.70, 54.41) 부근의 좁은 동박은 제거하고 기존 접지 비아는 남겼다. 정비 UART 끝도 정리했다. L4 채움의 이격은 0.25 mm, 최소 폭은 0.48 mm다. 최종 12개 영역에는 각각 2~214개의 GND 비아가 있다. 모두 L2에 연결되며 고립 동박은 없다. 면적은 약 3,903 mm²로 홀 면적을 따로 빼지 않았다.
- 2.48 GHz와 가정한 상대유전율 4.15로 계산한 기판 내 파장의 1/10은 약 5.9 mm다. 여유 있는 외곽은 4.5 mm 간격을 목표로 했다. 안테나 구리 금지 영역, 우상단 로고, 좌하단 배터리 인입선과 커넥터를 우선해 전체 둘레가 이 간격을 충족하지는 않는다. L3 접지면 표본에서 가장 가까운 같은 면의 접지 비아까지 직선거리는 95백분위 16.52 → 3.94 mm, 최대 23.52 → 11.42 mm다. 최대 지점은 우상단 로고 아래다. 이 수치는 비아 사이 간격과 다르다.
- U10 측 (33.525, 46.50)에서 U1 측 (11.15, 10.55) mm까지 L3 전원 동박 가장자리로부터 1.5 mm 이상 떨어진 점끼리 이어지는지 0.025 mm 격자로 검사했다. (29.4, 37.5) 부근의 후보 비아 하나가 경로를 좁혀 제외했다. R1과 최종 R2 모두 연결된다. 면 채움 형상만 검사했으며 실제 전류 용량과 전압 강하는 별도다.
- BNO_INT_N(U2.14–U1.34)은 센서 데이터 준비 신호다. C42 경기정 펌웨어는 하강 에지에서 시각을 저장하며 가속도와 자이로를 각각 100 Hz로 요청한다. 이는 W70 실측 인터럽트 빈도가 아니다. 발생이 드물면 반복 잡음 부담이 줄어도 한 번의 전환에서 고주파 성분이 생길 수 있다. SD 클록을 우선하고 INT는 신호 비아 6개를 유지한 채 L4 길이를 75.94 → 77.73 mm로 늘려 경계 통과 두 곳을 피했다. 옆의 BNO_SCL과 BUZZ_PWM을 같이 조정했다. LED_GPIO42는 L3에 새로 들어온 접지 경계를 피해 약 6.25 mm를 L1으로 보냈다.
- BNO_INT_N, BNO_SCL·SDA, BUZZ_PWM, SD MOSI·MISO·CS의 L4 구간을 길이 방향 100점/mm, 선폭 양끝 포함 21점으로 검사했다. 자신의 신호 비아 반경 0.55 mm 이내를 제외한 표본은 모두 L3 3.3 V 영역에 있다. GNSS TX·RX·PPS와 정비 TX·RX의 L4 중심은 1.8 V 위에 있다. 두 버튼 입력은 경계를 지난다. [전체 34개 네트 중심선 및 상세 결과](checks.json)
- SD 클록과 USB는 L1이다. SD 데이터·선택 신호의 기존 층 전환 비아 9개에서 가장 가까운 3.3 V–GND 커패시터 중심까지 거리는 약 4.8~11.1 mm다. 이번 GND 비아가 L2 GND와 L3 전원 사이의 귀환까지 해결하지는 않는다. 실측이 필요하다. RF 13개 네트의 급전선 아래 L2 접지가 비는 표본은 기존 안테나 제한 구역과 일치한다.

## 도넛 형상 비교

L3의 KiCad 채움 결과에서 +3V3의 윤곽과 이격 공간을 가져와 L2를 이상적인 접지로 가정했다. 네 경우 모두 동일한 경계 조건을 썼다. 아래 값은 0.125 mm 격자에서 계산한 첫 두 비영 고유 주파수다.

| 전원면 형상 | 첫 번째 | 두 번째 |
|---|---:|---:|
| W70 R2의 +3V3 동박 | 653 MHz | 1,110 MHz |
| W70 R1의 +3V3 동박 | 860 MHz | 934 MHz |
| R1 계산에서만 GNSS 자리를 메워 비교 | 1,084 MHz | 1,231 MHz |
| R1 계산에서만 위쪽 연결 폭 1 mm를 제거 | 589 MHz | 936 MHz |

가운데를 채운 가상안은 1.8 V 전원과 해당 신호의 재배치가 필요하다. 절개 가상안은 X 38~39 mm, Y 0~21 mm에서 3.3 V만 제거했다. 두 가상안 모두 CAD에 반영하지 않았다.

2차원 평행판 모델에서 동박 경계의 법선 미분을 0으로 놓았다. 4방향 격자의 이산 라플라시안 고유값 λ와 간격 h(m)로 f = c√λ/(2πh√εr)를 계산했다. 적층의 추정 εr은 4.15다. 60 × 50 mm 직사각형의 첫 모드는 이론값과 0.25 mm 격자값이 모두 약 1,226 MHz다. W70 R1에서 0.25 / 0.20 / 0.15 / 0.125 mm로 바꾸면 두 번째 값은 928.5 / 929.2 / 934.2 / 933.7 MHz다. 같은 순서로 R2의 두 번째 값은 1099.6 / 1102.4 / 1108.7 / 1109.7 MHz다. 이 범위는 수치 격자 비교만 보여 준다.

**한계** 각 전원 간 결합, L4, 비아의 전기적 특성, 실장 소자와 디커플링, 케이스, 배터리, 손실, 잡음원 세기와 위치를 모델링하지 않았다. 1.8 V 면은 3.3 V 형상에서 제외한 영역으로만 취급했다. 계산값의 차이를 실제 감도 저하나 공진 대역폭으로 해석할 수 없다. 펌웨어의 통상 채널 922.55 MHz와 거리 시험용 922.5 MHz를 구분한다.

## 다음 검증

1. 시제품에서 U1·U12 근처 전원과 GND 사이의 임피던스 또는 전달 특성을 확인한다. 922.55 MHz, GNSS 대역과 2.4 GHz를 포함해 비교한다.
2. 외부 안테나와 측정 위치를 고정하고 송신을 끈 상태에서 SD·부저·전원 부하별로 L3 경계, U1 전원, 안테나 급전부의 근접장 스펙트럼을 비교한다. RF Explorer나 HackRF의 수신 스펙트럼만으로 전원면 임피던스를 측정할 수는 없다.
3. 같은 입력 레벨과 패킷 조건으로 수신 성공률을 확인한다. 기존 C42의 통신 거리와 이번 W70 계산 결과는 다른 판본의 자료다.

## 근거

- [TI Precision Labs, Crosstalk on PCB Layouts, 공개 PDF 20쪽](https://www.ti.com/content/dam/videos/external-videos/en-us/9/3816841626001/6307563213112.mp4/subassets/crosstalk-on-pcb-layouts-presentation-quiz.pdf#page=20)는 접지되지 않은 동박을 피하고 가늘게 뻗은 끝을 비아로 연결하는 예를 든다. [ST AN5407 Rev 4 §11.6~7, 27~28쪽](https://www.st.com/resource/en/application_note/an5407-optimized-rf-board-layout-for-stm32wl-series-stmicroelectronics.pdf#page=28)은 전원면 바깥에 접지를 두고 외곽 비아 간격을 기판 내 파장의 1/10 이내로 권한다. STM32WL 예제다.
- [TI SLLA414A 2026년 1월 개정, 8쪽 그림 3-6~8](https://www.ti.com/lit/an/slla414a/slla414a.pdf#page=8)은 기준면 분할을 피하고 같은 전위의 접지면을 비아로 잇도록 한다. 서로 다른 전원·접지 사이의 고주파 귀환에는 커패시터 경로를 검토한다. 고속 인터페이스 지침을 귀환 경로 판단에 참고했다.
- [CEVA BNO08X v1.17 §6.5.4 그림 6-10, 48쪽](https://www.ceva-ip.com/wp-content/uploads/BNO080_085-Datasheet.pdf#page=48)은 I²C에서 H_INTN으로 호스트에 데이터 준비를 알리는 동작을 설명한다. [C42 경기정 설정](/Users/hojunsong/Desktop/SailingAnalyzer/esp32-test/15-race-lora/main/plan.c#L29)과 [인터럽트 및 보고 주기 설정](/Users/hojunsong/Desktop/SailingAnalyzer/esp32-test/common/bringup/bno.c#L543)을 대조했다.

- [TI AN098, SWRA367A 4~5쪽 §3.3~3.5](https://www.ti.com/lit/an/swra367a/swra367a.pdf#page=4)에서 4층 저전력 RF 적층, 접지 연속성, 디커플링과 접지 비아를 검토했다. [ADI RF 및 혼합신호 지침, Ground Planes](https://www.analog.com/en/resources/technical-articles/pcbs-layout-guidelines-for-rf--mixedsignal.html)에서도 RF 선로 아래 연속 접지를 권장한다.
- [TI SBAA405B 24~25쪽, 그림 10-5](https://www.ti.com/lit/an/sbaa405b/sbaa405b.pdf#page=25)는 기준면 분할을 넘을 때의 귀환 경로를, [ADI AN-0971 그림 2~3](https://www.analog.com/en/resources/app-notes/an-0971.html)는 전원면 가장자리 방사를 설명한다. 해당 제품의 측정값을 W70에 적용하지 않았다.
- [Power Bus Isolation Using Power Islands in Printed Circuit Boards, IEEE TEMC 44(2), 2002년 378~380쪽](https://mst.elsevierpure.com/ws/portalfiles/portal/40011659/Power%20Bus%20Isolation%20Using%20Power%20Islands%20in%20Printed%20Circuit%20Boards.pdf#page=7)은 전원 영역 간 결합과 공진, 소자 위치와 실장 유무를 비교했다.
- [Xu 외, IEEE EMC 2000, 78쪽](https://mst.elsevierpure.com/ws/portalfiles/portal/40010181/Development%20of%20a%20Closed-Form%20Expression%20for%20the%20Input%20Impedance%20o.pdf#page=3)의 평행판 경계 조건을 참고했다. 불규칙한 W70 형상의 격자 계산은 이번 검토에서 수행했다.
