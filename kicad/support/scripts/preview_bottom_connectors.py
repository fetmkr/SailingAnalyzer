"""Dimensioned placement illustration from the installed C4 placement report."""
from pathlib import Path
import json,html,sys
K=Path(__file__).resolve().parents[2];O=K/'support/reports'/('j1-service-pads' if '--j1-service-pads' in sys.argv else ('qwiic' if '--qwiic' in sys.argv else 'bottom-connectors'));D=K/'support/docs/diagrams'
d=json.loads((O/'placement.json').read_text());p={q['ref']:q for q in d['placements']}
parts=['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="810" viewBox="0 0 1200 810"><rect width="1200" height="810" fill="white"/><defs><pattern id="hatch" width="9" height="9" patternUnits="userSpaceOnUse"><path d="M-2,2 L2,-2 M0,9 L9,0 M7,11 L11,7" stroke="#D3C9DE" stroke-width="1" fill="none"/></pattern></defs>']
def text(x,y,t,size=20,anchor='start',color='#243B4B',bold=False):parts.append(f'<text x="{x}" y="{y}" font-family="Apple SD Gothic Neo,Arial,sans-serif" font-size="{size}" text-anchor="{anchor}" fill="{color}" font-weight="{600 if bold else 400}">{html.escape(t)}</text>')
def line(x,y,X,Y,c='#708795',w=1.5):parts.append(f'<line x1="{x}" y1="{y}" x2="{X}" y2="{Y}" stroke="{c}" stroke-width="{w}"/>')
def rect(x,y,w,h,fill,stroke='#82959E',sw=1,rx=0):parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
def xy(x,y):return 100+x*10,150+y*10
def boxmm(q,fill,stroke='#82959E',sw=1):x,y=xy(q[0],q[1]);rect(x,y,(q[2]-q[0])*10,(q[3]-q[1])*10,fill,stroke,sw)
text(60,46,'경기정 단말기 PCB 배치 초안',30,bold=True)
text(60,78,'100 × 50 mm  /  4층  /  앞면 73개 · 뒷면 119개  /  배선 없음',20)
line(100,125,1100,125);line(100,116,100,136);line(1100,116,1100,136);text(600,118,'100 mm',18,'middle')
line(65,150,65,650);line(56,150,74,150);line(56,650,74,650);text(49,408,'50',18,'middle');text(49,432,'mm',15,'middle')
rect(100,150,1000,500,'#FAFCFA','#3E6650',2)
boxmm([40,0,60,22],'#EFF7F0','#A0C5A6');text(600,338,'IMU 뒷면 비움',16,'middle','#42724B');text(600,360,'부저 중심까지 약 28 mm',13,'middle','#42724B')
for q,label in [(d['antenna_reservations_mm'][0],'② BLE / Wi-Fi 안테나 자리'),(d['antenna_reservations_mm'][1],'① GNSS 안테나 자리')]:
    boxmm(q,'#FFF1CF','#BAA268');x,y=xy((q[0]+q[2])/2,(q[1]+q[3])/2);text(x,y+6,label,16,'middle')
boxmm([76,22,100,30],'url(#hatch)','#B5A8C4');boxmm([76,30,84,50],'url(#hatch)','#B5A8C4')
text(980,414,'절연 간격 8 mm 예약',15,'middle','#6A517D')
major={'U1','U2','U10','BZ1','U16','U17','J2','J6','J12'}
for r,v in p.items():
    if v['side']=='F' and r not in major:boxmm(v['bounds'],'#E2E7E9','#A5B1B8',.65)
for r,labels,color,sz in [('U1',['RAK3112','MCU / LoRa'],'#DCEAF6',22),('U2',['BNO086'],'#CDE5D1',16),('U10',['SE868SY-D','GNSS'],'#DCEAF6',20),('U16',['ISO1042'],'#ECE3F3',17),('U17',['CAN 전원'],'#ECE3F3',17),('J2',['USB'],'#EFEAF6',14),('J6',['Qi 5V'],'#EFEAF6',13),('J12',['디버그 화면'],'#EFEAF6',17)]:
    q=p[r]['bounds'];boxmm(q,color,'#6C8393',1.3);x,y=xy((q[0]+q[2])/2,(q[1]+q[3])/2)
    for i,t in enumerate(labels):text(x,y+(i-(len(labels)-1)/2)*25+6,t,sz,'middle',bold=(r=='U2'))
q=p['BZ1']['bounds'];x,y=xy((q[0]+q[2])/2,(q[1]+q[3])/2);rad=(q[2]-q[0])*5
parts.append(f'<circle cx="{x}" cy="{y}" r="{rad}" fill="#FFF1D9" stroke="#B79555" stroke-width="2"/>')
text(x,y-5,'PT-2040PQ',24,'middle');text(x,y+25,'부저 영역',20,'middle')
text(437,532,'TPS63070',18,'middle');text(437,556,'3.3V 전원',17,'middle')
text(985,642,'코치보트 CAN',17,'middle','#6A517D')
text(760,185,'LED × 4',16,'middle')
text(103,682,'앞면 하단 ↓ USB · Qi 입력 · 디버그 화면',17)
text(103,713,'뒷면 하단 ↓ 배터리 · SD · 버튼 · Qwiic · NMEA' if '--j1-service-pads' in sys.argv else '뒷면 하단 ↓ 배터리 · SD · 정비 · 버튼 · Qwiic · NMEA' if '--qwiic' in sys.argv else '뒷면 하단 ↓ 배터리 · SD · 정비 · 버튼 1/2 · NMEA',16)
text(650,682,('J1은 정비 패드 / 옆꽂이 8개 + SD 하향' if '--j1-service-pads' in sys.argv else '100×50mm 유지 / 옆꽂이 9개 + SD 하향' if '--qwiic' in sys.argv else '100×50mm 유지 / 옆꽂이 8개 + SD 하향'),17)
text(650,713,('Qwiic: JST SH 1mm / U.FL만 수직형' if ('--qwiic' in sys.argv or '--j1-service-pads' in sys.argv) else '예외: Grove · U.FL은 수직 삽입형'),17)
text(60,757,'③ LoRa는 왼쪽 측벽 · ④ 18650은 케이스 하단 · ⑤ Qi 코일은 PCB 아래 별도 공간',19)
text(60,787,'안테나 영역은 품번 선정 전 공간 예약. 기구 고정·배선·RF/헤딩 검증은 후속.',17,color='#60707A')
parts.append('</svg>');svg=''.join(parts)
(D/'unified-placement.svg').write_text(svg);(O/'layout-overview.svg').write_text(svg)
print('Wrote dimensioned layout overview')
