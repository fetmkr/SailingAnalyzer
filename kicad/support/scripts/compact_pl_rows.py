"""Group PL purchase/spec rows while retaining reference-level variants and counts."""
from pathlib import Path
from collections import OrderedDict,Counter
from copy import deepcopy
import json,re,shutil
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'kicad/support/reports/pl-row-cleanup-20261208';R.mkdir(exist_ok=True)
P=ROOT/'kicad/support/reports/parts-list/pl-data.json';X=ROOT/'outputs/01a24af4-7313-7d73-ad4b-991217d8d4cc/경기정_메인_GNSS_PL.xlsx'
for source,dest in [(P,R/'before-data.json'),(X,R/'before.xlsx')]:
 if not dest.exists():shutil.copy2(source,dest)
D=json.loads((R/'before-data.json').read_text());original=deepcopy(D['boards']);summary={};mapping={}
def key(r):
 if r['nobuy']==r['total']:return ('nonpurchase',)
 if r['ref'] in ['D1','D2','D3','D4']:return ('ui_led_positions',)
 if r['buy_mpn'] not in ('미선정','해당 없음'):return ('mpn',r['buy_mpn'],r['manufacturer'])
 return ('spec',r['value'],r['footprint'])
def sortkey(s):
 m=re.match(r'(\D+)(\d+)$',s);return (m[1],int(m[2])) if m else (s,0)
def refs(items):
 items=sorted(set(items),key=sortkey);runs=[];group=[]
 for s in items:
  if group and (sortkey(s)[0]!=sortkey(group[-1])[0] or sortkey(s)[1]!=sortkey(group[-1])[1]+1):runs.append(group);group=[]
  group.append(s)
 if group:runs.append(group)
 return ', '.join(g[0]+'–'+g[-1] if len(g)>2 else ', '.join(g) for g in runs)
for board,rows in original.items():
 groups=OrderedDict()
 for i,r in enumerate(rows,11):groups.setdefault(key(r),[]).append((i,r))
 if ('nonpurchase',) in groups:groups.move_to_end(('nonpurchase',))
 new=[];mapping[board]=[]
 for k,members in groups.items():
  r=deepcopy(members[0][1]);rr=[v for _,v in members];r['members']=sorted([v for x in rr for v in x['members']],key=sortkey);r['refs']=refs(r['members'])
  for f in ['total','base','optional','nobuy']:r[f]=sum(v[f] for v in rr)
  r['member_groups']=[{'refs':v['refs'],'members':v['members'],'value':v['value'],'variant':v['variant'],'dnp':v['dnp'],'exclude':v['exclude'],'note':v['notes']} for v in rr]
  variants=OrderedDict()
  for v in rr:variants.setdefault(v['variant'],[]).extend(v['members'])
  r['variant']=next(iter(variants)) if len(variants)==1 else '\n'.join(f'{name}: {refs(ids)}' for name,ids in variants.items())
  noteGroups=OrderedDict()
  for v in rr:noteGroups.setdefault(v['notes'],[]).extend(v['members'])
  r['notes']=next(iter(noteGroups)) if len(noteGroups)==1 else '\n'.join(f'{refs(ids)}: {note}' for note,ids in noteGroups.items())
  if r['base'] and r['optional']:
   baseRefs=[v for x in rr if x['base'] for v in x['members']];optRefs=[v for x in rr if x['optional'] for v in x['members']]
   r['notes']+='\n기본: '+refs(baseRefs)+' / DNP 선택: '+refs(optRefs)
  r['dnp']=all(v['dnp'] for v in rr);r['exclude']=all(v['exclude'] for v in rr)
  r['cad_mpn_display']=r['mpn']
  if k[0]=='nonpurchase':
   r.update(value='시험패드·BOM 제외 자리',mpn='',manufacturer='',footprint='',buy_mpn='구매 대상 아님',status='비구매',package='PCB 자체 패드 / 제외 자리',size=[None,None,None],fab=[],courtyard=[],basis='개별 형상은 CAD 참조',mount='',source='',buy_url='',buy_label='',availability='구매 수량 0',notes='기존 CAD의 시험패드 및 BOM 제외 자리만 모음. 실제 부품 구매 수량에 합산하지 않음. 상세 구성은 원본 참조번호별 기록 보존.',variant='회로별 비구매 자리 · 상세는 참조번호별 기록',cad_mpn_display='')
  elif k[0]=='ui_led_positions':
   r.update(value='단색 UI LED · 4자리',buy_mpn='선정 필요 · UI LED',status='색상·품번·패키지 선정 필요',notes='D1–D4는 독립 on/off LED 4자리. 아직 동일 품번/동일 색으로 확정한 것이 아니며 구매 규격 확정 후 분리 가능.',cad_mpn_display='')
  elif r['buy_mpn']=='미선정':
   if r['ref'].startswith(('R','C')):
    r['buy_mpn']='튜닝 후 결정' if r['value']=='DNP / tune' else '선정 필요 · R/C';r['status']='RF 튜닝 후 값·품번 결정' if r['value']=='DNP / tune' else '값·패키지 지정 / 구매 품번 필요'
   elif r['ref']=='BT1':r['buy_mpn']='선정 필요 · 18650 셀';r['status']='셀 모델·용량 선정 필요'
   else:r['buy_mpn']='선정 필요 · 충전 LED';r['status']='품번·패키지 선정 필요'
  elif not r['mpn']:
   r['cad_mpn_display']='값: '+r['value'];r['status']='품번 확인 · CAD 속성 보완' if r['value']=='CSD16301Q2' else r['status']
  new.append(r);mapping[board].append({'new_row':len(new)+10,'old_rows':[i for i,_ in members],'members':r['members']})
 D['boards'][board]=new
 beforeRefs=[x for r in rows for x in r['members']];afterRefs=[x for r in new for x in r['members']]
 assert Counter(beforeRefs)==Counter(afterRefs) and len(afterRefs)==len(set(afterRefs))
 for f in ['total','base','optional','nobuy']:assert sum(r[f] for r in rows)==sum(r[f] for r in new)
 summary[board]={'before_rows':len(rows),'after_rows':len(new),'references':len(afterRefs),'quantity_counts':{f:sum(r[f] for r in new) for f in ['total','base','optional','nobuy']},'not_yet_selected_rows':sum(k[0] in ['spec','ui_led_positions'] for k in groups)}
D['pl_grouping_revision']={'date':'2026-12-08','rule':'Exact purchase MPN + manufacturer; otherwise exact value + footprint. Variant/DNP retained per reference. UI LED unselected positions grouped explicitly; nonpurchase positions grouped separately.','summary':summary}
(R/'compact-data.json').write_text(json.dumps(D,ensure_ascii=False,indent=2)+'\n');(R/'mapping.json').write_text(json.dumps(mapping,ensure_ascii=False,indent=2)+'\n');(R/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n');print(json.dumps(summary,ensure_ascii=False,indent=2))
