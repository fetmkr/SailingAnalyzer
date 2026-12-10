"""Record exact JLCPCB website observations, not LCSC distributor inventory."""
from pathlib import Path
from datetime import datetime
import json, shutil
ROOT=Path(__file__).resolve().parents[3]
R=ROOT/'kicad/support/reports/jlc-stock-20261208';R.mkdir(exist_ok=True)
PL=ROOT/'outputs/01a24af4-7313-7d73-ad4b-991217d8d4cc/경기정_메인_GNSS_PL.xlsx'
if not (R/'before.xlsx').exists():shutil.copy2(PL,R/'before.xlsx')
# MPN | JLC code | visible stock | minimum order | route | lead days | detail path
raw='''RAK3112-9-SM-I|C51883856|38|1|stock||RAKwireless-RAK3112_9_SMI
BNO086|C5264422|0|1|preorder|11|CEVA-BNO086
PAM8904EGPR|C510550|1342|1|stock||DiodesIncorporated-PAM8904EGPR
USBLC6-2SC6|C7519|15633|1|stock||STMicroelectronics-USBLC62SC6
MCP6002T-I/SN|C7377|65603|1|stock||MicrochipTech-MCP6002T_ISN
BQ29700DSER|C183096|797|1|stock||TexasInstruments-BQ29700DSER
TP4054-42-SOT25R|C32574|44839|1|stock||33539-TP4054_42SOT25R
TPS63070RNMR|C109322|23129|1|stock||TexasInstruments-TPS63070RNMR
OCVPB21-13F6|C3662810|0|8|preorder|30|STMicroelectronics-OCVPB2113F6
TCA9535PWR|C130204|8004|1|stock||TexasInstruments-TCA9535PWR
ISO1042DWVR|C2671714|0|2|preorder|10|TexasInstruments-ISO1042DWVR
R-78E5.0-0.5|C5199916|0|3|consign||RecomPower-R_78E5_0_05
TPS22919DCKR|C2149796|38428|1|stock||TexasInstruments-TPS22919DCKR
TCA4307DGKR|C880333|9503|1|stock||TexasInstruments-TCA4307DGKR
BSS84,215|C493579|1073|1|stock||Nexperia-BSS84215
2N7002,215|C65189|231884|1|stock||Nexperia-2N7002215
CSD16301Q2|C140340|5477|1|stock||TexasInstruments-CSD16301Q2
NCE40P05Y|C163738|8821|1|stock||175120-NCE40P05Y
SS14-E3/5AT|C511349|10631|1|stock||VishayIntertech-SS14_E35AT
SMBJ16CA-E3/52|C232207|9091|1|stock||VishayIntertech-SMBJ16CA_E352
PESD1CAN,215|C15771|65679|1|stock||Nexperia-PESD1CAN215
MBR140SFT1G|C43381|7587|1|stock||onsemi-MBR140SFT1G
LBZT52B5V6T1G|C2912016|10757|1|stock||LRC-LBZT52B5V6T1G
PT-2040PQ|C7262163|0|1|preorder||8231003-PT2040PQ
ABS07-32.768KHZ-T|C130253|6471|1|stock||AbraconLLC-ABS07_32_768KHZT
XFL4020-152MEC|C3033018|29812|1|stock||Coilcraft-XFL4020152MEC
SM06B-GHS-TB(LF)(SN)|C133065|26705|1|stock||JST-SM06B_GHS_TB_LF_SN
SM04B-GHS-TB(LF)(SN)|C189895|44991|1|stock||JST-SM04B_GHS_TB_LF_SN
SM02B-GHS-TB(LF)(SN)|C189893|3|21|preorder|9|JST-SM02B_GHS_TB_LF_SN
S2B-PH-SM4-TB(LF)(SN)|C295747|0|45|preorder|10|JST-S2B_PH_SM4_TB_LF_SN
SM05B-GHS-TB(LF)(SN)|C189896|21132|1|stock||JST-SM05B_GHS_TB_LF_SN
DM3D-SF|C719027|6941|1|stock||HRS_Hirose-DM3DSF
SM12B-GHS-TB(LF)(SN)|C265421|33700|1|stock||JST-SM12B_GHS_TB_LF_SN
110990030|C9900193404|0|441|consign||JLCPCBAssembly-110990030
GRM188R61E106MA73D|C91606|256686|1|stock||MurataElectronics-GRM188R61E106MA73D
GRM21BC71E106ME11L|C42407631|2|35|preorder|28|44380600-GRM21BC71E106ME11L
GRM21BC81C226ME44L|C258782|35128|1|stock||251469-GRM21BC81C226ME44L
SE868SYD160T001000|C52738900|0|1|consign||Telit-SE868SYD160T001000
TPS7A2018PDBVR|C963430|33086|1|stock||TexasInstruments-TPS7A2018PDBVR
SN74AXC1T45DCKR|C2677392|3149|1|stock||TexasInstruments-SN74AXC1T45DCKR
ANT-GNCP-TH258L15|C3284990|0|2|preorder||Linx-ANT_GNCPTH258L15
U.FL-R-SMT-1(80)|C88374|393606|1|stock||HRS_Hirose-U_FL_R_SMT_1_80'''
records={}
for line in raw.splitlines():
 mpn,code,stock,minimum,route,lead,slug=line.split('|')
 records[mpn]={'mpn':mpn,'code':code,'stock':int(stock),'minimum':int(minimum),'route':route,'lead_days':int(lead) if lead else None,'library':'Promotional Extended' if code in ['C7377','C32574'] else 'Extended','url':f'https://jlcpcb.com/partdetail/{slug}/{code}','evidence':'Live JLCPCB visible product/search table, via browser','observed_date_kst':'2026-12-08','observed_window_kst':'17:43–17:49','match':'Exact MPN and manufacturer'}
