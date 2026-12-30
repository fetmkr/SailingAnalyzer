# RB01 P5 · 회로도 연결 찾기

페이지를 누르면 회로도 PDF의 해당 장이 열린다. U1.25는 U1의 25번 핀이다. 선으로 이어진 같은 장의 경로를 포함한 전체 연결은 [핀별 표](../../reports/raceboat/connections.csv)에 있다.

## 여러 장에 걸친 신호

| 신호 | 시트와 핀 |
|---|---|
| `BNO_INT_N` | [01 MCU·SD](raceboat.pdf#page=1) U1.34 ↔ [02 IMU](raceboat.pdf#page=2) U2.14 |
| `BNO_SCL` | [01 MCU·SD](raceboat.pdf#page=1) U1.39 ↔ [02 IMU](raceboat.pdf#page=2) R12.2, U2.19 |
| `BNO_SDA` | [01 MCU·SD](raceboat.pdf#page=1) U1.40 ↔ [02 IMU](raceboat.pdf#page=2) R13.2, U2.20 |
| `BUZZ_PWM` | [01 MCU·SD](raceboat.pdf#page=1) U1.23 ↔ [04 부저](raceboat.pdf#page=4) R26.1, U5.3 |
| `HOST_PPS_3V3` | [01 MCU·SD](raceboat.pdf#page=1) U1.18 ↔ [11 레벨 변환](raceboat.pdf#page=11) U13.14 |
| `LED_GPIO42` | [01 MCU·SD](raceboat.pdf#page=1) U1.19 ↔ [12 정비·USB](raceboat.pdf#page=12) R71.1 |
| `LORA_RF` | [01 MCU·SD](raceboat.pdf#page=1) U1.37 ↔ [09 안테나](raceboat.pdf#page=9) C42.1, R54.1 |
| `MCU_BOOT_N` | [01 MCU·SD](raceboat.pdf#page=1) R2.2, U1.24 ↔ [12 정비·USB](raceboat.pdf#page=12) R72.1 |
| `MCU_DN` | [01 MCU·SD](raceboat.pdf#page=1) U1.2 ↔ [12 정비·USB](raceboat.pdf#page=12) R65.1 |
| `MCU_DP` | [01 MCU·SD](raceboat.pdf#page=1) U1.3 ↔ [12 정비·USB](raceboat.pdf#page=12) R66.1 |
| `MCU_RESET_N` | [01 MCU·SD](raceboat.pdf#page=1) C4.1, R1.2, U1.17 ↔ [12 정비·USB](raceboat.pdf#page=12) J9.6 |
| `MCU_RX` | [01 MCU·SD](raceboat.pdf#page=1) U1.6 ↔ [12 정비·USB](raceboat.pdf#page=12) R69.1, R70.1 |
| `MCU_TX` | [01 MCU·SD](raceboat.pdf#page=1) U1.7 ↔ [12 정비·USB](raceboat.pdf#page=12) R67.1 |
| `PANEL_BUTTON2_N` | [01 MCU·SD](raceboat.pdf#page=1) U1.41 ↔ [03 버튼·상태등](raceboat.pdf#page=3) C15.1, R19.2, R20.2 |
| `PANEL_BUTTON_N` | [01 MCU·SD](raceboat.pdf#page=1) U1.27 ↔ [03 버튼·상태등](raceboat.pdf#page=3) C14.1, R17.2, R18.2 |
| `UI_SCL` | [01 MCU·SD](raceboat.pdf#page=1) U1.13 ↔ [03 버튼·상태등](raceboat.pdf#page=3) R25.2, U4.14 ↔ [08 Qwiic](raceboat.pdf#page=8) J6.4 |
| `UI_SDA` | [01 MCU·SD](raceboat.pdf#page=1) U1.12 ↔ [03 버튼·상태등](raceboat.pdf#page=3) R24.2, U4.15 ↔ [08 Qwiic](raceboat.pdf#page=8) J6.3 |
| `VBAT_ADC` | [01 MCU·SD](raceboat.pdf#page=1) U1.26 ↔ [07 전압·충전 감지](raceboat.pdf#page=7) C38.1, R50.2 |
| `WDT_DONE` | [01 MCU·SD](raceboat.pdf#page=1) U1.28 ↔ [06 전원](raceboat.pdf#page=6) R44.1, U9.4 |
| `WIFI_RF` | [01 MCU·SD](raceboat.pdf#page=1) U1.15 ↔ [09 안테나](raceboat.pdf#page=9) R55.1 |
| `BNO_RST_N` | [02 IMU](raceboat.pdf#page=2) R9.2, U2.11 ↔ [03 버튼·상태등](raceboat.pdf#page=3) U4.11 |
| `CHG_IN_N` | [03 버튼·상태등](raceboat.pdf#page=3) U4.10 ↔ [07 전압·충전 감지](raceboat.pdf#page=7) Q2.3, R52.2, TP2.1 |
| `CHRG_N` | [03 버튼·상태등](raceboat.pdf#page=3) U4.9 ↔ [07 전압·충전 감지](raceboat.pdf#page=7) R53.2 |
| `HOST_RESET_HIGH` | [03 버튼·상태등](raceboat.pdf#page=3) U4.7 ↔ [10 GNSS](raceboat.pdf#page=10) Q3.1, R59.1 |
| `CHRG_RAW_N` | [05 충전](raceboat.pdf#page=5) R32.2, U6.1 ↔ [07 전압·충전 감지](raceboat.pdf#page=7) R51.1, R53.1 |
| `SYS_RAW` | [05 충전](raceboat.pdf#page=5) C23.1, D6.1, Q1.2 ↔ [06 전원](raceboat.pdf#page=6) C25.1, C26.1, C27.1, R36.1, R41.1, U8.12, U8.13 |
| `USB_DN` | [05 충전](raceboat.pdf#page=5) J3.A7, J3.B7, U7.1, U7.6 ↔ [12 정비·USB](raceboat.pdf#page=12) R65.2 |
| `USB_DP` | [05 충전](raceboat.pdf#page=5) J3.A6, J3.B6, U7.3, U7.4 ↔ [12 정비·USB](raceboat.pdf#page=12) R66.2 |
| `VBAT` | [05 충전](raceboat.pdf#page=5) BT1.1, C22.1, J4.1, Q1.3, U6.3 ↔ [07 전압·충전 감지](raceboat.pdf#page=7) R48.1 |
| `VEXT_CHG` | [05 충전](raceboat.pdf#page=5) C21.1, D4.1, D5.1, D6.2, D7.1, D8.2, Q1.1, R33.1, U6.4 ↔ [07 전압·충전 감지](raceboat.pdf#page=7) Q2.1, R51.2 |
| `GNSS_ANT_MATCHED` | [09 안테나](raceboat.pdf#page=9) R58.2 ↔ [10 GNSS](raceboat.pdf#page=10) C54.1, R60.1 |
| `+1V8_GNSS` | [10 GNSS](raceboat.pdf#page=10) C49.1, C50.1, C51.1, C52.1, C53.1, TP3.1, U11.25, U11.27, U11.32, U12.5 ↔ [11 레벨 변환](raceboat.pdf#page=11) C57.1, R62.1, U13.3, U13.4 |
| `GNSS_CTS_1V8` | [10 GNSS](raceboat.pdf#page=10) U11.23 ↔ [11 레벨 변환](raceboat.pdf#page=11) R64.1, TP9.1 |
| `GNSS_PPS_1V8` | [10 GNSS](raceboat.pdf#page=10) U11.28 ↔ [11 레벨 변환](raceboat.pdf#page=11) R63.1, TP8.1, U13.7 |
| `GNSS_RTS_1V8` | [10 GNSS](raceboat.pdf#page=10) U11.24 ↔ [11 레벨 변환](raceboat.pdf#page=11) TP10.1 |
| `GNSS_RX_1V8` | [10 GNSS](raceboat.pdf#page=10) U11.11 ↔ [11 레벨 변환](raceboat.pdf#page=11) TP7.1, U13.8 |
| `GNSS_TX_1V8` | [10 GNSS](raceboat.pdf#page=10) U11.10 ↔ [11 레벨 변환](raceboat.pdf#page=11) R62.2, TP6.1, U13.6 |
| `HOST_RX_3V3` | [11 레벨 변환](raceboat.pdf#page=11) U13.15 ↔ [12 정비·USB](raceboat.pdf#page=12) R69.2 |
| `HOST_TX_3V3` | [11 레벨 변환](raceboat.pdf#page=11) R61.2, U13.13 ↔ [12 정비·USB](raceboat.pdf#page=12) R68.2 |

## +3V3

| 장 | 연결 핀 |
|---|---|
| [01 MCU·SD](raceboat.pdf#page=1) | C1.1, C2.1, C3.1, C5.1, C6.1, J1.4, R1.1, R2.1, R3.1, R4.1, R5.1, R6.1, R7.1, U1.20, U1.21 |
| [02 IMU](raceboat.pdf#page=2) | C7.1, C8.1, C9.1, C10.1, R8.1, R9.1, R10.1, R11.1, R12.1, R13.1, R15.2, U2.3, U2.28 |
| [03 버튼·상태등](raceboat.pdf#page=3) | C16.1, R17.1, R19.1, R24.1, R25.1, U3.5, U4.16 |
| [04 부저](raceboat.pdf#page=4) | C17.1, R28.2, R30.2, U5.12 |
| [06 전원](raceboat.pdf#page=6) | C37.1, R47.1, U10.6 |
| [07 전압·충전 감지](raceboat.pdf#page=7) | C39.1, R52.1 |
| [08 Qwiic](raceboat.pdf#page=8) | C40.1, C41.1, J6.2 |
| [10 GNSS](raceboat.pdf#page=10) | C48.1, U12.1, U12.3 |
| [11 레벨 변환](raceboat.pdf#page=11) | C58.1, R61.1, U13.2 |
| [12 정비·USB](raceboat.pdf#page=12) | J9.1 |

## GND

| 장 | 연결 핀 |
|---|---|
| [01 MCU·SD](raceboat.pdf#page=1) | C1.2, C2.2, C3.2, C4.2, C5.2, C6.2, J1.6, J1.SH, U1.14, U1.16, U1.22, U1.35, U1.36, U1.38, U1.42 |
| [02 IMU](raceboat.pdf#page=2) | C7.2, C8.2, C9.2, C10.2, C11.2, C12.2, C13.2, R14.2, R16.2, U2.2, U2.6, U2.10, U2.18, U2.25 |
| [03 버튼·상태등](raceboat.pdf#page=3) | C14.2, C15.2, C16.2, D1.1, D2.1, D3.1, J2.2, J2.4, U3.2, U4.1, U4.2, U4.3, U4.8 |
| [04 부저](raceboat.pdf#page=4) | C17.2, C20.2, R26.2, R27.2, R29.2, U5.5, U5.13 |
| [05 충전](raceboat.pdf#page=5) | BT1.2, C21.2, C22.2, C23.2, C24.2, D7.2, D9.2, J3.A1, J3.B1, J3.SH, J3.A12, J3.B12, J4.2, J5.2, R31.2, R33.2, R34.2, R35.2, U6.2, U7.2 |
| [06 전원](raceboat.pdf#page=6) | C25.2, C26.2, C27.2, C28.2, C29.2, C30.2, C31.2, C32.2, C33.2, C34.2, C35.2, C36.2, C37.2, R38.2, R40.2, R42.2, R43.2, R44.2, U8.4, U8.10, U8.15, U9.2, U10.2 |
| [07 전압·충전 감지](raceboat.pdf#page=7) | C38.2, C39.2, Q2.2, R49.2 |
| [08 Qwiic](raceboat.pdf#page=8) | C40.2, C41.2, J6.1 |
| [09 안테나](raceboat.pdf#page=9) | C42.2, C43.2, C45.2, C47.2, J7.2, L2.2, R56.2, R57.2 |
| [10 GNSS](raceboat.pdf#page=10) | C48.2, C49.2, C50.2, C51.2, C52.2, C53.2, C54.2, C55.2, Q3.2, R59.2, TP4.1, U11.1, U11.4, U11.7, U11.9, U11.21, U11.31, U12.2 |
| [11 레벨 변환](raceboat.pdf#page=11) | C57.2, C58.2, R63.2, R64.2, U13.1, U13.5, U13.10, U13.11, U13.12, U13.16 |
| [12 정비·USB](raceboat.pdf#page=12) | D10.1, J9.2 |
