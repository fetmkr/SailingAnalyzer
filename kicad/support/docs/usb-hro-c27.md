# HRO USB-C J2 확정 교체 — C27 / 2026-12-10

사용자 지시로 J2는 HRO TYPE-C-31-M-12 / JLC C165948로 확정했다. 기존 GCT USB4105-GF-A는 이번 제작·구매 대상에서 제외하고 이전 라이브러리는 보존했다. 40대 공통 JLC 재고 실장, 현재 즉시 사용188,338개 확인. 예약·주문을 실행한 것은 아니다. 기존 웹 구매목록의 JLC 재고품으로 옮기고 후보/프리오더 표기를 제거했다.

프로젝트 전용 심볼 TYPE-C-31-M-12, 풋프린트 USB_C_Receptacle_HRO_TYPE-C-31-M-12_20201208, STEP 및 생성 원본을 추가했다. 모든 경로는 프로젝트 내부다. KiCad USB2.0 심볼 기반이며 Reference/Value1.27mm, 연결 그리드2.54mm, 필드1.27mm 그리드 및 기존 회로 좌표를 유지했다. 전원/GND 중복 핀은 동일 연결점에 스택된 기존 방식이다. 미사용 SBU1/2는 보이고 NC 표시를 유지한다.

## 제조사 도면 대조

HRO 도면2020-12-08, LCSC C165948 제공 PDF1장. 몸체8.94×7.35×3.26mm. 신호 패드 폭0.30mm, 전원/GND 결합 패드0.60mm; 길이1.14mm는 치수1.64−0.50에서 산출. 정렬핀 홀Ø0.60mm, X간격5.78mm. 셸 슬롯 X간격8.65mm, Y간격4.18mm; 뒤 슬롯0.60×1.70mm/구리0.90×2.00mm, 앞 슬롯0.60×1.40mm/구리0.90×1.70mm. 구형 KiCad HRO 기본 패드길이1.45mm·앞슬롯1.20mm를 그대로 사용하지 않았다.

도면 핀표는 B6=DN2/B7=DP2로 기재되어 표준 USB-C와 반대인 오기가 있다. 실제 접점 번호/배열 및 USB2.0 KiCad 표준에 맞춰 B6=D+,B7=D−를 유지했다. A6/B6 D+, A7/B7 D−, A5CC1/B5CC2, A8/B8 SBU NC. 원문을 수정하지 않고 그대로 보존했다.

SMD 패드 외곽·중심은 제조사 치수, 모서리는 프로젝트 normal roundrect25%다. 셸 PTH에는 기존 리플로우 실장 방식의 F.Paste를 유지했다. 마스크/스텐실 및 삽입성은 JLC 제조 검토에서 확인한다. 제조사 body-center 원점, 로컬 STEP scale1/offset0/rotation0. STEP은 치수 기반 단순 외형이며 접점·셸 상세 형상 인증 모델이 아니다. 외부 모델 다운로드 실패를 모델 확보 완료로 표시하지 않는다.

J2 중심은 보드 기준(38.5,59.325)mm, 전면은 PCB아래1.00mm 돌출. 폭8.94mm와 길이7.35mm가 기존과 같아서 기존 치수선과 배치를 유지했다. 제조사 권장 PCB edge는 로컬Y3.185mm이고 현재 보드edge는2.675mm, 즉0.51mm 더 돌출된다. 모든 고정 슬롯과 패드는 기판 안에 있으며 DRC 검사했다. 케이스 USB 플러그 삽입 공간 검증은 별도다.

## 연결·검증

CC1/CC2 각5.1k, VBUS5V 입력, USB D±·ESD·역급전 보호 모두 그대로. J2의 전기 넷리스트/패드 넷 동일, 나머지217개 풋프린트·배선·비아·GND·절연 영역·치수선 동일. DRC오류0/경고32, 기존미연결258. ERC기존PAM EP13 미연결1건. 11장 모두A4/C27 PDF. 보드는 아직 배선 초안이며 완성/제조 승인으로 해석하지 않는다.

근거: [HRO 도면](https://datasheet.lcsc.com/datasheet/pdf/9e56b777c022540fcce7c7f67825f55e.pdf?productCode=C165948), [JLC C165948](https://jlcpcb.com/partdetail/KoreanHropartsElec-TYPE_C_31_M12/C165948), [Octave RP2040 공개 BOM](https://github.com/takayoshiotake/octave-12-key-macropad/blob/main/prototype-2/README.md). 기존 KiCad 기반 심볼·풋프린트 라이선스는 libs/KiCad-library-LICENSE.md를 따른다.
