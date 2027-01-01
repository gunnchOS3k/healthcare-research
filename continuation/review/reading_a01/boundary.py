"""Post hoc resolution check confined to the observed 15-second bracket."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from statistics import fmean

from replay import ROOT, Q, transfer, replay, pairings, load, counts, read, render


def rows():
    for item in (ROOT/'refinement.sha256').read_text().splitlines():
        digest, name = item.split('  ',1)
        if sha256((ROOT/name).read_bytes()).hexdigest()!=digest:
            raise ValueError('Boundary input changed: '+name)
    cfg,days=load()
    grid={(r['demand'],round(float(r['reset_min'])*60)):r
          for r in read(ROOT/'results/decisions.csv') if r['model']=='linked'}
    diff=counts(cfg,'bay')[-1]-counts(cfg,'reset')[-1]
    records=[]
    for demand in ('usual','surge'):
        order=[transfer(days[demand,i],2) for i in range(1,41)]
        for seconds in range(720,736):
            t=(seconds*Q+30)//60
            pairs=[]
            for day in order:
                calc=lambda load,plan: replay(day,load,cfg,plan,'linked',t)['wait_min']
                pairs.append([calc(stream,'bay')-calc(stream,'reset') for stream in pairings(day)])
            x,y=map(fmean,zip(*pairs))
            if seconds in (720,735):
                prev=grid[demand,seconds]
                if any(f'{v:.6f}'!=prev[k] for k,v in [('key_gap',x),('position_gap',y)]):
                    raise ValueError('Grid endpoint mismatch')
            a,b=['reset' if v>=0 else 'bay' for v in (x,y)]
            records.append(dict(demand=demand,reset_seconds=seconds,key_gap=x,position_gap=y,
                                key_pick=a,position_pick=b,different=int(a!=b),
                                magnitude_over_one=int(max(abs(x),abs(y))>1),
                                bay_extra_scheduled_usd=diff))
    return records


if __name__=='__main__':
    parser=ArgumentParser()
    parser.add_argument('--new',type=Path,help='Fresh file name')
    args=parser.parse_args()
    data=render(rows())
    if args.new:
        with args.new.open('xb') as out:
            out.write(data)
    elif data!=(ROOT/'results/boundary.csv').read_bytes():
        raise ValueError('Boundary file changed')
    print('32 post hoc paired checks, four matched endpoints.')
