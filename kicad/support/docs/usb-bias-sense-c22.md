# USB-C, 충전 입력 감지와 외부 GNSS 급전 — C22 / 2026-12-10

사용자 확인: MCP6002 A의 기존 배터리 ADC는 유지한다. B는 USB/Qi 충전 입력 유무를 디지털로 읽는다. 전원 이름 VBAT_PROT는 VBAT으로 바꾼다. 배터리는 여전히 보호회로 내장18650이고 코치보트에는 배터리/충전부를 실장하지 않는다. 현재 제작 수량은 경기정35대와 코치보트5대, 합계40대다.

## 충전 입력과 충전 상태

- U5A: 기존330k/100k 분압, 차단FET, 버퍼,GPIO1 유지. VBAT=4.3×ADC전압.
- U5B: R22/R87/R88/R89=100k 1%, R90=1M 1%, C75=10nF. VEXT_CHG는 D8 USB와 D9 Qi가 합쳐진 뒤의 전압이며 NMEA 입력은 포함하지 않는다.
- U5B 출력 CHG_IN_OK→U15 P05(pin9), TP2. 3.3V 기준 명목 상승3.465V/하강3.135V. 저속 존재 감지이며 정밀 비교기가 아니다. 실제 임계점은 출력 swing, 저항·전원·offset 오차에 따라 달라진다. 펌웨어100ms 디바운스가 필요하다.
- U7 CHRG→CHRG_N→U15 P04(pin8). R60은10k VEXT_CHG 풀업으로 변경했다. 기존 충전 표시LED는 유지한다. TCA9535의5.5V 허용 입력을 사용하며 P04는 반드시 입력으로 유지한다. 3.3V 출력으로 구동하면 안 된다.
- CHG_IN_OK=0이면 입력 없음. 1이면서 CHRG_N=0이면 충전 중. 1이면서 CHRG_N=1이면 충전 종료/대기이며 배터리 존재나 만충전을 단독 확정하지 않는다. TP4054의 충전 종료 약한 pull-down은10k 풀업에서HIGH가 된다.
- 이 감지 회로/U5는 경기정 실장 기준. 코치보트는 NMEA 절연5V→D13→SYS_RAW, 기존 USB 대체 급전 유지. 온도 보호 방식은 사용자 지시대로 보류.
- MCP6002는 op amp이므로 saturation recovery/기동 시험이 필요하다. 3.3V OFF/USB·Qi ON 상태에서는100k가 입력 보호다이오드 전류를 제한하지만 미세 역급전이 없어지는 것은 아니다. 실물에서 OFF rail과 기동 상태를 측정한다. 펌웨어는 변경하지 않았다.

## USB-C와 기구

J2를 내부 JST GH4에서 GCT USB4105-GF-A 실물 리셉터클로 바꿨다. USB2.0 D+/D−는 GPIO20/19 그대로다. CC1/CC2는 R91/R92 각5.1k로 접지한다. 5V sink이며 USB-PD 회로가 아니다. VBUS/GND 중복 핀은 모두 연결하고 SBU1/2는NC, shell은GND다. U21 USBLC6 및 C70 유지. D8/D10 역급전 방지 경로를 보존했다.

제조사 USB4105 도면 RevCC의8.94×7.35mm 몸체, 높이3.31mm, 고정 슬롯/peg를 대조했다. KiCad 공식 USB4105 풋프린트/STEP를 프로젝트 내부에 복사했다(CC-BY-SA4.0+KiCad library exception, 출처는 아래). 기본 품번과 -060/-120은 고정 탭 길이가 달라 임의 대체하지 않는다. 이 부품은 케이스 내부 개발/정비용이고 방수 패널 포트가 아니다. USB 전원 전류 예산은 시스템 부하+약298mA 충전 합계로 실측해야 한다.

보드 원점(100,100) 기준 J2=(38.5,59.325) 앞면, 커넥터 전면은 보드 하단보다1.00mm 돌출. J5 배터리는(50,56.5) 뒷면, J1 서비스패드는(38,49.4), U21은(38.5,53.5)로 이동했다. 나머지 기존 부품 배치와100×62mm/4층은 유지했다. L2 GND와 L3 power+GND, BNO 뒤 GND도 유지했다.

Dwgs.User에는 보드/USB 위치·돌출 치수, Cmts.User에는 커넥터 Fab외형 치수와 USB/SD 접근 예약공간을 추가했다. Fab외형은 상대 커넥터를 포함한 케이스 가공 치수가 아니다. USB14×15mm/SD12×15mm 접근공간은 설계 예약값이다. 최종 케이스, 공차, 케이블 plug/SD 돌출은 실물 확인해야 한다.

