**2026-12-12 · C31 회로 기준**　[실장표와 검증](C31/README.md) · [핀맵](module-pinmap.md)

기본 Race_I2C. BNO086은 GPIO17/18로 I²C를 쓰며 R97·R99·R8·R9 대신 R98을 넣으면 UART-SHTP를 선택할 수 있다. Qwiic은 GPIO45로 U18·U24를 제어하며 UI 풀업은 상시 3.3V다. GNSS U12는 SN74AXC4T245PWR 한 개, R39·40은 5.1kΩ이다. J2는 GCT USB4105-GF-A-120이다. 코치보트는 ISO1044BD와 MCP1792T-5002H/DB, TMR 6-2411WI 및 D13을 사용하며 Q6와 배터리·충전부를 제외한다.

**기존 PCB는 C31과 불일치한다.** 제작 전 동기화와 검증이 필요하다. U3 EP13 미확인으로 ERC 1건이 남아 U3·BZ1은 첫 실장에서 제외한다. C30 이전의 품번과 실장 지시는 이력으로만 본다.

J13은 1 GND, 2 QWIIC_3V3, 3 QWIIC_SDA, 4 QWIIC_SCL이다. U24 SN74LVC2G66DCTR에서 신호를 끊는다. C80은 100nF, U25는 선택 보호소자다. GPIO45 LOW에서 U15부터 초기화하고 필요할 때만 HIGH로 전환한다.
---

## 이전 설계 기록

# J13 Qwiic 전환 · C5 · 2026-12-08

**2026-12-09 C10 · 전원 복구/절연 급전/배치:** TCA4307 U19·C65·R77–R79·R59·TP13 삭제. **GPIO45(RAK23) → TPS22919 ON**, R58 10k로 부팅 LOW. J13은 UI SDA9/SCL40 직결, R48/R49는 QWIIC_3V3 풀업. BNO17/18 전용 버스 유지. **U20 TMR 6-2411WI 절연5V + D13**을 추가해 D8 USB/D9 Qi와 VEXT_CHG에서 OR, TP4054 입력과 D10 시스템 경로로 분기했다. U17은 CAN측 전용. **현재는 명목12V 설계 초안이며 D5 강하 때문에 NMEA 커넥터9V 동작을 보장하지 않는다.** 기존 AXC1T45×3은 유지; TXS0102 교체는 사용자 우려로 검토 보류했다. 사용자 스케치에 맞춰 상단 BLE/IMU/GNSS, 하단 전원/CAN/SD/부저 순으로 100×62mm·4층·178개 풋프린트를 배치했다. 트랙/비아/구리 채움0. 회로193개 참조·PL80개 그룹. 펌웨어/실물/EMC/제조 검증 전. [상세·한계](review-c10.md).

사용자 “ㅇㅇ 그럼 qwiic로” 승인에 따라 Grove 2mm 직립형을 Qwiic 1mm 옆꽂이형으로 교체했다. 경기정/코치보트 공통 메인 PCB의 내부 센서 확장 포트다.

| 항목 | 현재 구현 |
|---|---|
| PCB 커넥터 | JST **SM04B-SRSS-TB(LF)(SN)**, SH 4핀, SMT side entry |
| 상대 / 케이블 | SHR-04V-S 또는 SHR-04V-S-B 하우징의 표준 Qwiic 케이블; 길이 미선정 |
| 전원·신호 | **1 GND / 2 스위칭3.3V / 3 SDA / 4 SCL** |
| 위치 | 뒷면 (70,46)mm, 180°, PCB 하단(+Y) 접속; 좌표는 앞면 좌상단 기준 |
| 명목 몸체 | 6.0×4.25×2.9mm; 결합 하우징·케이블 공간은 별도 |
| 랜드 | 신호 0.6×1.55mm, 고정탭 1.2×1.8mm, 접점 피치1.0mm |
| JLC | **C160404 / 제조사 JST / Extended / 36,599개** 조회. 재고는 변동됨 |

