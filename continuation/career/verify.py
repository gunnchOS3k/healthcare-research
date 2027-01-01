"""Check arithmetic anchors against actual files. Offline, no learner data."""
from pathlib import Path
import csv, re
D=Path(__file__).resolve().parent
def select(path,**pairs):
    with (D/path).open() as f:
        rows=[r for r in csv.DictReader(f) if all(r[k]==str(v) for k,v in pairs.items())]
    if len(rows)!=1: raise ValueError((path,pairs))
    return rows[0]
for p in D.glob("*.md"):
    for link in re.findall(r'\]\(([^)]+)\)',p.read_text()):
        if not link.startswith('https://') and not (D/link).is_file(): raise ValueError(link)
def same(x,y):
    if x!=y: raise ValueError((x,y))
def save(a,b):
    return int(select('../operations/HA-04/results.csv',forms_cut_pct=a,transport_cut_pct=b)['saved_min'])
same((save(0,50),save(50,0),save(50,50)),(107,82,230))
same(select('../informatics/results/trials.csv',project='HI-02',trial='reassigned patient')['field'],'Encounter/v1.patient')
def score(which):
    return select('../extensions/tech/results/AI-01.csv',setting='high_pulse 1-56 all '+which)
a,b=score('weekday4'),score('neighbors3')
same(round((float(b['mae'])-float(a['mae']))*224/(float(a['shortfall'])-float(b['shortfall'])),3),0.594)
def net(months):
    return float(select('../finance/results/HF-02.csv',uptake=0.5,months=months,downtime=0,conversion=0.55,overtime_h=1000)['npv_usd'])
same(round(net(0)-net(6),2),11785.71)
def retained(policy):
    return int(select('../../projects/RA-02/results/decisions.csv',policy=policy,budget_usd=130000,monthly_hours=84,files='timely')['retained_usd'])
same(retained("calendar")-retained("pooled"),215000)
same(select('../community/results/PH-02.csv',setting='10 sites, device central, broadband central, floor 500')['retained'],'6')
print('Five role anchors, community comparison and local links verified')
