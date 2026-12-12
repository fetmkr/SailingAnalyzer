# C34 커넥터와 패드

[실장 기준](C34/README.md) · [전체 핀맵](module-pinmap.md)

회로 핀 기준이다. J2는 GCT USB4105이며 외곽선에 맞춘 배치 초안이다. 커넥터 실제 극성을 측정한다.

J1 정비 시 전원을 끄고 R108과 R109를 모두 제거한 뒤 3.3V UART를 연결한다. J13은 U15와 주 전원 및 GPIO39/40을 공유한다.

| 참조 | 핀 | 회로망 | 용도 |
|---|---|---|---|
| J1 | 1 | +3V3 | 3.3V 관측 전용 |
| J1 | 2 | GND | 공통 접지 |
| J1 | 3 | SVC_TX | 어댑터 RX · R105 |
| J1 | 4 | SVC_RX | 어댑터 TX · R108·109 제거 후 |
| J1 | 5 | /MCU_BOOT_N | 부트 선택 |
| J1 | 6 | /MCU_RESET_N | 리셋 |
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
| J13 | 1 | GND | J13 주 전원 공유 · 외부 급전 금지 |
| J13 | 2 | +3V3 | J13 주 전원 공유 · 외부 급전 금지 |
| J13 | 3 | UI_SDA | J13 주 전원 공유 · 외부 급전 금지 |
| J13 | 4 | UI_SCL | J13 주 전원 공유 · 외부 급전 금지 |
| J14 | 1 | GNSS_RF_EXTERNAL | 외장 GNSS · R43 제거 및 R81 실장 |
| J14 | 2 | GND | 외장 GNSS · R43 제거 및 R81 실장 |
| J15 | 1 | Net-(J15-RF) | 외장 Wi-Fi · R70 제거 및 R93 실장 |
| J15 | 2 | GND | 외장 Wi-Fi · R70 제거 및 R93 실장 |
| J16 | 1 | LORA_RF_ANT | LoRa 선 안테나 패드 |
