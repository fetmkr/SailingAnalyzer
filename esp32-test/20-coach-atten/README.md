# C42 코치보트 20번 · 감쇠 시험

83C4 보드 전용이다. 18번의 직접 SPI 수신 경로에서 암시적 길이를 9 B로 맞췄다. LoRa 송신 명령은 없다. 기존 16번과 별도다. ESP-IDF 6.1에서 esp32-test 경로 기준으로 IDF_COMPONENT_MANAGER=0 ./build.sh 20-coach-atten 명령을 사용한다. ../atten-ble 및 공통 핀 정의가 필요하다.

- LoRa 수신과 BLE 광고는 부팅 때 시작한다. 19번과 같은 PHY, RX 이득 레지스터 0x08AC에 0x96을 쓰고 대조한다. 태블릿의 코치보트 화면에서 SAIL-COACH-83C4를 연결한다. 선수 1의 LoRa 상세에 신호와 누계가 표시된다. 필드용 SAIL UUID 2와 6을 사용한다. 위치, 속도, 방향 등은 미측정이다. SD 기록, Wi-Fi, GNSS/IMU와 NMEA 기능은 기동하지 않는다.
- BLE 출력은 tx_coach의 ble 키를 읽으며 기본값은 9 dBm이다. 광고 간격은 100~150 ms, 연결된 한 기기의 기본 상태와 수신 보고 주기는 250 ms다. 모듈의 알림 전송 성공은 태블릿 표시를 보증하지 않는다. 연결, 구독과 전송 실패를 따로 기록한다.
- USB LF 명령 status로 상태 확인, begin run db로 회차 시작, sent run total slot으로 경기정의 TxDone 건을 통보하고 stop으로 기록을 닫는다. 중단 뒤에도 BLE와 LoRa 수신은 유지한다. 로그는 230초 또는 USB 단절이 250 ms 이상 이어질 때 중지한다. 실제 TX 상태와 수신은 호스트에서 시험 번호와 일련번호로 대조한다.
- GetPacketStatus의 pkt2와 sig2는 각각 −0.5 dBm, snr4는 부호 있는 0.25 dB 단위다. 태블릿에는 sig2를 정수 dBm으로 반올림해 보낸다. GetRssiInst의 1 ms 전후 간격 표본을 I 행에 16진수로 묶는다. 패킷 수신 도중의 표본에는 신호가 포함된다. 잡음 비교는 송신 전후 및 송신에서 떨어진 구간만 사용한다.
- PRE, CRC, HDR 등은 발생한 IRQ이다. CRC 실패 패킷의 송신자를 알 수 없다. 시험 순번과 검증된 정상 패킷만 RX로 센다. BLE 연결 전환, 광고, 알림, 무선부 카운터와 USB 출력 누락은 RX20 행에 있다.
