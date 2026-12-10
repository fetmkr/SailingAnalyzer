# 라이브러리 작성·보관 기준

**C14 · 2026-12-09:** USB U21은 기존 USBLC6 제조사 랜드를, C70은 기존0603 Normal 랜드를 재사용했다. 라이브러리 파일은 변경하지 않았다. 제품 `sailing_device_main.kicad_dru`에서 U3 내부 Pad–Pad와 U8 내부 Pad–Pad에만0.15mm 간격을 적용한다. 기본0.20mm·제조사 패드 크기는 유지하며 다른 부품/배선으로 예외를 확장하지 않는다. [근거·검증](review-c14.md).

**2026-12-09 C8 · J12 표면 테스트 패드:** 사용자 “그냥 패드로 뽑자”에 따라 J12를 **2×4 표면 패드8개, 피치2.54mm, 패드1.5mm**로 변경했다. 구멍·페이스트·커넥터·상대 하우징·STEP 없이 앞(34.5,46)mm에 둔다. 기존8개 연결과 R73–R76 기본 미실장 선택은 유지한다. J12는 BOM/CPL 제외이며 구매 수량0이다. OLED는 J13 Qwiic을 사용한다. 100×50mm·4층·192개 풋프린트·무배선, 다른191개 부품은 그대로다. 아래 C7 GH8 표기는 이전 이력이다.

**C7 · 2026-12-09:** J12를 이잉크 드라이버용 GH8로 변경했다. JST GH 도면과 대조한 공식 KiCad normal 풋프린트·STEP를 프로젝트 내부에 추가했고 기존 GH12는 보존했다. 제조사 참조랜드와 KiCad의 toe 길이 차이는 [8핀 연결 기록](expansion-selection.md)에 명시했다. 심볼은 기존 연결 위치를 유지한100mil 핀 간격과50mil 글자 크기이며, 원점 기준50mil 오프셋·일렬 passive 핀·제조사 필드·상대 STEP 경로는 프로젝트 예외다. 전체 KLC 인증을 뜻하지 않는다.

**C6 · 2026-12-08:** J1 GH6을 여섯 신호 그대로 내부 정비 패드로 교체했다. 패드1=3V3,2=GND,3=TX43,4=RX44,5=BOOT_N,6=RESET_N. J2 USB와 나머지 커넥터·GPIO는 동일하다. [치수·BOM 제외·프로젝트 예외](j1-service-pads.md).

2026-12-08 Qwiic J13: 공식 KiCad JST SH normal 랜드와 STEP를 프로젝트 내부로 복사했다. 랜드 치수는 JST 도면과 대조했으며, 심볼100mil 그리드/50mil 글자 크기를 적용했다. 커넥터의 일렬 passive 핀·제조사 추적 필드·프로젝트 상대 STEP 경로는 KLC 검사 예외로 기록한다. [부품별 근거](qwiic-connector.md).


**2026-12-08 새 안테나:** ANT-GNCP-TH258L15 심볼·풋프린트·명목 STEP를 추가했다. Taoglas 자산은 보존하며 그 원점·RF 특수 패드 규칙을 새 안테나에 복제하지 않는다. [제조사 근거와 프로젝트 공정값](antenna-th258l15.md).

**2026-12-08 JST 추가:** 공식 KiCad JST-PH SMT 풋프린트의 치수는 유지하고 모델 경로만 프로젝트 상대 경로로 바꿨다. 전용 심볼·명목 외형 STEP의 제조사 근거, 원점/3D 범위는 [JST 기록](jst-battery.md)을 따른다.

