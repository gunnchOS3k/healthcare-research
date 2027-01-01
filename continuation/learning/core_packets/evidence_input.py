"""Produce blinded comparison inputs for Source. Only decoded rows enter the exercise."""
import io,csv,json,sys,random
from pathlib import Path
from assignments import C,D
sys.path[:0]=[str(C/'review/source_match'),str(C/'review/guard12')]
import run,receiver12,audit12
def generate():
    items=[]
    for identity,request,observation in run.replay(receiver12,audit12):
        items.append((identity,observation.get('rows')))
    assert len(items)==102
    random.Random(2027010101).shuffle(items)
    z=[]
    for j,(ident,rows) in enumerate(items):
        z.append(dict(sample=f'Q{j+1:03}',channel=ident[1],observed=rows))
        if ident[0]=='original' and ident[1]=='visits' and ident[2] in ('clean','flipped active'):print(ident,z[-1]['sample'])
    return (json.dumps(z,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
if __name__=='__main__':
    raw=generate()
    if '--create' in sys.argv:
        with (D/'observations.json').open('xb') as f:f.write(raw)
    else:assert raw==(D/'observations.json').read_bytes()
