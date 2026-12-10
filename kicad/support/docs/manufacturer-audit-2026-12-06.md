# 제조사 매뉴얼 대조 및 라이브러리 정정 · 2026-12-06

> 이 문서의 GVLB256.A 검토는 당시 이력이다. 현재 AE1은 사용자 선정 ANT-GNCP-TH258L15이며 [최신 안테나 기록](antenna-th258l15.md)을 따른다. Taoglas 라이브러리는 그대로 보존한다.

사용자 요청: “다른 부품들도 추측해서 만들지 말고 제조사 매뉴얼이랑 꼼꼼히 대조해서 수정해.”

**기존 GNSS 주변 부품까지 범위를 넓혀 확인했다.** 제조사 랜드 예제와 달랐던 LDO·레벨 변환기·리셋 MOSFET은 전용 풋프린트 3종으로 분리하고, 실제 회로도·PCB의 U2/U3/U4/U5/Q1에 반영했다. 기존 범용 KiCad 풋프린트가 모두 불량이라는 판정은 아니다. 이번 파일은 제조사가 제시한 랜드 예제를 직접 추적할 수 있도록 만든 버전이다.

부품 선정은 바꾸지 않았다. BNO086 칩 직접 실장, MCU·LoRa 기성 모듈, PT-2040PQ+PAM8904E, 18650 형식 결정은 그대로다. TI·Nexperia 주변 부품은 기존 GNSS 초안의 설계 제안이며 사용자 구매 확정으로 승격하지 않는다.

## 1. 변경한 구리 패드·페이스트·심볼

치수는 mm, 몸체 중심 원점의 **윗면 기준**이다. 실제 보드의 해당 부품은 뒷면에 있으므로 Y 반전까지 검사했다.

