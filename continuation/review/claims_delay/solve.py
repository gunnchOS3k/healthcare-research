"""Finite, exact disclosure sets for the fictional VC-01 provider. No external calls."""
import csv
from dataclasses import dataclass
from hashlib import sha256
from itertools import combinations, accumulate
from math import comb
from pathlib import Path
from argparse import ArgumentParser

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parents[2] / "projects/VC-01"
OPENING = 3000000
DATES = (1, 2, 4, 5, 7, 8, 10, 11)
LEVELS = ("counts","amounts","year","quarters")
ORDERS = ("any","ordered")
LAGS = (0,1,3)


def check_freeze():
    for line in (HERE/"freeze.sha256").read_text().splitlines():
        expected, name = line.split("  ", 1)
        if sha256((HERE/name).read_bytes()).hexdigest() != expected:
            raise ValueError(f"Review changed file {name}")


def records(path):
    with path.open(encoding="utf8",newline="") as inp:
        return list(csv.DictReader(inp))


def source():
    rows = [tuple(map(int,r.values())) for r in records(ORIGINAL/"months.csv")]
    if [x[0] for x in rows] != list(range(1,13)):
        raise ValueError("The input requires one ordered row per service month")
    fees = tuple(14*m*(104 if p>=90 else 96) for _,m,_,p,_ in rows)
    costs = tuple(600000+7500*v for _,_,v,_,_ in rows)+(0,)*4
    settlement = sum(50*(10*m-x) for _,m,_,_,x in rows)
    return fees,costs,settlement


def dollars(cents):
    return ("-" if cents<0 else "")+f"{abs(cents)//100}.{abs(cents)%100:02}"


def words(count):
    """Distinct words of the prescribed makeup. Never construct duplicate permutations."""
    for zero in combinations(range(12),count[0]):
        rest = tuple(i for i in range(12) if i not in zero)
        for one in combinations(rest,count[1]):
            lag = [3]*12
            for i in zero:
                lag[i]=0
            for i in one:
                lag[i]=1
            yield lag


@dataclass(frozen=True,slots=True)
class State:
    word:str
    bins:tuple
    cash:tuple
    low:int
    ordered:bool


def collect(lag, fees, costs, settlement):
    incoming = [0]*16
    totals = [0]*4
    prior = -1
    ordered = True
    for i,d in enumerate(lag):
        dest = i+d
        if dest < prior:
            ordered = False
        prior = dest
        incoming[dest] += fees[i]
        totals[d] += fees[i]
    incoming[-1] += settlement
    cash = tuple(accumulate([a-b for a,b in zip(incoming,costs)],initial=OPENING))[1:]
    return State(''.join(map(str,lag)),(totals[0],totals[1],totals[3]),cash,min(cash),ordered)


def disclosed(x,level):
    if level=="counts":
        return ()
    if level=="amounts":
        return x.bins
    if level=="year":
        return x.bins+(x.cash[11],)
    return x.bins+x.cash[2:12:3]


def date_label(mask):
    return ' '.join('M'+str(m) for j,m in enumerate(DATES) if mask & (1<<j)) or 'none'


class Bounds:
    def __init__(self):
        self.histories = self.groups = self.mixed_groups = self.mixed_words = 0
        self.min_width = self.year_width = 0
        self.choice = None
        self.examples = None

    def add(self,bucket):
        n = len(bucket)
        self.histories += n
        self.groups += 1
        lo = min(bucket,key=lambda x:(x.low,x.word))
        hi = min(bucket,key=lambda x:(-x.low,x.word))
        spread = hi.low-lo.low
        ambiguous = lo.low < 0 <= hi.low
        if ambiguous:
            self.mixed_groups += 1
            self.mixed_words += n
        self.min_width = max(self.min_width,spread)
        y = [x.cash[11] for x in bucket]
        self.year_width = max(self.year_width,max(y)-min(y))
        rank = (not ambiguous,-spread,lo.word,hi.word)
        if self.choice is None or rank < self.choice:
            self.choice = rank
            self.examples = lo,hi,n
        return ambiguous

    def report(self,order,level):
        lo,hi,n = self.examples
        return dict(order=order,disclosure=level,schedules=self.histories,groups=self.groups,
                    ambiguous_groups=self.mixed_groups,schedules_in_ambiguous_groups=self.mixed_words,
                    widest_minimum_usd=dollars(self.min_width),widest_close12_usd=dollars(self.year_width),
                    example_group_size=n,example_crosses_zero=int(not self.choice[0]),
                    lower_word='L'+lo.word,upper_word='L'+hi.word,
                    lower_minimum_usd=dollars(lo.low),upper_minimum_usd=dollars(hi.low))