USB 공식 랜드의 GND pad-peg hole 간격0.1944mm에만 내부0.19mm 예외를 적용했다. J2 내부 Pad↔Pad에 한정하며 다른 footprint, 배선, via에는 기본0.25mm hole clearance 유지. 패드를 줄여 오류를 숨기지 않았다.

## 외부 액티브 GNSS 안테나 옵션

Telit SE868SY-D HW Design Manual Rev5 Fig7(p25)의 외부VANT/RF초크/DC차단 구조를 참고했다. 공식 포털의 Rev17과 EVK 회로는 로그인이 필요해 전문을 확인하지 못했다. 따라서 최신공식EVK회로와 동일하다고 주장하지 않는다.

- U10 LNA_EN(pin26,1.8V)→U23 SN74LVC1G34DBVR→U22 TPS22948DCKR ON.
- Telit VOLmax0.45V는 U22 VILmax0.35V보다 높아 직접 연결을 피했다. U23은1.8V에서VIL0.35VCC/VIH0.65VCC를 충족하며 rail출력으로U22를 제어한다.
- +3V3→U22 전류제한 스위치→L5(56nH)→J14 동축 중심. C78=27pF와 C79=18nF는 초크 전원측 bypass. C76/C77은1.8V/3.3V bypass.
- 기존 C49=27pF가 RF입력으로 가는 DC를 차단한다. 외부 경로 R81을실장하면 내부칩 경로 R43은제거한다. 동시에 실장하지 않는다.
- U22 제한130–350mA, short/thermal protection 및 reverse blocking을 사용한다. L5 LQW18AN56NG80D는56nH, SRFmin2.6GHz,85°C이하정격770mA. 외부 안테나 설계부하는3.3V/100mA이하로 잡았다. 5V전용 안테나는 연결하면 안 된다.
- U22/U23/L5/C76–C79 7개 참조번호는 모두기본DNP. J14/R81 기존기본DNP도유지. 코치보트5대라고 자동실장하지 않는다. 실제 안테나모델·케이블손실/외부LNA이득을확인한뒤 선택한다.
- 값과배선은 제작초안이다. 최종 RF배선/50Ω임피던스, L1/L5에서mounted초크/정합특성, 케이블단락 및복구, 자체무선송신시C/N0 검증이남는다. 안테나성능을보장하는완료상태가아니다.

## 검증과 남은 작업

회로223개 참조번호, 보드209개 footprint. 기존 전기연결은 승인된변경 대상핀을제외하고넷리스트로보존확인했다. 모든활성11장A4, C22날짜통일. 기존 PAM8904 U3 EP13 미확정 ERC1건을숨기지않고유지한다. PCB간섭/단락 등 error0, 배선중단등warning24, 미연결255개다. 원래배선초안의미연결195개가남아있었고 이번추가회로/이동부품주변은재배선대상이다. 이동부품과충돌/옛접속을가진82개 track/via조각만제거했다. 전체라우팅완료나제조승인이아니다.

추가부품JLC실장수량재조회: USB4105-GF-A 표시1,309/즉시실장0 → DigiKey45개(40+5). 신규감지R/C와CC저항은JLC실장가능. 옵션안테나회로는이번구매0개. C78 정확품번은JLC검색0건으로선택실장시별도조달한다. 기존품목의재고는이전2026-12-10조회값을유지했다. 실제발주전재고변동을확인한다.

실시간 FigJam은이번작업에서수정하지않았다. 최신CAD/PDF/PL/핀맵/주문목록과이문서를기준으로읽는다.

## 원문

- [Telit 공식 문서 포털](https://www.telit.com/se868sy-d-download-zone/)
- [Telit Rev5 공개본](https://manualzz.com/doc/77923850/telit-wireless-solutions-se868sy-d-hw-design-manual), Fig7의이미지는support/sources에보관.
- [TPS22948](https://www.ti.com/lit/ds/symlink/tps22948.pdf), [SN74LVC1G34](https://www.ti.com/lit/ds/symlink/sn74lvc1g34.pdf)
- [MCP600x DS20001733L](https://ww1.microchip.com/downloads/aemDocuments/documents/MSLD/ProductDocuments/DataSheets/MCP6001-1R-1U-2-4-1-MHz-Low-Power-Op-Amp-DS20001733L.pdf)
- [GCT USB4105 RevCC](https://gct.co/files/drawings/usb4105.pdf)
- [KiCad USB footprint](https://gitlab.com/kicad/libraries/kicad-footprints/-/blob/master/Connector_USB.pretty/USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal.kicad_mod)
- [Murata LQW18AN56NG80D](https://www.murata.com/en-global/products/productdetail?partno=LQW18AN56NG80D)
