**2026-12-12 · C31 회로 기준**　[실장표와 검증](C31/README.md) · [핀맵](module-pinmap.md)

기본 Race_I2C. BNO086은 GPIO17/18로 I²C를 쓰며 R97·R99·R8·R9 대신 R98을 넣으면 UART-SHTP를 선택할 수 있다. Qwiic은 GPIO45로 U18·U24를 제어하며 UI 풀업은 상시 3.3V다. GNSS U12는 SN74AXC4T245PWR 한 개, R39·40은 5.1kΩ이다. J2는 GCT USB4105-GF-A-120이다. 코치보트는 ISO1044BD와 MCP1792T-5002H/DB, TMR 6-2411WI 및 D13을 사용하며 Q6와 배터리·충전부를 제외한다.

**기존 PCB는 C31과 불일치한다.** 제작 전 동기화와 검증이 필요하다. U3 EP13 미확인으로 ERC 1건이 남아 U3·BZ1은 첫 실장에서 제외한다. C30 이전의 품번과 실장 지시는 이력으로만 본다.


---

## 이전 설계 기록

# 선정 부품 라이브러리 · 2026-12-06

**2026-12-10 C23 최신:** U1=RAK3112-9-SM-NI 확정. 패드15→R70→Wi-Fi/BLE 칩 안테나, 패드37→R69→J10 LoRa U.FL. R93/J15는 외부 Wi-Fi 선택 DNP. MHF4 케이블 제거. 실제 회로·PCB·라이브러리·PDF·PL·핀맵·주문표 반영. 221개 회로부품/215개 PCB풋프린트, 11장 A4. 아래 MHF형/NC/재고 근거는 과거 이력이다. [C23 연결·검증·남은 배선](rak-ni-c23.md).


**2026-12-10 C22 현재:** J2=GCT USB4105-GF-A USB-C(실물), CC1/2 각5.1k. U5A 배터리 ADC 유지, U5B CHG_IN_OK→U15 P05(pin9), TP4054 CHRG_N→P04(pin8); P04 입력전용/R60 VEXT_CHG 풀업. VBAT_PROT→VBAT. GNSS LNA_EN→1.8V 버퍼→전류제한3.3V→RF초크→J14 바이어스티는 기본미실장. 100×62mm/4층,209풋프린트,223회로부품/11장A4. J2/J5/J1/U21 이동과치수추가,배선초안. 경기정35/코치5대. 자세한검증·구매·한계는 [C22 기록](usb-bias-sense-c22.md). 아래날짜별기록은이전이력이다.


**2026-12-08 추가:** J501용 `JST_S2B-PH-SM4-TB` 심볼과 공식 KiCad JST-PH 풋프린트, 명목 외형 STEP/생성 원본을 추가했다. 현재 로컬 자산은 심볼43개/풋프린트43개/STEP25개다. [제조사 대조와 모델 한계](jst-battery.md).

**2026-12-07 라이브러리 통합:** 현재 선택/참조 이름은 `sailing_device_reference`다. 아래 `Sailing_*` 이름은 통합 전 출처·검사 그룹이며 부품·핀·패드 사양은 유지했다. [현재 라이브러리](../../libs/README.md).

사용자 요청에 따라 `Sailing_Device`를 프로젝트 라이브러리에 추가했다. **IMU는 BNO086 칩 직접 실장**이다. 작업 중 사용자의 “bno086은 칩쓸거야...” 정정을 반영했으며, SparkFun 보드의 장착 풋프린트는 만들지 않았다. MCU·LoRa는 기성 모듈을 쓰는 기존 방향을 유지한다.

초기 라이브러리 추가에서는 기존 `telit_gvlb256_reference` 파일을 수정하지 않았다. 이후 사용자가 요청한 [전체 제조사 대조](manufacturer-audit-2026-12-06.md)에서 GNSS 주변 5개 풋프린트·연결 속성과 기존 STEP를 정정했다. 회로 연결과 부품 배치는 보존했다. 새 부품은 기존 프로젝트의 심볼 선택창에서 `sailing_device_reference`로 찾을 수 있다. 전체 회로 연결, 배치 및 배선은 이번 라이브러리 추가와 별개다.

