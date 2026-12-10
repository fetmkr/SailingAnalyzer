"""Read-only check of reference-only workbook edits and retained formatting."""
from pathlib import Path
import copy,json
from openpyxl import load_workbook
from renumber_references import ROOT,B,translate
rel='outputs/01a24af4-7313-7d73-ad4b-991217d8d4cc/경기정_부품목록_ESP32_전체핀맵.xlsx'
old=load_workbook(B/rel);new=load_workbook(ROOT/rel);checks=[]
def ck(ok,msg):
 checks.append({'check':msg,'pass':bool(ok)})
 if not ok:print('FAIL',msg)
ck(old.sheetnames==new.sheetnames,'Same five worksheets in original order')
for s in old:
 n=new[s.title]
 for row in s:
  for c in row:
   a=n[c.coordinate];v=translate(c.value) if isinstance(c.value,str) and c.data_type!='f' else c.value
   ck(a.value==v,s.title+'!'+c.coordinate+' value / reference')
   ck(all(copy.copy(getattr(c,k))==copy.copy(getattr(a,k)) for k in ['font','fill','border','alignment','number_format']),s.title+'!'+c.coordinate+' format')
   if c.hyperlink:ck(a.hyperlink and c.hyperlink.target==a.hyperlink.target,s.title+'!'+c.coordinate+' source hyperlink')
 ck(str(s.merged_cells)==str(n.merged_cells),s.title+' merges')
 ck(s.freeze_panes==n.freeze_panes,s.title+' freeze panes')
 ck([(t.ref,t.displayName) for t in s.tables.values()]==[(t.ref,t.displayName) for t in n.tables.values()],s.title+' tables')
 for key,v in s.row_dimensions.items():ck(v.height==n.row_dimensions[key].height,s.title+' row '+str(key))
 for key,v in s.column_dimensions.items():ck(v.width==n.column_dimensions[key].width,s.title+' column '+str(key))
ck(not any(c.data_type=='e' for s in new for row in s for c in row),'No Excel error values')
d=json.loads((ROOT/'kicad/support/reports/connector-pinmap.json').read_text());s=new['커넥터']
ck([[s.cell(i+9,j+2).value for j in range(8)] for i in range(9)]==d['summary_rows'],'9 connector rows equal current CAD manifest')
ck([[str(s.cell(i+24,j+2).value) for j in range(3)] for i in range(41)]==[r[:3] for r in d['pin_rows']],'41 connector pins equal current netlist')
result={'status':'PASS' if all(x['pass'] for x in checks) else 'FAIL','passed':sum(x['pass'] for x in checks),'total':len(checks),'checks':checks}
(ROOT/'kicad/support/reports/reference-workbook-verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(result['status'],result['passed'],'/',result['total'])
if result['status']=='FAIL':raise SystemExit(1)
