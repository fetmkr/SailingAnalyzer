from pathlib import Path
import json,re,hashlib,xml.etree.ElementTree as E
K=Path(__file__).resolve().parents[2];root=K.parent;P=json.loads((K/'support/reports/unified-staging/placement.json').read_text())
intro='''**2026-12-08 단일 PCB 통합 구현:** 사용자 승인에 따라 GNSS를 메인에 통합했다. 현재 진입점은 `sailing_device_main.kicad_pro/.kicad_sch/.kicad_pcb` 한 세트다. **100×85mm 임시 외곽·4층·192개 풋프린트 배치, 트랙/비아/구리 채움0**. U2 BNO086은 (50,42.5)mm 중앙, GNSS/RF/1.8V/레벨 변환은 상단, 충전·TPS63070은 하단이다. Qi 수신 회로·코일·18650은 PCB 밖 케이스 하부에 따로 둔다. J7/J15와 포고 U9/R37/R38/C34/TP3를 삭제했고 J2 GH4는 고정 극성 내부 USB 서비스(1=5V,2=D−,3=D+,4=GND)로 변경했다. J6는 기존 다이오드를 거치는 Qi 안정화5V 또는 솔라 한 소스 입력이다. GNSS 칩 안테나는 품번 미정이므로 AE1은 일반 RF 포트 심볼과 영역 예약만 유지하며 패치 풋프린트는 제거했다. TE/Taoglas 기존 라이브러리·GPIO·기타 연결은 보존했다. 모든 회로도는 가로 A4, 루트1+한 단계 하위10장이다. 코치보트 본체 전원/USB 선택·액티브 안테나 바이어스·부저 EP13 등은 후속이다. 상세는 `kicad/support/docs/unified-board.md`, 검증은 `kicad/support/reports/unified-board/installed.json`을 따른다. **아래의 두 보드·포고 유지·패치 현재 선정·배치 미완료 기록은 이 변경 이전 이력이다.**

'''
for p in [root/'AGENTS.md',K/'AGENTS.md',root/'specs/README.md']:
 s=p.read_text();cut=s.find('\n');p.write_text(s[:cut+1]+'\n'+intro+s[cut+1:])
for name in ['two-board-projects.md','function-first-layout.md','support-circuits.md','connectors.md','qi-receiver-reference.md','tp4054-rak19007.md']:
 p=K/'support/docs'/name;s=p.read_text();cut=s.find('\n');p.write_text(s[:cut+1]+'\n'+intro.replace('`kicad/support/docs/unified-board.md`','[통합 배치 기록](unified-board.md)')+s[cut+1:])
