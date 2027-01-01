"""Capture relevant index rows, with renumberable file labels normalized to locations."""
from pathlib import Path
import csv
from archive import CASES,HOSTS,IDS,HERE,read,unique

SNAP=HERE/'scope'


def rows():
    assets=[r for r in read(CASES/'assets.csv') if r['project'] in HOSTS and
            (r['kind']=='assignment' or r['file']=='review/travel_access/results/practice.zip')]
    refs=unique(assets,'ref')
    labels={k:r['file']+'#'+r['member'] for k,r in refs.items()}
    for row in assets:
        row['ref']=labels[row['ref']]
    pairs=[r for r in read(CASES/'reuse.csv') if r['a'] in IDS and r['b'] in IDS]
    matches=[]
    for row in read(CASES/'matches.csv'):
        if row['a'] in IDS and row['b'] in IDS:
            for name in ('ref_a','ref_b'):
                row[name]=labels.get(row[name],row[name])
            matches.append(row)
    cases=[r for r in read(CASES/'cases.csv') if r['project'] in HOSTS]
    supplements=[r for r in read(CASES/'followups.csv') if r['lab']=='ReturnTrip']
    return dict(assets=assets,reuse=pairs,matches=matches,cases=cases,followups=supplements)


def capture():
    SNAP.mkdir(exist_ok=False)
    for label,data in rows().items():
        with (SNAP/(label+'.csv')).open('w',encoding='utf-8',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(data[0]),lineterminator='\n')
            w.writeheader()
            w.writerows(data)


if __name__=='__main__':
    drift=False
    for label,current in rows().items():
        archived=read(SNAP/(label+'.csv'))
        same=current==archived
        drift|=not same
        print(label,len(current),'current vs',len(archived),'archived','same' if same else 'review changes')
    raise SystemExit(int(drift))
