# SailingAnalyzer

경기정·코치보트용 세일링 계측 단말기의 KiCad 하드웨어 설계입니다.

## KiCad 프로젝트 열기

KiCad 10.0.8에서 [`kicad/sailing_device_main.kicad_pro`](kicad/sailing_device_main.kicad_pro)를 엽니다. 회로도, PCB, 프로젝트 전용 심볼·풋프린트·3D 모델을 `kicad/`에 함께 보관하며 라이브러리는 프로젝트 상대 경로를 사용합니다.

```text
SailingAnalyzer/
├── LICENSE
├── README.md
└── kicad/
    ├── sailing_device_main.kicad_pro
    ├── sailing_device_main.kicad_sch
    ├── sailing_device_main.kicad_pcb
    ├── sailing_device_main.kicad_dru
    ├── sym-lib-table / fp-lib-table
    ├── sheets/    # 하위 회로도
    ├── libs/      # 프로젝트 전용 라이브러리와 3D 모델
    └── support/   # 설계 근거·검토·미리보기·제조사 자료·작업 스크립트
```

## 현재 상태: R1 배치·배선 검토 초안

- 100 × 62 mm, 4층, PCB 풋프린트 183개.
- 2층은 시스템 GND와 별도 NMEA 절연 GND, 3층은 전원 + GND.
- BNO086 위치와 아래쪽 GND를 유지합니다.
- 현재 활성화된 DRC 규칙 기준 단락·간격 등 위반 0건, **미연결 113건**. 일부 전원·접지도 미연결이며 제작·전원 투입용 완성본이 아닙니다.
- 배치를 세밀하게 고정하지 않습니다. 연결이 복잡해지면 RF·IMU·절연·전원 루프 등 필수 제약을 지키면서 위치 제약이 적은 부품을 옮겨 개선합니다.
- USB/RF/CAN 배선, SD 경로, 버튼 보호소자 위치, 발열·신호 품질·실물 검증 등이 남아 있습니다.

[현재 배선 검토](kicad/support/docs/routing-r1.md) · [회로도 PDF](kicad/support/preview/main-circuits.pdf) · [검증 결과](kicad/support/reports/routing-r1/verification.json)

![R1 PCB 4층 배치·배선](kicad/support/preview/routing-r1/layers-overview.png)

## 보관 범위

회로·보드·라이브러리·설계 문서·제조사 참고자료를 포함합니다. KiCad 자동 백업, 잠금 파일, 개인 작업 설정, 패키지 캐시 및 과거 대형 검토 스냅샷은 Git에서 제외하고 로컬에 유지합니다. 최신 R1 검증 결과는 포함합니다. 과거 문서의 로컬 보고서 링크는 저장소에 없을 수 있습니다.

`support/scripts/`에는 설계 과정의 생성·이행 스크립트도 포함됩니다. 일부는 과거 작업 경로나 백업을 전제로 하므로, 현재 CAD를 재생성하는 명령으로 일괄 실행하지 않습니다. 최신 상태는 위 프로젝트 파일과 R1 검토 문서를 기준으로 합니다.

기존 저장소의 `LICENSE`를 유지합니다. 포함된 제조사 데이터시트와 제3자 원본 자료의 저작권·라이선스는 각 원저작자의 조건을 따릅니다.
