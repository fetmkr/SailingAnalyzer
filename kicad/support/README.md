**2026-12-12 · C31 회로 기준**　[실장표와 검증](docs/C31/README.md) · [핀맵](docs/module-pinmap.md)

기본 Race_I2C. BNO086은 GPIO17/18로 I²C를 쓰며 R97·R99·R8·R9 대신 R98을 넣으면 UART-SHTP를 선택할 수 있다. Qwiic은 GPIO45로 U18·U24를 제어하며 UI 풀업은 상시 3.3V다. GNSS U12는 SN74AXC4T245PWR 한 개, R39·40은 5.1kΩ이다. J2는 GCT USB4105-GF-A-120이다. 코치보트는 ISO1044BD와 MCP1792T-5002H/DB, TMR 6-2411WI 및 D13을 사용하며 Q6와 배터리·충전부를 제외한다.

**기존 PCB는 C31과 불일치한다.** 제작 전 동기화와 검증이 필요하다. U3 EP13 미확인으로 ERC 1건이 남아 U3·BZ1은 첫 실장에서 제외한다. C30 이전의 품번과 실장 지시는 이력으로만 본다.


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
