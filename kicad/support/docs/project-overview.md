**2026-12-12 · C31 회로 기준**　[실장표와 검증](C31/README.md) · [핀맵](module-pinmap.md)

기본 Race_I2C. BNO086은 GPIO17/18로 I²C를 쓰며 R97·R99·R8·R9 대신 R98을 넣으면 UART-SHTP를 선택할 수 있다. Qwiic은 GPIO45로 U18·U24를 제어하며 UI 풀업은 상시 3.3V다. GNSS U12는 SN74AXC4T245PWR 한 개, R39·40은 5.1kΩ이다. J2는 GCT USB4105-GF-A-120이다. 코치보트는 ISO1044BD와 MCP1792T-5002H/DB, TMR 6-2411WI 및 D13을 사용하며 Q6와 배터리·충전부를 제외한다.

**기존 PCB는 C31과 불일치한다.** 제작 전 동기화와 검증이 필요하다. U3 EP13 미확인으로 ERC 1건이 남아 U3·BZ1은 첫 실장에서 제외한다. C30 이전의 품번과 실장 지시는 이력으로만 본다.


---

## 이전 설계 기록

# 경기정 단말기 · KiCad

**2026-12-08 전원 변경:** 현재 회로는 TP4054 + RAK19007 USB/솔라/배터리 전환, TPS63070 유지다. J6 솔라 GH2. 아래 PCB 그림은 BQ24074/NTC가 남은 이전 배치이고 새 회로와 미동기화다. [현재 회로·검증](tp4054-rak19007.md).

**2026-12-08 커넥터 정의·배치:** 배터리 J501은 JST-PH2 유지, 버튼2/NTC/포고/NMEA/서비스 내부 하네스7개는 JST-GH로 실물 부품과 핀 순서를 정의했다. microSD는 **Hirose DM3D-SF**를 추가했다. 현재 **70×70mm·4층·174개(앞67/뒤107)·미배선**. 외장 IP68 버튼·포고 헤드와 케이스 치수는 미확정이다. [부품·핀표·배치·제조사 근거](connectors.md).


**2026-12-08 P2-JST:** J501을 실제 JST-PH SMT 헤더로 교체하고 J502 NTC를4mm 이동했다. 70×70mm/173개/앞66·뒤107/4층/미배선은 유지한다. [변경 상세](jst-battery.md).

**KiCad 10.0.8 · 현재 통합 프로젝트 한 개.** [sailing_device_reference.kicad_pro](../../sailing_device_reference.kicad_pro)를 열고 회로도 또는 PCB 편집기로 들어간다. 공용PCB 선택 실장 또는 경기정·코치보트 별도PCB 제작은 논의 중이다.

