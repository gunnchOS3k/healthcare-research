"""Select using only previous simulated training summaries."""
import csv,io,itertools,hashlib
from pathlib import Path
D=Path(__file__).resolve().parent
V=D.parent/'flow/validation'
STATES=list(itertools.product((0,6),(0,3,6)))
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write_bytes(rows):
    f=io.StringIO();w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader();w.writerows(rows);return f.getvalue().encode()
def train():
    allrows=list(csv.DictReader((V/'results/levels.csv').read_text().splitlines()))
    z={(int(r['rush']),int(r['occupied'])):float(r['mean_min']) for r in allrows if (r['rate'],r['shape'],r['scale'])==('1','uniform','0.8')}
    assert len(allrows)==24 and set(z)==set(STATES)
    def pick(rush=None,occupied=None):
        xs=[v for (r,o),v in z.items() if (rush is None or r==rush) and (occupied is None or o==occupied)]
        return 'bay' if sum(xs)<=0 else 'desk'
    return [dict(rush=r,occupied=o,fixed=pick(),rush_only=pick(rush=r),count_only=pick(occupied=o),both=pick(r,o)) for r,o in STATES]
if __name__=='__main__':
    with (D/'locked.csv').open('xb') as h:h.write(write_bytes(train()))
