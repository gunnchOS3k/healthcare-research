"""Exact binary information requirement. No queries sent anywhere."""
import csv
import hashlib
import sys
from collections import defaultdict
from functools import lru_cache
from itertools import permutations,combinations
import audit

N=('count','loss','speed')
QUESTIONS=tuple(s+'_by5' for s in N)+tuple(a+'_before_'+b for a,b in combinations(N,2))


def facts(t):
    return tuple(x<=5 for x in t)+tuple(a<b for a,b in combinations(t,2))


def states(members,indexes):
    return {(tuple(v[i] for i in indexes),e) for v,e in members}


@lru_cache(None)
def best(members):
    if len(set(e for _,e in members))==1:
        return 0,-1
    answers=[]
    for j in range(6):
        parts=[frozenset((v,e) for v,e in members if v[j]==b) for b in (True,False)]
        if all(parts):
            answers.append((1+max(best(part)[0] for part in parts),j))
    if not answers:
        raise ValueError('insufficient facts')
    return min(answers)


def follow(members,f):
    length=0
    while True:
        _,j=best(members)
        if j<0:
            return length,next(iter(members))[1]
        members=frozenset((v,e) for v,e in members if v[j]==f[j])
        length+=1


def fixed(members):
    for d in range(7):
        for subset in combinations(range(6),d):
            out=states(members,subset)
            if len({v for v,e in out})==len(out):
                return subset
    raise ValueError('insufficient facts')


def build():
    audit.frozen()
    m=audit.ROOT/'addendum.sha256'
    audit.require(hashlib.sha256(m.read_bytes()).hexdigest()==
                  (audit.ROOT/'added.txt').read_text().splitlines()[1].split()[0],'addendum')
    for line in m.read_text().splitlines():
        digest,name=line.split('  ',1)
        audit.require(hashlib.sha256((audit.ROOT/name).read_bytes()).hexdigest()==digest,name)
    out=[]
    for rule in ('bucket','order','boundary','both'):
        logs=defaultdict(list)
        for t in permutations(range(1,10),3):
            logs[audit.observe(t,rule)].append((facts(t),audit.actual(t)))
        for key,cases in sorted(logs.items()):
            members=frozenset(cases)
            d,j=best(members)
            const=fixed(members)
            values=[]
            for f,e in cases:
                length,identified=follow(members,f)
                audit.require(identified==e,'decision')
                values.append(length)
            audit.require(max(values)==d,'depth')
            out.append(dict(rule=rule,log=key,histories=len(cases),depth=d,
                         first=QUESTIONS[j] if d else '',actual_queries=sum(values),
                         fixed_depth=len(const),fixed_queries=len(const)*len(values),
                         fixed_set=' '.join(QUESTIONS[i] for i in const)))
    return out


def generate(path):
    out=build()
    with path.open('x',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(out[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(out)


if __name__=='__main__':
    if (len(sys.argv)!=2 or audit.Path(sys.argv[1]).name!=sys.argv[1]
            or not sys.argv[1].endswith('.csv')):
        sys.exit('Supply a new local CSV name.')
    generate(audit.ROOT/sys.argv[1])