text='''# 단일 PCB 통합·기능별 재배치

2026-12-08 사용자 요청: GNSS 메인 통합, 포고 삭제, 배선 없이 재배치, FigJam/엑셀 동기화.

## 현재 파일

- `kicad/sailing_device_main.kicad_pro`, `.kicad_sch`, `.kicad_pcb` 한 세트.
- 루트 회로도 + 10개 기능 시트, 모두 실제 가로 A4. 하위 시트는 `sheets/` 한 단계다.
- 207개 회로 부품, 192개 PCB 풋프린트. LED5개와 미선정 칩 안테나 등은 확정된 실물 풋프린트가 아니다.
- 이전 두 프로젝트·라이브러리·엑셀·문서는 `support/reports/unified-before/`에 보존했다. 기존 패치 라이브러리도 유지했다.

## 배치 의도

100×85mm는 부품 구획을 검토하는 **임시 외곽**이다. 케이스·안테나 선정에 따른 변경을 허용한다. L1 신호 / L2 연속 GND / L3 전원+국부RF GND / L4 신호로 계획하며, NMEA 절연 경계 이외의 시스템 GND를 기능마다 잘라 나누지 않는다. 실제 구리 채움은 아직 없다.

| 구역 | 배치 이유 |
|---|---|
| 중앙 U2 BNO086 (50,42.5)mm | 조립체 중앙 목표. 중앙 뒤쪽에도 타 회로를 넣지 않음. 크리스털과 바이패스는 같은 근처 |
| 상단 GNSS·정합·U11·U12–U14 | 안테나 영역과 수신기 RF 입력을 가까이, 1.8V와 변환도 같은 보드 안에 유지 |
| 왼쪽 RAK·SD·서비스 | MCU 가까이 SD 버스, 외곽으로 카드 인출·정비 케이블 접근 |
| 아래쪽 TP4054·셀 보호·TPS63070 | 배터리/Qi 입력 근처. 중앙 IMU에서 스위칭 전류·인덕터를 이격 |
| 오른쪽 UI·Grove·화면 | 외장 버튼·확장 케이블을 보드 가장자리로 연결 |
| 오른쪽 아래 NMEA | 8mm 폭 절연 계획 영역. CAN 로직 GND와 버스측 GND는 분리 |
| 하부 별도 공간 | Qi 코일·페라이트/수신 회로·18650은 메인 PCB에 실장하지 않음. BNO 바로 아래 겹침도 실측 없이 허용하지 않음 |

상단 30×7.6mm 예약 도형은 **선정된 안테나 크기나 구리 keepout이 아니다**. 품번 선정 후 제조사 요구로 다시 정한다. R43/C47/C48 등 기존 정합 회로와 J14/R81 외부 선택을 유지했으며, 6–8개 정합 랜드를 검증 없이 추가하지 않았다. 코치보트 액티브 안테나 바이어스도 아직 없다.

## 제거와 연결 변경

- J7/J15 보드 간 GH6 두 개와 6선 하네스 삭제. UART43/44·PPS21·RESET·전원은 같은 PCB 내부 연결.
- 포고 U9 OCVPB21, R37, R38, C34, TP3 삭제. 보드 연결점이었던 J2의 실제 JST GH4는 내부 서비스 USB로 재사용했다.
- J2: 1 VBUS_5V, 2 USB_DM, 3 USB_DP, 4 GND. 고정 극성. 기존 OCVPB21의 ESD/OVP/OCP 보호는 남아 있다고 간주하지 않는다. 외부 방수 USB-C 패널 포트를 구현한 것이 아니다.
- J2 5V→D8, J6의 외부 안정화5V→D9→VEXT_CHG→기존 TP4054/RAK19007 전원 경로. J6는 Qi 또는 솔라 **한 소스씩** 연결한다. 두 수신부 출력을 직접 병렬 연결하지 않는다.
- 18650은 J5의 VBAT_PROT/CELL_MINUS에 연결. CELL_MINUS와 시스템 GND는 보호 MOSFET을 사이에 두고 구분한다.
- 기존 GPIO·IC·RLC값·실물 풋프린트 패드 치수·3D 모델은 변경하지 않았다. 참조번호는 제거한 번호를 비워 기존 부품의 추적성을 유지했다.

## 검증과 남은 과제

KiCad 10.0.8 파싱·netlist/PDF 내보내기, 변경 전후 모든 잔존 핀 연결 대조를 통과했다. J2의 네 핀 변경과 RF_PATCH→RF_CHIP 이름 변경 이외의 핀 배정은 보존했다. 동일 면 courtyard 충돌0, 외곽 밖 부품0, PCB와 netlist 대응 검증. **트랙0, 비아0, 구리 채움0**이며 미배선 항목452개는 예상된 상태다.

ERC는 기존 U3 EP13 미연결1건. DRC는 기존 U3/U6/U8 제조사 랜드 내부 간격24건. 신규 부품간 단락·배치 충돌은 없다. 제조/발주 승인이 아니며 RF 정합·EMC·열·헤딩·Qi 동작·케이스 치수는 실물 검증이 필요하다. 코치보트 본체급전/USB 전원선택, 액티브 안테나 바이어스, LED 패키지와 Qi/안테나 정확한 품번도 후속이다.

## 커넥터 임시 위치

좌표는 PCB 좌상단 기준 mm, 부품 기준점이며 커넥터 입구/케이스 컷아웃 좌표가 아니다.

| 참조 | 용도 | 면 | X | Y |
|---|---|---|---:|---:|
'''
roles={'J1':'MCU 서비스','J2':'내부 USB','J3':'버튼1','J4':'버튼2','J5':'18650','J6':'Qi / 솔라5V','J8':'절연 NMEA','J9':'microSD','J12':'화면','J13':'Grove3.3V','J14':'외부 GNSS RF'}
for p in P['placements']:
 if p['ref'] in roles:text+=f"| {p['ref']} | {roles[p['ref']]} | {'앞' if p['side']=='F' else '뒤'} | {p['x']} | {p['y']} |\n"
