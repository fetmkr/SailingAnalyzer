"""Main-board / daughter-board concept only; no CAD mutation."""
from pathlib import Path
from html import escape
out=Path(__file__).resolve().parents[2]/'support/preview/function-first-layout.svg'
s=['<svg xmlns="http://www.w3.org/2000/svg" width="1320" height="820" viewBox="0 0 1320 820">',
'<rect width="1320" height="820" fill="#f5f7fa"/><style>text{font-family:Arial,Apple SD Gothic Neo,sans-serif;fill:#17283a}.title{font-size:32px;font-weight:700}.head{font-size:24px;font-weight:700}.body{font-size:19px}.sub{font-size:18px;fill:#58697c}</style>',
'<text x="40" y="55" class="title">BNO086은 메인보드 중앙 · GNSS는 도터 보드</text>',
'<text x="40" y="94" class="sub">사용자 정정 반영 · 2026-12-08 · 위치 관계만 표시 / 치수·장착 방식 미정 / CAD 분리 전</text>',
'<rect x="40" y="140" width="800" height="560" rx="20" fill="white" stroke="#90a2b4" stroke-width="2"/>',
'<text x="65" y="181" class="head">메인보드</text>',
'<rect x="930" y="140" width="350" height="560" rx="20" fill="white" stroke="#90a2b4" stroke-width="2"/>',
'<text x="955" y="181" class="head">도터 보드</text>']
def box(x,y,w,h,color,title,lines):
 s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{color}" stroke="#9eb1c4" stroke-width="1.5"/>')
 s.append(f'<text x="{x+18}" y="{y+33}" class="head">{escape(title)}</text>')
 for i,line in enumerate(lines):s.append(f'<text x="{x+18}" y="{y+65+i*27}" class="body">{escape(line)}</text>')
box(80,220,220,105,'#eef2f7','버튼·LED / UI',['상시 전원 유지'])
box(580,220,220,105,'#edf0fb','RAK3112 + SD',['서로 가까이 배치'])
box(300,340,280,160,'#dff2e9','U2 · BNO086',['메인보드 중앙','크리스털·바이패스 인접','자기장·체결 응력 고려'])
box(80,550,270,108,'#fff5dc','전원·충전 / 배터리',['중앙 IMU와 이격'])
box(380,550,220,108,'#fff2e5','NMEA / CAN',['절연 구역 유지'])
box(630,550,170,108,'#faedf0','부저 / USB',['외곽 배치'])
box(955,220,300,270,'#e8f2fb','GNSS',['패치 안테나 + 접지면','U10 · SE868SY-D','1.8V LDO / 레벨 변환','RF 급전 경로 짧게','기존 UART + PPS 유지'])
box(955,530,300,128,'#eef2f7','추가 센서 자리',['I²C 확장 분기 검토','품번·전원 복구 회로 미정'])
s.append('<path d="M840 420 H930" stroke="#607b93" stroke-width="3"/><text x="885" y="400" text-anchor="middle" class="sub">보드 간</text><text x="885" y="453" text-anchor="middle" class="sub">연결</text>')
s.append('<text x="40" y="747" class="body">BNO 전용 I²C0 유지 · GNSS UART/PPS 유지 · 추가 I²C 센서는 분리·전원 복구 가능한 확장으로 검토</text>')
s.append('<text x="40" y="785" class="sub">실제 PCB는 기존 70×70mm / 4층 / 174개 위치 유지. 도터 보드 외곽·커넥터·기구 배치는 후속 설계.</text></svg>')
out.write_text(''.join(s));print(out)