## 추가한 파일

| 대상 | 심볼 | 풋프린트·3D |
|---|---|---|
| BNO086 칩 | `BNO086` | LGA-28, 5.2×3.8mm, 피치 0.5mm, 최대 몸체 높이 1.18mm |
| RAK3112 | `RAK3112_RF_16MB`, `RAK3112_IPEX_16MB` | RF 패드형 / MHF4 IPEX형 2종, 23×15mm 모듈 |
| 부저 드라이버 | `PAM8904EGPR` | W-QFN2020-12 **Type US**, 2×2mm, 피치 0.4mm |
| 부저 | `PT-2040PQ` | Ø22mm, 리드 간격 10mm, THT |
| 배터리 | `Battery_18650_LiIon` | **기구 검토용 18×65mm 명목 외형** 1종. 전기 패드·홀더 없음 |

합계 **심볼 6개, 풋프린트 6개, STEP 6개**다. RAK의 두 심볼은 구매 확정을 의미하지 않으며 주문 MPN은 비워 두었다. 공식 구성은 **16MB Flash + 8MB PSRAM**이며 심볼 이름의 16MB는 Flash다. 매뉴얼 재대조에서 근거 없는 8MB Flash형 심볼 2개를 제거했다. 선택한 실물의 메모리·안테나·지역 suffix와 대조한 뒤 사용한다.

- [심볼](../../libs/sailing_device_reference.kicad_sym)
- [풋프린트](../../libs/sailing_device_reference.pretty)
- [STEP 모델](../../libs/3dmodels/sailing_device_reference.3dshapes)
- [심볼 확인용 프로젝트](../tests/selected_parts_library_review.kicad_pro) · [회로도](../tests/selected_parts_library_review.kicad_sch)
- [풋프린트·3D 확인용 PCB](../tests/selected_parts_footprint_review.kicad_pcb) · [3D 미리보기](../preview/selected-parts/board-3d.png)

확인용 회로도의 모든 핀은 의도적으로 미연결이다. 확인용 PCB도 연결·배선 없는 부품 전시판이며, 크기·배치는 최종 제품 설계가 아니다. 같은 배에 두 RAK 모듈을 탑재한다는 뜻도 아니다.

## 제조사 대조와 적용 기준

### BNO086

