# C12 — NMEA 입력 보호·CAN 전원 실제 교체 (2026-12-09)

사용자가 요청한 교체를 회로도·PCB·프로젝트 라이브러리에 적용했다. C11의 ‘재선정 검토 중’ 상태를 이 기록으로 대체한다. 입력 목표는 **NMEA 명목 12V, 커넥터 10–18V**다. 엑셀·PL·FigJam·기존 로컬 연결도는 지시에 따라 갱신하지 않았다.

## 적용 부품

| 참조 | 적용한 부품 | 패키지/주요 사양 | 변경 이유 |
|---|---|---|---|
| D6 | Vishay **SMBJ26CA-E3/52** | SMB, 양방향 TVS, VRWM 26V | 기존 SMBJ16CA를 교체. 18V 정상 입력과 TVS 동작점을 분리하고 후단 내압을 함께 확보 |
| U17 | RECOM **R-78HE5.0-0.3** | SIP3 THT, 몸체 11.5×8.5×12.5mm, 입력 6.5–72V, 출력 5V/300mA | 기존 R-78E5.0-0.5 교체. ISO1042 버스측만 공급하며 본체 절연 전원과 역할을 구분 |
| D5 | ST **STPS2H100A** | SMA, 2A/100V Schottky | 기존 SS14 교체. 입력 역극성 및 충전된 입력 커패시터와의 역전압 차이에 대한 여유 확보 |
| F1 | SCHURTER **3403.0168.24**, UMT250 T1.6A | SMT, 10.1×3×3mm, 지연형, 125VDC | TMR 6WI 제조사의 1.6A slow-blow 입력 퓨즈 권고에 따라 추가 |
| L2 | RECOM **RLS-126-R** | SMT, 4.5×3.2×2.6mm, 12µH ±20%, 800mA, DCR 최대420mΩ | R-78HE 제조사 입력 필터 구조에 따라 CAN 전원 가지에만 추가 |
| R63 | 삭제 | 기존 470Ω 최소부하 | 새 U17은 최소부하가 0이므로 약10.6mA 상시 소비 제거 |

본체용 절연 전원 **U20 TMR 6-2411WI(5V/1.2A)**와 CAN 절연 **U16 ISO1042DWV**는 유지했다. U17의 300mA를 본체 전체 전류 한도로 해석하지 않는다. U17 몸체 높이는 기존 부품보다 커졌으므로 케이스 아래 배터리/Qi와의 최종 기구 간격은 확인해야 한다.

## 실제 연결

NMEA J8.2 → F1 → D5 → N2K_VIN 순서다. **D6는 F1 뒤·D5 앞에서 N2K_GND로 연결**해 TVS 펄스 전류가 D5를 통과하지 않게 했다. N2K_VIN에서 두 가지로 나뉜다.

- U20 입력 → **절연된** NMEA_ISO_5V → D13 → 기존 USB D8/Qi D9와 VEXT_CHG에서 OR → TP4054 입력 및 D10 시스템 전원으로 분기.
- C53 입력 바이패스 → L2 → U17 → ISO1042의 버스측 VCC2. N2K_GND 기준이며 시스템 GND와 직결하지 않는다.

C53/C67은 기존 10µF/50V를 유지했다. R-78HE 공개 Class A 예시는 12µH 및 2.2µF이며, 이번에는 기존 10µF를 유지한 같은 입력 필터 구조를 사용한다. **제조사의 EMC 시험 결과를 이번 PCB에 그대로 전용하지 않는다.** U17 데이터시트는 0 최소부하, 출력 정확도 최대 ±2.5%, 해당 시험 조건에서 리플 최대150mVpp를 명시한다. 실제 VCC2의 기동·부하변화·잡음은 검증 전이다.

## TVS 선정 근거와 확인 범위

