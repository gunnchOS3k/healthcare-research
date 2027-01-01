"""Sharp differences on common tracts. Regenerates into an unused directory."""
from argparse import ArgumentParser
from csv import DictWriter
from itertools import product
from pathlib import Path
from archive import HERE,COUNTIES,verify_sources,catalog,actual,tracts,selection,check

PAIRS=[*product(('original','X_count','X_share','minimax'),('equal','regional','counts')),
       ('equal','regional'),('X_count','minimax')]


def span(rows):
    return sum(t['low'] for t in rows),sum(t['high'] for t in rows)


def scores(rows):
    # Marginal effect of each additional joint unit. Cost zero for both or neither.
    return {t['tract']:t['right']-t['left'] for t in rows}


def profile(rows):
    """All attainable overlap totals. Carry only endpoint scores in memory."""
    weights=scores(rows)
    base=sum(-weights[t['tract']]*(t['X']+t['V']-t['low']) for t in rows)
    steps=sorted(w for t in rows for w in [weights[t['tract']]]*(t['high']-t['low']))
    start,_=span(rows)
    lower=upper=base
    result=[(start,base,base)]
    for q,(a,b) in enumerate(zip(steps,reversed(steps)),start+1):
        lower+=a
        upper+=b
        result.append((q,lower,upper))
    return result


def fill(rows,total,reverse=False):
    w=scores(rows)
    q=total-span(rows)[0]
    check(q>=0,'Below minimum')
    use={}
    for t in sorted(rows,key=lambda t:((-1 if reverse else 1)*w[t['tract']],t['tract'])):
        size=min(t['high']-t['low'],q)
        use[t['tract']]=t['low']+size
        q-=size
    check(q==0,'Above maximum')
    return use


def value(rows,side,z):
    return sum(t['X']+t['V']-z[t['tract']] for t in rows if t[side])


def summarize(rows):
    variations=profile(rows)
    signals=[q for q,a,b in variations if a<0<b]
    check(not signals or signals==list(range(signals[0],signals[-1]+1)),'Noncontiguous reversals')
    def independent(side,endpoint):
        return sum(t['X']+t['V']-t[endpoint] for t in rows if t[side])
    return dict(same=sum(t['left']*t['right'] for t in rows),
                loose_low=independent('left','high')-independent('right','low'),
                loose_high=independent('left','low')-independent('right','high'),
                paired_low=min(a for q,a,b in variations),paired_high=max(b for q,a,b in variations),
                possible_totals=len(variations),first_reversal=signals[0] if signals else '',
                last_reversal=signals[-1] if signals else '',reversal_totals=len(signals))


def conditioned(rows,part):
    zlo,zhi,levels={},{},{}
    for county in COUNTIES:
        subset=[t for t in rows if t['county']==county]
        lower,upper=span(subset)
        level=lower+(upper-lower)*part//4
        levels['z_'+county]=level
        zlo.update(fill(subset,level))
        zhi.update(fill(subset,level,True))
    l0,r0=value(rows,'left',zlo),value(rows,'right',zlo)
    l1,r1=value(rows,'left',zhi),value(rows,'right',zhi)
    check(l0-r0<=l1-r1,'Extrema out of order')
    summary=dict(percent=25*part,**levels,z_total=sum(levels.values()),left_at_low=l0,right_at_low=r0,
                 low=l0-r0,left_at_high=l1,right_at_high=r1,high=l1-r1,strict_reversal=int(l0<r0 and l1>r1))
    return summary,zlo,zhi


def results():
    verify_sources()
    sources,pairs=catalog()
    cases=actual()
    data,frames=tracts()
    lists=selection(data)
    lookup={r['tract']:r for r in data}
    shortlists=[]
    for rule,keys in lists.items():
        subset=[lookup[g] for g in keys]
        shortlists.append(dict(rule=rule,tracts=len(keys),households=sum(t['N'] for t in subset),
                               X=sum(t['X'] for t in subset),V=sum(t['V'] for t in subset),
                               lower_either=sum(t['X']+t['V']-t['high'] for t in subset),
                               upper_either=sum(t['X']+t['V']-t['low'] for t in subset),
                               sorted_ids=' '.join(sorted(keys))))
    contrasts,county,witness=[],[],[]
    for L,R in PAIRS:
        labels=dict(rule_a=L,rule_b=R)
        rows=[dict(**r,left=int(r['tract'] in lists[L]),right=int(r['tract'] in lists[R])) for r in data]
        contrasts.append(dict(**labels,**summarize(rows)))
        for part in range(5):
            info,lo,hi=conditioned(rows,part)
            county.append(dict(**labels,**info))
            if part==2:
                for t in rows:
                    g=t['tract']
                    witness.append(dict(**labels,**t,z_at_low=lo[g],z_at_high=hi[g]))
    return dict(assignments=sources,reuse=pairs,illustrations=cases,geographies=frames,
                lists=shortlists,regional=contrasts,county=county,midpoint=witness)


def build(folder):
    tables=results()
    folder.mkdir(parents=True,exist_ok=False)
    for name,rows in tables.items():
        with (folder/(name+'.csv')).open('w',encoding='utf-8',newline='') as f:
            writer=DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)
    return tables


if __name__=='__main__':
    parser=ArgumentParser()
    parser.add_argument('--new',type=Path,default=HERE/'results')
    for k,v in build(parser.parse_args().new).items():
        print(k,len(v),'x',len(v[0]))
