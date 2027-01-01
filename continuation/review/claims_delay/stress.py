"""Separate implementation using unpaid balances, no imports from solve."""
from pathlib import Path
from itertools import combinations, product, accumulate
from collections import defaultdict
from functools import lru_cache
import csv
import sys

HERE=Path(__file__).resolve().parent
with (HERE/'../../../projects/VC-01/months.csv').open(newline='') as f:
    RAW=list(csv.DictReader(f))
EARN=tuple(int(r['members'])*(1456 if int(r['process_pct'])>=90 else 1344) for r in RAW)
COST=tuple(600000+7500*int(r['visits']) for r in RAW)
AVAILABLE=tuple(accumulate((a-b for a,b in zip(EARN,COST)),initial=3000000))[1:]
NONQ=(1,2,4,5,7,8,10,11)


def balance(word):
    path=[]
    recent=old=0
    for i,lag in enumerate(word):
        unpaid=(EARN[i] if lag else 0)+(EARN[i-1] if recent>=2 else 0)+(EARN[i-2] if old==3 else 0)
        path.append(AVAILABLE[i]-unpaid)
        old,recent=recent,lag
    return tuple(path)


def dp(ordered):
    """Count schedules and propagate endpoint extrema using a two-lag state."""
    current={(0,0,0,0):(1,10**10,10**10,0,0)}
    for i in range(12):
        nxt={}
        for (n0,n1,old,recent),(n,lo,hi,_,_) in current.items():
            for lag in [0,1,3]:
                if ordered and recent>lag+1:
                    continue
                closing=AVAILABLE[i]-EARN[i]*(lag>0)-EARN[i-1]*(recent==3)-EARN[i-2]*(old==3)
                k=(n0+(lag==0),n1+(lag==1),recent,lag)
                total,mn,mx,endmin,endmax=nxt.get(k,(0,10**10,-10**10,10**10,-10**10))
                nxt[k]=(total+n,min(mn,lo,closing),max(mx,min(hi,closing)),min(endmin,closing),max(endmax,closing))
        current=nxt
    grouped=defaultdict(list)
    for (n0,n1,_,_),record in current.items():
        grouped[(n0,n1,12-n0-n1)].append(record)
    return {k:(sum(z[0] for z in bag),min(z[1] for z in bag),max(z[2] for z in bag),
               min(z[3] for z in bag),max(z[4] for z in bag)) for k,bag in grouped.items()}


def sequences(domain,ordered):
    """Groups disjoint in their number of lag-three assignments."""
    if ordered:
        def visit(prefix):
            if len(prefix)==12:
                yield prefix
            else:
                for lag in domain:
                    if not prefix or prefix[-1]<=lag+1:
                        yield from visit(prefix+(lag,))
        batches=defaultdict(list)
        for word in visit(()):
            batches[word.count(3)].append(word)
        yield from batches.values()
    else:
        for n3 in range(13):
            def block(n3):
                for pos in combinations(range(12),n3):
                    for seq in product([0,1],repeat=12-n3):
                        it=iter(seq)
                        yield tuple(3 if i in pos else next(it) for i in range(12))
            yield block(n3)


def quotient(x,unit):
    return (-1 if x<0 else 1)*((abs(x)+unit//2)//unit)


def classify(domain,ordered,scales):
    reports=[dict(groups=0,ambiguous=0,in_ambiguous=0,patterns=set()) for unit in scales]
    by_count=defaultdict(set)
    n=0
    for block in sequences(domain,ordered):
        maps=[defaultdict(list) for unit in scales]
        for word in block:
            n+=1
            cash=balance(word)
            safe=min(cash)>=0
            codes=tuple(word.count(k) for k in domain)
            by_count[codes].add(safe)
            sums=[0]*4
            for i,k in enumerate(word):
                sums[k]+=EARN[i]
            fields=tuple(sums[k] for k in domain)+cash[2::3]
            for m,u in zip(maps,scales):
                key=fields if u==1 else tuple(quotient(v,u) for v in fields)
                m[codes+key].append((safe,cash))
        for rep,m in zip(reports,maps):
            rep['groups']+=len(m)
            for items in m.values():
                if len(items)==1:
                    continue
                good={row for safe,row in items if safe}
                bad={row for safe,row in items if not safe}
                if not(good and bad):
                    continue
                rep['ambiguous']+=1
                rep['in_ambiguous']+=len(items)
                for a in good:
                    for b in bad:
                        changed=frozenset(j for j in NONQ if a[j-1]!=b[j-1])
                        rep['patterns'].add(changed)
    for rep,unit in zip(reports,scales):
        patterns=rep.pop('patterns')
        if frozenset() in patterns:
            best=['impossible']
        else:
            for length in range(9):
                best=['+'.join(map(str,choice)) or 'none' for choice in combinations(NONQ,length)
                      if all(p.intersection(choice) for p in patterns)]
                if best:
                    break
        yield dict(order='ordered' if ordered else 'any',allowed_lags=' '.join(map(str,domain)),
                   precision_cents=unit,schedules=n,count_groups=len(by_count),
                   mixed_count_groups=sum(len(g)>1 for g in by_count.values()),**rep,
                   patterns=len(patterns),smallest_lists=' or '.join(best))


def main(path):
    rows=list(classify([0,1,3],False,[1,10000,100000]))
    rows+=list(classify([0,1,3],True,[1]))
    rows+=list(classify([0,1,2,3],True,[1]))
    with path.open('x',newline='',encoding='utf8') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


if __name__=='__main__':
    main(Path(sys.argv[1]))
