"""Synchronize C8 pad-only J12 metadata without regenerating electrical design."""
from pathlib import Path
import json, csv, hashlib, re, shutil
from lxml import etree as E

ROOT=Path(__file__).resolve().parents[3]; K=ROOT/'kicad'; O=K/'support/reports/j12-test-pads'
note='**2026-12-09 C8 · J12 표면 테스트 패드:** 사용자 “그냥 패드로 뽑자”에 따라 J12를 **2×4 표면 패드8개, 피치2.54mm, 패드1.5mm**로 변경했다. 구멍·페이스트·커넥터·상대 하우징·STEP 없이 앞(34.5,46)mm에 둔다. 기존8개 연결과 R73–R76 기본 미실장 선택은 유지한다. J12는 BOM/CPL 제외이며 구매 수량0이다. OLED는 J13 Qwiic을 사용한다. 100×50mm·4층·192개 풋프린트·무배선, 다른191개 부품은 그대로다. 아래 C7 GH8 표기는 이전 이력이다.'
for rel in ['AGENTS.md','specs/README.md','kicad/AGENTS.md','kicad/README.md','kicad/support/docs/module-pinmap.md','kicad/support/docs/expansion-selection.md','kicad/support/docs/unified-board.md','kicad/support/docs/library-standards.md']:
    p=ROOT/rel; t=p.read_text(); assert 'C8 · J12 표면 테스트 패드' not in t
    first,rest=t.split('\n',1); p.write_text(first+'\n\n'+note+'\n\n'+rest.lstrip('\n'))

p=K/'support/docs/connectors.md'; t=p.read_text().replace('· C7 ·','· C8 ·',1).replace('옆꽂이8개와SD','옆꽂이7개와SD',1)
t=t.replace('| J12 | 이잉크 드라이버 | SM08B-GHS-TB(LF)(SN) | GHR-08V-S | 앞 (34.5, 46) | 하단 ↓ |','| J12 | 테스트 패드8개 | PCB 동박 / 2×4 / 피치2.54mm | 없음 | 앞 (34.5, 46) | 표면 프로브·납땜 접근 |')
t=t.replace('8=DISP_BUSY | 선택 | main |','8=DISP_BUSY | 구매·실장 제외 | main |',1)
t=t.replace('현재 실제 소켓은10개다.','C6 당시 실제 소켓은10개였다. C8 현재는 J12까지 패드로 변경해9개다.')
t=t.replace('- J12의 화면/CAN 선택 GPIO·0Ω 구성은','- J12는 구멍 없는 표면 패드다. [패드 치수·핀표](j12-test-pads.md). 기존 화면/CAN 선택 GPIO·0Ω 구성은')
p.write_text(t)
p=K/'support/docs/module-pinmap.md'; t=p.read_text();t=re.sub(r'^\| 화면 확장 \| JST GH8 .*?\|$', '| 테스트 확장 | PCB 표면 패드2×4 / 2.54mm | 구매0 | J12 | 기존8개 연결 보존; R73–R76 기본 미실장 |',t,flags=re.M);p.write_text(t)
p=K/'support/scripts/export_module_pinmap.py'; t=p.read_text().replace("('화면 확장','JST GH8 SM08B-GHS-TB','1','J12','3.3V 이잉크 드라이버8핀; 패널 미정')","('테스트 확장','PCB 표면 패드2×4 / 2.54mm','0','J12','구매 없음; 기존8개 연결 보존; R73–R76 기본 미실장')");p.write_text(t)

