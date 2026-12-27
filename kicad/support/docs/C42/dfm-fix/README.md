# C42 전원·GNSS·MOSFET 수정 기록

## 2026-12-18 · C42 제작 전 국부 수정 · PCB fbaf7917

- **사용자 결정** L1 아래 비아·통과 배선을 옮기고 수신기 RF_IN에 접지 비아를 추가한다. Q5·Q8은 구매한 Diodes 2N7002-7-F의 권장 패턴을 쓴다.
- **제조사 도면** [Würth 74438356015 Rev.003.002 1쪽](https://www.we-online.com/components/products/datasheet/74438356015.pdf#page=1), [Telit 1VV0301705 Rev.5 25~26쪽](https://manualzz.com/doc/77923850/telit-wireless-solutions-se868sy-d-hw-design-manual), [Diodes DS11303 Rev.40-2 4쪽](https://www.diodes.com/datasheet/download/2N7002.pdf#page=4)을 기존 검토와 같은 조건으로 적용했다. Telit의 최신판 본문과 실물 RF 특성은 미확인이다.
- **적용 결과** L1을 우측으로 0.35 mm 이동하고 R27·R29를 재배치했다. 최대 4.30 mm 정사각형 아래 비아·뒷면 패드·통과 배선이 없다. 전면 두 단자 인입과 내층 평면은 유지했다. 새 L1 풋프린트에 양면 비아 및 뒷면 배선 금지 영역을 추가했다. C49.2~U10.8의 0.30 mm 직선을 유지하고 일반 접지 비아 세 개를 추가해 좌우 각각 최대 간격 1.65 / 1.05 mm를 확보했다. 거버에서 세 링의 전면 및 2층 접지 동박 접속을 확인했다.
- **설계 판단** Q5와 Q8의 핀 1·2·3은 G·S·D, 피치 1.90 mm, 두 열 간격 2.00 mm다. 보드 방향에 맞춰 동박 0.90 × 0.80 mm, 페이스트 1대1, 마스크 사방 0.05 mm 확장으로 설정했다. 3D 외형은 기존 SOT-23 공용 모델을 유지했다. SD·RF 배선 및 전기 연결은 그대로다.
- **제조 조건** DRC·미배선·회로도 불일치 0건, ERC 오류 0건과 기존 경고 10건. 거버·드릴은 0.10 mm 마스크 댐 기준 위반 0건이다. 0.12 mm 조건에서는 U29와 U15의 댐 28곳을 유지하기 어렵다. 0.10 mm 댐 유지 조건을 한샘 CAM 담당자와 확인한다.

[거버 및 드릴](../../../../SailingAnalyzer-C42-100x78-4L-fbaf7917.zip) · [검사 결과](../verification.txt) · [거버 검사](../main-cam.txt) · [0.12 mm 조건](cam-0.12mm.txt)

![전원](L1.png)

![GNSS](GNSS.png)

![Q5와 Q8](Q5-Q8.png)

![앞뒷면](both.png)
