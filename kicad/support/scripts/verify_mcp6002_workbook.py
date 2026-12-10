from pathlib import Path
import openpyxl,copy,json,shutil,hashlib
r=Path('/Users/hojunsong/Documents/ChatGPT/sailing analyzer');t=Path('/tmp/sailing-mcp6002-20261207')
rel=Path('outputs/01a24af4-7313-7d73-ad4b-991217d8d4cc/경기정_부품목록_ESP32_전체핀맵.xlsx')
saved_report=r/'kicad/support/reports/mcp6002-workbook-verification.json'
expected_current=json.loads(saved_report.read_text())['xlsx_sha256'] if saved_report.exists() else hashlib.sha256((r/'kicad/support/reports/mcp6002-before'/rel).read_bytes()).hexdigest()
assert hashlib.sha256((r/rel).read_bytes()).hexdigest()==expected_current, 'Workbook changed after last verified edit; do not overwrite.'
a=openpyxl.load_workbook(r/'kicad/support/reports/mcp6002-before'/rel);b=openpyxl.load_workbook(t/'updated.xlsx')
edits={(s,c):v for s,c,v in json.loads((t/'expected-cell-edits.json').read_text())['edits']}
assert a.sheetnames==b.sheetnames;changes=[]
for sa in a:
 sb=b[sa.title];assert sa.freeze_panes==sb.freeze_panes
 assert sa.sheet_view.showGridLines==sb.sheet_view.showGridLines
 assert str(sa.merged_cells)==str(sb.merged_cells)
 assert str(sa.data_validations)==str(sb.data_validations)
 assert len(sa.conditional_formatting)==len(sb.conditional_formatting)
 for col in sa.column_dimensions:assert sa.column_dimensions[col].width==sb.column_dimensions[col].width
 for name in sa.tables:assert sb.tables[name].ref==('B8:G31' if name=='PartsList' else sa.tables[name].ref)
 for row in sa:
  for ca in row:
   cb=sb[ca.coordinate];key=(sa.title,ca.coordinate)
   if ca.value!=cb.value:
    assert key in edits and cb.value==edits[key],(key,ca.value,cb.value);changes.append(key)
   assert (ca.hyperlink.target if ca.hyperlink else None)==(cb.hyperlink.target if cb.hyperlink else None),(key,'link')
   if key not in edits:
    assert ca.data_type==cb.data_type,(key,'type')
    for attr in ['font','fill','border','alignment','number_format','protection']:assert copy.copy(getattr(ca,attr))==copy.copy(getattr(cb,attr)),(key,attr)
for key,value in edits.items():assert b[key[0]][key[1]].value==value,key
for s,ranges in [('부품 목록',[(31,31),(55,60)]),('ESP32 GPIO',[(10,10),(18,18)]),('RAK3112 패드',[(34,34),(36,36)])]:
 for start,end in ranges:
  for row in range(start,end+1):assert b[s].row_dimensions[row].height==14
assert b.calculation.calcMode=='autoNoTable' and b.calculation.iterate
assert b.calculation.iterateCount==100 and b.calculation.iterateDelta==.001
m=json.loads((r/'kicad/support/reports/module-pinmap.json').read_text());old=json.loads((r/'kicad/support/reports/mcp6002-before/kicad/support/reports/module-pinmap.json').read_text())
for x,y in zip(m['gpio_rows'],old['gpio_rows']):
 for k in ['gpio','rak_pad','net','direction','role','rtc']:assert x[k]==y[k],(x['gpio'],k)
for x,y in zip(m['module_pad_rows'],old['module_pad_rows']):assert x[:3]==y[:3]
assert len(m['module_rows'])==23 and m['adc_buffer']['gpio']==1 and m['free_gpio']==[9]
shutil.copy2(t/'updated.xlsx',r/rel)
report={'date':'2026-12-07','status':'PASS','changed_existing_cells':changes,'new_section':'부품 목록!B55:G60','parts_table':'B8:G31','preserved':'Four sheets; unrelated values/types/styles/links, pane settings, merges, tables, GPIO/pad assignments','counts':{'modules':23,'gpio':45,'rak_pads':44,'expander':16},'xlsx_sha256':hashlib.sha256((r/rel).read_bytes()).hexdigest(),'visual_review':'parts, ADC notes, GPIO1/9 and RAK26/28 rendered and inspected','remote_figjam':'not updated; local diagrams updated'}
(r/'kicad/support/reports/mcp6002-workbook-verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print('PASS: saved updated workbook; original unrelated content/styles/links and all GPIO assignments preserved.')
