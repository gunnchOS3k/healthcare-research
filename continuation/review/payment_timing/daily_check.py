"""Independent 720-day reconstruction of the fictional primary model. No imports from controls or timing."""
from collections import defaultdict
import csv
from decimal import Decimal
from itertools import accumulate
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def rows(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


def cents(v):
    scaled = Decimal(v)*100
    if scaled != int(scaled):
        raise ValueError('Sub-cent value')
    return int(scaled)


def date(day):
    return f'M{1+day//30:02d}D{1+day%30:02d}'


def check(ok, what):
    if not ok:
        raise ValueError(str(what))


def primary(r):
    return (r['plan'],r['lag'],r['outside_pct'],r['settlement_month'],r['settlement_day']) == (
        'linked','2','100','16','28')


def verify():
    svc = rows(ROOT.parents[2]/'projects'/'VC-01'/'months.csv')
    spending = [0]*720
    spending[0] = 30000*100
    checks = []
    for i,r in enumerate(svc):
        cost = (6000+75*int(r['visits']))*100
        spending[i*30+9] -= cost//2
        spending[i*30+24] -= (cost+1)//2
        factor = Decimal('1.04') if int(r['process_pct'])>=90 else Decimal('0.96')
        checks.append(cents(14*int(r['members'])*factor))
    sharing = sum(10*int(r['members'])-int(r['outside_dollars']) for r in svc)
    spending[15*30+27] += 50*sharing
    monthly = [cents(r['common_close']) for r in rows(ROOT/'tables'/'month_ends.csv') if primary(r)]
    stored = rows(ROOT/'tables'/'primary.csv')
    reference = {r['early_ids']:r for r in stored}
    check(len(reference)==len(stored)==4096, 'Subset duplication')
    pool = defaultdict(list)
    for mask in range(1<<12):
        subset = tuple(i+1 for i in range(12) if mask & (1<<i))
        ledger = spending.copy()
        for i, invoice in enumerate(checks):
            offset = 4 if i+1 in subset else 27
            ledger[30*(i+2)+offset] += invoice
        cash = list(accumulate(ledger))
        check(cash[29::30]==monthly and cash[-1]==4013120,subset)
        least = min(cash)
        neg = [i for i,x in enumerate(cash) if x<0]
        reserve = max(0,-least)
        day_sum = -sum(cash[i] for i in neg)
        name = ' '.join(str(x) for x in subset) or 'none'
        found = reference[name]
        check(int(found['k'])==len(subset) and cents(found['extra_opening'])==reserve and
              cents(found['minimum'])==least and int(found['negative_days'])==len(neg) and
              int(found['hidden_days'])==sum(monthly[i//30]>=0 for i in neg) and
              found['earliest_negative']==(date(neg[0]) if neg else '') and
              found['first_low']==date(cash.index(least)) and cents(found['shortfall_unit_days'])==day_sum, name)
        pool[len(subset)].append((reserve,day_sum,subset,name,len(neg)))
    frontier = [r for r in rows(ROOT/'tables'/'frontier.csv') if primary(r)]
    for row in frontier:
        k = int(row['k'])
        scores = pool[k]
        best = min(scores)
        worst = max(scores,key=lambda x:(x[0],x[1],tuple(-n for n in x[2])))
        check(int(row['subsets'])==len(scores) and int(row['nonnegative'])==sum(x[0]==0 for x in scores),k)
        for label, score in [('best',best),('worst',worst)]:
            check(cents(row[label+'_extra'])==score[0] and cents(row[label+'_unit_days'])==score[1]
                  and row[label+'_ids']==score[3],k)
        check(cents(row['first_k_extra'])==scores[0][0] and cents(row['first_k_unit_days'])==scores[0][1]
              and int(row['best_days'])==best[4],k)
    return len(reference),len(reference)*720,len(frontier)


if __name__=='__main__':
    print('Daily replay matched primary calendars, daily balances evaluated and frontier rows', *verify())
