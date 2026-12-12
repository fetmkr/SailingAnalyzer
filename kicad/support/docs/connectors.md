# C31 커넥터와 패드

[실장 기준](C31/README.md) · [전체 핀맵](module-pinmap.md)

회로 핀 기준이다. 보드 외형과 방향은 이전 배치이며 J2는 GCT로 다시 맞춰야 한다. 커넥터 실제 극성을 측정한다.

| 참조 | 핀 | 회로망 | 용도 |
|---|---|---|---|
| J1 | 1 | +3V3 | 내부 정비 패드 · 핀4 외부 TX 금지 |
| J1 | 2 | GND | 내부 정비 패드 · 핀4 외부 TX 금지 |
| J1 | 3 | HOST_TX_3V3 | 내부 정비 패드 · 핀4 외부 TX 금지 |
| J1 | 4 | HOST_RX_3V3 | 내부 정비 패드 · 핀4 외부 TX 금지 |
| J1 | 5 | MCU_BOOT_N | 내부 정비 패드 · 핀4 외부 TX 금지 |
| J1 | 6 | MCU_RESET_N | 내부 정비 패드 · 핀4 외부 TX 금지 |
| J2 | A1 | GND | GCT USB4105-GF-A-120 · USB 2.0 |
| J2 | A4 | VBUS_5V | GCT USB4105-GF-A-120 · USB 2.0 |
| J2 | A5 | Net-(J2-CC1) | GCT USB4105-GF-A-120 · USB 2.0 |
| J2 | A6 | USB_DP | GCT USB4105-GF-A-120 · USB 2.0 |
| J2 | A7 | USB_DM | GCT USB4105-GF-A-120 · USB 2.0 |
| J2 | A8 | NC | GCT USB4105-GF-A-120 · USB 2.0 |
| J2 | A9 | VBUS_5V | GCT USB4105-GF-A-120 · USB 2.0 |
| J2 | B1 | GND | GCT USB4105-GF-A-120 · USB 2.0 |
| J2 | B4 | VBUS_5V | GCT USB4105-GF-A-120 · USB 2.0 |
| J2 | B5 | Net-(J2-CC2) | GCT USB4105-GF-A-120 · USB 2.0 |
| J2 | B6 | USB_DP | GCT USB4105-GF-A-120 · USB 2.0 |
| J2 | B7 | USB_DM | GCT USB4105-GF-A-120 · USB 2.0 |
| J2 | B8 | NC | GCT USB4105-GF-A-120 · USB 2.0 |
| J2 | B9 | VBUS_5V | GCT USB4105-GF-A-120 · USB 2.0 |
| J2 | SH | GND | GCT USB4105-GF-A-120 · USB 2.0 |
| J2 | A12 | GND | GCT USB4105-GF-A-120 · USB 2.0 |
| J2 | B12 | GND | GCT USB4105-GF-A-120 · USB 2.0 |
| J3 | 1 | BUTTON_CABLE | 버튼 1 · GPIO2 |
| J3 | 2 | GND | 버튼 1 · GPIO2 |
| J4 | 1 | BUTTON2_CABLE | 버튼 2 · GPIO21 |
| J4 | 2 | GND | 버튼 2 · GPIO21 |
| J5 | 1 | VBAT | 경기정 JST PH 2.0mm · 1번 VBAT |
| J5 | 2 | GND | 경기정 JST PH 2.0mm · 1번 VBAT |
| J6 | 1 | SOLAR_5V | 경기정 Qi / solar / 5V · 안정화 5V만 |
| J6 | 2 | GND | 경기정 Qi / solar / 5V · 안정화 5V만 |
| J8 | 1 | N2K_SHIELD | 코치 NMEA 2000 · 절연 경계 유지 |
| J8 | 2 | N2K_NET_S | 코치 NMEA 2000 · 절연 경계 유지 |
| J8 | 3 | N2K_GND | 코치 NMEA 2000 · 절연 경계 유지 |
| J8 | 4 | N2K_CANH | 코치 NMEA 2000 · 절연 경계 유지 |
| J8 | 5 | N2K_CANL | 코치 NMEA 2000 · 절연 경계 유지 |
| J9 | 1 | SD_DAT2 | microSD SPI2 |
| J9 | 2 | SD_CS_N | microSD SPI2 |
| J9 | 3 | SD_MOSI | microSD SPI2 |
| J9 | 4 | +3V3 | microSD SPI2 |
| J9 | 5 | SD_SCK | microSD SPI2 |
| J9 | 6 | GND | microSD SPI2 |
| J9 | 7 | SD_MISO | microSD SPI2 |
| J9 | 8 | SD_DAT1 | microSD SPI2 |
| J9 | 9 | NC | microSD SPI2 |
| J9 | 10 | NC | microSD SPI2 |
| J9 | SH | GND | microSD SPI2 |
| J10 | 1 | LORA_RF_ANT | LoRa U.FL · J16과 안테나 하나만 |
| J10 | 2 | GND | LoRa U.FL · J16과 안테나 하나만 |
| J12 | 1 | DISP_3V3 | 테스트 패드 · R73~76 기본 미실장 |
| J12 | 2 | GND | 테스트 패드 · R73~76 기본 미실장 |
| J12 | 3 | PPS_MON | 테스트 패드 · R73~76 기본 미실장 |
| J12 | 4 | DISP_MOSI | 테스트 패드 · R73~76 기본 미실장 |
| J12 | 5 | DISP_CS | 테스트 패드 · R73~76 기본 미실장 |
| J12 | 6 | DISP_DC | 테스트 패드 · R73~76 기본 미실장 |
| J12 | 7 | DISP_RST_N | 테스트 패드 · R73~76 기본 미실장 |
| J12 | 8 | DISP_BUSY | 테스트 패드 · R73~76 기본 미실장 |
| J13 | 1 | GND | 3.3V Qwiic · GPIO45 HIGH에서 연결 |
| J13 | 2 | QWIIC_3V3 | 3.3V Qwiic · GPIO45 HIGH에서 연결 |
| J13 | 3 | QWIIC_SDA | 3.3V Qwiic · GPIO45 HIGH에서 연결 |
| J13 | 4 | QWIIC_SCL | 3.3V Qwiic · GPIO45 HIGH에서 연결 |
| J14 | 1 | GNSS_RF_EXTERNAL | 외장 GNSS · R43 제거 및 R81 실장 |
| J14 | 2 | GND | 외장 GNSS · R43 제거 및 R81 실장 |
| J15 | 1 | Net-(J15-RF) | 외장 Wi-Fi · R70 제거 및 R93 실장 |
| J15 | 2 | GND | 외장 Wi-Fi · R70 제거 및 R93 실장 |
| J16 | 1 | LORA_RF_ANT | LoRa 선 안테나 패드 |