(K/'support/docs/unified-board.md').write_text(text)
(K/'README.md').write_text('''# 경기정 단말기 KiCad

**GNSS까지 한 PCB에 통합했다.** 열 파일은 [sailing_device_main.kicad_pro](sailing_device_main.kicad_pro) 하나다.

| 파일 | 내용 |
|---|---|
| [회로도](sailing_device_main.kicad_sch) | 207개 부품, 가로 A4 11장, 한 단계 하위 시트 |
| [PCB](sailing_device_main.kicad_pcb) | 100×85mm 임시 외곽, 4층, 192개 풋프린트, 무배선 |
| [PDF](support/preview/support-circuits.pdf) | 현재 통합 회로도 11장 A4 |
| [통합 PL](../outputs/01a24af4-7313-7d73-ad4b-991217d8d4cc/경기정_통합보드_PL.xlsx) | 84행·8열, 패키지/수량/구매 링크/JLC 기존 조회 재고 |
| [부품·전체 핀맵](../outputs/01a24af4-7313-7d73-ad4b-991217d8d4cc/경기정_부품목록_ESP32_전체핀맵.xlsx) | 모듈, ESP32, RAK 패드, 확장칩, 커넥터 위치 |

```text
kicad/
├── sailing_device_main.kicad_pro / .kicad_sch / .kicad_pcb
├── libs/       # sailing_device_reference 심볼·풋프린트·3D
├── sheets/     # 실제 하위 회로도
├── support/    # 문서·보고서·PDF·제조사 원본·과거 시험
├── sym-lib-table
└── fp-lib-table
```

BNO086은 중앙, GNSS·RF·1.8V·변환은 상단, 충전·승강압은 하단에 배치했다. Qi 수신부·코일·18650은 기판 밖 하부에 별도 설치한다. 포고 전단과 J7/J15 하네스는 제거했다. 내부 서비스 USB J2는 고정 극성 GH4다.

칩 안테나는 품번 미정으로 영역만 예약했다. 기존 TE/Taoglas 라이브러리는 보존한다. 코치보트 본체 전원/USB 선택·외부 액티브 안테나 바이어스·부저 EP13 등은 미완료다. 배선·제조 승인 상태가 아니다.

[배치 이유·변경·검증](support/docs/unified-board.md) · [핀맵](support/docs/module-pinmap.md) · [FigJam](https://www.figma.com/board/L1UA6BUivirEkTdgzNfmHh/) · [검증 명령](support/README.md)

이전 두 보드 파일은 `support/reports/unified-before/`에 보존했다. 오래된 생성기로 현재 파일을 덮어쓰지 않는다.
''')
(K/'support/README.md').write_text('''# KiCad 보조 자료

현재 프로젝트는 상위 `sailing_device_main` 한 세트다. GNSS를 포함하며 100×85mm 임시 외곽·4층·무배선이다. `docs/` 설계 기록, `reports/` 검증/백업, `preview/` PDF·이미지, `sources/` 제조사 자료, `scripts/` 도구, `tests/` 독립 시험이다.

현재 통합 결과는 `reports/unified-board/installed.json`, `placement.json`, `erc.json`, `drc.json`을 따른다. `reports/unified-before/`는 이전 두 보드 원본이다. `unified-staging/`은 일회성 검토 산출물이며 제품 CAD 진입점이 아니다.

```sh
python3 kicad/support/scripts/export_unified_review.py
python3 kicad/support/scripts/export_module_pinmap.py
```

`support-netlist.xml`은 현재 단일 CAD의 netlist다. PDF는 실제 회로도와 동일한 가로 A4 11장이다. 기존 두 보드 이행/검증 스크립트는 과거 기록이며 현재 파일에 재실행하지 않는다. PL은 통합84행·8열이다. 수량187은 선택 자리와 기판 밖18650까지 포함하며 경기정/코치보트 전체를 합쳐 주문하는 수량이 아니다. JLC 재고는 2026-12-08 17:43–17:49 KST 기존 조회값이다.
''')
# Correct the pinmap generator so later exports cannot restore removed hardware descriptions.
p=K/'support/scripts/export_module_pinmap.py';s=p.read_text();s=s.replace('두 모델 공통 PC 연결; OCVPB21 경유; 펌웨어/SD 전송용','내부 J2에서 USB_DM 직접 연결; 개발·복구용').replace('두 모델 공통 PC 연결; OCVPB21 경유; 전원 선택과 별도','내부 J2에서 USB_DP 직접 연결; 전원 선택과 별도')
s=s.replace("('GNSS 안테나','TE/Linx ANT-GNCP-TH258L15','1','AE1','사용자 선정; 25.1×25.1×8.0mm+접착0.12mm, 70×70mm 기준 GND; 케이스/RF 검증 후속; Taoglas 라이브러리 보존')","('GNSS 안테나','L1/L5 칩 안테나 · 품번 미정','1','AE1','방식 확정; PCB에는 영역만 예약, 제조사 정합/keepout 후속; 기존 패치 라이브러리 보존')")
s=s.replace("('현재 USB 전단','OCVPB21-13F6','1','U9','방수 USB-C 패널 사용 결정; 이전 포고 전단 CAD 전환 전. 현재 입력500mA급')","('내부 USB 서비스','JST GH4 고정 극성','1','J2','1=5V,2=D-,3=D+,4=GND; 포고 전단 삭제; 보호회로를 갖춘 외부 포트 아님')")
s=s.replace("['방수 USB-C 패널 / USB 데이터·입력','실장','실장','사용자 패널 사용 결정; 현재 OCVPB21 전단 CAD 전환 대기. PC 펌웨어·SD 데이터용']","['내부 USB J2 / 개발·복구','선택','선택','고정 극성 5V/D-/D+/GND; 코치보트 입력 선택 후속']")
s=re.sub(r'\*\*두 보드:\*\*[^\n]+','**단일 PCB:** GNSS/RF/1.8V/변환 포함 메인 한 프로젝트. J7/J15 삭제, BNO086 중앙. [통합 배치 기록](unified-board.md).',s)
s=s.replace('두 PCB에 풋프린트 동기화, 새 부품 최종 배치는 후속','통합 PCB에 배치, Qi 수신부/코일/배터리는 외부 하부').replace('새 부품 PCB 배치와 펌웨어 반영은 아직이다','PCB 배치는 반영했고 펌웨어 적용·실물 검증은 후속이다').replace('메인+GNSS 도터로 분리했다. 경기정/코치보트 메인 실장 변형 상세는 후속이다','GNSS 포함 한 PCB다. 경기정/코치보트 실장 변형 상세는 후속이다').replace('[18장 A4 PDF]','[11장 A4 PDF]')
s=s.replace('J6=솔라 GH2','J6=Qi 안정화5V 또는 솔라 GH2').replace('경기정만; J5 JST-PH','PCB 밖 하부, 경기정만; J5 JST-PH')
p.write_text(s)
