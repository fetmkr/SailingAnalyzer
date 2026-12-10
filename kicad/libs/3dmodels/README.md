# 프로젝트 3D 모델

현재 STEP 22개는 `sailing_device_reference.3dshapes/` 하나에 있다. `source/`의 기존 생성기와 그룹별 검증 근거를 보존했다. 아래 그룹 이름은 통합 전 출처 이력이다.

# Project-local 3D models

Store STEP models under `<library>.3dshapes/`, named to match their footprints.
Use `${KIPRJMOD}/libs/3dmodels/<library>.3dshapes/<footprint>.step` in footprints.
Do not link to an installed global KiCad model directory or a user's home folder.

Store editable originals and generators in `source/`, with dimensions, source URL,
revision, license and any conversion notes. Use millimetres and align the model
to the footprint so the association uses scale 1, offset 0 and rotation 0.

The original `Sailing_GNSS` library still has no STEP models. See
`../../support/docs/library-standards.md` for that A0 status.

## 2026-12-06 추가 모델

`Sailing_Device.3dshapes/`에 선정 부품의 STEP 6개와 `source/build_device_models.py` 원본을 추가했다. [부품별 근거·단순화 범위](../../support/docs/selected-parts-library.md)를 따른다. 기존 GNSS 모델 준비 상태와 구분한다.

