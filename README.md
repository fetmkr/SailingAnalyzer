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

## 현재 설계

**2026-12-12 · C31 회로 기준**　[실장표와 검증](kicad/support/docs/C31/README.md) · [핀맵](kicad/support/docs/module-pinmap.md)

기본 Race_I2C. BNO086은 GPIO17/18로 I²C를 쓰며 R97·R99·R8·R9 대신 R98을 넣으면 UART-SHTP를 선택할 수 있다. Qwiic은 GPIO45로 U18·U24를 제어하며 UI 풀업은 상시 3.3V다. GNSS U12는 SN74AXC4T245PWR 한 개, R39·40은 5.1kΩ이다. J2는 GCT USB4105-GF-A-120이다. 코치보트는 ISO1044BD와 MCP1792T-5002H/DB, TMR 6-2411WI 및 D13을 사용하며 Q6와 배터리·충전부를 제외한다.

**기존 PCB는 C31과 불일치한다.** 제작 전 동기화와 검증이 필요하다. U3 EP13 미확인으로 ERC 1건이 남아 U3·BZ1은 첫 실장에서 제외한다. C30 이전의 품번과 실장 지시는 이력으로만 본다.

[기본 회로도](kicad/support/preview/main-circuits.pdf) · [PL 및 핀맵 Excel](kicad/support/docs/C31/C31.xlsx) · [이전 배선 검토](kicad/support/docs/routing-r1.md)

## 보관 범위

회로·보드·라이브러리·설계 문서·제조사 참고자료를 포함합니다. KiCad 자동 백업, 잠금 파일, 개인 작업 설정, 패키지 캐시 및 과거 대형 검토 스냅샷은 Git에서 제외하고 로컬에 유지합니다. 이전 R1 검증 결과는 포함합니다. 과거 문서의 로컬 보고서 링크는 저장소에 없을 수 있습니다.

`support/scripts/`에는 설계 과정의 생성·이행 스크립트도 포함됩니다. 일부는 과거 작업 경로나 백업을 전제로 하므로, 현재 CAD를 재생성하는 명령으로 일괄 실행하지 않습니다. 최신 상태는 C31 회로도와 실장표를 기준으로 합니다.

기존 저장소의 `LICENSE`를 유지합니다. 포함된 제조사 데이터시트와 제3자 원본 자료의 저작권·라이선스는 각 원저작자의 조건을 따릅니다.