def record_differences(bucket,certificates):
    for x in bucket:
        if x.low>=0:
            continue
        for y in bucket:
            if y.low<0:
                continue
            mask = sum(1<<i for i,m in enumerate(DATES) if x.cash[m-1]!=y.cash[m-1])
            if mask==0:
                raise ArithmeticError("Equal service closes cannot have opposite signs after positive runoff")
            if mask not in certificates or (x.word,y.word)<certificates[mask]:
                certificates[mask] = (x.word,y.word)


def group_histogram(count,order,items,report,certificates):
    for level in LEVELS:
        groups={}
        for x in items:
            groups.setdefault(disclosed(x,level),[]).append(x)
        for bucket in groups.values():
            mixed=report[order,level].add(bucket)
            if mixed and level=="quarters":
                record_differences(bucket,certificates[order])
    low = min(x.low for x in items)
    high = max(x.low for x in items)
    return dict(order=order,n0=count[0],n1=count[1],n3=count[2],schedules=len(items),
                low_minimum_usd=dollars(low),high_minimum_usd=dollars(high),
                low_close12_usd=dollars(min(x.cash[11] for x in items)),
                high_close12_usd=dollars(max(x.cash[11] for x in items)),
                crosses_zero=int(low<0<=high))


def monthly(order,level,name,x,fees,costs,settlement):
    lag = list(map(int,x.word))
    previous = OPENING
    for i,close in enumerate(x.cash):
        batches = [j for j,d in enumerate(lag) if j+d==i]
        paid = sum(fees[j] for j in batches)
        transfer = settlement if i==15 else 0
        if close!=previous+paid+transfer-costs[i]:
            raise ArithmeticError("Transfer mismatch")
        yield dict(order=order,disclosure=level,endpoint=name,word='L'+x.word,month=i+1,
                   paid_service_months=' '.join('M'+str(j+1) for j in batches) or 'none',
                   opening_usd=dollars(previous),ordinary_paid_usd=dollars(paid),settlement_paid_usd=dollars(transfer),
                   expense_usd=dollars(costs[i]),close_usd=dollars(close),
                   minimum_usd=dollars(x.low),lag0_usd=dollars(x.bins[0]),lag1_usd=dollars(x.bins[1]),lag3_usd=dollars(x.bins[2]))
        previous = close


def all_tables():
    check_freeze()
    params=source()
    report={(order,level):Bounds() for order in ORDERS for level in LEVELS}
    certificates={order:{} for order in ORDERS}
    tables={k:[] for k in ('bounds','summary','paths','differences','subsets','minimum')}
    for n0 in range(13):
        for n1 in range(13-n0):
            count=(n0,n1,12-n0-n1)
            pool=[collect(word,*params) for word in words(count)]
            if len(pool)!=comb(12,n0)*comb(12-n0,n1):
                raise ArithmeticError("Incomplete profile")
            for order,items in [('any',pool),('ordered',[x for x in pool if x.ordered])]:
                tables['bounds'].append(group_histogram(count,order,items,report,certificates))
    for (order,level),stats in report.items():
        tables['summary'].append(stats.report(order,level))
        for name,x in zip(('lower','upper'),stats.examples):
            tables['paths'].extend(monthly(order,level,name,x,*params))
    for order,certs in certificates.items():
        for mask,(bad,good) in sorted(certs.items()):
            tables['differences'].append(dict(order=order,distinct_dates=date_label(mask),
                below_word='L'+bad,nonnegative_word='L'+good))
        rows=[]
        for subset in range(256):
            missed=sum((mask&subset)==0 for mask in certs)
            rows.append(dict(order=order,months=date_label(subset),size=subset.bit_count(),
                             unresolved_patterns=missed,sufficient=int(missed==0)))
        rows.sort(key=lambda x:(x['size'],x['months']))
        tables['subsets'].extend(rows)
        shortest = min(r['size'] for r in rows if r['sufficient'])
        tables['minimum'].extend(r for r in rows if r['sufficient'] and r['size']==shortest)
    return tables


def write_tables(out):
    if out.exists():
        raise FileExistsError("Choose a fresh output directory.")
    tables=all_tables()
    out.mkdir()
    for name,rows in tables.items():
        with (out/(name+'.csv')).open('x',encoding='utf8',newline='') as f:
            cols = rows[0].keys() if rows else ['order','distinct_dates','below_word','nonnegative_word']
            writer=csv.DictWriter(f,fieldnames=cols,lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)
        print(name,len(rows))


if __name__=='__main__':
    arg=ArgumentParser()
    arg.add_argument('out',type=Path,help='new local result folder')
    write_tables(arg.parse_args().out)