records['TPS63070RNMR']['available_order_qty']=21978
records['110990030']['match']='MPN only; generic JLCPCB Assembly consignment listing, not verified Seeed stock'
records['110990030']['note']='사급용 등록만 확인. 제조사=JLCPCB Assembly; Seeed 정품 재고/패키지 검증 아님. 표시 MOQ441은 사급 등록값이며 실제 부품 구매 조건으로 취급하지 않음.'
records['R-78E5.0-0.5']['note']='RECOM C5199916만 대조. 같은 품번의 YLPTEC/EVISUN 재고는 다른 제조사이므로 제외.'
records['BSS84,215']['note']='동일 Nexperia 품번 중 재고 있는 C493579 선택. 별도 C75548은0개이며 합산하지 않음.'
records['U.FL-R-SMT-1(80)']['note']='Hirose C88374. JLCPCB Assembly 사급용 중복 등록은 제외.'
records['TPS63070RNMR']['note']='In Stock23,129 / Available Order Qty21,978을 별도로 표시. 보유량과 주문 가능량은 다를 수 있음.'
records['RAK3112-9-SM-I']['note']='PL에 기록된 주문 SKU 후보 기준. 모듈 옵션/최종 SKU 확정이 필요함.'
records['TP4054-42-SOT25R']['note']='PL 구매 품번 후보 기준. CAD의 TP4054-42-SOT235와 주문 코드 대조 필요.'
records['GRM188R61E106MA73D']['note']='PL의 포장 접미사D 보완 후보 기준. CAD 기본품번과 포장 코드 대조 필요.'
data=json.loads((ROOT/'kicad/support/reports/parts-list/pl-data.json').read_text())
needed={r['buy_mpn'] for rows in data['boards'].values() for r in rows if r['buy_mpn'] not in ['미선정','해당 없음']}
assert needed==set(records),(needed-set(records),set(records)-needed)
result={'date':'2026-12-08','observed_window_kst':'17:43–17:49','source':'JLCPCB PCBA Parts Library live UI (not LCSC retail stock)','parts':records,'not_selected':'Resistors/capacitors/LEDs without exact MPN: no speculative stock match; unknown is not zero.'}
(R/'stock-evidence.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
from collections import Counter
print('Unique purchase MPNs:',len(records),'routes:',dict(Counter(x['route'] for x in records.values())))
