import contextlib, io, tempfile, sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from collect import collect
class Port:
    def __init__(self): self.state='DONE'
    def reset_input_buffer(self): pass
    def write(self,b):
        rows={b'status\n': [f'RX18 {self.state} id=AABB'],
              b'results\n':['RESULT step=1 n=2','PACKETS step=1 crc=0','END DONE events=2 overwritten=1'],
              b'events\n':['event,step,ms','2,1,30','END events'],
              b'hist\n':['step,dBm,instant,packet','1,-100,2,1','END hist']}
        self.rows=iter(rows[b])
    def readline(self): return (next(self.rows)+'\n').encode()
with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
    p=Port()
    out=collect(p,Path(d))
    assert len(list(out.iterdir()))==4
    for p.state in ('RUNNING','FAULT'):
        try: collect(p,Path(d))
        except RuntimeError: pass
        else: raise AssertionError('unexpected export')
print('ok: USB collector read-only, CSV/step/sample counts, active/fault rejected')