공개 [OpenBoatProjects OBP60 V2.1 회로](https://obp60-v2-docu.readthedocs.io/de/latest/_static/files/Schematic_OBP60_V2.1.pdf)의 **26V TVS** 사례를 참고했다. 그 회로와 같은 부품/보호 전체를 복사한 것은 아니다. [HatLabs SH-ESP32 v2.0.2](https://github.com/hatlabs/SH-ESP32-hardware/blob/v2.0.2/canbus.kicad_sch)는 33V TVS와 60V LDO를 함께 사용하지만, 33V TVS의 정격 클램프 53.3V는 우리 U20의 50V 서지 한도보다 높으므로 그대로 적용하지 않았다. 원본 비교는 [C11 조사 기록](review-c11.md)에 보존했다.

SMBJ26CA는 **VRWM 26V, 항복 28.9–31.9V, 정격 펄스 최대 클램프 42.1V @14.3A**다. 이는 25°C·10/1000µs 시험 조건이며 모든 입력 파형의 최대 전압이 42.1V라는 뜻은 아니다. U20은 정상 입력9–36V/최대 서지50V·1초, 새 U17은 정상6.5–72V/100V·100ms 서지다. 정상 입력·펄스 내압·TVS 정격을 구분하여 선정했다.

정적 사양 비교와 실제 보호 성능 인증은 다르다. 높은 온도, 배선 인덕턴스, 실제 서지 에너지, 지속 과전압 시 퓨즈와 TVS 협조는 실측 항목이다. F1은 지연형 퓨즈이지 즉시 동작하는 1.6A 전류 제한기가 아니다. 입력10V에서 퓨즈와 D5의 강하를 뺀 U20 핀 전압이9V 이상인지 저온 기동/최대 부하에서 확인해야 한다. D5의 최대 VF0.79V는2A·25°C 조건이며 저온 전체 범위를 보장하는 수치가 아니다. 이 한계를 숨기고 제조 승인 또는 NMEA 인증 완료로 표시하지 않는다.

## 라이브러리 및 PCB

기존 라이브러리를 보존하고 구체 부품 심볼5개·풋프린트4개·STEP 외형4개를 추가했다. D6는 검토된 기존 Vishay SMB 랜드를 재사용했다. ST SMA와 RLS는 제조사 랜드 기준, F1은 공식 KiCad Normal 풋프린트를 제조사 도면과 대조했다. 손납땜 확대 패드는 사용하지 않았다. R-78HE의 홀1.1mm/패드1.7×2.3mm는 최대 핀 단면을 고려한 프로젝트 Normal 가공값이며 제조사 지정 홀로 표현하지 않는다.

STEP는 명목 몸체의 단순 외형이다. 실제 리드·내부 형상·공차 또는 완성 조립체 간섭 인증을 대신하지 않는다. 라이브러리와 3D 참조는 프로젝트 상대 경로다. [랜드 수치/출처](../../libs/review-c12-provenance.json), [KiCad 라이브러리 라이선스](../../libs/KiCad-library-LICENSE.md).

PCB **100×62mm·4층·179개 풋프린트**, 트랙/비아/구리 채움0개. 입력 보호·CAN·절연 전원은 왼쪽에 유지하고 새 부품 간격에 맞춰 U17/C53/C67/R62만 국소 이동했다. BNO086·GNSS·부저 위치, 하단 커넥터/SD 방향은 보존했다. U5 다중 유닛의 PCB 대응 경로도 유효한 단일 유닛 UUID로 기록했다. NMEA 위쪽 구획과 ISO1042 주변의 기존8mm 예약, TMR 핀 사이3.05mm 예약을 유지하며 전체 절연 경계를8mm로 주장하지 않는다.

## 검증 결과

[독립 비교 결과](../reports/review-c12/verification.json): **53항목 통과**. 회로194개 참조/162개 핀 연결 그룹, PCB179개. 교체 구간 외 기존 핀 연결/부품 값/패드 형상/위치를 대조했고 모든 PCB 패드가 새 회로 넷과 일치한다. 추가 부품·교체 부품의 심볼 캐시, 핀 번호와 패드 번호, 로컬3D 참조도 확인했다.

- ERC: 기존 U3 PAM8904E EP13 미연결1건만 유지.
- DRC: 기존 U3/U8 내부랜드 간격22건만 유지. 새 단락/간섭/실크 오류 없음.
- 무배선 미연결410개. 제조용 배선/구리 채움/실물시험은 완료한 상태가 아니다.
- 루트 포함11장 모두 가로 A4. 바뀐 CAN 페이지를 렌더링해 확인했다.
- 보류한 엑셀·PL·로컬 연결도13파일의 해시 동일. FigJam 갱신 안 함.

최신 [A4 회로 PDF](../preview/main-circuits.pdf), [PCB 앞면 검토](../reports/review-c12/pcb-F.png), [PCB 뒷면 검토](../reports/review-c12/pcb-B.png). 뒷면 그림은 앞에서 투시한 좌표이며 실물 뒤집어 본 방향과 반대다.

## 제조사 자료

- [Vishay SMBJ](https://www.vishay.com/docs/88392/smbj.pdf), [RECOM R-78HE](https://recom-power.com/pdf/Innoline/R-78HE-0.3.pdf).
- [ST STPS2H100A, DS1452 Rev10, p11–12](https://www.st.com/resource/en/datasheet/stps2h100.pdf), [RECOM RLS-126, Rev2/2024, p2](https://recom-power.com/pdf/Accessories/RLS-126.pdf).
- [SCHURTER UMT250](https://www.schurter.com/en/datasheet/typ_UMT_250.pdf), [제조사 도면 유통본](https://www.enika.eu/data/files/produkty/komponenty/jisteni/typ_UMT_250.pdf), [Traco TMR 6WI](https://www.tracopower.com/products/tmr6wi.pdf).

현재 SCHURTER 웹 자료와 로컬 보관된 과거 유통본의 I²t 값은 다르므로 혼용하지 않았다. 유통본은 물리 치수·랜드 대조에 사용했다. 보관 자료와 URL/해시는 `support/sources/review-c12/provenance.json`에 기록했다.
