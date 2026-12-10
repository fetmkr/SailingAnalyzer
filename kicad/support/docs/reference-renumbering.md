# 연속 참조번호 · 2026-12-08

사용자 “연속으로 붙여”에 따라 본 프로젝트의188개 부품을 종류별1번부터 연속으로 변경했다. **R1–R70, C1–C60, U1–U17, J1–J11, D1–D7, Q1–Q5, TP1–TP12**, AE1/BT1/BZ1/RT1/Y1/L1이다. PCB 제외 RF 대안 J10/J11은 실제 커넥터 J1–J9 다음으로 뒀다. 가상 전원 심볼 #PWR/#FLG는 부품/BOM 참조번호가 아니므로 유지했다.

| 기능 | 이전 | 현재 |
|---|---|---|
| RAK3112 | U101 | U1 |
| BNO086 | U201 | U2 |
| PAM8904E / 부저 | U301 / BZ301 | U3 / BZ1 |
| MCP6002 | U402 | U5 (A/B/C 단위 유지) |
| BQ29700 / BQ24074 | U501 / U502 | U6 / U7 |
| TPS63070 | U601 | U8 |
| OCVPB21 | U701 | U9 |
| GNSS / LDO / 레벨 변환 | U801 / U802 / U803–U805 | U10 / U11 / U12–U14 |
| TCA9535 / ISO1042 / R-78 | U1001 / U1101 / U1102 | U15 / U16 / U17 |
| MCU / GNSS 서비스 | J101 / J801 | J1 / J7 |
| 포고 / 버튼 | J102 / J401 / J402 | J2 / J3 / J4 |
| 배터리 / NTC | J501 / J502 | J5 / J6 |
| NMEA / microSD | J1101 / J1201 | J8 / J9 |

[전체 이전→현재 표](../reports/reference-renumber-map.csv)와 [JSON](../reports/reference-renumber-map.json)에 부품 UUID·값·시트도 보관한다. 부품 핀 번호, ESP32 GPIO, 기능별 버스, DNP, 모든 전기 연결, 심볼/풋프린트 형상과 라이브러리 자산은 그대로다. PCB70×70mm·4층·174개(앞67/뒤107), 위치·회전·레이어도 그대로며 배선은0이다. 참조 글자 크기는 건드리지 않고 번호의 길이를 줄였다.

현재 회로도12장, PCB, 검토 BOM169행, 부품/전체핀맵 엑셀5시트, 커넥터/핀맵 문서와 현재 미리보기를 맞췄다. PDF12장은 가로 A4다. FigJam 웹 원본은 이 작업에서 수정하지 않았다.

검증은 [reference-renumber-verification.json](../reports/reference-renumber-verification.json), 엑셀은 [reference-workbook-verification.json](../reports/reference-workbook-verification.json)을 따른다. 번호를 포함한 텍스트 이외의 CAD 구조, 모든 넷의 부품/핀 집합, PCB600패드 연결과 현재 netlist를 대조했다. 기존 내부랜드 DRC24건·미배선421건·LED 풋프린트4개 미정·PAM U3 EP13 ERC1건은 남아 있다.

`support/reports/sequential-before/`는 변경 전의 원본과 해시다. 이전 날짜의 검증 보고서·독립 시험 프로젝트·생성기·이전 캡처는 당시 번호를 유지한다. 과거 결과를 현재 번호로 바꿔 쓰거나 과거 생성기를 실행해 현재 CAD를 덮어쓰지 않는다. 현재 번호 대조에는 위 매핑을 사용한다. `support/README.md`의 새 검증 순서를 따른다.
