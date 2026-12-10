# KiCad 초기 작업 이력

2026-12-07 폴더 정리 전 README를 보존한 기록이다. 현재 진입점·구성은 [프로젝트 안내](../../README.md)를 따른다. 아래 8장/9장·10.0.1·GNSS 단독 설명은 해당 작업 시점의 내용이다.

# 경기정 단말기 · KiCad 프로젝트

**현재 사용 버전 · 2026-12-07: KiCad 10.0.8.** 사용자 확인과 설치된 앱 버전을 대조했다. 현재 통합 프로젝트는 [sailing_device_reference.kicad_pro](../../sailing_device_reference.kicad_pro)다. 아래 10.0.1 표기는 최초 초안의 과거 검증 기록이다.

[모듈 목록과 ESP32 전체 핀맵](module-pinmap.md): 현재 회로의 주요 부품 목록, ESP32-S3 GPIO45개, RAK3112 물리 패드44개, TCA9535 포트16개를 정리했다. GPIO 번호와 모듈 패드 번호를 구분한다.

**최신 버스 배정 · 2026-12-07:** **BNO086 전용 I²C0: SDA17/SCL18, INT14, 400kHz·0x4A / SD 전용 SPI2: MISO10/MOSI11/CS12/SCK13, 20MHz 초기값 / 내부 LoRa SPI3 / UI 전용 I²C1: SCL40/SDA41, INT2**이다. GNSS UART1 TX43/RX44는 기존 시험기와 같게 복구했다. GPIO9는 여유, 콘솔은 USB19/20이다. [변경 근거·제약](ui-can.md).

**UI/CAN:** 버튼2개(인터럽트로sleep깨우기),독립단색LED4개,절연NMEA2000 CAN을 반영했다. [현재 GPIO 배정·제조사 근거·최신 연결 검사](ui-can.md), [12장 A4 PDF](../preview/support-circuits.pdf). GPS는UART/PPS유지. 아래9장/126개등의수치는앞선작업이력이다.

**PDF 용지:** [전체 회로도 PDF](../preview/support-circuits.pdf)의12페이지를 모두 **가로 A4(297×210mm)**로 통일했다. 이후 `scripts/export_support_review.py`로 갱신할 때도 도면 비율·벡터·링크를 유지해 같은 크기로 출력한다.

