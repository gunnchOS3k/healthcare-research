"""Build one offline CP-02 scorecard with an embedded data snapshot."""
import csv, json, hashlib, sys
from pathlib import Path
HOME=Path(__file__).resolve().parent
STUDY=HOME.parents[2]/'projects/CP-02'
def source(path):
    with (STUDY/(path+'.csv')).open(encoding='utf-8',newline='') as f:
        return list(csv.DictReader(f))
def inputs():
    for line in (HOME/'inputs.sha256').read_text().splitlines():
        h,f=line.split(maxsplit=1)
        if hashlib.sha256((HOME/f).read_bytes()).hexdigest()!=h:raise ValueError(f)
    groups={}
    for row in source('results/plans'):
        item=dict(name=row['plan'],cost=int(row['cost_usd']),base=int(row['base_no_vehicle']),
                  add=int(row['added_no_vehicle']),all=int(row['added_households']),
                  repeat=int(row['duplicate_no_vehicle']),
                  counties=[float(row[k+'_pct']) for k in ('lake','porter','laporte')])
        groups.setdefault(row['window']+row['cutoff_min'],[]).append(item)
    if sum(map(len,groups.values()))!=144:raise ValueError('Expected 144 plans')
    return groups
def render():
    page=(HOME/'page.html.in').read_text()
    values={'INPUTS':json.dumps(inputs(),separators=(',',':'),sort_keys=True),
            'ENGINE':(HOME/'engine.js').read_text(),'VIEW':(HOME/'view.js').read_text()}
    for key,value in values.items():
        if page.count('@@'+key+'@@')!=1:raise ValueError(key)
        page=page.replace('@@'+key+'@@',value)
    return page.encode()
if __name__=='__main__':
    name=sys.argv[1] if len(sys.argv)==2 else 'index'
    if not name.isidentifier() or len(sys.argv)>2:raise SystemExit('Choose a new local stem')
    data=render()
    with (HOME/(name+'.html')).open('xb') as stream:
        stream.write(data)
    print(name+'.html',len(data),hashlib.sha256(data).hexdigest())
