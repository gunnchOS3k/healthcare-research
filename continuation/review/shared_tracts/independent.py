"""Separate arithmetic from original vehicle packet and alternate digital identities."""
from collections import defaultdict
from csv import DictReader
from io import StringIO
from itertools import product
from zipfile import ZipFile
from archive import HERE,ROOT,ROBUST,read,check

OUT=HERE/'results'


def alternative():
    with ZipFile(ROOT/'labs/CP-02/practice.zip') as z:
        vehicle={r['GEO_ID']:int(r['B08201_E002']) for r in DictReader(StringIO(z.read('tracts.csv').decode()))}
    records={}
    for t in read(ROBUST/'tract_counts.csv'):
        g=t['GEO_ID']
        if g not in vehicle:
            continue
        n=int(t['B28003_E001'])
        d=n-int(t['B28003_E002'])
        h=sum(int(t[f'B28002_E{i:03}']) for i in [3,12,13])
        x=h-int(t['B28003_E003'])-int(t['B28003_E005'])
        v=vehicle[g]
        records[g]=dict(N=n,D=d,H=h,X=x,V=v,low=max(x+v-n,0),high=min(x,v))
    check(len(records)==len(vehicle)==206,'Missing geography')
    return records


def lines(rows):
    # Lagrange multiplier m adds m*(q - sum(z)) to the score.
    # Each endpoint can be selected independently after relaxation.
    # At an optimal fill, m can be the marginal coefficient of the last unit.
    bounds=[]
    for m in (-1,0,1):
        low=high=0
        for s,x,v,l,u in rows:
            a=s*(x+v-l)-m*l
            b=s*(x+v-u)-m*u
            low+=min(a,b)
            high+=max(a,b)
        bounds.append((m,low,high))
    return bounds


def extrema(bounds,q):
    return max(m*q+lo for m,lo,hi in bounds),min(m*q+hi for m,lo,hi in bounds)


def equal(row,**fields):
    check(all(row[k]==str(v) for k,v in fields.items()),'Mismatch '+str(fields))


def mapping(filename,fields):
    rows=read(OUT/(filename+'.csv'))
    index={tuple(r[k] for k in fields):r for r in rows}
    check(len(index)==len(rows),'Nonunique result keys')
    return index


def verify(sweep=None):
    records=alternative()
    keys=['rule_a','rule_b']
    lists={}
    for r in read(OUT/'lists.csv'):
        ids=set(r['sorted_ids'].split())
        lists[r['rule']]=ids
        total=lambda k:sum(records[g][k] for g in ids)
        s=total('X')+total('V')
        equal(r,tracts=len(ids),households=total('N'),X=total('X'),V=total('V'),
              lower_either=s-total('high'),upper_either=s-total('low'))
    check(len(lists)==7 and all(len(v)==10 for v in lists.values()),'List lengths')
    county=mapping('county',keys+['percent'])
    summaries=mapping('regional',keys)
    witnesses=mapping('midpoint',keys+['tract'])
    expected=set(product(['original','X_count','X_share','minimax'],['equal','regional','counts']))
    expected.update([('X_count','minimax'),('equal','regional')])
    check(expected==set(summaries) and len(county)==70 and len(witnesses)==2884,'Coverage')
    totals=checked=both=0
    for pair,row in summaries.items():
        A,B=(lists[k] for k in pair)
        groups=defaultdict(list)
        for g,r in records.items():
            sign=int(g in A)-int(g in B)
            groups[g[9:14]].append((sign,r['X'],r['V'],r['low'],r['high']))
        all_rows=sum(groups.values(),[])
        dual=lines(all_rows)
        lower=sum(x[3] for x in all_rows)
        upper=sum(x[4] for x in all_rows)
        profile=[(q,*extrema(dual,q)) for q in range(lower,upper+1)]
        if sweep is not None:
            table=[dict(tract=g,left=int(g in A),right=int(g in B),**r) for g,r in records.items()]
            check(sweep(table)==profile,'Different regional profiles')
        totals+=len(profile)
        strict=[q for q,a,b in profile if a<0<b]
        lo=min(a for q,a,b in profile)
        hi=max(b for q,a,b in profile)
        # A separate, freely varying copy for each shared tract adds exactly this much false uncertainty.
        padding=sum(records[g]['high']-records[g]['low'] for g in A&B)
        equal(row,same=len(A&B),possible_totals=upper-lower+1,paired_low=lo,paired_high=hi,
              loose_low=lo-padding,loose_high=hi+padding,first_reversal=min(strict,default=''),
              last_reversal=max(strict,default=''),reversal_totals=len(strict))
        for pct in (0,25,50,75,100):
            scenario=county[pair+(str(pct),)]
            low=high=total=0
            for loc,items in groups.items():
                q=(sum((100-pct)*l+pct*u for _,_,_,l,u in items))//100
                check(int(scenario['z_'+loc])==q,'County level')
                a,b=extrema(lines(items),q)
                low+=a
                high+=b
                total+=q
            equal(scenario,z_total=total,low=low,high=high,strict_reversal=int(low<0<high))
            for label,endpoint in (('low',low),('high',high)):
                check(int(scenario['left_at_'+label])-int(scenario['right_at_'+label])==endpoint,'Difference')
            checked+=1
        scenario=county[pair+('50',)]
        both+=int(scenario['strict_reversal'])
        for direction in ('low','high'):
            counts=defaultdict(int)
            left=right=0
            for g,counts_in_tract in records.items():
                t=witnesses[pair+(g,)]
                equal(t,**counts_in_tract,county=g[9:14],left=int(g in A),right=int(g in B))
                z=int(t['z_at_'+direction])
                counts[g[9:14]]+=z
                n,x,v=(counts_in_tract[key] for key in ('N','X','V'))
                both_g,x_only,v_only,neither=z,x-z,v-z,n-x-v+z
                check(min(both_g,x_only,v_only,neither)>=0,'Impossible four cells')
                left+=(n-neither)*(g in A)
                right+=(n-neither)*(g in B)
            equal(scenario,**{'z_'+c:s for c,s in counts.items()},
                  **{'left_at_'+direction:left,'right_at_'+direction:right,direction:left-right})
    return totals,checked,2*len(witnesses),both


if __name__=='__main__':
    print('Regional totals, county cases, aggregate four-cell checks, midpoint reversals')
    print(verify())