**최신 실장 기준:** TPS63070은 두 모델 공통으로 유지한다. 경기정형만18650·충전/셀 보호를 쓰고 코치보트형만NMEA급전/CAN을 쓴다. 코치보트의 새 본체 급전은 충전IC를 거치지 않으며, PC USB와의 입력 선택·역류 차단이 필요하다. [구성표와 현재 CAD의 차이](module-pinmap.md#모델별-실장-구성), [전원 경로](diagrams/power-flow.mmd)를 따른다.

| 메인 파일 | 역할 |
|---|---|
| [sailing_device_reference.kicad_pro](../../sailing_device_reference.kicad_pro) | 프로젝트 설정과 진입점 |
| [sailing_device_reference.kicad_sch](../../sailing_device_reference.kicad_sch) | 메인 회로도. 하위 11장을 포함해 총 12페이지 |
| [sailing_device_reference.kicad_pcb](../../sailing_device_reference.kicad_pcb) | 통합 제품 보드 파일. **4층·70×70mm 임시 외곽·173개 풋프린트 배치, 미배선 P2** |
| [sym-lib-table](../../sym-lib-table) · [fp-lib-table](../../fp-lib-table) | 프로젝트 로컬 라이브러리 등록 |

```text
kicad/
  sailing_device_reference.kicad_pro
  sailing_device_reference.kicad_sch
  sailing_device_reference.kicad_pcb
  sym-lib-table / fp-lib-table
  sheets/     하위 회로 11장 — 메인에서 함께 연다
  libs/       심볼·풋프린트·3D·모델 원본
  support/
    tests/    GPS 단독 초안, 라이브러리·풋프린트 시험 프로젝트
    docs/     설계 근거와 핀맵
    sources/  제조사 문서와 출처
    reports/  검증 결과·BOM·이전 검증 스냅샷
    preview/  A4 PDF와 미리보기
    scripts/  내보내기·검증 도구
```

`.kicad_prl`과 `.lck`는 KiCad가 만드는 로컬 상태/잠금 파일이다. 하위 페이지는 KiCad 저장 방식에 따라 개별 파일이지만 **하나의 회로·하나의 제품 PCB**에 속한다. `tests/`의 보드는 제품 PCB와 별개인 과거 시험 자료다. 이동 전 파일과 유틸리티는 [백업 ZIP](../tests/archive/folder-layout-before-2026-12-07.zip)에 보존했다.

## 4층 PCB 배치 초안 · 2026-12-07

사용자 “더 작아 지게”를 반영해 **P1 100×100mm→P2 70×70mm**, 면적을51% 줄였다. 최종 케이스 규격이 아닌 임시 외곽이다. 같은173개 풋프린트를 **앞면66개/뒷면107개**로 재배치했고 부품 삭제나 패드 축소는 하지 않았다. 모든 회로도·핀맵·라이브러리·PCB footprint UUID/회로 연결을 보존했다. 트랙0·비아0·구리 채움0이다.

| 영역 | 현재 배치 |
|---|---|
| GNSS | 앞면 ANT-GNCP-TH258L15 패치, 뒷면 SE868SY-D·정합·LDO·레벨 변환. 급전핀→RF핀 직선8.3mm 유지; 실제 배선 길이는 미정 |
| IMU | 앞면 좌상단 BNO086·외부32.768kHz·주변 R/C. 전원 인덕터·부저는 하단 |
| MCU/SD/LED | 앞면 중앙 우측 RAK3112. 위쪽 SD 예약18×16mm(기존16×18mm 자리 회전), LED3×3mm 자리4개. MHF4 케이블 기구 미정 |
| UI/부저 | 버튼 접점2개는 앞면 좌측, TCA9535·ESD·부저 드라이버는 뒷면. PT-2040PQ는 앞면 좌하단 |
| 전원/ADC | TPS63070·인덕터는 앞면 하단. 충전/셀 보호·포고IC·MCP6002/분압은 뒷면. C405→VDD 패드 중심1.925mm 유지 |
| CAN | 우하단 ISO1042와RECOM 버스측 전원, CAN 배선 접점은 뒷면. 기존8mm 폭의 L자 절연 rule area를4개 구리층에 유지 |

층 구상은 L1신호/부품·L2접지·L3전원(뒷면RF 아래 접지 기준면)·L4신호/부품이다. 각 절연 영역의 전원/접지를 분리해야 하며 아직 구리면·층 두께·50Ω 선폭은 만들거나 확정하지 않았다. **70×70mm 외곽 자체가 제조사 평가용70×70mm 접지면과 같다는 뜻은 아니다.** 패치 위치·접지 연속성·절연 경계·주변 부품과 케이스 조건이 달라져 RF 튜닝과 실측이 필요하다. 패치 아래 전체를 copper keepout으로 비우지 않는다.

LED4개와microSD는 실제 풋프린트가 아닌 도형 예약이다. 버튼/포고는 기존 배선 접점이며 실물 헤드의 기구를 확정하지 않았다. 배터리/NTC는 외부 부품으로 제외했고 홀더·고정홀은 미작성이다. RF 대안8개도 기존 exclude_from_board대로 제외했다. 공용PCB/별도PCB와 모델별DNP는 미정이다.

**검증:** KiCad10.0.8에서 부품간 courtyard 겹침·관통핀 간섭·패드 단락·실크 충돌0건, 회로도 핀/넷/속성 불일치0건이다. 미선정 풋프린트5건과 미배선409건은 남는다. **제조사 랜드 내부 간격24건(U301/PAM, U501/BQ29700, U601/TPS63070)은 기본0.20mm 규칙의 실제 DRC 오류로 보존했다.** 전역 규칙 완화나 패드 변경으로 숨기지 않았다. 기존PAM EP13·코치보트 본체 절연 급전/USB 선택·방열/RF/EMC/기구는 후속 검증이다. P2는 제조 승인본이 아니다.

[앞뒷면 개요](../preview/placement-overview.png) · [앞면 상세](../preview/placement-front.png) · [뒷면 상세](../preview/placement-back.png) · [앞면3D](../preview/placement-3d.png) · [뒷면3D](../preview/placement-3d-back.png). 3D는 현재 모델이 있는 부품만 표시하며 GNSS 패치/수신부 등 일부 실물은 외곽선/패드로 보인다.

[현재 배치 기록](../reports/placement-4layer.json) · [독립 배치 검사1558항목](../reports/placement-verification.json) · [원시 DRC](../reports/placement-drc.json) · [100mm P1 보존본](../reports/placement-compact-before/) · [최초 빈 PCB 보존본](../reports/placement-before/). 기존MCP6002 검사기도 독립 배치 검사와 현재 board/netlist/DRC 해시를 대조한다.

검사만 할 때 설치된 KiCad Python으로 `support/scripts/verify_board_placement.py`를 실행한다. PCB 변경 후에는 `pcb drc --schematic-parity --format json`으로 원시 DRC를 먼저 갱신한다. P1 생성기 `place_board_4layer.py`는 P2 이후 되돌림을 차단했다. `compact_board_placement.py`도 수동 편집된 보드를 덮어쓰지 않도록 해시를 검사한다. 배치 참고 제조사 자료는 보관한 TPS63070 §11, BQ24074 §11, ISO1042 §9, MCP6002 §4.4, TE/Linx ANT-GNCP-TH258L15 데이터시트다.

## 프로젝트 라이브러리

KiCad의 라이브러리 이름은 **`sailing_device_reference` 하나**다. 메인 프로젝트와 시험 프로젝트가 같은 자산을 사용한다.

- [심볼 42개](../../libs/sailing_device_reference.kicad_sym)
- [풋프린트 42개](../../libs/sailing_device_reference.pretty)
- [STEP 24개](../../libs/3dmodels/sailing_device_reference.3dshapes)

부품명·핀·패드 치수는 유지했다. 중복 C_0805만 동일 형상을 확인해 합쳤다. 이전 4개 이름은 출처/검사 그룹으로 기록하며 라이브러리 선택창에는 등록하지 않는다. [통합 검증](../reports/library-merge.json) · [원본 백업](../tests/archive/library-before-merge-2026-12-07.zip).

## 현재 회로

RAK3112 모듈 작업 옵션, BNO086 칩 직접 실장, Telit SE868SY-D, PT-2040PQ/PAM8904E, 18650 1S1P, 버튼 2개·단색 LED 4개, NMEA 2000 CAN, microSD가 포함된 기존 통합 회로다. **두 모델의 실장 구분과 코치보트 절연 본체 급전·USB 입력 선택은 아직 CAD에 반영되지 않았다.** Seeed 상세 품번과 물리 SD 소켓 등 미선정 부품은 임의로 확정하지 않는다.

- GNSS: 기존 UART1 TX43/RX44, PPS21, 1.8V 레벨 변환.
- BNO086: 전용 I²C0 SDA17/SCL18, INT14.
- SD: 전용 SPI2 MISO10/MOSI11/CS12/SCK13. LoRa: 모듈 내부 SPI3.
- UI: I²C1 SCL40/SDA41, 버튼 INT→RTC GPIO2. CAN: TWAI TX38/RX42.

[전체 핀맵](module-pinmap.md) · [12페이지 A4 PDF](../preview/support-circuits.pdf) · [전체 BOM](../reports/support-bom-review.csv) · [회로 근거](support-circuits.md) · [UI/CAN](ui-can.md)

회로는 MCP6002 주변회로를 포함해188개 컴포넌트다. 기존 PAM8904E EP13의 전기 연결 미확인 1건은 그대로 남아 있다. 회로 검증과 PCB 제조 완료는 구분한다.

## 편집 후 확인

프로젝트 상위 폴더에서 다음 순서로 실행한다. 현재 편집본을 내보내고 검사하며 회로를 재생성하지 않는다.

```sh
python3 kicad/support/scripts/export_support_review.py
python3 kicad/support/scripts/verify_mcp6002_adc.py
python3 kicad/support/scripts/verify_gnss_compatible.py
python3 kicad/support/scripts/verify_bno_i2c_sd.py
python3 kicad/support/scripts/verify_ui_can.py
python3 kicad/support/scripts/verify_support_circuits.py
python3 kicad/support/scripts/export_module_pinmap.py
```

최초 생성기·이미 적용한 일회성 이행 스크립트는 과거 경로/회로로 되돌리지 않도록 실행을 차단했다. 시험 보드 생성기는 `tests/`를 대상으로 하며 기존 덮어쓰기 보호를 유지한다. 라이브러리는 `libs/` 한 곳에서 관리한다. 시험 프로젝트는 같은 폴더 안의 테이블로 `../../libs/`를 참조하고, 시험 보드에 저장된 STEP 경로도 그 위치를 기준으로 한다. 모든 CAD 자산은 `kicad/` 내부에서 해결한다.

[시험 프로젝트 안내](../tests/README.md) · [라이브러리 기준](library-standards.md) · [초기 작업 이력](project-history.md) · [파일 이동·검증 기록](../reports/folder-layout-migration.json)