**미사용 핀 표시:** 숨겨져 있던 BNO086·RAK3112·BQ29700의 NC19개를 번호·이름·미연결 ×와 함께 표시했다. RAK IPEX 라이브러리 옵션과 부품 검토 시트도 반영했다. [최신 회로 PDF](../preview/support-circuits.pdf), [변경·검증](support-circuits.md#미사용-핀-표시).

**회로도 가독성 정비:** 하위8장의 R/L/C를 관련 부품 근처에 배치하고91개 연결을 직접 배선했다. 부품 값·전기 연결·PCB 패드 치수는 유지했다. [최신12장 PDF](../preview/support-circuits.pdf), [배치 원칙·검증 기록](support-circuits.md#회로도-가독성-정비), [연결 보존 검사](../reports/schematic-layout-verification.json).

**2026-12-06 필수 주변회로 통합:** [sailing_device_reference.kicad_pro](../../sailing_device_reference.kicad_pro)를 열면 GNSS, BNO086 칩, RAK3112 모듈, 부저, 18650 **1S1P** 충전·보호·3.3V 전원, 외부 인터페이스와 **OCVPB21 양방향 포고 입력을 연결한9장 회로**를 볼 수 있다. [구성·제조사 근거·검증·남은 항목](support-circuits.md). OCVPB21 심볼·전용풋프린트·STEP/원본은 모두 프로젝트 안에 있다. 새 전원 부품은 설계 제안이며 PAM EP 미확인과 제품 PCB 배치·배선은 남아 있다. 아래 기존 GNSS 단독 프로젝트의 설명·검증 결과와 구분한다.

2026-11-30 · A0 회로·라이브러리 초안 · KiCad **10.0.1**에서 검증

**2026-12-06 선정 부품 라이브러리 추가:** `Sailing_Device`에 **BNO086 칩**, RAK3112 16MB Flash 모듈의 안테나별 심볼, PT-2040PQ, PAM8904EGPR, 18650 배터리 심볼을 추가했다. **심볼 6개·풋프린트 6개·로컬 STEP 6개**이며, 기존 프로젝트에서 바로 선택할 수 있다. [부품별 내용·제작 전 확인](selected-parts-library.md), [심볼 확인용 프로젝트](../tests/selected_parts_library_review.kicad_pro), [풋프린트·3D 확인용 PCB](../tests/selected_parts_footprint_review.kicad_pcb), [3D 미리보기](../preview/selected-parts/board-3d.png).

**KLC 정비 완료 · 2026-12-06:** 새 라이브러리의 핀 배치·패드 모양·텍스트·실크·Fab·RAK 방향과 3D를 공식 KLC 기준으로 수정했다. [공식 검사 기록](../reports/klc/README.md)에 프로젝트 경로·BOM 필드·미선정 배터리의 예외를 남겼다. 기존 `Sailing_GNSS` 전체의 KLC 완료를 의미하지 않는다.

새 라이브러리는 제조사 핀·치수와 파일 정합 **278개 검사 통과**, 확인용 ERC·DRC 위반0이다. **PAM8904E 중앙 패드 전기 연결, RAK 제조 도면의 치수 해석과 실제 주문형식은 제작 전 확인 대상**이다. 배터리는 명목 외형이며 홀더가 아니다. Seeed 등 품번 미특정 부품은 임의로 생성하지 않았다. 후속 제조사 대조에서 GNSS 주변 5개 부품의 랜드를 수정했다. 회로 연결·배치는 보존했다.

**전체 제조사 대조 정정 · 2026-12-06:** TPS7A20·SN74AXC1T45·2N7002를 제조사 전용 랜드로 교체해 실제 U2–U5·Q1에 적용하고, 3D 모델에서 근거 없는 상세 형상을 제거했다. [부품별 출처·전후 수치·미확인 사항](manufacturer-audit-2026-12-06.md). 전후 보존/치수217개·GNSS190개 검사 통과, ERC0·DRC 기타위반0·회로도 불일치0이며 미배선80은 남아 있다. 새 GNSS 풋프린트의 STEP는 미연결이다.

**기존 GNSS만 보려면 `telit_gvlb256_reference.kicad_pro`를 연다.** 심볼과 풋프린트는 프로젝트 안에 있으며 `${KIPRJMOD}` 상대 경로로 연결돼 있다. 전역 라이브러리 설정이나 별도 다운로드 없이 수정할 수 있다.

**라이브러리 관리 결정 · 2026-11-30:** 사용자 요청에 따라 공식 KLC를 최대한 따르고, 심볼·풋프린트·3D 모델과 편집 원본을 모두 이 `kicad` 폴더 안에서 관리한다. [작성 기준·현재 KLC 점검 상태](library-standards.md), [작업 지침](../../AGENTS.md). 기존 A0의 전기 검사 통과와 KLC 전체 준수 여부는 구분한다.

현재 기본 수신기 **Telit SE868SY-D 표준 1.8V형**, 작업용 안테나 **Taoglas GVLB256.A 수동 L1/L5 패치**를 기준으로 했다. 안테나는 기존 우선 후보를 회로 작업 대상으로 사용한 것이며 주문 완료·최종 성능 선정으로 기록하지 않는다. 이 프로젝트는 GNSS 주변 회로다. ESP32-S3, 배터리·충전, 무선·센서 전체 회로는 아직 포함하지 않는다.

## 들어 있는 파일

| 파일 | 용도 |
|---|---|
| [KiCad 프로젝트](../tests/telit_gvlb256_reference.kicad_pro) | 처음 열 파일 |
| [회로도](../tests/telit_gvlb256_reference.kicad_sch) · [PDF 미리보기](../preview/schematic.pdf) | 전원, 수신기, RF 정합, UART/PPS 변환, 리셋, 시험 패드 |
| [PCB 초안](../tests/telit_gvlb256_reference.kicad_pcb) | **배선 0개**인 70×70mm 평가용 배치 시작점; 4층 제안, 접지 존은 아직 채우지 않음 |
| [심볼 라이브러리](../../libs/sailing_device_reference.kicad_sym) | 전용·기본 심볼 12개 |
| [풋프린트 라이브러리](../../libs/sailing_device_reference.pretty) | 표준 9개 + Telit 1개 + 안테나 2종 + 제조사 랜드 3종 = 15개 |
| [설계 근거·핀 연결·검증 대기](design-notes.md) | 필수 회로와 제안 부품, 제조사 수치, RF 배치 조건 |
| [UART·I²C·SPI 재조사](telit-host-interfaces-research-2026-11-30.md) | SPI roadmap 각주, NMEA와 바이너리 구분, Telit V50에서 남은 확인 |
| [JLCPCB / EasyEDA 인계](jlcpcb-handoff.md) | 직접 제조 파일 내보내기와 변환 주의점 |
| [검토용 BOM](../reports/bom-review.csv) | DNP 포함; MPN 미선정 수동 부품 표시 |
| [JLC 형식 SMT BOM 초안](../reports/jlcpcb-bom-DRAFT.csv) | DNP·수동 조립 부품 제외; 발주용 완성 BOM 아님 |
| [연결·치수 검사](../reports/verification.json) · [ERC](../reports/erc.rpt) · [PCB DRC](../reports/pcb-drc-draft.json) | 파일별 검증 결과; 미배선 항목은 남아 있음 |
| [자료 출처](../sources/manifest.json) | 제조사 자료 URL·판본·로컬 파일 SHA-256·확인 범위 |

## 현재 완료 범위와 다음 작업

- 전원 1.8V, 32핀 연결, UART 기본 선택, RF DC 차단, 안테나 정합 자리, 3.3V 호스트 인터페이스를 연결했다.
- Telit과 안테나의 설치된 KiCad 기본 라이브러리가 없어 제조사 도면으로 만들었다. TI·리셋 부품 심볼도 핀표에 맞췄고, 범용 풋프린트는 설치된 공식 KiCad 라이브러리를 프로젝트에 복사했다.
- 회로 **ERC 오류0·경고0**, 연결·핀·풋프린트 치수 검사 **190개 통과**. KiCad PCB 검사에서 회로와의 불일치0·배치/실크 등 기타 위반0이며, **미배선 항목80개**가 남아 있다. 이 결과는 JLC 전용 제조 조건이나 RF 성능 검증 통과를 뜻하지 않는다.
- **Telit 최신 HW Guide r17·최신 EVK 회로도와의 대조**, 안테나 홀 테두리의 JLC 제조 조건 조정, 실제 보드 적층에 맞는 50Ω 배선, 최종 케이스 안테나 튜닝이 남아 있다. [세부 목록](design-notes.md#제작-전-남은-확인).
- 70×70mm는 Taoglas의 평가 접지면 기준이다. 경기정 제품의 크기 확정이나 사용자 최대 크기 요구로 사용하지 않는다.

## 회로를 고친 뒤 검토 파일 갱신

프로젝트 상위 디렉터리에서:

```sh
python3 kicad/support/scripts/export_review.py
```

이 명령은 현재 회로도에서 ERC·PDF·XML 연결 목록·BOM만 갱신한다. 회로도나 PCB를 다시 만들지 않는다. PCB 편집은 KiCad의 **Update PCB from Schematic(F8)**로 이어간다.

`scripts/build_starter.py`와 `scripts/build_board.py`는 최초 초안을 재현하는 생성기다. **수동 편집 후 재실행하면 기존 편집을 덮어쓸 수 있으므로** 재생성이 필요한 경우에만 복사본에서 사용한다. `verify_design.py`는 KiCad의 `pcbnew` Python이 필요하며 현재 기준 핀 연결·풋프린트 치수·보드와 회로 연결을 비교한다. 설계를 바꾸면 해당 검증 조건도 변경 의도에 맞게 갱신한다.

기존 `Sailing_GNSS` 부품의 STEP는 아직 없다. 새 `Sailing_Device`에는 위 6개 STEP와 편집 가능한 생성 원본을 포함했다. PCB 외곽·부품 실장 높이·케이스 간섭은 별도 기구 검토가 필요하다. 제조사 원문 자료의 권리는 각 제조사에 있고, 복사한 KiCad 범용 풋프린트의 출처·라이선스는 [libs](../../libs/KiCad-library-LICENSE.md)에 보관했다.
