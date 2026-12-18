# C42 부품 3D와 실장 구성 확인

2026-12-18 · KiCad 10.0.8 · [모델 출처와 실장 구성 CSV](models.csv) · [보드](../../../../sailing_device_main.kicad_pcb)

**실장 주의**　코치보트용 PCB 좌표 목록에 R127~R130이 동시에 들어간다. 목록을 실장 발주에 사용하지 않는다. 네 실장표 모두 R127·R130만 사용하며 R128·R129는 비운다. 두 쌍 중 하나라도 상하 0Ω을 함께 실장하면 3.3V와 GND가 단락된다.

**외형 확인용**　[사선](C42-all-3D.jpg) · [앞면](C42-all-front.jpg) · [뒷면](C42-all-back.jpg)

세 이미지는 선택 부품을 포함해 앞면 132곳, 뒷면 97곳을 모두 표시한다. 실제 조립에는 아래 실장표를 참조한다. Q6와 D13은 동시에 실장하지 않는다. AE1·AE2·F1·U3·U8은 직육면체로 단순화했다.

| 실장표 | 모델 위치 수 | 3D 출력에서 누락·추가 | 이미지 |
| --- | ---: | ---: | --- |
| [경기정 I²C](../main-Race_I2C.csv) | 194 | 0 | [앞](race-top.png) · [뒤](race-bottom.png) · [사선](race.jpg) |
| [코치보트 I²C](../main-Coach_I2C.csv) | 191 | 0 | [앞](../top.png) · [뒤](../bottom.png) · [사선](coach.jpg) |
| [경기정 UART](../main-Race_UART.csv) | 191 | 0 | GLB 검사 |
| [코치보트 UART](../main-Coach_UART.csv) | 188 | 0 | GLB 검사 |

전체 249자리에서 227개 보드 부품과 BOM에서 빠지는 RF 시험 자리 C57·C58을 합쳐 229개에 STEP이 있다. 이 중 62개를 복구했다. 기존에 0603 커패시터 49자리에서 PCB에만 연결이 빠졌고, 8종의 전용 풋프린트 13자리는 라이브러리에도 연결이 없었다. 나머지 20자리는 고정홀 4개, 테스트 패드 12개, J1·J12·J16과 LOGO1이다. 외부 팩 BT1은 PCB 위에 장착하는 부품이 아니다.

## 3D 파일 기준

**금속 색상**　U1 RAK3112와 U10 SE868SY-D의 STEP 실드를 은회색으로 바꿨다. 실물 치수와 좌표에 해당하는 형상은 유지했다. 게시용 렌더는 실드, USB-C와 microSD의 금속 덮개, U.FL 외곽에만 은색 반사 효과를 더했다. 커넥터의 KiCad 원본 STEP과 보드 실크는 유지했다. KiCad 뷰어에서는 반사 효과가 다르게 보일 수 있다.

