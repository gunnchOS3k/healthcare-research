"""Private G20 aggregate audit. See attribution.md for source locators and rights."""
import csv
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction as F
import hashlib
from math import comb
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parent

def load():
    for row in (ROOT/'inputs.sha256').read_text().splitlines():
        sha,name=row.split('  ',1)
        if hashlib.sha256((ROOT/name).read_bytes()).hexdigest()!=sha:
            raise ValueError(name)
    with (ROOT/'counts.csv').open(newline='') as f:
        items=list(csv.DictReader(f))
    if [int(r['figure3_row']) for r in items]!=list(range(1,9)):
        raise ValueError('unexpected study list')
    pairs=[(int(r['successful']),int(r['scope'])) for r in items]
    if any(s<0 or n<1 or s>n for s,n in pairs):
        raise ValueError('impossible count')
    return pairs

def pct(f,precision='0.01'):
    return str((Decimal(f.numerator)*100/Decimal(f.denominator)).quantize(Decimal(precision),rounding=ROUND_HALF_UP))

def metric(label,num,den):
    q=F(num,den)
    return dict(metric=label,numerator=num,denominator=den,exact=str(q),percent=pct(q))

def selection(pairs,k):
    eligible=[(s,n) for s,n in pairs if n>=k]
    if not eligible or k<1:
        raise ValueError('no eligible set')
    ways=[(comb(s,k),comb(n,k)) for s,n in eligible]
    equal=sum(F(a,b) for a,b in ways)/len(ways)
    pooled=F(sum(a for a,b in ways),sum(b for a,b in ways))
    low=sum(s==n for s,n in eligible)
    high=sum(s>=k for s,n in eligible)
    return dict(required=k,eligible=len(ways),outside_scope=len(pairs)-len(ways),guaranteed=low,
        possible=high,lower_pct=pct(F(low,len(ways))),upper_pct=pct(F(high,len(ways))),
        equal_study_fraction=str(equal),equal_study_pct=pct(equal),
        successful_sets=sum(a for a,b in ways),total_sets=sum(b for a,b in ways),
        each_set_fraction=str(pooled),each_set_pct=pct(pooled))

def seibold():
    # 2021 Results §"Do we receive ...", contact paragraph and Table 4 (journal PDF page 8).
    # A follow-up query differs from the initial eligibility contact.
    full={10,12,15,16,17,19}  # model computable yes AND same interpretation yes
    no_query={10,19}
    first_pass=14
    excluded=2+1
    n=first_pass-excluded
    partial=2
    return [metric('included_from_search',n,57),
            metric('full',len(full),n),metric('partial',partial,n),
            metric('unsuccessful',n-len(full)-partial,n),
            metric('full_or_partial',len(full)+partial,n),
            metric('queried_during_rebuild',n-len(no_query),n),
            metric('full_and_no_followup_query',len(full & no_query),n),
            metric('full_and_query',len(full-no_query),n)]

def build(out):
    pairs=load()
    tables={
        'heather':[metric('all_scoped_items',sum(s==n for s,n in pairs),len(pairs)),
                   metric('any_scoped_item',sum(s>0 for s,n in pairs),len(pairs)),
                   metric('items_pooled',sum(s for s,n in pairs),sum(n for s,n in pairs))],
        'requirements':[selection(pairs,k) for k in (1,2)],
        'seibold':seibold()}
    out.mkdir(parents=True,exist_ok=True)
    for name,rows in tables.items():
        with (out/(name+'.csv')).open('w',newline='',encoding='utf8') as f:
            writer=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)

if __name__=='__main__':
    build(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'results')
