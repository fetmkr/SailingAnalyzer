# Sailing_Device KLC 검사 · 2026-12-06

사용자 “cern 표준기준으로 라이브러리 만들어라” 요청에 따라 **공식 KiCad Library Conventions(KLC)**을 적용했다. 이번 수정 범위는 새 `Sailing_Device`의 심볼 6개·풋프린트 6개·STEP 6개와 독립 검토 회로/PCB다. CERN 인증이나 공식 KiCad 라이브러리 등재를 뜻하지 않는다.

## 결과

- 공식 검사: **문서화한 프로젝트 예외 외 지적 0개**. NC 표시 변경 후 원시 결과는 오류 8그룹·경고 16그룹이며, 검사 도구 종료코드는 심볼/풋프린트 모두 3이다. 이를 “KLC 오류0”으로 바꿔 기록하지 않는다.
- [기계 판독 결과·자산 SHA-256](device-klc-verification.json): `PASS_WITH_DOCUMENTED_PROJECT_EXCEPTIONS`.
- [심볼 원문](Sailing_Device-symbols-after.txt) · [XML](Sailing_Device-symbols-after.xml), [풋프린트 원문](Sailing_Device-footprints-after.txt) · [XML](Sailing_Device-footprints-after.xml). 전체 기본 규칙을 실행했으며 경고 숨기기·규칙 제외 옵션을 쓰지 않았다.
- 제조사 핀 번호·패드 치수·경로·파일 정합 [278개 검사 통과](../device-library-verification.json). [검토 ERC](../device-library-erc.json)·[검토 DRC](../device-footprints-drc.json) 위반0. 모든 단자는 의도적으로 미연결인 카탈로그이므로 제품의 전기적 완성을 검증한 것이 아니다.
- [STEP 6개 재열기·실치수 검사](../device-model-verification.json), [회로도](../../preview/selected-parts/selected_parts_library_review.png)·[풋프린트](../../preview/selected-parts/footprints.png)·[KiCad 3D 미리보기](../../preview/selected-parts/board-3d.png) 확인.
- 초기 KLC 정비에서는 기존 GNSS가 변경 전 해시와 일치했다. 이후 사용자가 요청한 제조사 대조에서 GNSS 심볼·회로·PCB를 범위 제한 수정했으므로 현재의 보존 근거는 [별도 전후 검증](../manual-audit-2026-12-06/verification.json)이다. 기존 라이브러리의 별도 KLC 지적은 이번 통과 범위에 포함하지 않는다.

## 수정한 규칙과 실제 적용

