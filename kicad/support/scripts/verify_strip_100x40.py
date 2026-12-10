"""Check placement invariants; optional guarded installation of the C2 draft."""
from pathlib import Path
from collections import Counter
import json,hashlib,shutil,sys
import pcbnew as p
K=Path(__file__).resolve().parents[2];O=K/'support/reports/strip-100x40'
def sha(q):return hashlib.sha256(q.read_bytes()).hexdigest()
old=p.LoadBoard(str(O/'before.kicad_pcb'));new=p.LoadBoard(str(O/'sailing_device_main.kicad_pcb'))
a={f.GetReference():f for f in old.GetFootprints()};b={f.GetReference():f for f in new.GetFootprints()};checks=[]
def check(ok,name):checks.append({'check':name,'pass':bool(ok)})
check(set(a)==set(b) and len(b)==192,'All 192 existing footprints retained')
def sig(f):
    return sorted((q.m_Uuid.AsString(),q.GetNumber(),q.GetNetname(),q.GetSize().x,q.GetSize().y,q.GetDrillSize().x,q.GetDrillSize().y,int(q.GetShape()),int(q.GetAttribute())) for q in f.Pads())
for r,f in a.items():
    n=b[r]
    check(f.m_Uuid==n.m_Uuid and f.GetPath().AsString()==n.GetPath().AsString(),r+' identity and schematic path')
    def lib(fp):return (str(fp.GetFPID().GetLibNickname()),str(fp.GetFPID().GetLibItemName()))
    check(lib(f)==lib(n) and f.GetValue()==n.GetValue() and f.GetAttributes()==n.GetAttributes(),r+' library, value and assembly flags')
    check(sig(f)==sig(n),r+' pad identities, electrical nets, size and holes')
check(new.GetCopperLayerCount()==4,'Four copper layers')
check(not list(new.GetTracks()),'No tracks or vias')
check(len(list(new.Zones()))==1 and all(z.GetIsRuleArea() for z in new.Zones()),'One isolation rule area; no copper fills')
e=new.GetBoardEdgesBoundingBox();check(abs(p.ToMM(e.GetWidth())-100)<.1 and abs(p.ToMM(e.GetHeight())-40)<.1,'100 x 40 mm outline')
d=json.loads((O/'drc.json').read_text());types=Counter(v['type'] for v in d['violations'])
check(set(types)<= {'lib_footprint_issues','clearance'} and types['clearance']==24,'DRC: only 24 pre-existing internal land clearances; staging library lookup warnings')
check(not any(v['type'] in ['courtyards_overlap','pth_inside_courtyard','shorting_items','disallowed_items','silk_overlap','silk_over_copper'] for v in d['violations']),'No intercomponent collisions/shorts, silk interference or pads in isolation keepout')
check(p.ToMM(b['U2'].GetPosition().x)==150 and p.ToMM(b['U2'].GetPosition().y)==110,'BNO086 at upper PCB (50,10) mm')
protected=[K/'sailing_device_main.kicad_sch',K/'sailing_device_main.kicad_pro',*sorted((K/'sheets').glob('*.kicad_sch')),*sorted((K/'libs').rglob('*'))]
hashes={str(f.relative_to(K)):sha(f) for f in protected if f.is_file()}
result={'status':'PASS_PLACEMENT_DRAFT' if all(c['pass'] for c in checks) else 'FAIL','checks':checks,'passed':sum(c['pass'] for c in checks),'total':len(checks),'board_sha256':sha(O/'sailing_device_main.kicad_pcb'),'protected_file_hashes':hashes,'drc_counts':dict(types),'unconnected_items':len(d.get('unconnected_items',[])),'limitations':['Unrouted; routing, thermal and RF feasibility are not certified','GNSS/BLE antenna MPN, real keepout and RF feed variant not implemented','Decoupling/switching-loop placement needs final routing review','Magnetic heading, enclosure, fastening and off-board harness clearances untested','Existing PAM EP13, coach main supply and active GNSS bias issues remain']}
(O/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(result['status'],result['passed'],'/',result['total'],dict(types))
if result['status']=='FAIL':
    print([c for c in checks if not c['pass']]);sys.exit(1)
if '--install' in sys.argv:
    live=K/'sailing_device_main.kicad_pcb';assert sha(live)==sha(O/'before.kicad_pcb'),'Live PCB changed since backup'
    shutil.copy2(O/'sailing_device_main.kicad_pcb',live)
    assert all(sha(K/n)==h for n,h in hashes.items())
    print('Installed C2; schematic/project/libraries unchanged')
