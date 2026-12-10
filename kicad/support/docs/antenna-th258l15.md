# GNSS 안테나 변경 · 2026-12-08

사용자 지정으로 **AE1 = TE Connectivity / Linx ANT-GNCP-TH258L15**를 선정했다. 메인/GNSS 도터 두 프로젝트, SE868SY-D, GPIO와 RF 선택 연결은 유지한다. 기존 Taoglas GVLB256.A 심볼·풋프린트 두 종류·자료는 삭제하거나 수정하지 않는다. 선정과 발주·실물 성능 검증은 별개다.

## 제조사 자료와 적용

[TE 제품](https://www.te.com/en/product-ANT-GNCP-TH258L15.html), [공식 데이터시트](https://www.te.com/commerce/DocumentDelivery/DDEController?Action=srchrtrv&DocNm=ant-gncp-th258l15-ds&DocType=Data%20Sheet&DocLang=English&DocFormat=pdf&PartCntxt=ANT-GNCP-TH258L15), [기구 도면 Rev.A](https://www.te.com/commerce/DocumentDelivery/DDEController?Action=srchrtrv&DocNm=C-ANT-GNCP-TH258L15&DocType=Customer%20Drawing&DocLang=English&DocFormat=pdf&PartCntxt=ANT-GNCP-TH258L15)을 대조했다. 로컬 원본은 [datasheet.pdf](../sources/ant-gncp-th258l15-20261208/datasheet.pdf). PDF p2·10·11 그림을 직접 확인했다.

| 항목 | 제조사 근거 / 이번 구현 |
|---|---|
| 형식 | 수동 L1/L5, 50Ω, RHCP, 접착 + 단일 RF 급전 핀. 안테나 자체 U.FL 커넥터 없음 |
| 명목 외형 | 데이터시트 p2: 25.1×25.1×8.0mm, 상단18×18mm, 4+4mm 적층, 17g |
| 접착층 | NITTO5015, OD23/ID11/두께0.12mm. 기본 접착 고정안 |
| 핀 | 데이터시트 Ø0.9mm, 돌출1.6mm, 중심에서2.5mm. p10 권장 PTH Ø0.95mm |
| PCB 랜드 | Ø1.50mm, finished holeØ0.95mm, 환형링0.275mm. 랜드/마스크+0.05mm/clearance0.25mm는 **프로젝트 공정값**, 제조사 치수라고 표시하지 않음 |
| GND | 70×70mm는 시험·권장 기준 접지면. 다른 크기와 장착 위치도 가능하나 성능은 최종 PCB/케이스에서 검증. 전체 copper keepout 아님 |
| 선택 납땜 고정 | 제조사는 강한 진동 등에 접착제를 제거하고 선택 고정 패드를 사용하는 방식을 설명함. 이번 기본 풋프린트에는 추가 고정 패드 없음. 실물 기구 고정 검증 필요 |

기구 도면 Rev.A에는 25.07mm, 높이8.3mm, 핀Ø0.830mm/돌출1.5mm가 표기되어 데이터시트와 차이가 있다. 데이터시트의 footer/그림 캡션에는 다른 모델명이 섞인 편집 오류도 있다. 제목·대상 품번·기구 그림을 함께 확인했으며, **제조사 도면 간 차이를 임의의 공차로 해석하지 않았다.** 이번 STEP는 데이터시트의 명목 외형 모델(접착 포함 높이8.12mm)이고 공급사 STEP/공차 모델이 아니다. 케이스 높이는8.5mm 이상을 설계 예약값으로 기록하되 최대 높이 보장이나 조립 승인으로 취급하지 않는다. 발주 전 실제 공급 도면/샘플로 핀·홀 맞춤, PCB 두께에 따른 핀 돌출과 납땜 공정을 확인한다.

## CAD 반영

새 로컬 심볼 `sailing_device_reference:ANT-GNCP-TH258L15`, 풋프린트 `TE_Linx_ANT-GNCP-TH258L15_25.1x25.1mm`, 동일 이름 STEP와 생성 원본을 추가했다. THT pin1을 원점으로 두고 몸체 중심은 풋프린트(0,−2.5mm), STEP(0,+2.5mm)다. 보드 AE1 원점을(122,133.5mm)로 보정하여 **몸체 중심(122,131mm)과 급전 핀 위치는 교체 전과 같다.** 3D는 프로젝트 상대 경로, scale1/offset0/rotation0이다. Fab는 명목 사각 외형이며 곡면·금속막·필렛을 추정하지 않았다.

RF핀1은 기존 `/RF_PATCH`에 연결한다. R43=0Ω, C47/C48=DNP의 π 정합 자리와 C49=27pF DC 차단은 유지한다. 제조사 p10의 미정합 초기 실장 지침과 일치하며 **최종 정합값/수신 성능 검증 완료는 아니다.** 외부 안테나는 J14 U.FL/R81 옵션을 유지한다. R43/R81 동시 실장 금지, J14에 능동 안테나 DC 바이어스는 없다.

메인 PCB·GPIO·다른 부품·전기 연결·4층·무배선 상태를 보존했다. GNSS PDF는2장, 메인은9장이고 모두 실제 A4 프레임이다. 현재 검증은 `support/reports/antenna-th258l15-verification.json`을 따른다. 이전 A4/보드 분리 검증은 해당 작업 시점의 이력이다.

## 구매와 자료 동기화

GNSS 도터당 AE1 **1개**, 메인에는0개다. [DigiKey 정확한 품번](https://www.digikey.com/en/products/detail/te-connectivity-linx/ANT-GNCP-TH258L15/13627260), [LCSC C3284990](https://www.lcsc.com/product-detail/C3284990.html). 재고·가격은 발주 시 재확인한다. 현재 PL 및 전체 핀맵 엑셀의 품번/패키지/치수/수량/구매 링크와 관련 문서·연결도를 갱신했다. `전체핀맵 2.xlsx`는 구번호 AE801의 과거 사본이라 현재 파일로 사용하지 않는다.

공식 PDF는 TE 저작물로 프로젝트 검토용 원본을 보관한다. 새 심볼·풋프린트·명목 모델/생성기는 프로젝트 작성물이며 기존 라이브러리와 동일한 프로젝트 관리 정책을 적용한다. RF 급전 랜드는 아직 50Ω 레이아웃 해석·실측 대상이다. KLC 검사와 RF·제조 승인을 구분한다.

## 반영·검증 완료

- 회로와 PCB의 AE1 및 새 로컬 심볼/풋프린트/명목 STEP를 적용했다. 기존 라이브러리142파일 중 통합 심볼 파일에는 새 항목만 추가했고, 기존59심볼과 나머지141파일은 변경 전과 같다.
- 두 보드의 전기적 연결은 변경 전과 동일하다. 메인176개/GNSS38개 부품, 외부 RF J14/R81 선택 회로를 유지했다.
- 새 심볼 KLC 통과. 풋프린트는 F9.3의 전역 3D 경로 대신 프로젝트 상대 경로를 쓰는 명시적 예외만 남는다. 회로도 심볼 원점은 RF 핀으로 정리했으며 시트의 실제 핀·그림 위치는 유지했다.
- GNSS ERC0·DRC 위반0·회로/PCB 불일치0. 무배선 연결84건은 그대로다. 메인에는 기존 ERC1·DRC24·회로/PCB 불일치5·무배선 연결388건이 남아 있다. 이번 안테나 변경으로 추가된 항목은 없다.
- PDF 메인9장/GNSS2장 모두 A4. 최종 저장된 엑셀2개를 다시 불러와 렌더링했고, 다른 셀·수식·시트 및 구매 하이퍼링크를 보존했다.
- [기존 FigJam 원본](https://www.figma.com/board/L1UA6BUivirEkTdgzNfmHh/)의 상세·미니멀·배치도와 기구 메모를 갱신했다. 다시 열어 새 품번3곳, 기존 GVLB256 표기0곳 및 치수 메모 저장을 확인했다.

[검증 보고서](../reports/antenna-th258l15-verification.json), [풋프린트 도면](../preview/antenna-th258l15/footprint.svg), [GNSS 회로 PDF](../preview/gnss-circuits.pdf). RF 정합·핀 납땜/고정·케이스 검증은 실물 후속 작업이다.
