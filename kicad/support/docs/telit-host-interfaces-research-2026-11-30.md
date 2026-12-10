# SE868SY-D 호스트 인터페이스 재확인

2026-11-30 · 사용자 요청: UART 외 옵션을 더 조사할 것. 기본 Telit 선정과 현재 UART 초안은 유지하며, 인터페이스 변경은 확정하지 않았다.

## 결론과 이전 설명 정정

**UART 외 후보는 I²C다. SPI를 현재 사용 가능한 고속 대안으로 추천한 것은 근거가 부족했다.** 2024-10 Telit 제품 요약에는 UART·I²C와 달리 SPI에 roadmap 각주가 있다. 최신 V50에서 출시됐는지는 확인하지 못했다. 하드웨어 핀·최대 버스 속도 표만으로 현재 펌웨어의 기능을 확정하지 않는다.

또한 **NMEA 미지원은 I²C 자체 또는 모든 위치 데이터 읽기 불가와 같은 말이 아니다.** NMEA는 데이터 형식이고, I²C는 전달 인터페이스다. 같은 Sony CXD5610의 공개 드라이버에는 바이너리 패킷으로 위치·속도·시각을 읽는 구현이 있다. 다만 이것을 Telit V50의 호환성 검증으로 취급하지 않는다.

## 원문에서 확인한 범위