2026-11-30 사용자 지침 반영. “최대한 CERN 기준”은 현재 작업에서 **공식 KiCad Library Conventions(KLC)을 가능한 한 준수한다**는 실무 기준으로 적용한다. CERN 인증 또는 확인하지 않은 별도 CERN 표준의 충족 선언은 아니다. [공식 KLC](https://klc.kicad.org/).

## 회로도 작성과 라이브러리 규칙의 구분

KLC는 라이브러리 작성 규칙이다. 회로도 문서 표현은 [IEC 61082-1](https://webstore.iec.ch/en/publication/4469), 전기 기호는 [IEC 60617](https://webstore.iec.ch/en/publication/2723)에서 다룬다. 관련 R/L/C의 근접 배치와 직접 배선, 전원·접지 방향, 라벨과 바이패스 커패시터 표시 등 이번 프로젝트의 회로도 관례는 [주변회로 문서](support-circuits.md#회로도-가독성-정비)를 따른다. 표준 전체 조항의 적합성 인증을 의미하지 않는다.

## 폴더와 경로

현재 라이브러리는 프로젝트명 `sailing_device_reference` 하나다. 아래 과거 그룹별 수치는 해당 작업 당시의 검토 범위다. 통합 자체로 미완료 KLC 항목이 완료된 것은 아니다.

2026-12-07 정리: 제품 프로젝트의 자산 경로는 기존과 같다. `tests/`로 이동한 독립 시험 프로젝트에 한해 라이브러리 테이블과 보드 STEP는 `${KIPRJMOD}/../../libs/`를 쓴다. 이 상대 경로는 동일 `kicad/` 내부에 머물며 라이브러리 복제·전역 환경변수·심볼릭 링크를 사용하지 않는다.

```text
kicad/
  sym-lib-table
  fp-lib-table
  libs/
    sailing_device_reference.kicad_sym
    sailing_device_reference.pretty/*.kicad_mod
    3dmodels/
      sailing_device_reference.3dshapes/*.step
      source/                         # FreeCAD/생성 코드·원본
    KiCad-library-LICENSE.md
    upstream-footprints.json
  sources/                            # 데이터시트·판본·출처
```

심볼: `${KIPRJMOD}/libs/sailing_device_reference.kicad_sym`  
풋프린트: `${KIPRJMOD}/libs/sailing_device_reference.pretty`  
3D 예시: `${KIPRJMOD}/libs/3dmodels/sailing_device_reference.3dshapes/<footprint-name>.step`

이 경로는 전역 라이브러리 환경변수 대신 사용하는 프로젝트 로컬 정책이다. 전체 `kicad` 폴더를 다른 컴퓨터로 옮겨도 CAD 자산을 찾을 수 있어야 한다. 아직 없는 모델 파일을 연결하거나, 외부 파일을 가리키는 심볼릭 링크로 대체하지 않는다. 라이브러리 원본·하위 의존성도 함께 보관한다.

기존 범용 풋프린트 9개는 이미 설치본에서 복사돼 있다. 최초 생성기는 이제 기본적으로 이 로컬 사본을 재사용한다. 빠진 파일을 설치본에서 처음 가져와야 할 때만 `--kicad-share`를 명시한다. KiCad 실행 프로그램·Python 실행 환경의 위치는 CAD 라이브러리 파일 의존성과 구분한다.

## 작성 기준

**사용자 지정 NC 표시 예외:** 미사용 핀도 숨기지 않고 번호·이름을 표시하고 회로도에 ×를 붙인다. 제조사 핀 번호와 `no_connect` 전기 타입은 유지한다. [KLC S4.6](https://klc.kicad.org/symbol/s4/s4.6/)의 숨김 요구와 다른 프로젝트 규칙이며 [적용 부품·검증 범위](support-circuits.md#미사용-핀-표시)를 따른다. 공통 연결 핀의 스택이나 연결 미확인 핀을 NC로 바꾸는 지침이 아니다.

| 대상 | 적용할 기준 |
|---|---|
| 공통 | KLC G1: 명확한 영문 명명, 기능별 분류, UTF-8/LF, 출처와 라이선스 기록 |
| 심볼 | S3/S4: 기본 50mil(1.27mm) 글자, 100mil(2.54mm) 핀 연결 그리드, 기능별 배치·전기 타입·active-low 표기. 작은 심볼 예외는 해당 규칙에 따라 기록 |
| 심볼 연결 | S5/S6: 정확한 로컬 footprint와 filter, 설명·키워드·데이터시트·MPN, 제조사 핀 번호 유지 |
| 풋프린트 | F4/F5: 제조사 패드 우선, pin1 식별, 실크/Fab/Courtyard 역할 분리, Fab의 `${REFERENCE}`, 외형·간격·마스크·paste 점검 |
| 원점 | SMD는 몸체 중심, THT는 원칙적으로 pin1. 특수 안테나 등 다른 기준을 사용하면 좌표·CPL·3D 정렬 영향 기록 |
| 3D | M1/M2: STEP, 실치수, 원점·축·높이 정합, scale 1·offset 0·rotation 0으로 연결 가능한 모델. 직접 제작한 모델은 FreeCAD/생성 원본도 보관 |
| JLC 대응 | 제조사 원형과 제조 검토용 변형을 별도 이름으로 유지. DFM 때문에 RF 패드를 바꾸면 RF 재검증 항목으로 관리 |

KLC도 [제조사 권장 사항을 우선](https://klc.kicad.org/footprint/f4/f4.1/)한다. 안테나처럼 특별한 구리 간격이 필요한 경우에는 [로컬 clearance 예외](https://klc.kicad.org/footprint/f4/f4.6/)가 허용된다. KLC에 맞춘다는 이유로 제조사 RF 치수를 일반값으로 바꾸지 않는다.

3D 형식과 정렬 근거: [STEP 요구](https://klc.kicad.org/model/m2/m2.1/), [정렬·스케일·회전](https://klc.kicad.org/model/m2/m2.2/). 상용 제조사 모델은 이용/재배포 조건을 함께 기록하고, 원본 모델을 입수하지 못한 경우 편집 원본 확보 완료라고 쓰지 않는다.

## 현재 A0 점검 상태

2026-12-06 별도 `Sailing_Device` 라이브러리에는 6개 심볼·6개 풋프린트·6개 STEP와 모델 원본을 추가했다. [선정 부품의 검사·예외·미확인 사항](selected-parts-library.md)을 따른다. 같은 날 KLC 정비로 RAK pin1도 좌측 상단으로 회전하고 STEP를 맞췄다. SMD roundrect·텍스트·실크·Fab·NC 배치를 수정했다. PAM 라이브러리의 clearance는 미설정이며 검토 PCB 내부의 0.15mm 규칙으로 분리했다. [공식 검사 기록과 프로젝트 예외](../reports/klc/README.md)를 따른다. 아래 A0 항목은 **기존 Sailing_GNSS**에 대한 기록이다.

**프로젝트 내부 보관·연결은 확인했다. KLC 전체 준수 검사가 끝난 상태는 아니다.**

- 심볼 12개와 풋프린트 15개는 로컬 라이브러리에 있다. 라이브러리 테이블, 회로 심볼 참조, footprint 연결이 해당 폴더에서 해결된다. 현재 외부 3D 파일 참조는 없으며 실제 STEP 모델도 아직 없다.
- Taoglas 급전 패드의 앞/내층·뒷면 간격과 동일 전기 핀의 두 구리 형상은 제조사 RF 형상을 표현한다. 일반 부품 규칙으로 통합하지 않는다.
- 안테나의 현재 원점은 body 중심이고 pin1은 (0,+2.5mm)다. **F7.2의 일반 THT pin1 원점과 다른 프로젝트 예외**다. 기존 배치·검증 좌표를 보존하며, pin1 원점으로 바꿀 때에는 PCB 배치 보정·3D·CPL를 함께 변경한다.
- 제조사 원형의 PTH 링0.10mm와 JLC 후보 링0.25mm는 구분한다. 제조사 원형은 현재 JLC 일반 제조 조건 검토가 남아 있다.
- 직접 만든 심볼 일부는 1.27mm 간격의 핀 위치·40mil 글자를 사용한다. Telit RFU 핀열과 호스트 헤더의 100mil 그리드 정리, 기능/전압을 덧붙인 핀 이름과 제조사 명칭의 구분, footprint filter·검색 키워드 보강은 다음 해당 라이브러리 편집 때 함께 점검한다. ERC 통과가 이 항목의 KLC 통과를 대신하지 않는다.
- 직접 만든 풋프린트 3종은 Fab의 `${REFERENCE}`와 Telit Fab pin1 모따기 표기 등 보강이 남아 있다. 범용 풋프린트 9개는 공식 KiCad 사본이다. 라이브러리 구조를 바꿀 때 기존 참조도 함께 이행한다.

초기 A0 점검에서는 회로의 전기 연결이나 PCB 패드 치수를 변경하지 않았다. 2026-12-06 후속 제조사 대조에서는 전기 연결을 유지하면서 U2–U5·Q1의 패드만 수정했다. [별도 검사·원문·예외](manufacturer-audit-2026-12-06.md)를 따른다. 이후 실제 모델·라이브러리를 만들거나 수정할 때 위 기준을 적용하고, 남은 항목을 해결한 범위만 검사 완료로 기록한다.

신규 제조사 랜드 3종의 F6.3(Nexperia 직사각형)은 제조사 도면을 우선한 기록된 예외다. F9.3(3D 모델 부재) 3건은 미완료 항목이며 예외 통과로 숨기지 않는다. TI R0.05, 제조사 스텐실 치수와 프로젝트 mask +0.05를 구분한다.
