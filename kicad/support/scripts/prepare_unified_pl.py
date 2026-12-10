from pathlib import Path
from collections import OrderedDict
import json,copy,xml.etree.ElementTree as E
K=Path(__file__).resolve().parents[2];O=K/'support/reports/unified-staging';D=json.loads((K/'support/reports/unified-before/pl-data.json').read_text());cs={r['ref']:r for r in D['components']};net=E.parse(O/'netlist.xml').getroot();active={c.get('ref') for c in net.findall('components/comp')}
oldrows=[r for rows in D['boards'].values() for r in rows];templates={ref:r for r in oldrows for ref in r['members']};newcs=[]
for ref,c in cs.items():
 if ref not in active:continue
 c=copy.deepcopy(c);t=templates[ref];c.update(board='main',jlc=copy.deepcopy(t.get('jlc')),variant=c['variant'].replace('공통 / GNSS 도터','공통 / GNSS').replace('기존 USB/RF 전단 / 전환 검토','내부 USB / RF 옵션'))
 if ref=='AE1':c.update(value='L1/L5 칩 안테나',mpn='',manufacturer='',footprint='',datasheet='',buy_mpn='선정 필요 · 칩 안테나',status='품번·패키지 선정 필요',buy_url='',buy_label='',package='칩 안테나 · 패키지 미정',size=[None,None,None],basis='안테나와 제조사 keepout 선정 후 확정',source='',notes='기존 TE 패치는 현 구매 목록에서 제외. AE1은 회로의 RF 포트만 유지하고 PCB에는 영역만 예약. TE/Taoglas 라이브러리 보존.',jlc=None)
 if ref=='J2':c.update(value='GH4 내부 USB 서비스',notes='1=5V,2=D-,3=D+,4=GND. 고정 극성. 포고/OCVPB21 삭제. 개발·복구 케이블용이며 USB-C 패널 또는 ESD/OVP/OCP 보호를 구현한 포트가 아님.')
 if ref=='J6':c.update(value='GH2 Qi / 솔라 입력',notes='기판 밖 Qi 수신부의 안정화5V 또는 솔라 한 소스 연결. 핀1=SOLAR_5V,2=GND; 최대5.5V. D9 역류 방지. Qi IC/코일 품번은 미선정.')
 if ref=='BT1':c.update(notes='PCB 밖 케이스 하부에 배치. J5: 셀+ / CELL_MINUS. 메인보드 중앙 BNO 바로 아래 중첩은 피해서 기구 검증. 모델·용량 미정.',variant='경기정 / 기판 밖 배터리')
 newcs.append(c)
groups=OrderedDict()
for c in newcs:
 if c['nobuy']==c['total']:key=('nonpurchase',)
 elif c['ref'] in ['D1','D2','D3','D4']:key=('led',)
 elif c['ref']=='AE1':key=('antenna',)
 elif c['buy_mpn'] not in ['미선정','해당 없음'] and not c['buy_mpn'].startswith('선정 필요'):key=('mpn',c['buy_mpn'],c['manufacturer'])
 else:key=('spec',c['value'],c['footprint'])
 groups.setdefault(key,[]).append(c)
if ('nonpurchase',) in groups:groups.move_to_end(('nonpurchase',))
rows=[]
for k,members in groups.items():
 r=copy.deepcopy(templates[members[0]['ref']]);r.update(members[0]);r['members']=[c['ref'] for c in members];r['refs']=', '.join(r['members']);r['member_groups']=[{'refs':c['ref'],'members':[c['ref']],'value':c['value'],'variant':c['variant'],'dnp':c['dnp'],'exclude':c['exclude'],'note':c['notes']} for c in members]
 for f in ['total','base','optional','nobuy']:r[f]=sum(c[f] for c in members)
 r['notes']='\n'.join(dict.fromkeys(c['notes'] for c in members));r['dnp']=all(c['dnp'] for c in members)
 if k==('nonpurchase',):r.update(value='시험패드·BOM 제외 자리',buy_mpn='구매 불필요',manufacturer='',package='PCB 자체 패드',size=[None,None,None],basis='비구매',source='',buy_url='',buy_label='',jlc=None,notes='시험패드 및 BOM 제외 자리. 구매 수량에 합산하지 않음.')
 if k==('led',):r.update(value='단색 UI LED 4자리',buy_mpn='선정 필요 · UI LED',notes='4개 독립 on/off. 색상·품번·패키지 미정.')
 if r['buy_mpn']=='미선정':r['buy_mpn']='선정 필요 · '+('18650 셀' if r['ref']=='BT1' else 'R/C' if r['ref'][0] in 'RC' else '충전 LED')
 rows.append(r)
order={'U':0,'Y':1,'BZ':2,'L':3,'Q':4,'D':5,'J':6,'AE':7,'BT':8,'R':9,'C':10,'TP':11}
import re
rows.sort(key=lambda r:(99 if r['nobuy']==r['total'] else order.get(re.match(r'[^0-9]+',r['ref'])[0],12),int(re.search(r'[0-9]+',r['ref'])[0])))
D.update(boards={'main':rows},components=newcs,unified_revision={'date':'2026-12-08','removed_refs':sorted(set(cs)-active),'antenna':'chip MPN TBD','pcb':'100x85mm temporary, 4-layer, unrouted','JLC':'existing snapshot preserved, no new query'})
(O/'pl-data.json').write_text(json.dumps(D,ensure_ascii=False,indent=2));print('PL rows',len(rows),'references',sum(r['total'] for r in rows),'purchase positions',sum(r['total']-r['nobuy'] for r in rows),'removed',D['unified_revision']['removed_refs'])