detail='''# J12 표면 테스트 패드 · C8 · 2026-12-09

사용자 “그냥 패드로 뽑자”를 반영한 구멍 없는 표면 납땜/프로브 접점이다. 헤더나 소켓을 실장하지 않는다. 개발 중 임시 전선 납땜 또는 프로브 접촉용이며 새 커넥터 규격을 뜻하지 않는다.

- 앞면 중심(34.5,46)mm, 2×4, 행·열 피치2.54mm, 각 패드1.5×1.5mm. 1번 사각, 나머지 원형. 위쪽 홀수/아래쪽 짝수이며 왼쪽부터1/2,3/4,5/6,7/8이다.
- 패드층 F.Cu/F.Mask만 사용한다. 드릴·F.Paste·3D 모델·구매 품번·상대 하우징 없음. BOM/CPL 제외. 실물 접근과 납땜 전선의 고정은 후속 기구 검토다.
- 예약 영역9.6×4.6mm와 신호 실크를 적용했다. 이는 제조사 랜드가 아니라 프로젝트의 테스트 접점 설계값이다. 기존 GH8 라이브러리는 보존한다.

| 번호 | 실크 | 기존 net / 연결 |
|---|---|---|
| 1 | 3V3 | DISP_3V3 / R76을 거친3.3V |
| 2 | GND | 시스템GND |
| 3 | IO41 | DISP_SCK / GPIO41 → R75=33Ω |
| 4 | IO38 | DISP_MOSI / GPIO38 → R73=0Ω |
| 5 | IO42 | DISP_CS / GPIO42 → R74=0Ω |
| 6 | P12 | DISP_DC / TCA9535 P12 |
| 7 | P13 | DISP_RST_N / TCA9535 P13 |
| 8 | P14 | DISP_BUSY / TCA9535 P14 |

R73/R74/R75/R76은 기본 미실장이다. 해당 GPIO·3.3V를 사용하려면 선택저항을 실장해야 한다. R71/R72(CAN)와 R73/R74(테스트 확장)는 동시에 연결하지 않는다. P12–P14는 I/O 확장기 포트이며 ESP32 직접 GPIO나 고속 SPI 핀이 아니다. 기존 DISP_* net 이름은 전기 연결 추적을 위해 유지했다. 펌웨어 설정은 시험 대상에 맞춰 후속으로 정한다.

J13 Qwiic 디버그 OLED와 BNO 전용 I²C는 그대로다. 4층·100×50mm 외곽, 다른191개 풋프린트와 모든 기존 연결을 보존했다. 트랙·비아·구리 채움0. 검증 결과는 [C8 보고서](../reports/j12-test-pads/verification.json)를 따른다. 기존 PAM EP13 ERC와 내부랜드 DRC24건 및 미연결448개는 이 변경으로 해결된 것이 아니다.
'''
(K/'support/docs/j12-test-pads.md').write_text(detail)

for filename in ['module-connections.mmd','minimal-connections.mmd']:
 p=K/'support/docs/diagrams'/filename;t=p.read_text().replace('J12 이잉크 드라이버 · GH8<br/>3.3V/GND + SCK/MOSI/CS/DC/RST/BUSY<br/>SPI 화면과 CAN 동시 연결 금지','J12 표면 테스트 패드8개 · 2×4 / 2.54mm<br/>3V3/GND/IO41/IO38/IO42/P12/P13/P14<br/>구멍·커넥터 없음 · R73–R76 기본 미실장');p.write_text(t)
