**2026-12-12 · C31 회로 기준**　[실장표와 검증](C31/README.md) · [핀맵](module-pinmap.md)

기본 Race_I2C. BNO086은 GPIO17/18로 I²C를 쓰며 R97·R99·R8·R9 대신 R98을 넣으면 UART-SHTP를 선택할 수 있다. Qwiic은 GPIO45로 U18·U24를 제어하며 UI 풀업은 상시 3.3V다. GNSS U12는 SN74AXC4T245PWR 한 개, R39·40은 5.1kΩ이다. J2는 GCT USB4105-GF-A-120이다. 코치보트는 ISO1044BD와 MCP1792T-5002H/DB, TMR 6-2411WI 및 D13을 사용하며 Q6와 배터리·충전부를 제외한다.

**기존 PCB는 C31과 불일치한다.** 제작 전 동기화와 검증이 필요하다. U3 EP13 미확인으로 ERC 1건이 남아 U3·BZ1은 첫 실장에서 제외한다. C30 이전의 품번과 실장 지시는 이력으로만 본다.

제조 자료는 보류한다. 이전 CPL과 웹 재고, 주문 내역은 현 회로의 발주 지시로 쓰지 않는다.
---

## 이전 설계 기록

# KiCad → JLCPCB / EasyEDA 인계

2026-11-30 확인. **JLCPCB 제조를 위해 EasyEDA로 바꿀 필요는 없다.** KiCad를 설계 원본으로 유지하고 Gerber·드릴·BOM·부품 좌표를 제출할 수 있다. [JLCPCB KiCad 10 BOM/CPL 안내](https://jlcpcb.com/help/article/how-to-generate-the-bom-and-centroid-file-from-kicad), [제조 파일 안내](https://jlcpcb.com/help/article/how-to-generate-gerber-files-in-different-software).

## 지금 준비한 것

- 프로젝트 내부 심볼·풋프린트와 `${KIPRJMOD}` 상대 경로. `kicad` 디렉터리 전체를 복사하면 라이브러리 경로가 유지된다.
- 부품 필드 `Manufacturer`, `MPN`, `LCSC`, `DesignNote`. DNP는 KiCad의 실제 미실장 속성으로 저장했다.
- `reports/bom-review.csv`는 미실장 부품까지 포함한다. `reports/jlcpcb-bom-DRAFT.csv`는 SMT 예정 부품만, C101/C102·AE1·J1·시험 패드를 제외한다.
- Telit의 C52738900 이외 LCSC 코드는 미확인 상태로 비워뒀다. 형식 변환이 됐다고 조달·발주 가능한 BOM이 되는 것은 아니다.
- `.kicad_pcb`는 미배선이다. 생산용 Gerber/CPL/주문 ZIP을 만들어 제출하지 않았다.

## 배선 완료 후 제조 파일

1. 정확한 부품 MPN·LCSC 선택과 안테나 PTH 치수 문제를 해결한다. 적층·두께·1oz/2oz·표면처리·임피던스 조건을 결정한다.
2. 접지 존을 채운 뒤 KiCad ERC/DRC를 수행하고, PCB와 회로도의 차이도 검사한다. RF 및 케이스 변경 뒤에는 성능 검토를 별도로 한다.
3. PCB Editor의 Plot에서 Gerber를 출력한다. 현재 4층 안을 유지한다면 `F.Cu`, `In1.Cu`, `In2.Cu`, `B.Cu`, `F.Mask`, `B.Mask`, `F.Silkscreen`, `B.Silkscreen`, `Edge.Cuts`가 제조에 필요하다. 스텐실 발주에는 Paste도 출력한다. Fab/Courtyard/User 층을 동박층으로 넣지 않는다.
4. Excellon 드릴을 같은 원점·단위로 생성한다. PTH/NPTH 구분, 안테나 홀1mm, 레이어별 안테나 패드 지름을 Gerber Viewer로 비교한다. 원형은 top1.2/bottom2.2, JLC 후보는 top1.5/bottom2.2mm다.
5. BOM의 `Comment, Designator, Footprint, LCSC Part #`를 채운다. `MPN`과 실제 footprint가 같은 패키지인지 비교한다. GNSS·안테나는 별도 구매/위탁·수동 실장 여부를 확정한다.
6. Component Placement 출력은 mm 단위, 양면으로 생성한다. JLC의 `Designator, Mid X, Mid Y, Rotation, Layer`에 맞춘다. KiCad의 `Ref, PosX, PosY, Rot, Side`가 각각 대응한다. **U1 핀1, SOT-23 방향, 뒷면 회전·미러는 JLC 미리보기에서 직접 비교**한다. 자동 변환만으로 방향을 확정하지 않는다.

기본 footprint 출처와 상관없이 JLC 카탈로그의 회전 기준은 다를 수 있다. 패치의 풋프린트 원점은 body 중심이며 전기 핀은 (0,+2.5mm)다. 현재는 수동 조립 부품으로 제외했으며, 향후 자동 조립을 맡긴다면 픽업 중심·노즐·테이프/트레이·리플로우 허용 조건을 제조사와 검토한다.

JLCPCB 공식 안내가 소개하는 KiCad **Fabrication Toolkit** 플러그인은 향후 일괄 출력 선택지다. 이번에는 설치하지 않았다. 기본 KiCad 출력 경로로 작업을 시작할 수 있다.

## 나중에 EasyEDA 편집이 필요할 때

[EasyEDA Pro 공식 KiCad 가져오기 안내](https://prodocs.easyeda.com/en/import-export/import-kicad/)는 **KiCad 10.0 미만** 파일 지원이라고 명시한다(2026-11-30 확인). 현재 설치·검증한 KiCad는 10.0.1이므로 이 프로젝트의 완전한 직접 변환을 보장하지 않는다. 파일 내부의 version 숫자만 낮추는 방식은 사용하지 않는다.

전환 시점의 공식 변환기 지원 버전을 확인하고 KiCad 원본의 복사본으로 시험한다. 안내는 KiCad 내장 Archive Project로 라이브러리 포함 ZIP을 만들고 EasyEDA Pro에 가져오는 순서를 권장한다. 현재 로컬 프로젝트 폴더를 백업 ZIP으로 묶는 것과 변환기가 요구하는 프로젝트 압축을 같은 성공 보증으로 취급하지 않는다.

가져온 뒤 확인할 항목:

- SE868SY-D 핀1–32 번호·전원·예약 핀·패드 회전.
- 안테나의 동일 번호 `1`인 두 패드, 층별 지름·홀·clearance·마스크·paste 없음.
- RF 트랙·정합 부품, DNP, 1.8V/3.3V 네트 분리, 심볼↔footprint 연결.
- 구리 존의 재계산, keepout/개별 패드 간격, board stackup와 제조 원점.
- BOM의 MPN/LCSC와 뒷면 실장 좌표/회전.

EasyEDA Pro 공식 안내도 가져온 뒤 구리 영역이 다시 계산되므로 확인하라고 명시한다. 변환 결과를 KiCad netlist·Gerber와 비교한 뒤 별도 수정본으로 관리한다. **JLC 제조 파일 제출은 이 편집기 변환 문제와 별개로 가능하다.**
