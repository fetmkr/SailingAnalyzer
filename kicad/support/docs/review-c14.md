# C14 · 잔여 회로 점검과 PCB 작업 준비 · 2026-12-09

사용자 “6w로 해”, “나머지들 체크 및 업데이트. 내일은 보드 만들자” 반영. **U20은 TRACO TMR 6-2411WI로 확정**했다. 오늘은 회로 검토·필요한 보완·문서 정리까지이며 배선하지 않았다. 엑셀·PL·FigJam·기존 연결도는 앞선 보류 지시를 유지한다.

현재 파일은 `sailing_device_main.kicad_pro/.kicad_sch/.kicad_pcb` 한 세트다. 회로 195개 부품, PCB 180개 풋프린트, 100×62mm 임시 외곽, 4층, 트랙·비아·구리 채움 0개다. 회로/PDF는 가로 A4 11장이다. PCB에 없는 15개는 미선정 LED 5개·GNSS 안테나 1개, 외장 배터리 1개, PCB 제외한 기존 RAK RF 패드 옵션 8개다. 누락을 모두 실장 완료로 취급하지 않는다.

## 이번에 수정한 것

### 내부 USB 정비 단자 ESD

기존 J2 D+/D−가 RAK3112까지 ESD 소자 없이 연결돼 있었다. **U21=ST USBLC6-2SC6**, **C70=Murata GRM188R71H104KA93D(100nF/50V/X7R/0603)**를 추가했다. 버튼용 U4는 그대로 두고 프로젝트의 기존 제조사 랜드/심볼을 재사용했다.

| 핀 | 연결 |
|---|---|
| U21 1·6 | USB_DM |
| U21 3·4 | USB_DP |
| U21 5 | USB 입력 VBUS_5V, D8 이전 |
| U21 2 | 시스템 GND |
| C70 1·2 | VBUS_5V / GND |