p=K/'support/docs/diagrams/unified-placement.svg';svg=E.fromstring(p.read_bytes()); ns={'s':'http://www.w3.org/2000/svg'}
label=next(n for n in svg.findall('s:text',ns) if n.text=='이잉크 8핀'); idx=list(svg).index(label); box=svg[idx-1];assert E.QName(box).localname=='rect'
for key,val in dict(x='397',y='587',width='96',height='46',fill='#F1F6F3').items():box.set(key,val)
label.text='J12 패드';label.set('y','580');label.set('font-size','14')
for i in range(8):
 x=445+(-3.81+(i//2)*2.54)*10;y=610+(-1.27 if i%2==0 else 1.27)*10
 if i==0:E.SubElement(svg,'{'+ns['s']+'}rect',x=str(x-7.5),y=str(y-7.5),width='15',height='15',fill='#CBA64F')
 else:E.SubElement(svg,'{'+ns['s']+'}circle',cx=str(x),cy=str(y),r='7.5',fill='#CBA64F')
for n in svg.findall('s:text',ns):
 if n.text=='앞면 하단 ↓ USB · Qi 입력 · 디버그 화면':n.text='앞면 하단 ↓ USB · Qi 입력 / J12 표면 패드'
 if n.text=='J1은 정비 패드 / 옆꽂이 8개 + SD 하향':n.text='J1·J12 패드 / 옆꽂이 7개 + SD 하향'
 if n.text=='Qwiic: JST SH 1mm / U.FL만 수직형':n.text='Qwiic → OLED / U.FL만 수직형'
p.write_bytes(E.tostring(svg,encoding='utf-8'))

def load(rel):return json.loads((K/rel).read_text())
def save(rel,d):(K/rel).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
d=load('support/reports/module-pinmap.json');d['date']='2026-12-09'
for row in d['module_rows']:
 if row[3]=='J12':row[:]=['테스트 확장','PCB 표면 패드2×4 / 2.54mm','0','J12','구매 없음; 기존8개 연결 보존; R73–R76 기본 미실장']
d['netlist_sha256']=hashlib.sha256((K/'support/reports/main-netlist.xml').read_bytes()).hexdigest();d['doc_sha256']=hashlib.sha256((K/'support/docs/module-pinmap.md').read_bytes()).hexdigest();save('support/reports/module-pinmap.json',d)
d=load('support/reports/connector-pinmap.json');d['date']='2026-12-09'
for row in d['summary_rows']:
 if row[0]=='J12':row[1:6]=['테스트 패드8개','PCB 동박 / 2×4 / 피치2.54mm','없음','앞 (34.5, 46)','표면 프로브·납땜 접근'];row[7]='구매·실장 제외'
save('support/reports/connector-pinmap.json',d)
with (K/'support/reports/connector-pinmap.csv').open('w',newline='',encoding='utf-8-sig') as f:
 w=csv.writer(f);w.writerow(['참조','용도','PCB 부품','상대 부품','면·좌표 mm','위치','핀 순서','실장 계획','보드']);w.writerows(d['summary_rows'])
d=load('support/reports/parts-list/pl-data.json')
for r in d['boards']['main']+d['components']:
 if r.get('ref')!='J12':continue
 updates=dict(value='TEST_PADS_8',mpn='',manufacturer='',footprint='TestPads_2x04_P2.54mm_D1.5mm',datasheet='',exclude=True,note='PCB 표면 테스트 패드8개; 구멍·부품 없음',fab=[9.12,4.04],courtyard=[9.6,4.6],fp_description='Eight exposed surface test pads; no drill, paste or fitted part',base=0,optional=0,nobuy=1,variant='PCB 패드 / 부품 실장 없음',buy_mpn='',status='구매 없음',buy_url='',buy_label='구매 없음',availability='해당 없음 — PCB 동박',package='2×4 표면 패드 / 피치2.54mm',size=[9.12,4.04,0],basis='동박 영역; 패드1.5mm / 예약9.6×4.6mm',source='kicad/support/docs/j12-test-pads.md',notes='R73–R76 기본 미실장 유지. CAN/확장 선택 조건은 기존과 동일.',mount='PCB copper only',cad_mpn_display='해당 없음')
 r.update({k:v for k,v in updates.items() if k in r or k in ['exclude','note']});r.pop('jlc',None)
 if 'member_groups' in r:r['member_groups']=[dict(refs='J12',members=['J12'],value='TEST_PADS_8',variant='PCB 패드 / 부품 실장 없음',dnp=False,exclude=True,note=updates['notes'])]
d['test_pad_revision']={'date':'2026-12-09','revision':'C8','J12':'8 copper pads; no purchased part; old JLC connector snapshot is historical'};save('support/reports/parts-list/pl-data.json',d)

d=load('support/docs/diagrams/module-diagram.json');d['date']='2026-12-09';d['pcb']=d['pcb'].replace('C7','C8');d['current']['connector_direction']='Seven side-entry J2/J3/J4/J5/J6/J8/J13 + microSD J9 face bottom (+Y); J14 vertical; J1 and J12 are surface pads.'
d['current']['eink']='Deferred. J12 now eight surface test pads; existing signals and DNP selection links retained.'
d['current']['J12']='F(34.5,46)mm, 2x4 pitch2.54mm, 1.5mm surface pads; no holes, paste or fitted connector; BOM/CPL excluded.'
d['current']['debug_OLED']='SparkFun LCD-23453, 1.3in 128x64, directly via J13 Qwiic, SDA9/SCL40; BNO17/18 separate.'
d['figjam_status']='C8 detailed status and minimal UI text updated and visually verified; layout image replacement pending'
d['figjam_issue']='Existing placement image needs C8 replacement; earlier C5/C6/C7 access errors are historical.'
d['verification'].append('2026-12-09 C8: edited and visually verified existing detailed status3-325 and minimal UI8-185; no new diagram section created.')
d['source_sha256']={f:hashlib.sha256((K/'support/docs/diagrams'/f).read_bytes()).hexdigest() for f in d['source_files']};save('support/docs/diagrams/module-diagram.json',d)

# Prepare narrowly scoped workbook edits for Artifact authoring.
OUT=ROOT/'outputs/01a24af4-7313-7d73-ad4b-991217d8d4cc'
names=['경기정_통합보드_PL.xlsx','경기정_부품목록_ESP32_전체핀맵.xlsx']
for name in names:shutil.copy2(O/'before/outputs/01a24af4-7313-7d73-ad4b-991217d8d4cc'/name,O/'before'/name)
edits0=[]
def cells(sh,row,data,target):
 for col,value in data.items():target.append([sh,f'{col}{row}',value])
cells('통합 PL',47,{'B':'표면 테스트 패드8개\nJ12','C':'구매 부품 없음\nPCB 동박','D':'2×4 / 피치2.54mm\n패드1.5mm / 구멍 없음\n예약9.6 × 4.6mm','E':0,'F':'PCB 패드 / 부품 실장 없음','G':'구매 없음','H':'해당 없음','I':'커넥터·상대 하우징 없음\n구멍·페이스트 없음\nR73–R76 기본 미실장 유지'},edits0)
cells('외장과 하네스',13,{'C':'테스트 패드 접속','D':'상대 하우징 없음','E':0,'F':'표면 패드 / 피치2.54mm','G':'개발 시 프로브 또는 임시 전선 납땜. 기존 CAN/확장 선택 유지.','H':'구매 없음','I':'PCB 패드','J':'구매 없음'},edits0)
edits1=[]
cells('부품 목록',64,{'B':'테스트 확장','C':'PCB 표면 패드2×4 / 2.54mm','D':0,'F':'패드 구현','G':'구매 없음. 기존8개 연결 유지; R73–R76 기본 미실장'},edits1)
cells('커넥터',77,{'C':'테스트 패드8개','D':'PCB 동박 / 피치2.54mm','E':'없음','G':'표면 프로브·납땜','I':'구멍·커넥터 없음. 기존8개 연결/선택저항 유지; OLED는 J13'},edits1)
edits1.append(['커넥터','B6','100×50mm / 4층 / 옆꽂이7개+SD 하단 / U.FL 수직 / J1·J12 표면 패드'])
for i,e,pre,links,heights in [(0,edits0,[['통합 PL','B45:I49'],['외장과 하네스','B12:J15']],[['통합 PL',c] for c in ['D47','G47','H47']]+[['외장과 하네스',c] for c in ['H13','I13']],[['통합 PL','B47:I47',72],['외장과 하네스','B13:J13',62]]),(1,edits1,[['부품 목록','B63:H67'],['커넥터','B76:I78']],[],[['부품 목록','B64:H64',54],['커넥터','B77:I77',70]])]:
 (O/f'edits-{i}.json').write_text(json.dumps(dict(edits=e,previews=pre,clearLinks=links,links=[],heights=heights,tableExtensions=[]),ensure_ascii=False,indent=2)+'\n')
src=K/'support/reports/debug-oled/update-workbooks.mjs'; t=src.read_text().replace('support/reports/debug-oled','support/reports/j12-test-pads').replace("['외장과 하네스','B8:J18']:['부품 목록','B60:H67']","['통합 PL','B45:I49']:['커넥터','B76:I78']")
(O/'update-workbooks.mjs').write_text(t)
print('C8 docs, data, local diagrams and workbook edit plans synchronized.')
