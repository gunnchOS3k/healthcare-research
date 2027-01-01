"""Create a deterministic exercise from the typed inputs, withholding result labels."""
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_STORED
import csv,io,sys
D=Path(__file__).resolve().parent
def rows(name):
    with (D.parent/'source_match/results'/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))
def render(values):
    s=io.StringIO()
    w=csv.DictWriter(s,values[0].keys(),lineterminator='\n')
    w.writeheader()
    w.writerows(values)
    return s.getvalue().encode()
def build(path):
    files={'Start.md':(D/'learn.md').read_bytes()}
    key=lambda r:(r['series'],r['stream'],r['trial'])
    inventory=[]
    for phase,calls,data in [('development','cases','fields'),('challenge','probes','probe_fields')]:
        names={}
        for q in rows(calls):
            tag=f"Q{len(inventory)+1:03d}"
            names[key(q)]=tag
            status=q['status']
            inventory.append(dict(phase=phase,call=tag,family='visit' if q['stream']=='visits' else 'motion',
                                  gate='comparable' if status in {'equivalent','changed'} else status))
        files[phase+'.csv']=render([dict(call=names[key(q)],**{k:q[k] for k in
            ('path','row','field','source','observed','source_type','observed_type')}) for q in rows(data)])
    files['inventory.csv']=render(inventory)
    with ZipFile(path,'x') as z:
        for name,b in files.items():
            m=ZipInfo(name)
            m.create_system=3
            m.external_attr=0o100600<<16
            z.writestr(m,b,compress_type=ZIP_STORED)
if __name__=='__main__':build(sys.argv[1])
