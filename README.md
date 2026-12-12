**C34 공유 회로도 원칙**　선택 부품은 기본 회로도와 공유 PDF에 모두 표시하고 적용 조건을 주석으로 설명한다. 실장 여부는 사용자가 결정한다. 기존 네 가지 실장 구성은 비교용으로 보존한다. 기본 전체 목록을 그대로 실장하지 않는다. Q6와 D13은 동시 실장 금지다.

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

**2026-12-13 · C34 회로 및 PCB 배치 초안**　[실장표와 검증](kicad/support/docs/C34/README.md) · [핀맵](kicad/support/docs/module-pinmap.md)

C34 · A4 12장. 6장은 TPS63070과 TPL5010·TPS22918, 7장은 MCP6002 배터리 측정과 충전 감지다. GPIO9 DONE, GPIO39/40 UI와 J13, GPIO45 부저, GPIO2·21 직접 기상. U18·R58·R80·D18은 삭제했다. U15와 J13은 주 전원 +3V3을 공유한다. R114를 연결하면 DONE 펄스가 필요하다. 펌웨어 적용 전에는 R114를 열어 둔다. J1 외부 UART 사용 전 R108·R109를 모두 제거한다. Q6와 D13은 함께 실장하지 않는다.

**제작 보류.** ERC 0건, 회로도와 PCB 불일치 0건, 트랙·비아 0개, 미배선 499건, DRC 경고 3건. C33까지의 기록은 이력이다.

[앞면 배치](kicad/support/docs/C34/top.png) · [뒷면 배치](kicad/support/docs/C34/bottom.png) · 기존 배선은 커밋 `022f621`에서 확인할 수 있다.

[공유용 전체 회로도](kicad/support/preview/main-circuits.pdf) · [엑셀](kicad/support/docs/C34/C34.xlsx) · [보드](kicad/sailing_device_main.kicad_pcb)

## 보관 범위

회로·보드·라이브러리·설계 문서·제조사 참고자료를 포함합니다. KiCad 자동 백업, 잠금 파일, 개인 작업 설정, 패키지 캐시 및 과거 대형 검토 스냅샷은 Git에서 제외하고 로컬에 유지합니다. 이전 R1 검증 결과는 포함합니다. 과거 문서의 로컬 보고서 링크는 저장소에 없을 수 있습니다.

`support/scripts/`에는 설계 과정의 생성·이행 스크립트도 포함됩니다. 일부는 과거 작업 경로나 백업을 전제로 하므로, 현재 CAD를 재생성하는 명령으로 일괄 실행하지 않습니다. 최신 상태는 C34 회로도와 실장표를 기준으로 합니다.

기존 저장소의 `LICENSE`를 유지합니다. 포함된 제조사 데이터시트와 제3자 원본 자료의 저작권·라이선스는 각 원저작자의 조건을 따릅니다.