| 규칙 | 반영 내용 |
|---|---|
| [S4.1](https://klc.kicad.org/symbol/s4/s4.1/) | 100mil 핀 그리드 유지. BNO086의 19·20번 세 기능은 기본 이름+alternate pin으로 표현 |
| [S4.3](https://klc.kicad.org/symbol/s4/s4.3/), [S4.6](https://klc.kicad.org/symbol/s4/s4.6/) | 최초에는 NC를 몸체 내부에 개별 숨김. 후속 사용자 요청으로 NC 스택 없이 외곽에 번호·이름·미연결 × 표시; 아래 S4.6 예외 적용 |
| [S6.1](https://klc.kicad.org/symbol/s6/s6.1/), [S5.2](https://klc.kicad.org/symbol/s5/s5.2/) | 부저 접두사 LS, 부품별 footprint filter와 설명 정리 |
| [F4.2](https://klc.kicad.org/footprint/f4/f4.2/) | RAK3112 pin1을 좌측 상단으로 90° 회전. 심볼 참조·풋프린트·STEP·검토 PCB 함께 갱신 |
| [F4.6](https://klc.kicad.org/footprint/f4/f4.6/) | PAM 라이브러리 clearance 미설정. 카탈로그 PCB U4 내부 패드 간격만 0.15mm 보드 규칙으로 검사 |
| [F5.1](https://klc.kicad.org/footprint/f5/f5.1/), [F5.2](https://klc.kicad.org/footprint/f5/f5.2/), [F5.3](https://klc.kicad.org/footprint/f5/f5.3/) | Ref/Value 1mm·선폭0.15mm, 실크0.12mm, Fab0.1mm·모따기·참조, Courtyard0.05mm. 작은 Fab 참조0.5mm·선폭0.075mm |
| [F6.3](https://klc.kicad.org/footprint/f6/f6.3/) | SMD roundrect, 모서리 반지름은 짧은 변의25% 이하0.25mm. 제조사 랜드 중심·외곽 치수·피치 유지 |
| [F9.1](https://klc.kicad.org/footprint/f9/f9.1/), [M2.2](https://klc.kicad.org/model/m2/m2.2/) | 풋프린트 설명에 제조사 자료 링크 추가. STEP 실치수·원점 정렬, 이동0·회전0·배율1 |

## 의도적으로 유지한 프로젝트 예외

| 범위 | 공식 검사 지적 | 근거 |
|---|---|---|
| BNO086·RAK3112 RF/IPEX | S4.6 NC 표시 경고3그룹 | 사용자가 모든 NC 번호/이름과 × 표시를 명시적으로 요청했다. BNO9핀·RF9핀·IPEX11핀 집합만 허용하며 전기 타입 no_connect와 실제 미연결을 독립 검사한다. KLC 기본 숨김 규칙과 다른 프로젝트 선택이다 |
| STEP 6개 | F9.3의 전역 모델 경로/디렉터리 요구: 오류6·경고6그룹 | 사용자가 모든 자산을 `kicad/`에 보관하도록 지시했다. `${KIPRJMOD}/libs/3dmodels/Sailing_Device.3dshapes/`로 연결하고 존재·배율·이동·회전을 별도 확인한다. 전역 `${KICAD10_3DMODEL_DIR}`로 바꾸지 않는다 |
| 심볼 6개 | S6.2 추가 필드 경고6그룹 | 프로젝트 BOM에 필요한 Manufacturer·MPN·LCSC와 미확인 사항을 드러내는 Variant·Selection·Review 필드를 유지한다. 필드별 허용 목록으로 검사하며 다른 S6.2 문제는 통과시키지 않는다 |
| 일반 18650 심볼 | S6.2 데이터시트 오류1, S5.2 filter 부재 경고1그룹 | 셀 품번·전극 연결·홀더가 미선정이다. 특정 제품 데이터시트나 전기 풋프린트를 임의로 지정하지 않는다. `~`는 KiCad 10 임시 정규화 과정에서 빈 문자열로 저장된다 |
| 18650 명목 외형 | F9.1 데이터시트 URL 오류1그룹 | 제조사 부품이 아닌 18×65mm 명목 기구 외형이다. 전기 패드가 없고 BOM·좌표 출력에서 제외된다 |

프로젝트별 선정 부품을 하나의 `Sailing_Device` 네임스페이스로 묶는 구조 역시 공식 배포 라이브러리의 기능별 분류와 다른 로컬 구성이다. 공식 배포에 기여할 때는 분류·라이선스·메타데이터를 별도로 맞춰야 한다. 자동 도구가 KLC의 모든 수동 검토 항목을 대신하지는 않는다.

PAM 중앙 패드 `EP_VERIFY`의 전기 연결, RAK 래스터 랜드 도면 해석과 주문 옵션, 배터리 홀더, 실물 조립 및 RF/제조 검증은 [부품 문서](../../docs/selected-parts-library.md)에 남겨 두었다.

## 도구와 재현

KiCad 10.0.1, 공식 [kicad-library-utils](https://gitlab.com/kicad/libraries/kicad-library-utils) 커밋 `90b0af91eaffcd91552027c3bfd166896f78c7de`를 사용했다. 검사 도구 코드는 수정하지 않았으며 CAD 파일의 실행 의존성도 아니다.

```sh
python3 kicad/scripts/check_device_klc.py --utils /path/to/kicad-library-utils
```

필요하면 `--cli /path/to/kicad-cli`를 지정한다. 검사 도구가 KiCad 10 심볼 직렬화를 요구하므로 **임시 사본만** `kicad-cli sym upgrade`로 정규화한다. 원본을 덮어쓰지 않는다. 검사기 실행 실패·전체 부품 누락·허용 목록 외 진단은 실패로 처리하고 원문 TXT/XML을 보존한다.

`*-before.txt`는 수정 전 기록이다. 심볼의 `*-before.txt` 중 처음 것은 버전 파서 거부이며, 실제 수정 전 심볼 결과는 `*-normalized-before.txt`다. `Sailing_GNSS-*`는 기존 라이브러리를 읽기만 한 별도 현황이고, 이번 수정 완료 기록은 `Sailing_Device-*-after.*`다.


## 별도 매뉴얼 재검토와 최신 수량

같은 날 사용자 요청으로 [매뉴얼을 다시 대조](../../docs/selected-parts-library.md#제조사-매뉴얼-재대조--2026-12-06)한 결과, 근거 없는 RAK 8MB Flash 심볼 2개를 제거했다. 현재 위 결과는 **심볼6개·풋프린트6개**를 검사한 최신 보고서다. 삭제 전 8심볼/393개 검증 결과는 `pre-manual-review/`에 보관한 과거 이력이다. 해당 메모리 정정 단계에서는 STEP와 풋프린트·검토 PCB에 변경이 없었다. 이후 전체 매뉴얼 대조에서 STEP 상세 형상을 제거했으며 현재 자산 해시는 최신 보고서에 반영했다.


## GNSS 제조사 랜드의 별도 검사

후속 생성한 GNSS 랜드3종은 이 문서의 Sailing_Device 예외 통과에 합산하지 않는다. [원문](../manual-audit-2026-12-06/manufacturer-footprints-klc.txt)에는 제조사 직사각형 패드 F6.3 경고1그룹과 3D 미연결 F9.3 오류3그룹이 남는다. [대조 문서](../../docs/manufacturer-audit-2026-12-06.md)에서 제조사 우선 예외와 미완료 항목을 구분했다.
