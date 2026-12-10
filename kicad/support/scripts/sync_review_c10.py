from review_c10_helpers import *
import re,hashlib,csv,urllib.parse
from openpyxl import load_workbook
ROOT=K.parent
load=lambda p:json.loads(p.read_text())
def jsave(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
change=load(O/'change.json');removed=set(change['removed'])
p=K/'support/reports/parts-list/pl-data.json';d=load(B/p.relative_to(ROOT));before={r['ref']:deepcopy(r) for r in d['components']};components={r:deepcopy(v) for r,v in before.items() if r not in removed}
for ref,template in [('U20','U17'),('D13','D9'),('C67','C53'),('C68','C54'),('C69','C52')]:
 components[ref]=deepcopy(before[template]);components[ref]['ref']=ref
x=ET.parse(K/'support/reports/main-netlist.xml');cs={c.get('ref'):c for c in x.findall('.//components/comp')}
for ref,r in components.items():
 r['variant']=r['variant'].replace('Grove','Qwiic')
 c=cs[ref];r['sheet']=c.find('sheetpath').get('names');r['value']=c.findtext('value');r['footprint']=c.findtext('footprint','').split(':')[-1]
for ref in ['D8','D10','D11','C23','C25']:
 components[ref]['variant']='공통 / USB·시스템 전원';components[ref]['notes']='코치보트 배터리 미장착형도 사용하는 공통 입력·시스템 전원 경로.'
for ref in ['U20','D13','C67','C68','C69']:components[ref]['variant']='코치보트 / NMEA'
components['R58']['notes']='GPIO45 / RAK23 direct Qwiic power enable. 10k boot LOW pull-down.'
for ref in ['R48','R49']:components[ref]['notes']='UI I2C pull-up to switched QWIIC_3V3; no always-on pull-up on shared external bus.'
components['U18']['notes']='GPIO45 direct ON control. TCA4307 removed; external bus has no hardware isolation. Firmware bounded timeout + power cycle required.'
components['U17']['notes']='CAN 버스측 전용 비절연5V. 본체는 별도 U20 절연5V 사용.'
for ref,mpn,maker,size,package,url,code,jlcurl,note in [
 ('U20','TMR 6-2411WI','TRACO Power',[21.8,9.1,11.2],'SIP-8 7 leads / THT / P2.54','https://www.digikey.com/en/products/detail/traco-power/TMR-6-2411WI/9383642','C7401038','https://jlcpcb.com/partdetail/TRACOPOWER-TMR_62411WI/C7401038','9–36V → 절연5V/1.2A. 입력 D5 전압강하 때문에 커넥터9V 동작 미보장. 기존 시스템 다이오드 경로1A; 충전 포함 전력예산·EMC 실측 필요.')]:
  r=components[ref];r.update(mpn=mpn,manufacturer=maker,buy_mpn=mpn,package=package,size=size,fab=size[:2],basis='제조사 명목 XY / 최대 높이. TMR 기구도2024, 전기사양2026 대조',source='https://www.ti.com/lit/ds/symlink/txs0102.pdf' if ref=='U12' else 'https://www.tracopower.com/products/tmr6wi.pdf',datasheet='https://www.ti.com/lit/ds/symlink/txs0102.pdf' if ref=='U12' else 'https://www.tracopower.com/products/tmr6wi.pdf',buy_url=url,buy_label='DigiKey 상품',availability='JLC 등록 확인 / 재고 수량 미확인',status='C10 설계 적용; 구매 미확정',notes=note,mount='SMT' if ref=='U12' else 'THT',jlc={'code':code,'mpn':mpn,'stock':None,'status':'registered_stock_unknown','url':jlcurl,'observed_date_kst':'2026-12-09','evidence':'공개 JLC 제품 페이지에서 품번/패키지/실장 방식 확인; 수량은 노출되지 않음'},courtyard=[5.4,3.6] if ref=='U12' else [23.3,10.6])
# Preserve the compact established groups; only split replaced/new orderable parts.
oldgroups=deepcopy(d['boards']['main']);buckets=[]
for old in oldgroups:
 keep=[r for r in old['members'] if r in components]
 if keep:buckets.append(keep)

for ref,template in [('D13','D9'),('C67','C53'),('C68','C54'),('C69','C52')]:
 next(g for g in buckets if template in g).append(ref)
for ref in ['U20']:buckets.append([ref])
rows=[]
for members in buckets:
 rr=[components[r] for r in members];g=deepcopy(rr[0]);g.update(members=members,refs=', '.join(members),total=len(rr),base=sum(not r['dnp'] and not r['exclude'] for r in rr),optional=sum(r['dnp'] and not r['exclude'] for r in rr),nobuy=sum(r['exclude'] for r in rr),variant='\n'.join(dict.fromkeys(r['variant'] for r in rr)),cad_mpn_display=rr[0]['mpn'] or '미선정',member_groups=[{'refs':r['ref'],'members':[r['ref']],'value':r['value'],'variant':r['variant'],'dnp':r['dnp'],'exclude':r['exclude'],'note':r.get('notes','')} for r in rr]);rows.append(g)
d['components']=list(components.values());d['boards']['main']=rows;d['date']='2026-12-09';d['review_c10']=change|{'schematic_components':len(components),'pcb_footprints':178,'groups':len(rows)};jsave(p,d)
for fn in ['main-bom-review.csv','support-bom-review.csv']:
 with (K/'support/reports'/fn).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(['Board','Reference','Value','MPN','Footprint','DNP','Note','Status'])
  for r in components.values():w.writerow(['main',r['ref'],r['value'],r['mpn'],('sailing_device_reference:'+r['footprint']) if r['footprint'] else '',str(r['dnp']).lower(),r.get('notes',''),'C10 REVIEW; unrouted, hardware validation pending'])
# Current pinmap facts, without rerunning historical layout/pinmap generators.
p=K/'support/reports/module-pinmap.json';m=load(B/p.relative_to(ROOT));m['date']='2026-12-09'
for r in m['gpio_rows']:
 if r['gpio']==45:r.update(net='QWIIC_PWR_EN',direction='출력',role='Qwiic 전원 직접 제어',note='RAK23→TPS22919 ON. R58 10k pulldown; boot LOW 유지, 이후 HIGH=ON.')
 if r['gpio']==9:r['note']='UI I2C1 SDA9. Qwiic 직접 연결; 풀업은 QWIIC_3V3.'
 if r['gpio']==40:r['note']='UI I2C1 SCL40. 풀업은 QWIIC_3V3; JTAG MTDO 해제; OFF 복구 시 내부 풀업 금지.'
for r in m['module_pad_rows']:
 if r[0]==23:r[2:]=['QWIIC_PWR_EN','GPIO45 boot LOW; 직접 전원 제어']
for r in m['expander_rows']:
 if r[0] in ['P16','P17']:r[2:]=['NC','미사용','예비 포트','TCA4307 삭제; 전원 제어는 GPIO45']
for r in m['module_rows']:
 if r[0]=='GNSS 레벨 변환':r[1:]=['SN74AXC1T45DCKR','3','U12 / U13 / U14','기존 UART TX/RX/PPS 유지. TXS0102는 사용자 검토로 보류.']
 if '전원·버스' in r[0]:r[:]=['Qwiic 전원','TPS22919DCKR','1','U18 / J13','GPIO45 직접 전원 복구; 버퍼 제거; SDA9/SCL40']
 if r[0]=='충전 / PowerPath':r[4]='TP4054는 경기정형; D8/D10 공통 시스템 경로. D13 NMEA 절연5V OR. R27 약298mA.'
 if r[0]=='배터리':r[1]='KC 인증·보호18650 1S1P'
m['module_rows'].append(['NMEA 본체 절연5V','TMR 6-2411WI','1','U20 / D13','5V1.2A 모듈, 시스템 다이오드1A; D5 강하 포함9V 동작 미검증'])
m['conditional_gpio']=[46];m['spare_expander_ports']=['P15','P16','P17'];m['connected_gpio_crosschecks']=22;m['review_c10']=change;m['netlist_sha256']=hashlib.sha256((K/'support/reports/main-netlist.xml').read_bytes()).hexdigest()
for r in m['assembly_variant_rows']:
 if '본체용' in r[0]:r[:]=['NMEA 본체 절연5V / D13 OR','미실장','실장','U20 TMR6-2411WI와 D13 회로/PCB 구현; 실물 검증 전']
 if 'USB J2' in r[0]:r[3]='D8 쇼트키로 입력 OR; 데이터19/20 유지'
m['board_by_ref']={ref:'main' for ref in cs}
m['assembly_status']='C10 CAD implemented; electrical/hardware qualification pending';jsave(p,m)
p=K/'support/reports/connector-pinmap.json';c=load(B/p.relative_to(ROOT))
def replace(v):
 if isinstance(v,str):return v.replace('QWIIC_SDA','UI_SDA').replace('QWIIC_SCL','UI_SCL')
 if isinstance(v,list):return [replace(a) for a in v]
 if isinstance(v,dict):return {k:replace(a) for k,a in v.items()}
 return v
c=replace(c);c['review_c10']={'qwiic':'SDA9/SCL40 direct; GPIO45 power; no TCA4307'};jsave(p,c)
# Workbook cell plans; Artifact authors these values, native formatting/link metadata kept on installation.
REL=Path('outputs/01a24af4-7313-7d73-ad4b-991217d8d4cc');names=['경기정_통합보드_PL.xlsx','경기정_부품목록_ESP32_전체핀맵.xlsx']
for i,name in enumerate(names):
 w=load_workbook(B/REL/name);ed={};rs=[];tables=[];links=[];heights=[]
 def put(sh,cell,v):ed[sh,cell]=None if v=='' else v
 def row(sh,r,**kv):
  for col,v in kv.items():put(sh,f'{col}{r}',v)
 if i==0:
  sh='통합 PL';s=w[sh];oldrefrow={}
  for rr in range(11,95):
   for ref in re.findall(r'\b[A-Z]+\d+\b',str(s.cell(rr,2).value or '').split('\n',1)[-1]):oldrefrow[ref]=rr
  for rr,g in enumerate(rows,11):
   src=next((oldrefrow[r] for r in g['members'] if r in oldrefrow),23 if g['ref']=='U20' else 50);rs.append([sh,rr,src])
   size=' × '.join('미확인' if x is None else str(x) for x in g['size']);qty=0 if g['exclude'] else g['total'];j=g.get('jlc') or {};stock=j.get('stock');stock='미확인' if stock is None and j.get('url') else stock
   note=g.get('notes','')
   if j.get('observed_date_kst'):note='JLC '+str(j.get('code',''))+' / '+j['observed_date_kst']+' 확인'+(' (수량 미확인)' if stock is None else '')+'\n'+note
   if g['dnp']:note='평소 미장착 / 선택 시 '+str(g['total'])+'개\n'+note
   if g['exclude']:note='PCB 패드/외장 참조 등 구매 수량0\n'+note
   vals=[g['value']+'\n'+g['refs'],(g['buy_mpn'] if g['buy_mpn']!='미선정' else '선정 필요 · R/C')+'\n'+g['manufacturer'],g['package']+'\n'+size+' mm',qty,g['variant'],g['buy_label'],stock,note]
   for col,v in zip('BCDEFGHI',vals):put(sh,f'{col}{rr}',v)
   if g.get('datasheet','').startswith('http'):links.append([sh,f'D{rr}',g['datasheet']])
   if g.get('buy_url'):links.append([sh,f'G{rr}',g['buy_url']])
   if j.get('url'):links.append([sh,f'H{rr}',j['url']])
   heights.append([sh,f'B{rr}:I{rr}',100 if len(g['refs'])<120 else 130])
  end=10+len(rows)
  for rr in range(end+1,95):
   for col in 'BCDEFGHI':put(sh,f'{col}{rr}',None)
  tables.append([sh,'unifiedParts',f'B10:I{end}'])
  put('구매 검토','B5',f'2026-12-09 / 통합 PL {len(rows)}행 / 회로{len(components)}개 참조번호 / PCB178개 풋프린트')
  row('구매 검토',28,C='CAN + 본체 절연5V 구현',D='TMR 6-2411WI / D13 OR',E='C10 CAD 반영',F='USB/Qi/NMEA → 충전 입력·시스템',G='9V endpoint·피크전류·발열·EMC 실측 필요')
  put('구매 검토','B38','C10: GPIO45 Qwiic 직접 전원제어, TCA4307 제거, NMEA 절연5V/OR 반영. GNSS AXC 유지. 배선 전 검토용.')
  previews=[['통합 PL','B18:I25'],['통합 PL',f'B{end-2}:I{end}']]
 else:
  row('부품 목록',26,C='SN74AXC1T45DCKR',D=3,E='U12 / U13 / U14',F='기존 회로 유지',G='UART TX/RX/PPS 고정방향. TXS0102 교체는 검토 보류.')
  row('부품 목록',44,C='보호18650 / TP4054 / Qi / 배터리 측정',G='TP4054와 팩은 경기정형. D8/D10 공통 시스템 전원; D13 NMEA 절연5V 합류.')
  row('부품 목록',46,C='TMR 6-2411WI / D13 쇼트키',E='실장',F='C10 CAD 반영',G='절연5V→USB/Qi와 OR→본체. 입력 D5 강하 포함9V 동작 미보장; 실물 전력/EMC 검증 전.')
  row('부품 목록',47,G='D8로 USB 역류 차단. D9 Qi/D13 NMEA와 VEXT_CHG 합류. 데이터19/20 유지.')
  put('부품 목록','C50','NMEA 보호 → U20 절연5V → D13 OR → VEXT_CHG → D10/SYS_RAW → TPS63070. 배터리 없이 본체 구동 경로 구현.')
  put('부품 목록','C51','D8 USB / D9 Qi / D13 NMEA 각 쇼트키 입력. 높은 전압 소스가 공급; 고정 우선순위·전류 균등분담 없음.')
  row('부품 목록',65,B='Qwiic 전원',C='TPS22919DCKR',D=1,E='U18 / J13',F='C10 회로 반영',G='GPIO45 직접 ON; R58 10k boot LOW. TCA4307 삭제. SDA9/SCL40 직접, 풀업도 전원 차단.')
  put('부품 목록','C91','상단 GNSS 칩 안테나·SE868SY-D·TPS7A2018·AXC1T45×3(UART/PPS)·J14/R81')
  put('부품 목록','C95','100×62mm 임시 외곽 / 4층 / 178개 풋프린트 / 트랙·비아·구리 채움0. 최신 사용자 기능 구역 스케치 반영.')
  put('부품 목록','C97','칩 안테나 품번·정합/keepout, 부저 EP13, LED품번, 외부 액티브 바이어스, NMEA 최소전압/피크전류/EMC, 기구/RF/헤딩 및 복구 펌웨어 검증.')
  row('ESP32 GPIO',50,E='QWIIC_PWR_EN',F='출력',G='Qwiic 전원 직접 제어',H='RAK23→U18 ON. R58 10k pulldown; boot LOW, 이후 HIGH=ON.')
  row('ESP32 GPIO',18,H='Qwiic 직접 연결. UI pull-up은 QWIIC_3V3. BNO 전용 버스와 분리.')
  row('ESP32 GPIO',45,H='QWIIC_3V3 풀업. JTAG MTDO 해제; 복구 때 내부 풀업 금지.')
  row('RAK3112 패드',31,D='QWIIC_PWR_EN',E='GPIO45 boot LOW; 직접 센서 전원제어')
  for rr in [27,28]:row('TCA9535 핀맵',rr,D='NC',E='미사용',F='예비 포트',G='전원 제어는 GPIO45; TCA4307 제거')
  for s in w:
   for rrr in s:
    for cc in rrr:
     if isinstance(cc.value,str) and ('QWIIC_SDA' in cc.value or 'QWIIC_SCL' in cc.value):put(s.title,cc.coordinate,replace(cc.value))
  previews=[['ESP32 GPIO','B48:H51'],['부품 목록','B44:G47'],['TCA9535 핀맵','B26:G28']]
 spec={'name':name,'edits':[[sh,c,v] for (sh,c),v in ed.items()],'row_sources':rs,'tableends':tables,'clearLinks':[],'hyperlinks':links,'heights':heights,'previews':previews};jsave(O/f'edits-{i}.json',spec)
print('C10',len(components),'refs,',len(rows),'groups; data/workbook plans saved')
