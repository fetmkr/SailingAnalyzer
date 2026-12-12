**C34 공유 회로도 원칙**　선택 부품은 기본 회로도와 공유 PDF에 모두 표시하고 적용 조건을 주석으로 설명한다. 실장 여부는 사용자가 결정한다. 기존 네 가지 실장 구성은 비교용으로 보존한다. 기본 전체 목록을 그대로 실장하지 않는다. Q6와 D13은 동시 실장 금지다.

**2026-12-13 · C34 회로 및 PCB 배치 초안**　[실장표와 검증](docs/C34/README.md) · [핀맵](docs/module-pinmap.md)

C34 · A4 12장. 6장은 TPS63070과 TPL5010·TPS22918, 7장은 MCP6002 배터리 측정과 충전 감지다. GPIO9 DONE, GPIO39/40 UI와 J13, GPIO45 부저, GPIO2·21 직접 기상. U18·R58·R80·D18은 삭제했다. U15와 J13은 주 전원 +3V3을 공유한다. R114를 연결하면 DONE 펄스가 필요하다. 펌웨어 적용 전에는 R114를 열어 둔다. J1 외부 UART 사용 전 R108·R109를 모두 제거한다. Q6와 D13은 함께 실장하지 않는다.

**제작 보류.** ERC 0건, 회로도와 PCB 불일치 0건, 트랙·비아 0개, 미배선 499건, DRC 경고 3건. C33까지의 기록은 이력이다.



---

## 이전 설계 기록

# KiCad 보조 자료

현재 진입점은 상위 `sailing_device_main` 한 세트다. **C15:100×62mm,4층,183개 풋프린트,무배선**. 회로198개 부품,11장 가로A4다. U20은TMR6-2411WI6W 사용자확정, 버튼GPIO2/21 직결·PPS41·미사용입력 풀다운을 반영했다.

- [최신 검토·미완료 항목](docs/review-c14.md)
- [현재 연결·부품·보존 검사](reports/review-c14/verification.json)
- [회로 PDF](preview/main-circuits.pdf), [netlist](reports/main-netlist.xml)
- [현재 핀맵](docs/module-pinmap.md), [커넥터/위치](docs/connectors.md), [UI/CAN/복구 절차](docs/ui-can.md)
- 수정 전 원본: `reports/review-c14/before/`

ERC는PAM EP13 미확인1건, 기타DRC0건,미배선423건이다. 제조사 랜드의0.15mm 규칙은U3/U8 각 부품 내부에만 적용한다. 제조 완료/발주 승인 상태가 아니다.

**엑셀·PL·FigJam·기존 연결도는 갱신 보류 중이며 최신 CAD와 일치하지 않는다.** 기존 재고는 과거 조회값이다. 기존 모든출력 생성기를 실행해 보류 파일까지 갱신하지 않는다. `support-circuits.pdf`/`support-netlist.xml`은 현재main PDF/netlist와 동일한 호환 사본이다.

`docs/` 설계기록, `reports/` 검증/백업, `preview/` PDF·이미지, `sources/` 제조사자료, `scripts/` 도구, `tests/` 독립시험이다. 과거이행스크립트와 C15생성스크립트는 이미 적용됐으므로 현재CAD에 재실행하지 않는다.

## 현재 검증 명령

저장한현재CAD를기준으로 아래명령을순서대로 실행한다. C15독립검증은 `pypdf`가 설치된Python이필요하며CAD를수정하지 않는다. 이후새회로변경은별도기준/검증으로구분한다.

```sh
/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli sch export netlist --format kicadxml -o kicad/support/reports/review-c14/netlist.xml kicad/sailing_device_main.kicad_sch
/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli sch erc --format json -o kicad/support/reports/review-c14/erc.json kicad/sailing_device_main.kicad_sch
/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli pcb drc --format json -o kicad/support/reports/review-c14/drc.json kicad/sailing_device_main.kicad_pcb
/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli sch export pdf -o kicad/support/preview/main-circuits.pdf kicad/sailing_device_main.kicad_sch
python3 kicad/support/scripts/verify_review_c14.py
```

배선착수전 안테나품번/keepout·PAM EP13·LED패키지/케이스를확정할부분이남았다. 열·충전말기헤드룸·기동/서지·RF공존/자기장·기록중전원상실은최종조립체시험항목이다.