| 자료 | 확인한 내용 | 해석의 한계 |
|---|---|---|
| [Telit Product Brief, 2024-10, p.2](https://www.telit.com/wp-content/uploads/2024/10/TC_SE868SY-D_Product_Brief.pdf) | UART, I²C, SPI 중 SPI에 roadmap 표시. PDF를 렌더링해 각주 위치 확인 | I²C의 구체적인 프레임·명령·RTCM 지원 범위는 설명하지 않음 |
| [Telit HW Guide Rev.5, pp.11·19–20](https://manualzz.com/doc/77923850/telit-wireless-solutions-se868sy-d-hw-design-manual) | I²C slave 및 SPI slave 핀·선택 저항. UART/SPI 하드웨어 최대 10Mbps, I²C Fast/High-Speed 표기 | 실제 V50의 지원 속도와 기능, ESP32와의 전송 성능을 보장하지 않음 |
| [Telit EVK Guide Rev.3, 2022-11-14, p.13](https://docs.rs-online.com/7f95/A700000012839552.pdf#page=13) | 당시 I²C/SPI에서 NMEA 통신 미지원 명시 | 모든 바이너리 기능의 미지원 선언이 아님. 최신 V50에서의 변경 여부 미확인 |
| [Telit 현재 Download Zone](https://www.telit.com/se868sy-d-download-zone/) | HW r17, V50 User Guide r11, Release Document r25, 일반형 V50_161_N115_0104 목록 | 최신 문서 본문은 로그인 필요. 웹 다운로드와 브라우저에서 확인했으나 미확보 |

현재 문서 링크: [HW r17](https://dz.telit.com/file/download/229), [V50 User Guide r11](https://dz.telit.com/file/download/2191), [V50 Release r25](https://dz.telit.com/file/download/2216). 2026-11-30 확인 시 로그인으로 연결됐다. 파일명 목록을 읽은 것과 본문을 읽은 것을 구분한다. 유통사 인터페이스 목록이나 SPI 속도 표를 이 공백의 대체 증거로 사용하지 않는다.

## I²C에서 바이너리 위치 데이터를 읽는 공개 구현

[Sony GNSS Add-on Board](https://developer.spresense.sony-semicon.com/products/gnss-add-on-board)는 CXD5610GF, 1.8V I/O, I²C 2핀과 인터럽트 1핀을 명시한다.

[Apache NuttX의 CXD5610 드라이버](https://github.com/apache/nuttx/blob/master/boards/arm/cxd56xx/drivers/sensors/cxd5610_gnss.c)는 바이너리 출력 설정, 위치·속도·시각 알림, 패킷 동기·길이·체크섬을 구현한다. [hishizuka의 드라이버](https://github.com/hishizuka/rpi-cxd56xx-gnss)는 Spresense에서 I²C 측위를 확인했고, [RTCM 수집 기록](https://github.com/hishizuka/rpi-cxd56xx-gnss/blob/main/docs/rtcm.md)은 Spresense FW v00.144의 수집 성공과 v00.103의 명령 거절을 구분한다.

따라서 I²C와 비-NMEA 바이너리 방식의 GNSS 데이터 처리는 실제 구현 경로다. 그러나 **Telit의 I²C 주소·프레임·명령이 같다는 직접 증거와 SE868SY-D 실물 성공 로그는 이번 조사에서 확보하지 못했다.** 위 구현의 0x24 주소, 명령 번호, 펌웨어를 Telit 확정 사양으로 복사하지 않는다. RTCM 출력 성공 또한 RTCM 보정 입력 성공과 별개다.

## 현재 회로에서의 영향

| 핀 | 현재 UART 용도 | 다른 인터페이스의 HW 문서 표기 |
|---|---|---|
| 10 | TX, Telit → 호스트 | I²C SDA / SPI MOSI, SPI에서는 호스트 → Telit |
| 11 | RX, 호스트 → Telit | I²C SCL / SPI SCLK |
| 23 | CTS, TP7만 연결 | SPI CS |
| 24 | RTS, TP8만 연결 | SPI MISO |
| 19 | HOST_SEL_0, 내부 풀다운으로 기본 UART | 1.8V에 4.7kΩ 풀업하면 I²C 선택; 20번은 기본 low |
| 20 | HOST_SEL_1, 내부 풀다운으로 기본 UART | 1.8V에 4.7kΩ 풀업하면 SPI 선택; 19번은 기본 low |
| 28 | PPS, U5로 3.3V 변환 | 다른 기능으로 DRI(HIF) 표기. I²C 알림 핀 사용 및 PPS 공존 여부 별도 확인 |

선택은 전원 투입 시 읽으며 19·20번을 둘 다 high로 선택하지 않는다. 같은 핀을 공유하므로 독립 UART와 I²C/SPI를 동시에 쓰는 구성으로 해석하지 않는다.

현재 U3/U4는 방향이 고정된 UART 레벨 변환 회로다. I²C로 변경하려면 오픈드레인 양방향 레벨 변환·양쪽 전압의 풀업·버스 용량을 검토해야 한다. SPI에서는 10번 방향도 바뀐다. 단순히 ESP32 소프트웨어에서 UART를 I²C/SPI로 바꾸는 작업이 아니다.

ESP32-S3의 공식 I²C 마스터 범위는 [ESP-IDF 문서 기준 100/400kHz](https://docs.espressif.com/projects/esp-idf/en/release-v5.5/esp32s3/api-reference/peripherals/i2c.html)다. Telit 문서의 3.4Mbps를 두 부품 사이의 보장 속도로 표기하지 않는다. PPS와 별도 IRQ가 필요한지도 결정 전 확인한다.

UART는 115200bps로 고정된 인터페이스가 아니다. 115200은 공개 DGNSS 가이드의 초기 시험 설정이다. 다만 HW 상한 10Mbps를 V50/ESP32 조합의 검증 속도로 사용하지 않는다. EVK Rev.3 p.22의 460800~921600bps 흐름 제어 권장·그 초과 필수 설명은 **펌웨어 플래싱 절**에 있으며 모든 운영 모드에 그대로 확대하지 않는다.

## I²C 전환 판단에 필요한 확인

1. 실제 공급 품번·V50 버전에서 I²C 명령/데이터 프로토콜이 무엇인지, Sony 바이너리 드라이버와 호환되는지 확인.
2. 위치·속도·시각과 MSM4/7 출력, DGNSS RTCM 입력을 각각 지원하는지 확인. 입력·출력·측위 기능을 하나의 지원 여부로 합치지 않음.
3. 주소·최대 전송 단위·인터럽트·분할 패킷·버퍼·응답 시한·오류 복구 조건, pin28의 DRI/PPS 선택 확인.
4. 확인한 프로토콜에 맞춘 레벨 변환 회로로 펌웨어 조회 → PVT 읽기 → 관측 출력 → 보정 입력 순으로 실물 검증.

이번 작업은 조사·정정 기록이다. 회로/PCB/라이브러리의 전기 연결을 변경하지 않았고 SPI 또는 I²C 채택을 사용자 결정으로 기록하지 않는다.
