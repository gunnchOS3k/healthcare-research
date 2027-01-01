"""Create a stand-alone, answer-free opening census and intake ledger."""
import csv,io,hashlib,zipfile
from pathlib import Path
import model as m
D=Path(__file__).resolve().parent
def encoded(rows):
    f=io.StringIO()
    w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
    w.writeheader();w.writerows(rows)
    return f.getvalue().encode()
def create(path):
    h=m.load()
    episode=[];cash=[]
    for e in m.WAVES:
        people,ledger=h[m.case(e)]
        episode.extend(dict(early=e,**vars(v)) for v in people)
        cash.extend(dict(early=e,day=i+1,spent=c,posts=p) for i,(c,p) in enumerate(ledger))
    files={f:(D/f).read_bytes() for f in ['design.md','learn.md','start.py']}
    files.update({'opening.csv':encoded(episode),'cash.csv':encoded(cash),'arrivals.csv':(D/'results/arrivals.csv').read_bytes()})
    files['checksums.sha256']=''.join(f'{hashlib.sha256(v).hexdigest()}  {k}\n' for k,v in files.items()).encode()
    with zipfile.ZipFile(path,'x') as z:
        for name,contents in files.items():
            entry=zipfile.ZipInfo(name,(2027,1,1,0,0,0));entry.external_attr=0o100600<<16
            z.writestr(entry,contents,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
if __name__=='__main__':create(D/'Rebuild.zip')
