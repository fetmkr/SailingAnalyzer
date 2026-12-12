# 첨부 회로 리뷰 검토 — C16, 2026-12-10

2026-12-10 후속: Q6는 사용자 승인으로 AOS AO3401A로 교체 완료. [현재 근거·구현](q6-c20.md). 아래 미교체 표기는 C16 당시 이력이다.


이번 요청은 리뷰에 대한 의견이다. 안테나 추가 및 오래된 설명 정정 외에 아래2–7의 전기 회로는 변경하지 않았다. 배터리 충전 온도 검토 보류도 유지한다.

|항목|판단과 이유|실제 적용|
|---|---|---|
|2 Q6 NCE40P05Y|교체 검토에 동의. Vth는 작은 전류가 흐르기 시작하는 조건이며 낮은 RDS(on) 보장이 아니다. 현 Q6는G=VEXT_CHG/S=SYS_RAW/D=VBAT_PROT로, 배터리 단독 기동 때 바디 다이오드 강하까지 고려하면 저전압 게이트 여유가 줄어든다. VGS−2.5V에서 RDS가 규정된 Alpha&Omega AO3401A가 적합한 대안. 25°C 최대85mΩ 기준1A에서약85mV/85mW, 고온은 별도. 반드시 항상 다이오드로만 흐른다는 단정은 하지 않는다.|미교체|
|3 PAM8904E EP|삭제에는 반대. 현 PAM8904EGPR W-QFN2020-12 TypeUS의 공식 패키지/권장 land에 중앙 패드가 실제 존재한다(p8–9). 핀표가1–12뿐이라는 이유로 동박·페이스트를 삭제하면 안 된다. 그러나 공개 핀표는 EP의 전기 연결을 명시하지 않아, GND라고 추측하여 연결하지 않는다. 제조사 회로/답변 또는 실제EVB 배선으로 확인해야 한다.|EP 유지, ERC1 남김|
|4 GNSS CTS|입력 상태 정의는 타당하나100k 풀다운을 확정할 근거는 부족. CTS23은 UARTCTS/SPI_CS/GPIO 다기능1.8V핀. 현재 UART flow-control OFF는 설계 의도이지 출하FW 확인 결과가 아니다. HW가이드의 HOST_SEL 47k 조건을 CTS용으로 오인하지 않는다. 사용 펌웨어 초기상태·내부풀·흐름제어를 먼저 확인하고 외부저항 선택.|미추가|
|5 LED1k|야외 밝기 확인에 동의. 330–470Ω 일괄 확정은 LED품번 전에는 이르다. 적색Vf2.0V 가정 시1k약1.3mA,470Ω약2.8mA,330Ω약3.9mA(출력전압 강하 제외). 청색Vf3.0V라면470Ω여도약0.64mA다. TCA9535 source VOH·LED광도·렌즈·케이스를 함께 보고 선택. 1k면 무조건 야외에서 보이지 않는다고 단정하지 않는다.|1k 유지|
|6 충전상태|CHRG→TCA9535 여유입력 사용에 동의. P04/P05에는 현재10k 풀다운이 있으므로 사용하는 한 채널은3.3V 풀업으로 바꾸고CHRG를 연결해야 한다. CHRG LOW=충전 중, HIGH만으로 완충/외부전원 없음/배터리 없음이 구별되지 않는다. 공통VEXT_CHG 존재를 별도 감지하면 기본상태 판별 가능. USB/Qi 각각의 소스 구분은 필요할 때 추가. 5V를ESP32 GPIO에 직접 넣지 않는다.|미연결|
|7 배터리 역삽입|현재는 보호회로 내장18650+JST PH팩이며 느슨한 셀을 끼우는 홀더가 아니다. 키형커넥터로 사용자 뒤집기는 줄지만, 시판JST팩의 반대극성 하네스는 가능하다. 팩 보호회로는 충전기 역극성 보호와 다름. 납품 하네스 핀순서/극성 표시를 고정하고 사용자가 셀을 직접 끼우는 구조로 바꾸면 별도역극성보호 필요.|기구/하네스 조건 유지|
|8 옛 RECOM설명|지적 맞음. U20은 TMR6-2411WI 절연5V/6W, C54는MCP1792 CAN측 LDO출력 캐패시터. SCH와PCB의 Design_Note 정정.|설명만 수정|

근거:
- [NCE40P05Y 제조사 데이터시트(유통사 보관본)](https://datasheet.lcsc.com/datasheet/pdf/ff5ed0486e5f3a30c4a33ebf7b671177.pdf).
- [Alpha&Omega AO3401A](https://www.aosmd.com/sites/default/files/res/datasheets/AO3401A.pdf), VGS−2.5V RDS(on) 조건. 같은 표기 타사 제품과 혼동하지 않는다.
- [Diodes PAM8904E DS41667](https://www.diodes.com/assets/Datasheets/PAM8904E.pdf), TypeUS 패키지 및 권장 land. 로컬 원본 sources/antenna-c16.
- [Telit HW가이드 공개 사본](https://manualzz.com/doc/77923850/telit-wireless-solutions-se868sy-d-hw-design-manual), 최신 출하FW/최신revision 별도 확인.
- [TI TCA9535 데이터시트](https://www.ti.com/lit/ds/symlink/tca9535.pdf), source current에 따른 VOH 조건.

우선순위: Q6 저전압 정격을 만족하는 품번 → CHRG/외부입력 감지 → LED품번·저항 실물 밝기 → CTS/EP 명세 확인. 이 우선순위를 교체 승인으로 확대하지 않는다.