[SparkFun Qwiic 공식 규격](https://www.sparkfun.com/qwiic)은 위 커넥터·하우징과 핀 순서를 명시한다. [JST 공식 SH 도면](https://www.jst-mfg.com/product/pdf/eng/eSH.pdf)의 4극 A=3.0mm/B=6.0mm, side-entry 외형·랜드·핀1 방향을 대조했다. 공식 사이트 PDF 원본 다운로드가 거부되어, 보존 원본은 [SparkFun이 제공하는 JST SH 카탈로그](https://docs.sparkfun.com/SparkFun_RTK_Postcard/assets/component_documentation/JST-SH_datasheet.pdf)를 사용했다. 보존본은 구판2페이지이고 최신 공식 온라인 문서와 판수가 다르므로 같은 개정판으로 취급하지 않는다. [보존 PDF](../sources/qwiic-2026-12-08/JST_SH.pdf)의 두 페이지를 렌더링해 시각 대조했다.

[JLC 부품 페이지](https://jlcpcb.com/partdetail/JST-SM04B_SRSS_TB_LF_SN/C160404)에서 제조사JST·C160404·재고36,599·Extended를 직접 확인했다. 페이지에 최소구매43개/Full Reel3000도 표시된다. 이 숫자를 PCB 실장 주문의 최소수량으로 단정하지 않으며 실제 PCBA 견적 조건을 확인한다. 다른 제조사의 유사 SH 커넥터나 LCSC 별도 재고와 혼동하지 않는다.

## 회로와 배치

기존 U18 TPS22919의 센서 전원 재인가와 U19 TCA4307의 I²C 분리 회로는 유지했다. UI GPIO40/9와 TCA9535 P16/P17도 그대로다. GROVE_* 네트명은 QWIIC_*로 바꾸고, J13의 기존 신호 위치에서 물리 핀 번호만 1↔4,2↔3으로 바꿨다. 전원/신호 케이블 순서까지 Qwiic에 맞췄으며 이름만 바꾼 것이 아니다. 3.3V 전원/논리 기준이며 전용 INT선은 없다.

J13을 하단으로 옮기면서 R80을 뒤(67,41)mm로 이동했다. 이 두 부품 외의 위치·회전·면은 C4와 같다. 현재 옆꽂이9개(J1/J2/J3/J4/J5/J6/J8/J12/J13)와 SD J9는 하단 방향, U.FL J14만 수직형이다. 100×50mm·4층·192개·무배선은 유지한다. PCB/전기 검증과 케이스 내 플러그 삽입·굽힘 여유 실측은 구분한다.

## 프로젝트 라이브러리와 KLC

심볼 `sailing_device_reference:Qwiic_I2C_3V3`, 풋프린트 `JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal`를 추가했다. 기존 Grove 자산은 보존한다. 풋프린트는 설치된 공식 KiCad10.0.8 **normal** 형상을 그대로 복사했고 HandSolder 확대형을 쓰지 않았다. 변경은 STEP 경로를 프로젝트 상대 경로로 만든 것뿐이다. STEP도 공식 KiCad 배포 모델이며 제조사가 인증한 CAD라고 표현하지 않는다. 출처·해시는 `libs/upstream-footprints.json`에 기록했다.

심볼 핀은100mil, 글자는50mil이다. 공식 KLC 검사에서 남는 S4.2/S4.4는 커넥터를 한 줄의 passive 접점으로 표시하는 예외, S6.2는 프로젝트 구매 추적용 MPN/Manufacturer 추가 필드 예외다. 풋프린트 F9.3의 전역 모델 경로 대신 프로젝트 상대 경로를 쓰는 것은 사용자 지침이다. 자동검사의 모든 규칙 무위반이나 CERN 인증을 주장하지 않는다. [심볼 검사](../reports/qwiic/klc-symbol.txt), [풋프린트 검사](../reports/qwiic/klc-footprint.txt).

## 검증과 산출물

- 전후641개 회로 핀 연결이 J13 번호 치환·네트명 정규화 후 모두 같다. PCB 패드 네트와도 대조했다.
- J13 외 패드·랜드·네트, 모든 참조/UUID, 외곽과 CAN 절연 예약 영역을 보존했다. 연결선/비아/구리 채움은0개다.
- ERC는 기존 PAM8904E EP13 1건, DRC는 기존 내부랜드 간격24건과 무배선 미연결452개가 남는다. 이번 교체의 신규 오류는 없다.
- 회로도11페이지 모두 가로 A4. PDF/BOM과 PL·전체 핀맵 Excel을 갱신했다. 엑셀은46개 셀과 구매/자료 링크6개만 변경하고 나머지 셀·서식·관계는 보존했다.
- [독립 검증](../reports/qwiic/verification.json), [엑셀 보존 검증](../reports/qwiic/workbook-preservation-verification.json), [뒷면](../reports/qwiic/back.png), [현재 배치도](../preview/unified-placement.png).

FigJam은 기존 상세 상태 문단(3-325)·미니멀 확장 도형(8-185)·IMU 도형(8-176)을 편집했다. 배치 이미지(56-222) 교체는 브라우저 파일 업로드 응답 중단과 네이티브 창 접근 실패로 완료하지 못했다. 최종 재열기 검증도 브라우저 연결 오류로 못 했으므로 전체 FigJam 동기화 완료로 표시하지 않는다. 최신 이미지 원본은 위 로컬 배치도다.
