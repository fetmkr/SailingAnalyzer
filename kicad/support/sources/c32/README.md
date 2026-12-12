# C32 부품 근거

[TI ESD2CANFD24 데이터시트](https://www.ti.com/lit/ds/symlink/esd2canfd24.pdf) 그림 5-1, 전기 특성 및 DBZ0003A 랜드 도면을 사용했다. 주문 품번은 ESD2CANFD24DBZR이다. SOT-23 3핀으로, 1번과 2번이 신호, 3번이 N2K_GND다. 1.30 × 0.60 mm 패드, 중심 열 간격 2.10 mm, 1~2번 피치 1.90 mm, 모서리 반경 0.05 mm를 적용했다. 외형과 STEP은 KiCad SOT-23 공용 모델이다. 기구 검증에는 TI 치수 도면을 사용한다. 기존 SM712 심볼과 풋프린트는 과거 설계용으로 보존했다.

R107과 C81은 프로젝트 0603 라이브러리를 재사용한다. [TI TPS63070](https://www.ti.com/lit/gpn/TPS63070)의 EN 임계와 [TI TCA9535](https://www.ti.com/lit/ds/symlink/tca9535.pdf)의 포트 초기 상태를 기준으로 했다. 필터 용량과 풀다운 저항은 이 보드의 시험값이다. [이전 라이브러리 근거](../c31/README.md)
