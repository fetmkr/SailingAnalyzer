# 시험·검토용 KiCad 파일

제품 개발은 [메인 프로젝트](../../sailing_device_reference.kicad_pro)에서 진행한다. 이 폴더의 회로·보드는 과거 시험/라이브러리 검토 자료이며 제품 PCB가 아니다.

| 파일 이름 | 목적 |
|---|---|
| `telit_gvlb256_reference.*` | 기존 GNSS 단독 회로·평가 PCB 초안 |
| `selected_parts_library_review.*` | 선정 부품 심볼 확인 |
| `selected_parts_footprint_review.*` | 선정 부품 풋프린트·3D 확인 |
| `support_footprint_review.*` | 전원 등 주변 부품 풋프린트 확인 |
| `ui_can_footprint_review.*` | UI/CAN 부품 풋프린트 확인 |

현재 라이브러리 이름은 `sailing_device_reference` 하나이며, 이 폴더의 모든 회로/보드도 같은 이름을 참조한다.

`*.kicad_pro`가 있는 경우 그 프로젝트를 연다. 회로·보드의 라이브러리 테이블은 이 폴더에 있고 `${KIPRJMOD}/../../libs/`로 공용 라이브러리를 참조한다. 저장된 시험 보드의 STEP 경로도 같은 기준으로 수정했다. 최상위 제품 프로젝트의 `${KIPRJMOD}/libs/`와 구분한다. 라이브러리에서 시험 보드에 새 풋프린트를 추가할 때에는 STEP 경로를 `../../libs/` 기준으로 맞춘다. 시험 보드 생성기는 이를 자동 처리한다.

`archive`에는 폴더 정리 전 원본 ZIP과 종료된 예전 프로젝트의 잠금 파일 기록을 보관한다. 검사 결과와 과거 변경 스냅샷은 기존 `../reports`에 유지한다.
