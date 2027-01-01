"""Make the learning display from paired endpoints, without fetching resources."""
import json,sys,math
from rank import D,load,COLUMNS
def build(rows):
    groups={}
    for r in rows:
        key=(int(r['percent']),r['objective'],r['scope'])
        if key[0] not in range(0,101,25) or key[1] not in COLUMNS or key[2] not in ('same','separate','pooled'):raise ValueError('unknown key')
        g=groups.setdefault(key,{})
        if r['endpoint'] in g:raise ValueError('duplicate')
        g[r['endpoint']]=r
    if len(groups)!=135:raise ValueError('missing combination')
    out={}
    for (p,objective,scope),g in groups.items():
        if set(g)!={'minimum','maximum'}:raise ValueError('missing endpoint')
        a,b=g['minimum'],g['maximum']
        if a['independent']!=b['independent']:raise ValueError('estimate mismatch')
        vals=[float(a[objective]),float(a['independent']),float(b[objective])]
        if not all(map(math.isfinite,vals)) or sorted(vals)!=vals:raise ValueError('invalid range')
        counts=[[int(z['at_three']),int(z['at_six'])] for z in (a,b)]
        if any(sum(z)!=2048*p/100 or min(z)<0 or max(z)>1024 or (scope!='pooled' and z[0]!=z[1]) for z in counts):raise ValueError('quota')
        out[f'{p}|{objective}|{scope}']=[vals,counts]
    return (D/'shell.in').read_text().replace('/*MODEL*/',json.dumps(out,separators=(',',':')))
if __name__=='__main__':
    s=build(load(D/'results/bounds.csv'))
    if '--write' in sys.argv:(D/'index.html').write_text(s)
    assert (D/'index.html').read_text()==s
