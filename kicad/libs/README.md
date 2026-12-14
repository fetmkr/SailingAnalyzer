**C36 · U5**　MCP6042T-I/SN 심볼을 추가했다. MCP6002와 동일한 Microchip SOIC-8 SN 풋프린트를 공유한다. [검증 근거](../support/docs/C36/README.md)

**2026-12-14 · C35 회로 및 PCB 배치 초안**　[실장표와 검증](../support/docs/C35/README.md) · [핀맵](../support/docs/module-pinmap.md)

C35 · A4 12장. 6장 U27 출력과 +3V3 사이에 7장 R117 20mΩ을 넣고 U29 INA190A2QDDFRQ1로 측정한다. GPIO10 ADC1_CH9, U15 P16 측정 활성화, SD SPI2 MISO13·MOSI11·CS12·SCK46이다. 기존 SD 설정으로 실행하지 않는다. GPIO9 DONE, GPIO39/40 UI, GPIO45 부저, GPIO2·21 기상은 유지한다. 펌웨어 적용 전 R114를 열어 둔다. J1 외부 UART 사용 전 R108·109를 분리한다. Q6와 D13은 동시에 실장하지 않는다.

**제작 보류.** ERC 0건, 회로도와 PCB 불일치 0건, 트랙·비아 0개, 미배선 499건, DRC 경고 3건. C34까지의 기록은 이력이다.

[C32 심볼과 3D 출처](../support/sources/c32/README.md)

---

## 이전 설계 기록

# sailing_device_reference 프로젝트 라이브러리

**2026-12-09 C12 NMEA:** 구체 심볼5개·풋프린트4개·STEP 단순 외형4개 추가. 기존 심볼/풋프린트 유지. F1은 설치된 공식 KiCad `Fuse_Schurter_UMT250`를 복사하고 STEP 참조만 프로젝트 상대 경로로 변경했다. 라이선스는 `KiCad-library-LICENSE.md`를 따른다. 제조사 랜드와 프로젝트 Normal 가공값의 구분은 [출처](review-c12-provenance.json), [적용 설명](../support/docs/review-c12.md)에 기록했다.

**2026-12-08 통합 PCB:** `GNSS_Chip_Antenna_TBD`는 품번 미정의 일반 RF 포트 심볼이며 물리 핀 번호·패키지 선정 완료를 뜻하지 않는다. 풋프린트/3D 모델은 연결하지 않았다. 기존 TE/Taoglas·포고 검토 자산은 보존하고 현재 회로에서 패치와 포고 IC를 사용하지 않는다. 현재 PCB는 GNSS 포함100×85mm 임시 외곽·4층·192개 풋프린트·무배선이다. 아래 배치 수치는 이전 이력이다.

**2026-12-08 최신 전원:** TP4054/NCE40P05Y/MBR140SFT1G/LBZT52B5V6T1G 심볼4개·풋프린트4개·STEP4개 추가. SOT23 계열은 Normal, 다이오드는 제조사 권장 치수를 우선했다. J6는 솔라 GH2로 변경하고 PCB는 미동기화다. [제조사 대조·KLC 예외](../support/docs/tp4054-rak19007.md). BQ24074 자산은 과거 회로 검토용으로 보존하며 현재 U7에 사용하지 않는다.

**2026-12-08 커넥터 정의·배치:** 배터리 J501은 JST-PH2 유지, 버튼2/NTC/포고/NMEA/서비스 내부 하네스7개는 JST-GH로 실물 부품과 핀 순서를 정의했다. microSD는 **Hirose DM3D-SF**를 추가했다. 현재 **70×70mm·4층·174개(앞67/뒤107)·미배선**. 외장 IP68 버튼·포고 헤드와 케이스 치수는 미확정이다. [부품·핀표·배치·제조사 근거](../support/docs/connectors.md).


2026-12-07 MCP6002/BSS84 심볼2개, 제조사 랜드2개, 로컬STEP2개를 추가했다. SOIC8은 Microchip DS20001733L p33 치수이며 명목 STEP와 원본/라이선스를 프로젝트에 보관한다. [현재 ADC 근거와 검사](../support/docs/support-circuits.md).

2026-12-07 사용자 요청으로 GNSS·선정 부품·전원 주변회로·UI/CAN 라이브러리를 **프로젝트명 하나**로 통합했다.

| 자산 | 위치 | 개수 |
|---|---|---:|
| 심볼 | [sailing_device_reference.kicad_sym](sailing_device_reference.kicad_sym) | 61 |
| 풋프린트 | [sailing_device_reference.pretty](sailing_device_reference.pretty) | 58 |
| STEP | [3dmodels/sailing_device_reference.3dshapes](3dmodels/sailing_device_reference.3dshapes) | 41 |
| 3D 편집 원본 | [3dmodels/source](3dmodels/source) | 기존 생성 코드 보존 |

심볼과 풋프린트는 각각 한 라이브러리로 등록된다. KiCad에서 `sailing_device_reference:BNO086`처럼 선택한다. 두 라이브러리 테이블과 모든 실제 회로/시험 보드의 참조를 함께 수정했다. 시험 프로젝트는 `${KIPRJMOD}/../../libs/`, 메인과 NMEA 프로젝트는 `${KIPRJMOD}/libs/`를 사용한다.

심볼 이름은 중복이 없었다. C_0805_2012Metric 풋프린트 두 개는 패드·실크·Fab·Courtyard 등 전체 도형이 같고 STEP 유무만 달라 기존 STEP가 있는 정의로 통합했다. 다른 부품의 핀·치수·형상이나 보드 배치는 변경하지 않았다. 3D 모델 22개는 원본과 바이트가 같다. [독립 검증](../support/reports/library-merge.json), [통합 전 원본](../support/tests/archive/library-before-merge-2026-12-07.zip).

공식 KLC를 작업 기준으로 유지하지만 전체 KLC 인증이나 제조 승인으로 표현하지 않는다. 제조사 요구와 기존 사용자 NC 표시 예외를 유지한다. PAM8904E EP13 전기 연결, 아직 없는 모델과 미선정 부품은 이번 파일 통합으로 해결된 것이 아니다. [상세 기준](../support/docs/library-standards.md).

출처 파일의 `Sailing_GNSS`, `Sailing_Device`, `Sailing_Support`, `Sailing_UI_CAN`은 **통합 전 출처 그룹**을 뜻한다. 과거 검증 결과의 경로·해시는 변경하지 않았다. 실제 현재 경로와 그룹별 소속은 [이행 기록](../support/reports/library-merge.json)에 있다.

- [KiCad 복사본 라이선스](KiCad-library-LICENSE.md) · [GNSS 복사본 출처](upstream-footprints.json)
- [선정 부품 근거](Sailing_Device-provenance.md) · [GNSS 제조사 랜드 근거](Sailing_GNSS-manufacturer-lands-provenance.md)
- [주변 부품 출처](support-import-provenance.json) · [UI/CAN 출처](ui-can-import-provenance.json)

Taoglas 안테나의 두 구리 도형은 모두 같은 전기 핀1이다. 별도 핀2로 바꾸지 않는다. 모든 라이브러리 자산과 의존성은 `kicad/` 안에 유지한다.
