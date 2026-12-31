"""Two-port ATT19 / ATT20 recorder. One explicitly armed, finite stage per process."""
import csv,datetime,hashlib,json,os,secrets,selectors,statistics,sys,time
from pathlib import Path
import serial
from serial.tools.list_ports import comports
from contextlib import ExitStack

ROOT=Path(__file__).resolve().parent
now=time.monotonic
def stamp():return datetime.datetime.now().astimezone().isoformat(timespec='milliseconds')
def port(id):
    found=[p.device for p in comports() if (p.vid,p.pid)==(0x303a,0x1001) and (p.serial_number or '').replace(':','').lower()=='d0cf1329'+id]
    if len(found)!=1:raise RuntimeError(('port',id,found))
    return found[0]
def require(ok,msg):
    if not ok:raise RuntimeError(msg)
def parse(s):return dict(i.split('=',1) for i in s.split()[1:] if '=' in i)
def summary(path):
    info=json.loads((path/'metadata.json').read_text())
    rows=[json.loads(x) for x in (path/'serial.jsonl').read_text().splitlines()]
    run=str(info['run'])
    samples=[];evs=[];slots={};logs=[];other=[];states=[]
    for t,ts,board,line in rows:
        tag=line.split()[0];v=parse(line)
        if tag in ('TX19','RX20','TX','SKIP'):states.append((t,board,v))
        if tag=='fire':slots[int(line.split()[-1])]={'seq':int(line.split()[-1]),'scheduled':ts,'start':t}
        if v.get('run')!=run:continue
        if tag=='I':
            raw=bytes.fromhex(v['raw']);require(len(raw)==int(v['n']),'bad noise log')
            samples.append((t,raw))
        elif tag in ('TX','SKIP'):
            slot=slots[int(v['seq'])]
            slot.update(tx=tag,tx_ms=round(1000*(t-slot['start']),1),lbt_peak_dbm=-int(v['peak2'])/2)
            for k in ('irq','dur','idle_mv','tx_mv','max_mv','sample_us','err','adv','conn','sub','live','drops','ble_dbm','pwr_ok'):slot[k]=v.get(k)
        elif tag=='RX':
            slot=slots.get(int(v['seq']))
            if slot is None or slot.get('rx'):other.append(line);continue
            slot.update(rx=1,rx_ms=round((t-slot['start'])*1000,1),pkt_dbm=-int(v['pkt2'])/2,
                        sig_dbm=-int(v['sig2'])/2,snr_db=int(v['snr4'])/4,rx_clk=v['ms'])
        elif tag in ('PRE','CRC','HDR','TIMEOUT','DUP','OTHER','IRQ'):evs.append((t,tag))
        elif tag=='RX20':logs.append(v)
    ticks=[v['start'] for v in slots.values()]
    from bisect import bisect_right
    for t,kind in evs:
        k=bisect_right(ticks,t)
        if k and t-ticks[k-1]<.35:slots[k][kind]=slots[k].get(kind,0)+1
    complete=bool(logs and ' LISTEN ' in next((r[3] for r in rows[::-1] if r[2]=='R' and r[3].startswith('RX20 ')),'')
        and int(logs[-1]['tx'])==sum(s.get('tx')=='TX' for s in slots.values()) and
        len(slots)==info['count'] and all(s.get('tx') for s in slots.values())
        and int(logs[-1]['rx'])==sum(1 for s in slots.values() if s.get('rx'))
        and logs[-1]['usb_drop']=='0' and not any(x[3].startswith(('REJECT','FAULT')) for x in rows))
    tx=[];rx=[];quiet=[];pre=[];post=[]
    for s in slots.values():
        if s.get('tx')=='TX':
            tx.append(s)
            if s.get('rx'):rx.append(s)
        s['verdict']=('unconfirmed' if not s.get('tx') else 'busy' if s.get('tx')=='SKIP' else
            'received' if s.get('rx') else 'unverified' if not complete else 'crc_near' if s.get('CRC') else 'pre_near' if s.get('PRE') else 'no_rx')
    for t,raw in samples:
        # 100 ms blocks, with a wide guard on both sides of every host request.
        if ticks and t<ticks[0]-.2:pre.extend(raw)
        elif ticks and t>ticks[-1]+.5:post.extend(raw)
        elif ticks and all(t<tk-.2 or t>tk+.5 for tk in ticks):quiet.extend(raw)
    def med(values):
        return round(statistics.median(values),3) if values else None
    def floor(raw):return med([-x/2 for x in raw])
    def vals(k):return [r[k] for r in rx]
    def ble(board):
        a=[d for _,b,d in states if b==board]
        if not a:return {}
        return {key:sorted(set(x.get(key) for x in a)) for key in ('ble','adv','conn','sub','ble_dbm','pwr_ok')} | {key:int(a[-1][key])-int(a[0][key]) for key in ('live','range','drops','edges')}
    out=dict(complete=complete,stage=path.name,db=info['db'],run=info['run'],target=info['count'],issued=len(slots),tx=len(tx),rx=len(rx),
        by1s=sum(0<=r['rx_ms']<1000 for r in rx),busy=sum(s.get('tx')=='SKIP' for s in slots.values()),
        missing=[s['seq'] for s in tx if not s.get('rx')] if complete else None,unexpected=other,
        pkt_dbm=med(vals('pkt_dbm')),signal_dbm=med(vals('sig_dbm')),snr_db=med(vals('snr_db')),
        before_dbm=floor(pre),before_n=len(pre),between_dbm=floor(quiet),after_dbm=floor(post),after_n=len(post),
        current_idle=med([float(r['idle_mv']) for r in tx]),current_tx=med([float(r['tx_mv']) for r in tx]),
        tx_ble=ble('T'),rx_ble=ble('R'),end=logs[-1] if logs else None)
    if slots:
        with (path/'slots.csv').open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for s in slots.values() for k in s)))
            w.writeheader();w.writerows(slots.values())
    (path/'summary.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out),flush=True)
    return out

def run(db,count,mode):
    require(30<=db<=80 and 1<=count<=200 and mode in ('advertise','connected'),'settings')
    ident=secrets.randbelow(65535)+1
    path=ROOT/(time.strftime('%Y%m%d-%H%M%S')+f'-{db}dB-{ident}')
    path.mkdir()
    print(path.name,flush=True)
    (path/'metadata.json').write_text(json.dumps(dict(run=ident,db=db,count=count,mode=mode,interval=1,spacing_m=1,
        race='839C',coach='83C4',profile='922.5/SF7/BW250/CR47/IMP9/CRC/PRE10/PA4-2-13',start=stamp(),
        apps={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in ROOT.glob('c42*at*.bin')}),indent=2))
    base=now()
    with ExitStack() as stack:
        f=stack.enter_context((path/'serial.jsonl').open('x',buffering=1))
        ports={b:stack.enter_context(serial.Serial(port(mac),115200,timeout=0,write_timeout=.3,exclusive=True)) for b,mac in (('T','839c'),('R','83c4'))}
        sel=stack.enter_context(selectors.DefaultSelector())
        buf={b:b'' for b in ports}
        for b,p in ports.items():sel.register(p,selectors.EVENT_READ,b)
        def log(b,s):print(json.dumps([round(now()-base,6),stamp(),b,s]),file=f)
        def send(b,line):
            log('>'+b,line)
            data=(line+'\n').encode()
            require(ports[b].write(data)==len(data),'short write')
        status={};sent={};got=set();last={};last_seq=0
        def collect(until):
            while now()<until:
                for event,_ in sel.select(max(0,until-now())):
                    b=event.data
                    buf[b]+=ports[b].read(8192)
                    require(len(buf[b])<16384,'USB backlog')
                    while b'\n' in buf[b]:
                        raw,buf[b]=buf[b].split(b'\n',1)
                        line=raw.decode('ascii').strip()
                        if not line:continue
                        log(b,line)
                        kind=line.split()[0];v=parse(line)
                        require(kind not in ('FAULT','REJECT') and 'FAULT' not in line,line)
                        if kind in ('TX19','RX20'):
                            status[b]=line;last[b]=now()
                            if b=='R' and ' LOG ' in line:
                                require(v['run']==str(ident) and v['usb_drop']=='0' and v['err']=='0',line)
                                require(v['sub']=='3' and v['conn']=='1',line)
                        if kind in ('TX','SKIP','RX'):
                            require(int(v['run'])==ident and int(v['db'])==db,line)
                            seq=int(v['seq'])
                            require(seq==last_seq and 1<=seq<=count,line)
                            if kind=='RX':
                                require(b=='R' and seq not in got,line);got.add(seq)
                            else:
                                require(b=='T' and seq not in sent,line)
                                if kind=='TX':require(int(v['irq'])&1 and int(v['err'])==0 and 18000<=int(v['dur'])<=41000,line)
                                sent[seq]=kind
                                require(v['ble']=='1' and v['pwr_ok']=='1' and (v['conn']=='1')==(mode=='connected') and (mode!='connected' or v['sub']=='1'),line)
        try:
            time.sleep(.18)
            for b,p in ports.items():p.reset_input_buffer();send(b,'status')
            collect(now()+.6)
            for b,expect in (('T','TX19 OFF id=839C'),('R','RX20 LISTEN id=83C4')):
                line=status.get(b,'')
                require(line.startswith(expect),line or 'No status '+b)
                v=parse(line)
                require(v['ble']=='1' and v['pwr_ok']=='1' and 'IMP9' in line,line)
                if b=='R':require(v['conn']=='1' and v['sub']=='3',line)
                elif mode=='connected':require(v['conn']=='1' and v['sub']=='1',line)
                else:require(v['conn']=='0' and v['adv']=='1',line)
                print(line,flush=True)
            send('R',f'begin {ident} {db}')
            collect(now()+4.2)
            deadline=now();total=0
            for slot in range(1,count+1):
                collect(deadline)
                require(now()-deadline<.08 and now()-last['R']<1.1 and ' LOG ' in status['R'],'timing or coach offline')
                last_seq=slot
                send('T',f'fire {ident} {db} {slot}')
                collect(deadline+.38)
                require(slot in sent,'TxDone missing')
                if sent[slot]=='TX':
                    total+=1
                    send('R',f'sent {ident} {total} {slot}')
                if slot==1 or slot%10==0 or slot==count:print('slots',slot,'tx',total,'rx',len(got),flush=True)
                deadline+=1
            collect(now()+2.5)
        finally:
            for b in ports:
                try:send(b,'stop')
                except Exception:pass
            try:collect(now()+.5)
            finally:f.flush();os.fsync(f.fileno());summary(path)
        require(' OFF ' in status['T'] and ' LISTEN ' in status['R'],'end check')
if __name__=='__main__':
    if len(sys.argv)==3 and sys.argv[1]=='summary':summary(Path(sys.argv[2]))
    elif len(sys.argv)==5 and sys.argv[1]=='stage':run(int(sys.argv[2]),int(sys.argv[3]),sys.argv[4])
    else:raise SystemExit('stage dB count advertise|connected or summary folder')
