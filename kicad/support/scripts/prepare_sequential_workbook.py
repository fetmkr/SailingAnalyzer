"""Read-only source workbook analysis; artifact-tool performs the actual edits."""
from pathlib import Path
import json
from openpyxl import load_workbook
from renumber_references import ROOT,B,translate
rel='outputs/01a24af4-7313-7d73-ad4b-991217d8d4cc/경기정_부품목록_ESP32_전체핀맵.xlsx'
w=load_workbook(B/rel);edits=[]
for s in w:
 for row in s:
  for c in row:
   if isinstance(c.value,str) and c.data_type!='f' and translate(c.value)!=c.value:
    edits.append([s.title,c.coordinate,translate(c.value)])
Path('/tmp/sailing-jst-20261208/sequential-edits.json').write_text(json.dumps(edits,ensure_ascii=False,indent=2))
print('Prepared',len(edits),'reference-only cell edits')