[ST DS4260 Rev7](https://www.st.com/resource/en/datasheet/usblc6-2.pdf)의 핀표·USB 적용 회로와 대조했다. 100nF는 로컬 VBUS 디커플링을 위한 설계 선택이며, USB 응용에 제조사가 반드시 지정한 값이라고 표현하지 않는다. C70의 주문품/패키지는 [Murata SimSurfing](https://ds.murata.com/simsurfing/mlcc.html?oripartnumbers=%5B%22GRM188R71H104KA93D%22%5D&partnumbers=%5B%22GRM188R71H104KA93%22%5D)과 [유통 등록](https://jlcpcb.com/partdetail/MurataElectronics-GRM188R71H104KA93D/C77055)을 대조했다. 현재 재고 수량을 이번에 갱신한 것은 아니다.

PCB 좌상단 기준 U21=뒤(32,56.5)mm, C70=뒤(33,52.8)mm에 추가했다. 기존 178개 위치·방향·패드·핀 연결은 보존했다. 내일 USB를 J2→U21→RAK 순으로 지나가게 배선하고 U21 접지 리턴을 짧게 만든다. 보호 소자 추가만으로 완제품 ESD 시험 통과를 보장하지 않는다.

### 제조사 랜드와 DRC 규칙

기존 DRC 22건은 U3 PAM8904E와 U8 TPS63070의 **동일 부품 내부 패드 간격 0.15mm**와 프로젝트 기본 0.20mm가 충돌한 항목이다. 패드 크기를 줄이지 않고 `sailing_device_main.kicad_dru`에 두 부품 각각의 Pad–Pad 조합에만 최소 0.15mm를 적용했다. 다른 부품과 배선에는 기본 0.20mm를 유지하고, DRC 제외 목록을 추가하지 않았다.

- PAM: 보관 중인 DS41667 Rev4-2 p9의 W-QFN2020-12(Type US), 피치0.4mm/패드폭0.25mm.
- TPS: [TI TPS63070 RNM0015A 랜드](https://www.ti.com/lit/ds/symlink/tps63070.pdf), 인접 전력 패드 간격0.15mm.
- 구리 간격과 솔더마스크·페이스트·조립 수율은 별도다. [JLC 공정 능력](https://jlcpcb.com/capabilities/Capabilities) 확인을 제조 승인으로 확대하지 않는다.

### 문서 불일치 정정

핀맵의 옛 RECOM 전원, GPIO45 미사용, TCA4307 유지 표기와 UI 문서의 LOW 점등/초기 래치0x3F를 정정했다. 현재 LED는 HIGH 점등이므로 첫 부팅 시 Output0=0x00을 쓴 후 출력 방향을 설정한다. 기존 시험기 펌웨어는 수정하지 않았다. 커넥터 표는 현 PCB의 실제 좌표와 Qwiic 직결 net 이름으로 갱신했다.

## 회로 재대조 결과

| 블록 | 현재 판정 | 실기·배선 시 확인할 것 |
|---|---|---|
| NMEA 본체 전원 | TMR 6-2411WI 6W 확정. 절연5V→D13→SYS_RAW→TPS63070. TP4054 입력과 분리 | 입력10–18V 기동, 서지·열·부하 과도. D13은1A 부품이므로 전체 경로를1.2A 보장으로 표시하지 않음 |
| CAN 버스측 전원 | MCP1792T-5002H/DB 유지. 탭4·핀2는N2K_GND | C13의1.01W 예산, 국부Ta≤60°C/유효θJA≤79°C/W를 만족하는 구리·열 비아 설계 및 측정 |
| NMEA 보호 | F1 T1.6A, SMBJ26CA, STPS2H100A,50V 입력 MLCC 유지 | 실제 서지 파형과 TVS/퓨즈 협조. 보호된 코치보트12V 분기 조건 |
| 전원 실장 구분 | 코치보트 배터리·U7·Q6·충전부 미실장. USB D8/D10과 NMEA D13이 SYS_RAW에서 OR | 배터리와 Q6를 남긴 혼합 구성 금지. 쇼트키 OR은 입력 우선순위 지정 회로가 아님 |
| 경기정 충전 | 보호18650 + TP4054/RAK19007 방식 유지. R27=2.7k, 약298mA | USB/Qi 전류는 시스템+충전 합계. 다이오드 강하 후 충전 말기 헤드룸·밀봉 발열 시험 |
| TPS63070 | 유지, FB470k/150k. PS/SYNC=GND 강제PWM | 충전과 RF/SD 동시 피크, 대기전류. 자동 절전모드 수치를 현재 구성의 소비로 쓰지 않음 |
| 배터리 ADC | MCP6002 A 버퍼/330k·100k, 출력1k·100nF. Q1/Q2 전원OFF 입력 차단 유지 | ADC 보정·입력/출력 정착·기동/차단. 예비B채널은 정의된 입력의 팔로어 |
| BNO086 | 전용I²C17/18·INT14·외부32.768kHz 유지 | SHTP/clock stretching, 자기장·부저·전원·RF 영향. Qwiic 전원 리셋은 BNO 전원 리셋이 아님 |
| Qwiic/UI | TCA4307 없음. GPIO45→TPS22919,10k 풀다운. SDA9/SCL40 직결, 풀업은QWIIC_3V3 | 버스 시간제한·복구 시 내부 풀업 해제/High-Z→OFF→ON→재초기화. UI와 버스 공유하므로 OFF 동안 확장칩 읽기도 불가 |
| 버튼/LED | 버튼2개→TCA9535→RTC GPIO2 INT. LED4개 HIGH ON·각1k | 첫 부팅 latch 먼저0. sleep 중 확장칩/INT 풀업 유지. 색상·밝기/MPN 미선정 |
| GNSS 전압/IO | TPS7A2018 1.8V, AXC1T45×3 고정 방향 UART43/44·PPS21 유지 | TXS0102 미채택. 출하 펌웨어·고속 설정 확인 |
| GNSS 핫 스타트 | 경기정은18650을 이용한 사용자OFF=저전력 대기 방향. 현재1.8V 유지 경로 있음 | 새 펌웨어 sleep/wake와 전체 대기전류 미검증. 코치보트 전원 상실 후 보존은 보장하지 않음 |
| microSD | Hirose DM3D-SF, SPI2 GPIO10–13·풀업/바이패스 유지 | 최종 카드 쓰기 피크·기록 종료·전원 상실 대응. 카드감지9/10은NC |
| 부저 | PT-2040PQ + PAM8904EGPR 유지 | **EP13 전기 연결 근거 미확인**. 임의GND나NC로 ERC를 숨기지 않음 |
| 안테나 | GNSS 칩 방식/상단 배치 영역, RAK MHF4 유지 | 정확한 GNSS·BLE/Wi-Fi·LoRa 안테나 품번, 제조사keepout/정합. 외부 액티브GNSS 바이어스 미완료 |

주요 부품의 공개 제품·제조사 EVM 적용 근거와 전원 계산은 [C13](review-c13.md)을 따른다. 이번에는 현재 netlist와 다시 대조했으며 모든 부품을 새로 선정한 것은 아니다. PAM DS41667 Rev4-2 핀표와 [2025 EVB 가이드](https://www.diodes.com/assets/Evaluation-Boards/PAM8904E_EVB-User-Guide.pdf)에서도 해당 패키지 EP의 전기 연결은 확인하지 못했다. 비E PAM8904의 다른 패키지 접지를 같은 부품의 제조사 지시로 대신하지 않는다.

## 검증 결과와 내일 시작점

[독립 검사](../reports/review-c14/verification.json) **426개 통과**: 기존193개 부품 연결/품번/UUID와 PCB178개 풋프린트 전부 보존, 새2개 핀/패드/net 대조, 라이브러리 전 파일 동일, 보류86파일 동일. 전기 연결망은161개다. [핀표·커넥터 좌표·문서/내보내기 대조](../reports/review-c14/documentation-verification.json)45개도 통과했다.

- ERC: 기존 U3 EP13 미확인 **1건**, 새 오류 없음.
- DRC: 간격·단락·부품 충돌 등 **0건**, 미배선418건은 남아 있음.
- PDF:11장 모두 가로A4, 전체 페이지와 수정 전원 페이지를 렌더링해 확인.
- 기존 엑셀·PL·FigJam/연결도는 최신 CAD와 아직 동기화하지 않았다.

**12월10일 PCB 작업:** 현재 배치에서 왼쪽 NMEA 절연·LDO 방열 구획과 아래쪽 커넥터/SD 접근을 먼저 확정하고, 전원 루프·USB·SD·센서 배선을 진행한다. 상단 BLE/BNO/GNSS 의도와 기판 밖 배터리/Qi 배치를 유지한다. RF 구획은 안테나 정확한 품번/제조사 랜드·keepout을 정하기 전 최종 확정하지 않는다. 부저 EP13도 그 부분의 배선 확정 전에 근거를 해결해야 한다. LED4개+충전LED의 패키지/광학 구조와 고정홀·케이스 조건은 아직 결정할 사항이다. C70이 재사용한 기존0603 캐패시터 풋프린트에는 STEP 모델이 없어 3D 외형 보완이 남는다. 제조사 랜드의 구리/실크/코트야드 검사와 3D 완성 여부는 구분한다. **배치 작업을 시작할 상태이며 제조 파일 발주 완료 상태가 아니다.**

수정 전 CAD는 `../reports/review-c14/before/`, 현재 PDF는 `../preview/main-circuits.pdf`다. 생성용 C14 스크립트는 적용 완료 상태이므로 재실행하지 않는다. 최신 검증 명령은 [support README](../README.md)를 따른다.
