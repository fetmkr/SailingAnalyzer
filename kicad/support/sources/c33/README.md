# C33 부저와 Qwiic 검토

- [Diodes PAM8904E DS41667](https://www.mouser.com/datasheet/2/115/PAM8904E-2998457.pdf) 12핀 열과 대조했다. 1 EN1, 2 EN2, 3 DIN, 4 CN1, 5 GND, 6 VO2, 7 VO1, 8 CN2, 9 CP1, 10 VOUT, 11 CP2, 12 VIN이다. 핀표에는 중앙 패드 전기 연결에 대한 별도 지시가 없다.
- [Adafruit STEMMA 회로](https://github.com/adafruit/Adafruit-STEMMA-Piezo-Driver-Amp-PCB/blob/main/Adafruit%20STEMMA%20Piezo%20Driver%20Amp.sch#L5576)와 [PCB](https://github.com/adafruit/Adafruit-STEMMA-Piezo-Driver-Amp-PCB/blob/main/Adafruit%20STEMMA%20Piezo%20Driver%20Amp.brd#L11267-L11290)에서 X1의 5번과 중앙 MT가 GND에 함께 속한다. 같은 2×2 mm 12핀 적용 사례에 따라 우리 라이브러리에서 중앙 패드에 할당한 13번을 접지했다. 해당 공개 보드의 전체 주문 접미사와 Diodes의 EP 지시는 별도 확인되지 않았다.
- [PAM8904E 평가보드](https://www.diodes.com/assets/Evaluation-Boards/PAM8904E_EVB-User-Guide.pdf)의 입력·출력 2.2µF, 펌프 1µF 두 개 구성을 따랐다. C13·14는 [TDK 0805 X7R 25V](https://product.tdk.com/en/search/capacitor/ceramic/mlcc/info?part_no=C2012X7R1E105K125AB)로 통일했다. R10은 ERJ-PC3B1003V다.
- [TI TPS22919](https://www.ti.com/lit/ds/symlink/tps22919.pdf)는 전원을 개폐한다. [TCA9535](https://www.ti.com/lit/ds/symlink/tca9535.pdf)의 버스는 외부 장치와 공유한다. [ST USBLC6-2SC6](https://www.st.com/resource/en/datasheet/usblc6-2.pdf)의 상단 클램프가 스위치 출력으로 전류를 보내지 않도록 선택 실장 U25의 VBUS는 상시 3.3V에 둔다. 외부 장치 자체의 신호선 역급전은 따로 확인한다.
- [이전 부품 근거](../c32/README.md)
