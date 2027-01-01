"""Single-file offline case viewer. All values come from the published local tables."""
import json,sys
from closeout import D,read,AXES
def render():
    options=read(D/'results/options.csv')
    keys=AXES+['policy','last_min','wait48','wait_final','audits48','audits_final','cost48','extra_cost','total_cost','advance0','advance30','settled','unposted48','unplaced48','extra_days','extra_office_min','extra_clean_min']
    assert len(options)==1776==len({tuple(r[k] for k in keys[:7]) for r in options})
    data=[[int(r[k]) if k!='policy' else r[k] for k in keys] for r in options]
    return (D/'template.html').read_text().replace('/*DATA*/',json.dumps(data,separators=(',',':'))).replace('/*KEYS*/',json.dumps(keys))
if __name__=='__main__':
    p=D/'finish.html'
    if '--write' in sys.argv:p.write_text(render())
    else:assert p.read_text()==render()
