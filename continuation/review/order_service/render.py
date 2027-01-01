"""Generate a stand-alone chart. Inputs remain local and no values are submitted."""
from pathlib import Path
from model import D,rows
import sys,json
def build():
    ds={}
    for f in ['historical','grid','scores','selection','contrasts']:
        ds[f]=[{k:float(v) if k not in ('rule','policy','pooled','both') else v for k,v in r.items()} for r in rows(D/'results'/(f+'.csv'))]
    old=rows(D.parents[2]/'projects/SC-01/results/decisions.csv')
    ds['old']=[dict(cap=int(r['budget_usd']),copy_pct=100 if r['shock']=='shared' else 0,
        target=int(r['minimum_fill_pct']),holding=r['lowest_holding'],days=r['fewest_shortages']) for r in old]
    s=json.dumps(ds,separators=(',',':')).replace('<','\\u003c')
    return (D/'shell.html').read_text().replace('/*EMBED*/',s).encode()
if __name__=='__main__':
    data=build()
    if '--write' in sys.argv:(D/'index.html').write_bytes(data)
    else:assert (D/'index.html').read_bytes()==data