| 부품 / 적용 위치 | 기존 범용 패드 | 제조사 예제에 맞춘 현재 패드 | 출처 |
|---|---|---|---|
| TPS7A2018PDBVR / U2 | 1.325×0.60, 행 중심 X=±1.1375 | **1.10×0.60, X=±1.30**, 피치0.95, R0.05 | [TI TPS7A20](https://www.ti.com/lit/ds/symlink/tps7a20.pdf), 로컬 PDF pp56–58, DBV0005A, 4214839/K 08/2024 |
| SN74AXC1T45DCKR / U3·U4·U5 | 1.025×0.35, X=±0.8375 | **0.90×0.40, X=±1.10**, 피치0.65, R0.05 | [TI SN74AXC1T45](https://www.ti.com/lit/ds/symlink/sn74axc1t45.pdf), 로컬 PDF pp30–32, DCK0006A, 4214835/D 11/2024 |
| Nexperia 2N7002,215 / Q1 | 1.475×0.60, X=±0.9375 | **0.70×0.60**, pin1=(-1,-0.95), pin2=(-1,+0.95), pin3=(+1,0); paste **0.60×0.50** | [Nexperia Rev7](https://assets.nexperia.com/documents/data-sheet/2N7002.pdf), pp1·8–9, Fig14 `sot023_fr` 리플로 예제 |

Nexperia 그림의 구리 0.60×0.70, paste 0.50×0.60을 KiCad pin1 좌측 상단 방향으로 회전했다. Fig15의 웨이브 솔더링 치수와 혼합하지 않았다. 핀은 **1=G, 2=S, 3=D**다.

TI 핀표도 별도로 대조했다. TPS7A20 DBV는 1=IN, 2=GND, 3=EN, 4=NC, 5=OUT이다. SN74AXC1T45 DCK는 1=VCCA, 2=GND, 3=A, 4=B, 5=DIR, 6=VCCB다. 심볼의 임의 전압 접미사 `OUT_1V8/A_1V8/B_3V3`는 제조사 이름 `OUT/A/B`로 정리했다. 실제 전압은 기존 전원·네트 이름에 남아 있고 회로 연결은 변하지 않았다.

새 파일은 모두 `libs/Sailing_GNSS.pretty/`에 있다.

- `TI_DBV0005A_SOT-23-5_ManufacturerLand.kicad_mod`
- `TI_DCK0006A_SC-70-6_ManufacturerLand.kicad_mod`
- `Nexperia_SOT23_2N7002_Reflow.kicad_mod`

**제조사 값과 프로젝트 공정값의 경계:** TI는 선호 NSMD 방식의 마스크 확장을 **0.07 MAX**로 표시한다. 0.07 MIN은 반대쪽 SMD 방식의 구리 겹침 조건이며 혼동하면 안 된다. 현재 새 3종의 mask +0.05는 명시적인 **프로젝트 초기 공정값**이다. TI 상한 안에 있으나 제조사 유일 권장값·공정 승인값이라는 뜻은 아니다. Nexperia 그림에서 개별 마스크 여유의 수치 지정은 확보하지 못했으므로 +0.05를 제조사 값으로 부르지 않는다. 실제 공장 마스크 정합·공차 확인이 필요하다.

TI paste는 pp58/32의 **0.125mm 스텐실 예제**에 맞춰 구리와 같은 크기·R0.05다. Nexperia paste는 양쪽 각0.05 감량으로 Fig14와 맞췄다. 전체 PCB의 스텐실 두께를 0.125mm로 확정한 것은 아니다. Courtyard·실크·Fab 문자는 KLC 및 프로젝트 조립 여유이며 제조사가 제공한 패드 좌표와 구분한다.

Fab의 몸체 중심선 치수는 도면 최소/최대의 중간값을 사용했다(DBV 1.60×2.90, DCK 1.25×2.00, Nexperia 1.30×2.90). 별도 제조사 TYP 치수로 주장하지 않으며 Courtyard는 몸체 최대치와 패드 외곽에 여유를 둔다.

## 2. 나머지 실장 부품의 대조 결과

| 부품 | 대조 근거 | 결과와 남은 제한 |
|---|---|---|
| Telit SE868SY-D Standard | 제조사 작성 1VV0301705 Rev5 pp11–13·28–30, [공개 사본](https://manualzz.com/doc/77923850/telit-wireless-solutions-se868sy-d-hw-design-manual) | 32핀·Standard 전원·RFU·1.00×0.45 랜드·1mm 피치·10.4mm 외곽 확인. 기존 RF 패드는 유지. 현재 심볼은 회로에서 쓰는 UART 모드의 핀 방향을 표현하며 모든 겸용 모드가 구현된 것은 아님. **최신 r17 본문은 로그인으로 미확보** |
| Taoglas GVLB256.A | [RevC](https://www.taoglas.com/datasheets/GVLB256.A.pdf) pp6·9–11 | (0,+2.5) 급전, 홀1.0, 앞/내층Ø1.2·뒤Ø2.2, 접지 제외Ø3.0/Ø3.5 확인. 변경 없음. `_JLC_...CANDIDATE`는 제조사 원형이 아닌 별도 변경 후보. 원형 PTH 링0.10의 제조 검토는 남음 |
| BNO086 | [CEVA v1.17](https://www.ceva-ip.com/wp-content/uploads/BNO080_085-Datasheet.pdf) pp10–11·53–54, 지정 참조 BMF055 Rev0.4 p18 | 핀·겸용 기능·NC·전원·랜드 대조. 핀7은 Mode 표기보다 Description의 NC 지시 적용, 26은 클록 출력/선택 입력 겸용. 패드 변경 없음. 3D의 근거 없는 마킹·단자 두께 제거 |
| RAK3112 RF/IPEX | [공식 Pin Definition 및 Layout Recommendation](https://docs.rakwireless.com/product-categories/wisduo/rak3112-module/datasheet/) | 44핀, GPIO·RF 제한 및 16MB Flash/8MB PSRAM 확인. 기존 90° 회전 랜드 유지. 3D에서 임의 커넥터 위치·크기, 실드 홈과 단자 형상 제거. 래스터 랜드 치수의 원본 CAD/실물 대조와 실제 주문형식 확인은 남음 |
| PAM8904EGPR | [Diodes DS41667 Rev4-2](https://www.diodes.com/datasheet/download/PAM8904E.pdf) pp1–2·6·8–10 | GPR=Type US, 12핀·0.50×0.25 랜드·중앙1.00×1.00 확인. 중앙 전기 연결은 공개 문서로 미확인: 로컬 13번 `EP_VERIFY` 유지. 3D의 임의 마킹·단자 두께 제거 |
| Mallory PT-2040PQ | [Sales Outline RevF](https://mspindy.com/spec-sheets/PT-2040PQ.pdf) p1 | Ø22±0.5, 본체7±0.5, 받침1.5±0.3, 리드Ø0.8·간격10±0.5 확인. 치수 없는 소리 구멍 모델 제거. **홀1.2·패드2.2 유지**. 확대 변경은 사용자 정정 후 취소. 제조사 지정 PCB 치수는 아니며 리드 지름보다0.4mm 여유([정정 기록](selected-parts-library.md#pt-2040pq)) |
| 18650 | 사용자 확정은 셀 형식뿐 | 제품 매뉴얼을 특정할 수 없음. 패드 없는 명목18×65 외형 유지, 추측한 양끝 단자 디스크 제거. 셀 공차·홀더·단자·셀 구성으로 확대하지 않음 |

부저의 홀1.2mm는 명목 리드Ø0.8mm보다 지름0.4mm 크다. 리드를 강체로 간주한 간격 공차 계산만으로 실제 조립 불가나 확대 필요를 단정하지 않는다. 홀1.5mm·패드2.5mm 변경은 사용자 정정 후 취소하고 기존 치수를 복원했다. 제조사 도면의2×Ø4는 부저 받침 외형이며 권장 PCB 패드/홀이 아니다. 완성 홀·리드·홀 위치 공차와 실제 삽입성 확인은 남는다. 전기 핀 번호1·2도 프로젝트 연결 번호이며 제조사 극성 표기가 아니다.

## 3. 3D 모델에서 제거한 추측

모델 6개와 편집 원본을 갱신했다. BNO는 명목5.2×3.8와 최대높이1.18, PAM은 명목2×2와 최대높이0.8, RAK은23×15×3 외형만 표현한다. RAK RF/IPEX의 현재 모델 형상이 같아진 이유는 확인하지 못한 커넥터 형상을 넣지 않았기 때문이다. Mallory는 도면으로 확인한 몸체·받침·리드만 남겼다. 배터리는 명목 원통뿐이다.

**명목 XY + 최대 Z 외형은 모든 축의 최대공차를 포함한 간섭 모델이 아니다.** 색, 직육면체/원통의 단순화는 가시화이며 제조사 정밀 CAD가 아니다. 새 GNSS 전용 풋프린트 3종에는 아직 검증된 STEP를 연결하지 않았다. 없는 모델을 가짜 경로로 등록하지 않았다.

## 4. 제조사 모델을 지정하지 않은 항목

`C_V/C_H`, `R_V/R_H`, 0402/0603/0805 범용 패드와 `Host_3V3_1x06`은 특정 제조사 제품이 아니다. 심볼·공식 KiCad 로컬 사본을 유지하되 **제품 매뉴얼 대조 완료로 표시하지 않는다.** 실효 정전용량·정격·RF 특성·단자 치수는 정확한 MPN 선정 후 확인한다. `TestPoint`와 `PWR_FLAG`는 구매 부품이 아닌 설계 객체다.

Seeed의 정확한 모듈 품번, 배터리 셀·홀더, 충전/보호 부품과 포고 접점 등은 품번이 특정되지 않았으므로 새 핀배치나 제품 풋프린트를 만들지 않았다.

## 5. 검증·보존·KLC

- [전후 검증](../reports/manual-audit-2026-12-06/verification.json): **217개 통과**. 전체 회로 네트 동일, 대상5개 위치·면·회전·속성·UUID 보존, 나머지31개 풋프린트와 보드 나머지 내용 바이트 동일.
- [GNSS 연결·치수](../reports/verification.json): **190개 통과**. [ERC](../reports/erc.rpt) 위반0. [PCB DRC](../reports/pcb-drc-draft.json) 기타위반0·회로도 불일치0, 기존 **미배선80** 유지. 제조 완료 보드가 아니다.
- [Sailing_Device](../reports/device-library-verification.json): **278개 통과**, 기존 카탈로그 ERC/DRC 위반0. 이 보드의 2D 패드·배치는 변경하지 않았으므로 같은 파일의 DRC 결과를 유지했다. 이전281개 검사에서 오래된 “GNSS 전체 미변경” 해시 검사를 새 이행 확인으로 바꾸고 상세 보존 검사를 위217개 보고서로 분리했다.
- [STEP](../reports/device-model-verification.json): 6개 재열기와 외형 치수 확인. [3D 미리보기](../preview/selected-parts/board-3d.png), [수정 후 회로 PDF](../preview/schematic.pdf), [보드 패드 SVG](../preview/manufacturer-audit-bottom.svg)를 확인했다.
- `Sailing_Device` 공식 KLC는 기존 문서화한 프로젝트 예외 외 지적0. **신규 GNSS 3종의 공식 KLC 원문은 [별도 TXT](../reports/manual-audit-2026-12-06/manufacturer-footprints-klc.txt)/[XML](../reports/manual-audit-2026-12-06/manufacturer-footprints-klc.xml)**: Nexperia 직사각형 패드 F6.3 경고1그룹, 미연결 3D 모델 F9.3 오류3그룹. 전자는 제조사 Fig14 형상을 우선한 예외이고 후자는 아직 모델이 없는 미완료 항목이다. 이를 KLC 전체 통과로 기록하지 않는다.

기존 공식 범용 풋프린트9개와 Telit/안테나3개는 수정하지 않았다. `Sailing_GNSS`는 **심볼12개·풋프린트15개**, `Sailing_Device`는 **심볼6개·풋프린트6개·STEP6개**다. 새 CAD와 생성 원본도 프로젝트 안에 있다.

재현 도구: [제조사 랜드 생성기](../scripts/build_manufacturer_lands.py), [한 번만 적용하는 범위 제한 이행 스크립트](../scripts/apply_manufacturer_lands.py), [독립 검증기](../scripts/verify_manufacturer_audit.py). 최초 회로/보드 생성기는 실행하지 않았다. 이행 스크립트는 이미 적용한 상태이며 다시 실행하지 않는다. 수정 전 파일·해시는 `reports/manual-audit-2026-12-06/before/`와 `before-sha256.json`에 보관했다.

자료 판본·파일 SHA-256·접근 제한은 [새 출처 기록](../sources/manual-audit-2026-12-06/manifest.json)에 있다. Nexperia 공식 PDF의 로컬 다운로드는403이어서 같은 Rev7의 배포 사본을 시각 확인에 사용했다. 공식 웹 원문의 핀표·도면 수치와 대조했으며 파일이 바이트 단위로 같은 공식 배포본이라고 주장하지 않는다.