[KiCad 공식 라이브러리](https://www.kicad.org/libraries/download/)에서 가져온 STEP을 [프로젝트 3D 폴더](../../../../libs/3dmodels/sailing_device_reference.3dshapes)에 보관한다. [KiCad 커뮤니티의 개인 라이브러리 연결 안내](https://forum.kicad.info/t/adding-3d-models-to-the-library/51324)도 참고했다. 상대 경로 KIPRJMOD를 사용하고 축척은 1, 이동과 회전은 0이다. 라이브러리에 남아 있는 예전 모델은 이번 집계에 포함하지 않았다.

- **217자리**는 설치된 KiCad 10.0.8 STEP과 SHA-256이 같다. [상세 원본 경로](models.csv)와 [라이선스](../../../../libs/KiCad-library-LICENSE.md)를 참조한다. 38개 로컬 파일 중 원본 종류는 30개다. 공용 패키지 외형과 실제 품번의 세부 치수·색상은 다를 수 있다. 예를 들어 D1~4 전용 랜드에는 기본 LED 0603 외형을 사용했다. 외형 높이 1.10 mm, [Kingbright DSAO7433 V.6A 1쪽](../../../sources/led-c40/APTD1608LSURCK.pdf) 표기 0.95 mm다. 부품 높이와 광학 기준은 제조사 자료를 따른다.
- **12자리**는 프로젝트 외형 모델이다. 기존 AE1·AE2, F1, U3, U8, U30 및 이번 [생성 원본](../../../../libs/3dmodels/source/c42_views.py)의 6종이다. 제조사가 발행한 STEP으로 간주하지 않는다. 핀 간격과 외곽 치수를 기준으로 외관을 표현했다. 세부 단차, 색, 실드, 접점과 개구는 단순화했다. 기구 공차와 체결은 실물·최신 제조 도면으로 검증해야 한다.

| 위치 | 원문과 적용 범위 |
| --- | --- |
| U1 | [RAK3112 기계 도면](../../../sources/selected-parts-2026-12-06/RAK3112-mechanical.png) · 15 × 23 × 3 mm. 프로젝트 축으로 90° 변환 후 NI형의 안테나 소켓을 비웠다. |
| U10 | Telit 1VV0301705 Rev.5 [28쪽](../../../sources/Telit_r5_p28_mechanical.png) · [29쪽](../../../sources/Telit_r5_p29_footprint.png). 10.95 mm 정사각, 높이 2.9 mm, 네 변 각 8접점, 피치 1.0 mm. |
| J8 | [Phoenix Contact 1751277 4·6~7쪽](https://www.phoenixcontact.com/en-us/products/printed-circuit-board-terminal-mkds-1-5-35-1751277?type=pdf#page=4). 18 × 7.3 mm, 실장 높이 8.5 mm. 3.50 mm 5핀 단자대 예시다. 배선 직납도 가능하며 발주 품번은 미정이다. |
| U20 | [TRACO TMR 6WI 2024-02-07 4쪽](../../../sources/review-c10/TMR6WI.pdf#page=4). 21.8 × 9.1 × 11.2 mm. 4번 핀 없음. [제조사 CAD](https://www.tracopower.com/int/product-assets-field/model/3396/3d-drawing)는 다운로드 응답 403으로 사용하지 않았다. KiCad 공용 TMR 모델은 몸체와 핀 열 기준이 다르다. |
| BZ1 | [Mallory PT-2040PQ Rev.F 1쪽](../../../sources/selected-parts-2026-12-06/PT-2040PQ-revF.pdf). Ø22 mm, 핀 간격 10 mm. 소리 구멍은 그림 비례를 적용한 표시다. |
| J5 | [JST PH SMT 4쪽](../../../sources/jst-ph-2026-12-08/JST_PH_catalog.pdf#page=4) · 폭 7.9 mm, 높이 5.5 mm. 측면 삽입구와 단자를 간략히 표시했다. |

## 실장 정보 및 재검사

PCB에 저장된 구성별 실장 속성은 이번 3D 작업 범위 밖이므로 유지했다. **PCB 자동 실장 좌표는 사용 보류**. 아래 차이를 먼저 해결한다.

변경 전 PCB의 위치 출력에서 확인한 차이는 아래와 같다. I²C와 UART가 같다.

| 구성 | 회로도보다 추가로 들어간 부품 | 회로도에서 실장하는데 빠진 부품 |
| --- | --- | --- |
| 경기정 | C72 | R127, R130 |
| 코치보트 | C72, C85, Q8, R128, R129, U28 | D20 |

Q6와 D13은 어느 조립 예시에서도 동시에 실장하지 않는다. R127·R128 중 한 개와 R129·R130 중 한 개만 선택한다. 3D 전체 보기에는 선택 자리까지 포함된다. 이번 KiCad 10.0.8 CLI GLB 내보내기에서 구성명과 --no-dnp를 함께 지정해도 229개가 모두 나왔다. 따라서 임시 사본에서 실장표의 미실장 모델 참조만 제외한 뒤 이미지와 GLB를 출력했다.

[재검사 도구](../../../scripts/check_c42_3d.py)는 Python 3.10 이상과 KiCad 10 CLI를 사용한다. 보드와 라이브러리 참조, GLB 부품별 형상, 회로도에서 다시 내보낸 네 BOM의 실장 참조번호, PCB 좌표 내보내기 목록을 대조한다. 목록이 다르면 실패로 종료한다. 실장용 파일을 생성하지 않는다.

- 연결한 STEP 50개 모두 Open CASCADE에서 실체로 열렸다. 각 구성의 GLB에서 부품 이름과 형상, XY 위치, 앞뒷면, 회전 방향을 대조했다. 모델 자체의 기구 정확도·부품 간 3D 충돌 검사는 별도다.
- 변경 전 PCB fbaf7917, 변경 후 PCB SHA-256 `9457184decf06b2778e7595f819d7c88fd67e2c1876a3602045ac1d25ea46d5c`. 배선·패드·부품 위치·전기적 연결은 그대로다. DRC 오류·경고·미배선·회로도 연결 불일치 0건. 기존 거버 ZIP의 14항목과 재출력한 거버·드릴·작업 정보는 생성 시각을 제외하면 모두 같다. 이 검사는 실장 선택 충돌을 검사하지 않는다.
