from pathlib import Path
import xml.etree.ElementTree as E
R=Path(__file__).resolve().parents[2];out=R/'support/preview'
def body(path):
 t=E.parse(path).getroot();t.set('x','0');t.set('y','0');t.set('width','560');t.set('height','560');s=E.tostring(t,encoding='unicode')
 for old,new in {'#C83434':'#E9BD64','#4D7FC4':'#7BBAD5','#F2EDA1':'#E5EEE7','#E8B2A7':'#E5EEE7','#D0D2CD':'#D2DFD4'}.items():s=s.replace(old,new)
 return s
s=['<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1000" viewBox="0 0 1600 1000"><rect width="1600" height="1000" fill="#101A21"/><style>text{font-family:Arial,Apple SD Gothic Neo,sans-serif;fill:#E9F1F4}.title{font-size:34px;font-weight:700}.sub{font-size:19px;fill:#A7BCC8}.label{font-size:20px;font-weight:600}.small{font-size:17px;fill:#B5CBD7}</style>']
s+=['<text x="70" y="65" class="title">커넥터 배치 · 70 × 70 mm</text><text x="70" y="99" class="sub">4층 / 앞 67개 · 뒤 107개 / 미배선 초안 · 2026-12-08</text>']
for x,side,path in [(145,'앞면','/tmp/connectors-front.svg'),(880,'뒷면 — 보드를 뒤집어 본 모습','/tmp/connectors-back.svg')]:
 s.append(f'<text x="{x}" y="153" class="label">{side}</text><g transform="translate({x},205)"><rect width="560" height="560" rx="6" fill="#18362C" stroke="#92AFA3" stroke-width="2"/>'+body(path)+'</g>')
def label(x,y,tx,ty,a,b,anchor='middle',color='#69D6BB'):
 s.append(f'<path d="M{x},{y} L{x},{ty+10} L{tx},{ty+10}" fill="none" stroke="{color}" stroke-width="2"/><circle cx="{x}" cy="{y}" r="5" fill="{color}"/><text x="{tx}" y="{ty}" text-anchor="{anchor}" class="label">{a}</text><text x="{tx}" y="{ty+29}" text-anchor="{anchor}" class="small">{b}</text>')
def f(x,y):return 145+x*8,205+y*8
def b(x,y):return 880+(70-x)*8,205+y*8
label(*f(3.5,25),137,350,'J3','버튼 1 · GH2','end')
label(*f(3.5,34),137,495,'J4','버튼 2 · GH2','end')
label(*f(60,11),620,175,'J9 · microSD','위쪽으로 카드 탈착')
label(*f(42,66.3),482,809,'J2 · GH4','포고 내부 케이블 ↓')
label(*b(3.6,24),1460,363,'J1','서비스 · GH6','start')
label(*b(38,4),1120,175,'J7 · GNSS 서비스','GH6 · 위쪽 출선')
label(*b(66.2,56.5),850,665,'J8','NMEA · GH5','end')
label(*b(7,64),1390,809,'J5 · PH2','18650 배터리 ↓')
label(*b(18,65.8),1190,851,'J6 · GH3','셀 NTC ↓')
s+=['<text x="70" y="914" class="label">배터리 PH2 유지 · 내부 하네스 GH 1.25 mm 잠금식 · SD Hirose DM3D-SF</text>','<text x="70" y="948" class="sub">좌표와 핀 순서는 커넥터 표에 기록. 외장 IP68 버튼·포고 헤드·케이스 치수는 후속 확정.</text>','<text x="70" y="977" class="small">RAK 안테나는 모듈 내 MHF4 사용. 배치도는 기구 확정 또는 제조 승인 도면이 아님.</text></svg>']
(out/'connector-placement.svg').write_text(''.join(s));print(out/'connector-placement.svg')