[CEVA BNO08X 1000-3927 v1.17](https://www.ceva-ip.com/wp-content/uploads/BNO080_085-Datasheet.pdf)의 p10 핀표, p53 패키지, p54 권장 랜드를 사용했다. 패키지는 문서가 지시하는 [Bosch BMF055 Rev0.4 p18](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmf055-ds000.pdf)과도 대조했다. BMF055의 전기 핀 기능을 BNO086에 적용하지 않았다.

제조사 p54 랜드 그림을 PCB 평면에서 반시계 방향 90° 돌려 pin1을 좌측 상단에 두었다. 원점은 몸체 중심이다. 긴 변의 20개 랜드는 0.25×0.675mm, 짧은 변의 8개 랜드는 0.575×0.25mm다. 중앙 패드는 없다. SPI/I²C/UART 겸용 핀과 BOOTN·NRST·H_INTN, VDD·VDDIO 및 예약 핀을 구분했다. XOUT32/CLKSEL1은 출력/선택 입력 겸용이므로 `bidirectional`, CAP은 수동 핀으로 표현했다.

실제 회로에서는 전원별 디커플링, CAP의 100nF, 부트·프로토콜·클록 설정과 호스트 연결을 설계해야 한다. 칩 라이브러리가 이 외부 회로를 포함하는 것은 아니다. 센서 축·장착 방향은 실제 PCB 회전과 펌웨어 좌표계에서 확인한다.

### RAK3112

**현재 작업 기준 · 2026-12-07:** 사용자 “일단 mhf4 로 생각하자”에 따라 U101은 `RAK3112_IPEX_16MB`와 MHF4형 풋프린트를 사용한다. 외부 패드15·37은 번호/이름과 미연결 ×를 표시한다. 두 안테나는 모듈 커넥터로 연결하며 케이블 고정 구조는 후속 설계다. RF 패드형 라이브러리는 대안으로 보존한다.

[RAK 공식 데이터시트](https://docs.rakwireless.com/product-categories/wisduo/rak3112-module/datasheet/)의 44핀 표와 권장 풋프린트를 사용했다. 공식 페이지가 링크하는 기구·풋프린트 그림의 URL 경로는 `rak4630-module`이지만, 해당 RAK3112 페이지에서 참조하는 자료임을 확인하고 원본을 보관했다.

- 16MB Flash형의 GPIO33~37과 모든 형식의 GPIO4는 `no_connect`다.
- IPEX형의 15·37번은 RF 연결에 사용하지 못하므로 `no_connect`, RF 패드형은 수동 RF 핀이다.
- 42번은 제조사 표의 기능 설명 `GND`에 따라 전원 입력으로 처리했다. 표의 Type `I/O`를 복제하지 않았다.
- GPIO46은 RAK의 I/O 표와 [Espressif S3 공식 GPIO 문서](https://docs.espressif.com/projects/esp-idf/en/v5.1.5/esp32s3/api-reference/peripherals/gpio.html)를 따라 양방향이다. S2 등의 입력 전용 제약을 가져오지 않았다.
- 원점은 모듈 중심이며 **제조사 도면을 PCB 평면에서 반시계 방향 90° 회전해 pin1을 좌측 상단에 배치**했다. Fab 모따기·실크 표식·STEP도 함께 회전했다. 풋프린트 이름은 `RAKwireless_RAK3112_RF_15x23mm` / `RAKwireless_RAK3112_IPEX_15x23mm`다. 패드 번호·실치수·상대 위치는 유지한다. 초기 `_23x15mm` 파일을 사용한 별도 배치는 이름과 각도를 함께 이행해야 한다. 이번 프로젝트에서는 독립 검토 PCB만 갱신했다.

랜드는 0.9×1.3mm, 피치 1.2mm다. 그림의 0.52mm 외측 돌출을 기준으로 패드 중심을 가장자리에서 0.13mm 안쪽에 두었다. 상·하·좌·우 행 시작 위치와 RF 핀 옆의 2.4mm 공백을 각각 보존했다. **래스터 권장도면의 치수 해석은 제조 발주 전에 실물/제조사 원본 CAD와 한 번 더 확인할 항목**이다. 50Ω 배선과 안테나 정합·RF 검증은 별도다.

### PAM8904EGPR

[Diodes DS41667 Rev4-2, July 2023](https://www.diodes.com/_files/datasheets/PAM8904E.pdf)의 p1~2 핀표, p8 외형, p9 Type US 랜드 패턴을 사용했다. `PAM8904EGPR-T`의 Type UX와 구분한다.

주변 패드는 0.50×0.25mm, 중심 간격 0.4mm, 전체 구리 외곽 2.3mm다. 중앙 랜드는 **X2/Y2=1.00×1.00mm**다. X1/Y1=1.05mm는 세 리드의 합계 외곽으로 중앙 패드 치수가 아니다. KLC F4.6에 맞춰 라이브러리의 로컬 clearance는 **미설정**으로 두었다. 제조사 랜드 치수만으로 clearance override 요구까지 입증되는 것은 아니다. 독립 검토 PCB의 `selected_parts_footprint_review.kicad_dru`에서 U4 내부 패드 사이에만 `0.15mm` 규칙을 적용했다. 다른 부품 사이의 기본 0.2mm 간격은 유지한다. 이 검토 규칙은 JLC 공정·마스크·스텐실 적합성 승인이 아니며 실제 제품 PCB에서는 공정 기준과 함께 다시 정한다.

**중앙 노출 패드의 전기 연결은 미확인이다.** 공개 데이터시트의 핀 표에 EP 연결 지시가 없고, [공식 EVB 가이드](https://www.diodes.com/assets/Evaluation-Boards/PAM8904E_EVB-User-Guide.pdf)에서도 확인되지 않았다. 라이브러리에서는 로컬 번호 **13, `EP_VERIFY`, passive**로 드러내 두었다. GND나 VOUT에 자동 합치지 않았다. 제조사 확인 후 핀 의미와 실제 회로를 정해야 하며, 이 항목이 남은 상태로 생산 회로를 확정하지 않는다.

### PT-2040PQ

[Mallory RevF 도면](https://mspindy.com/spec-sheets/PT-2040PQ.pdf) 기준: 몸체 Ø22±0.5mm, 본체 높이 7±0.5mm, 받침 1.5±0.3mm, 리드 Ø0.8mm, 간격 10±0.5mm다. pin1 원점, pin2=(10,0), 몸체 중심=(5,0)으로 만들었다. 제조사 도면에 전기 핀 번호/극성 표기가 없어 1·2는 **프로젝트 연결 번호**이고 극성 보증이 아니다.

홀 Ø1.2mm·패드2.2mm가 현재 프로젝트 설계값이다(1번 사각, 2번 원형). 리드 Ø0.8mm에 대해 명목 지름 여유0.4mm가 이미 있다. 2026-12-06 “좀 큰게 나아”를 추가 확대 지시로 해석해 홀1.5/패드2.5로 바꿨으나, 사용자 “아니 데이타 시트보니 이미 넓었잖아” 정정 후 원래1.2/2.2로 복원했다. 제조사 RevF의 2×Ø4는 부저 밑면의 리드 주변 받침 외형 치수이며 PCB 권장 패드나 홀 치수가 아니다. 제조사는 PCB 홀·패드 권장값을 지정하지 않는다. 리드가 전혀 변형되지 않는 극한 공차 계산만으로 실제 조립 불가나 확대 필수라고 단정하지 않는다. 완성 홀·리드·홀 위치 공차와 실물 삽입성은 별도 확인한다. STEP는 받침을 포함한 명목 높이8.5mm와 PCB 아래4.5mm 리드를 표현하며 치수가 없는 소리 구멍은 제거했다. 방수 부품이라는 뜻은 아니다.

### 18650 및 미선정 항목

배터리 전기 심볼에는 기본 풋프린트를 지정하지 않았다. 별도 `...NO_HOLDER` 풋프린트는 패드 없는 명목 외형이며 BOM·좌표 출력에서 제외된다. 실제 셀의 길이/지름 공차, 보호회로·돌출 단자·절연, 홀더·고정 공간을 보장하지 않는다. 셀 수나 직병렬 구성도 정하지 않는다.

**Seeed 정확한 품번, 18650 홀더, 충전·보호·전원 변환 부품, 포고 커넥터, 음향 방수막**은 현재 기록에 실장 제품이 특정되지 않아 임의의 핀배치·풋프린트를 만들지 않았다. GNSS·안테나와 기존 수동부품은 `Sailing_GNSS`를 유지한다.

## 보관·재현·검증

모든 참조는 `${KIPRJMOD}/libs/...`이며 외부 CAD 파일·전역 라이브러리·심볼릭 링크에 의존하지 않는다. STEP는 mm, 배율1·이동0·회전0이다. 단순화 모델의 색과 상세 형상은 제조사 제공 CAD가 아니다. RAK 커넥터의 실제 결합 검토에는 별도 정밀 모델이 필요하다.

- [라이브러리 생성기](../scripts/build_device_library.py): 심볼·풋프린트·독립 검토 회로만 생성. 기존 GNSS 회로·PCB를 쓰지 않는다.
- [편집 가능한 3D 생성 원본](../../libs/3dmodels/source/build_device_models.py): OpenCascade `cadquery-ocp 8.0.1.1.0` 사용. 이 Python 패키지는 재생성 때만 필요하며, KiCad에서 완성 STEP를 보는 데 필요하지 않다.
- [독립 검토 PCB 생성기](../scripts/build_device_review_board.py): KiCad의 `pcbnew` Python 사용.
- [검증기](../scripts/verify_device_library.py): 저장된 라이브러리를 파싱해 제조사 핀표·치수, 심볼/패드, 그리드, 로컬 경로, STEP 재열기와 ERC·DRC 보고서를 검사한다.
- [검증 결과](../reports/device-library-verification.json), [ERC](../reports/device-library-erc.json), [DRC](../reports/device-footprints-drc.json), [STEP 검증](../reports/device-model-verification.json).
- [자료·파일 해시와 출처](../sources/selected-parts-2026-12-06/manifest.json), [권리·원본 이력](../../libs/Sailing_Device-provenance.md).

라이브러리·검토 PCB 생성기는 기존 출력이 있으면 기본적으로 중단한다. 수동 편집 후 재생성하지 않는다. 초기 출력만 갱신해야 할 때 명시적인 `--overwrite-generated`를 사용한다. 3D 생성기는 수동 수정한 STEP를 덮어쓸 수 있으므로 변경 원본을 보존한다.

검토 회로의 ERC와 검토 PCB의 DRC는 라이브러리 확인 범위다. 핀들이 의도적으로 미연결이므로 전원 공급·부저 동작·센서 동작·전체 제품의 전기적 완성을 입증하지 않는다. 공식 KLC 검사 도구를 전체 기본 규칙으로 실행했으며, 문서화한 프로젝트 예외 외의 지적은 0개다. 자동 검사에 포함되지 않는 모든 KLC 항목의 완전 준수·JLC 제조 승인·실물 삽입·RF 튜닝까지 완료했다는 뜻은 아니다.


## KLC 정비 · 2026-12-06

사용자 “cern 표준기준으로 라이브러리 만들어라” 요청에 따라 공식 [KiCad Library Conventions](https://klc.kicad.org/)을 적용했다. 별도 CERN 인증으로 표현하지 않는다.

- 심볼: 100mil 핀 그리드, 50mil 글자, 10mil 외곽선. 최초에는 NC를 몸체 내부에 숨겼으나 후속 사용자 요청으로 BNO086·RAK3112의 NC 번호/이름을 외곽에 모두 표시하고 미연결 ×를 추가했다. [최신 표시 규칙·검증](support-circuits.md#미사용-핀-표시). BNO086 19·20번의 세 기능은 기본 핀 이름과 alternate pin으로 보존했다. 부저 참조 접두사는 KLC S6.1의 `LS`다.
- 풋프린트: SMD 패드는 KLC F6.3의 roundrect이며 제조사 랜드의 중심·외곽 치수·피치를 유지했다. 텍스트 1mm/0.15mm, 실크 0.12mm, Fab 0.1mm, Courtyard 0.05mm 선폭, Fab 모따기와 핀1 표식을 적용했다. 작은 Fab 참조는 0.5mm/0.075mm다. Courtyard 좌표는 0.05mm 간격으로 KLC의 0.01mm 그리드에도 놓인다.
- RAK의 풋프린트·3D 방향과 참조 이름을 함께 바꿨다. STEP 6개를 다시 열어 치수·축을 확인했고 KiCad 3D 미리보기도 확인했다.
- 공식 검사 원문과 범위·예외: [KLC 검사 기록](../reports/klc/README.md). 제조사 핀/패드·파일 정합 검사 281개 통과, 독립 검토 ERC·DRC 위반0. 이 결과를 전체 제품 회로 검사로 확대하지 않는다.

프로젝트 로컬 3D 경로, BOM용 추가 필드, 미선정 18650의 데이터시트/풋프린트 부재는 명시적 프로젝트 예외다. 이를 숨기기 위해 검사 규칙을 끄거나 임의 품번을 넣지 않았다. 기존 `Sailing_GNSS`는 이번 정비 범위에 포함하지 않았으며 원본 해시를 확인했다.


## 제조사 매뉴얼 재대조 · 2026-12-06

사용자 “매뉴얼 확인 잘하고” 요청에 따라 제조사 핀표와 도면을 다시 읽었다. **기존 8개 심볼 중 RAK3112의 8MB Flash 가정은 제조사 근거가 부족해 제거했다. 현재는 심볼 6개, 풋프린트/STEP 각 6개다.** 16MB Flash라는 조건부 GPIO 제한을 다른 Flash 용량 제품이 실제 판매된다는 근거로 확대하면 안 된다. [RAK 공식 Features 및 Pin Definition](https://docs.rakwireless.com/product-categories/wisduo/rak3112-module/datasheet/)은 16MB Flash + 8MB PSRAM을 명시한다. GPIO33~37과 내부 GPIO4는 현재 심볼에서 NC다. RF/IPEX 옵션 구분은 유지한다.

| 부품 | 확인한 제조사 문서·위치 | 확인 결과 |
|---|---|---|
| BNO086 칩 | CEVA 1000-3927 v1.17 p10~11, p18~19, p53~54 | 핀 번호·예약 NC·전원 구분·겸용 핀·권장 랜드를 대조했다. 현재 핀표와 패드 배치에 추가 수정 없음 |
| RAK3112 | 공식 Features·Pin Definition·RF 주의사항·Layout Recommendation | 미확인 8MB Flash 심볼 제거. 44핀 번호와 RF/IPEX 차이, 90° 회전한 패드 좌표는 유지 |
| PAM8904EGPR | DS41667 Rev4-2 p1~2, p6, p8~10 | GPR=Type US, GPR-T=Type UX를 재확인. 핀1 방향과 12핀 번호, Type US의 중앙1.00mm·주변0.50×0.25mm 랜드는 유지. EP의 전기 연결 근거는 여전히 확보하지 못함 |
| PT-2040PQ | Mallory Sales Outline Drawing RevF p1 | 리드 간격10±0.5mm·리드지름0.8mm·몸체22±0.5mm를 도면에서 확인. 프로젝트 홀1.2mm/패드2.2mm 유지. 리드보다 지름0.4mm 여유가 있으며 제조사 권장 PCB 치수로 표현하지 않음. 실물 삽입성 확인 유지 |

**회로 작성 때 반드시 이어서 반영할 조건:** BNO086의 CAP(9번)에는 GND로 100nF가 필요하고, ENV_SCL/SDA(15·16번)는 외부 환경 센서가 없어도 풀업해야 한다. UART에서는 내부 클록을 사용할 수 없으며 SPI에서는 PS0/WAKE와 부팅 시 프로토콜 선택 조건을 지켜야 한다. 근거는 [CEVA 매뉴얼](https://www.ceva-ip.com/wp-content/uploads/BNO080_085-Datasheet.pdf) p10~11, p18~19다. 이 항목들은 라이브러리 심볼 자체가 주변 회로를 구현했다는 뜻이 아니다.

RAK의 전원 범위·50Ω RF 배선·RF 접지 직결 요구도 실제 회로/PCB에서 확인한다. KLC 표기 규칙이 제조사 전기·기구·RF 요구를 대신하지 않는다. 정확한 Seeed 및 배터리 셀/홀더의 매뉴얼은 제품 식별 전에는 특정할 수 없다.

수정 후 제조사 핀/패드·파일 정합 **281개 검사 통과**, 새 검토 회로 ERC 위반0, KLC는 문서화한 예외 외 지적0이다. 풋프린트·STEP·검토 PCB 3D 배치 및 기존 GNSS 파일은 수정 전 해시와 일치한다. 따라서 PCB DRC는 앞선 동일 파일의 위반0 결과를 유지하고 불필요하게 반복 실행하지 않았다. 삭제 전 8심볼 기준의 검사 결과는 `reports/klc/pre-manual-review/`에 이력으로 보관했다.


## 후속 전체 제조사 대조 · 2026-12-06

[최신 대조·정정 기록](manufacturer-audit-2026-12-06.md)을 우선한다. 위 단계의 “기존 GNSS/STEP 미변경·281개 검사”는 당시 이력이다. 현재는 GNSS 주변5개를 제조사 랜드로 이행했고 STEP6개에서 추측한 세부 형상을 제거했다. 현재 검사는 Sailing_Device278개, GNSS190개, 별도 이행/제조사 치수217개다. 기존 카탈로그 2D 라이브러리·회로·PCB는 그대로이며 실제 제품 설계 완료를 뜻하지 않는다.
