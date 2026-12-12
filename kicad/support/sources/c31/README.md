# C31 라이브러리 근거

- [CEVA BNO08X v1.17](https://www.ceva-ip.com/wp-content/uploads/BNO080_085-Datasheet.pdf#page=10) 핀표와 그림 1-11, 1-18을 사용했다. U2의 19·20번에 RX·TX 기능을 병기했다. 핀 번호와 물리 랜드는 유지했다.
- [TI SN74LVC2G66](https://www.ti.com/lit/gpn/SN74LVC2G66) 3쪽 및 DCT0008A 4220784/D에 맞춰 U24 심볼을 작성했다. 1·2번은 SDA, 5·6번은 SCL, 3번 2C와 7번 1C는 HIGH 활성, 8번 VCC, 4번 GND다. 기존 프로젝트의 TI_DCT0008A_SSOP-8_ManufacturerLand와 STEP을 재사용한다. 피치 0.65mm, 열 중심 3.8mm, 패드 1.1×0.4mm를 확인했다.
- U25는 기존 USBLC6-2SC6 심볼과 ST 전용 랜드다. U24와 C80은 실장하고 U25는 기본 미실장이다.
- L2·L3·L4에 Coilcraft 0603DC 품번별 심볼과 프로젝트 전용 랜드 필터를 연결했다. L5는 Murata LQW18AN56NG80D 전용 심볼과 L_0603_1608Metric을 사용한다. L5의 패드 형상과 위치는 C30을 유지했다.
- C_0603_1608Metric.step과 L_0603_1608Metric.step은 KiCad 10.0.8 설치본의 Capacitor_SMD, Inductor_SMD 라이브러리에서 가져왔다. 공칭 외형 모델이며 실물 높이를 보증하지 않는다. [KiCad 라이선스](../../../libs/KiCad-library-LICENSE.md)
- [TI AXC](https://www.ti.com/lit/gpn/SN74AXC4T245) 7.3.9절 및 [TI TPS63070](https://www.ti.com/lit/gpn/TPS63070) EN·PS/SYNC 조건은 [실장 문서](../../docs/C31/README.md)를 따른다.
