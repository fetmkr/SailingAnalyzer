#!/usr/bin/env python3
"""Retrieve RX18's current RAM log. Read-only on firmware, no flash or RF trigger."""
import argparse
import csv
import io
from datetime import datetime
from pathlib import Path
import time

def request(s, cmd, prefix, wait=12):
    s.write((cmd+'\n').encode('ascii'))
    rows=[]
    deadline=time.monotonic()+wait
    while time.monotonic()<deadline:
        b=s.readline()
        if not b:
            continue
        row=b.decode('ascii').strip()
        if row.startswith(('ERROR','FAULT','PA17')):
            raise RuntimeError(row)
        rows.append(row)
        if row.startswith(prefix):
            return rows
    raise RuntimeError(f'{cmd} 응답을 확인하지 못했어. 포트와 18번 펌웨어를 확인해.')

def fields(line):
    return dict(x.split('=',1) for x in line.split() if '=' in x)

def collect(s, folder):
    s.reset_input_buffer()
    status=request(s,'status','RX18 ',2)[-1]
    print(status)
    if not status.startswith(('RX18 DONE ','RX18 STOPPED ')):
        raise RuntimeError('측정 완료 후 다시 읽어. 현재 측정과 저장된 기록은 그대로 유지돼.')
    results=request(s,'results','END ')
    if not results[-1].startswith(('END DONE ', 'END STOPPED ')):
        raise RuntimeError('측정 완료를 확인하지 못했어.')
    events=request(s,'events','END events',30)[:-1]
    hist=request(s,'hist','END hist',30)[:-1]
    last=fields(results[-1])
    count=int(last['events'])
    dropped=int(last['overwritten'])
    if not events or not hist or len(events)-1!=count-dropped:
        raise RuntimeError('기록이 덜 도착했어. 같은 측정에서 다시 읽어.')
    if not events[0].startswith('event,') or not hist[0].startswith('step,'):
        raise RuntimeError('잘못된 CSV 헤더')
    if [int(x.split(',')[0]) for x in events[1:]]!=list(range(dropped+1,count+1)):
        raise RuntimeError('이벤트 번호 불연속')
    summaries={}
    for line in results:
        print(line)
        row=fields(line)
        if 'step' in row:
            summaries.setdefault(row['step'],{}).update(row)
    totals={k:0 for k in summaries}
    for row in csv.DictReader(io.StringIO('\n'.join(hist))):
        totals[row['step']]+=int(row['instant'])
    if not summaries or any(totals[k]!=int(v['n']) for k,v in summaries.items()):
        raise RuntimeError('RSSI 표본 수 불일치')
    out=folder / ('RX18-'+fields(status)['id']+'-'+datetime.now().strftime('%Y%m%d-%H%M%S-%f'))
    out.mkdir(parents=True,exist_ok=False)
    for name,rows in [('events.csv',events),('hist.csv',hist),('report.txt',[status]+results)]:
        (out/name).write_text('\n'.join(rows)+'\n',encoding='utf-8')
    with (out/'summary.csv').open('w',newline='',encoding='utf-8-sig') as f:
        writer=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in summaries.values() for k in r)))
        writer.writeheader()
        writer.writerows(summaries.values())
    print(out)
    return out

if __name__=='__main__':
    import serial
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('port',help='18번 코치보트 USB 포트')
    parser.add_argument('--out',type=Path,default=Path.cwd())
    args=parser.parse_args()
    try:
        with serial.Serial(args.port,115200,timeout=.4,write_timeout=1,exclusive=True) as port:
            collect(port,args.out)
    except (OSError,RuntimeError,ValueError,KeyError) as e:
        raise SystemExit(str(e))
