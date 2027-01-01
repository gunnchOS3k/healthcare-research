"""HF-03. All statuses at claim age 60 include the last eligible service day."""
from collections import Counter
import itertools
from typing import NamedTuple
from common import read,check,save

KEY = 'slots priority filing_days payment_lag '
GROUPS = ['coding','documents','eligibility']


class Claim(NamedTuple):
    code: str
    day: int
    group: str
    amount: int
    delay: int
    success: int


class Event(NamedTuple):
    claim: Claim
    filed: int
    decision: int
    paid: int
    status: str


def inputs():
    raw = read('HF-03/inputs/denied.csv')
    rows = [Claim(x['claim'],int(x['day']),x['group'],int(x['amount']),int(x['delay']),
                  int(x['success'])) for x in raw]
    if (len(rows)!=360 or len({r.code for r in rows})!=360 or
            any(r.group not in GROUPS or min(r.amount,r.delay,r.day)<1 or
                r.success not in (0,1) for r in rows)):
        raise ValueError('Invalid claim inventory')
    return rows


def schedule(data,slots,policy,limit,lag):
    if slots<1 or policy not in ('old','value','guard') or (limit is not None and not 0<=limit<=60):
        raise ValueError('Bad filing terms')
    if limit is None and policy=='guard':
        raise ValueError('Guard requires a cutoff')
    future = sorted(data,key=lambda x:x.day,reverse=True)
    pending = []
    events = []
    day = 0
    while future or pending:
        day += 1
        while future and future[-1].day<=day:
            pending.append(future.pop())
        def order(x):
            if policy=='old':
                return (x.day,x.code)
            if policy=='guard' and x.day+limit-day<=2:
                return (0,x.day,-x.amount,x.code)
            return (1,0,-x.amount,x.code)
        pending.sort(key=order)
        for x in pending[:slots]:
            decision = day+x.delay
            paid = decision+lag if x.success else 0
            horizon = x.day+60
            status = ('unfiled' if day>horizon else 'pending' if decision>horizon
                      else 'failure' if not x.success else 'due' if paid>horizon else 'paid')
            events.append(Event(x,day,decision,paid,status))
        remain = []
        for x in pending[slots:]:
            if limit is not None and x.day+limit==day:
                events.append(Event(x,0,0,0,'expired'))
            else:
                remain.append(x)
        pending = remain
    if len(events)!=len(data):
        raise ArithmeticError('Missing decision')
    return events


def summarize(events):
    aging = []
    for group in GROUPS:
        claims = [e for e in events if e.claim.group==group]
        money = Counter()
        for e in claims:
            money[e.status] += e.claim.amount
        total = sum(x.claim.amount for x in claims)
        paid = money['paid']
        buckets = tuple(money[k] for k in ('expired','pending','due','failure','paid'))
        if sum(buckets)+money['unfiled']!=total:
            raise ArithmeticError('Waterfall')
        aging.append((group,total,*buckets,total-paid))
    by_age = [sum(x.claim.amount for x in events if x.paid and x.paid<=x.claim.day+a)
              for a in (30,60,90)]
    final = sum(x.claim.amount for x in events if x.paid)
    day90 = sum(x.claim.amount for x in events if 0<x.paid<=90)
    return (sum(x.claim.amount for x in events),*by_age,*(x[-1] for x in aging),day90,final),aging


def controls(data):
    trace = {(x['setting'],x['claim']):x for x in read('results/trace.csv')}
    controls = []
    for r in read('results/HF-03.csv'):
        label = r['setting']
        slots,rule,lag = label.split('-')
        events = schedule(data,int(slots),rule,None,int(lag))
        for x in events:
            a = x.claim
            row = trace.pop((label,a.code))
            check(list(row.values())[2:],(a.group,a.amount,a.day,x.filed,x.decision,x.paid,x.status))
        values,_ = summarize(events)
        check(list(r.values())[1:],values)
        controls.append((label,*values))
    if trace or len(controls)!=8:
        raise ArithmeticError('Incomplete HF-03 controls')
    return controls


def run(out,data):
    summary,waterfall,ledger = [],[],[]
    potential = sum(x.amount for x in data if x.success)
    for key in itertools.product((3,5),('old','value','guard'),(14,30,60),(7,30)):
        events = schedule(data,*key)
        totals,groups = summarize(events)
        top = min(groups,key=lambda x:(-x[-1],x[0]))[0]
        expired = [x for x in events if x.status=='expired']
        foregone = sum(x.claim.amount for x in expired if x.claim.success)
        if totals[-1]+foregone!=potential or any(x.status=='unfiled' for x in events):
            raise ArithmeticError('Final cash')
        summary.append((*key,*totals,len(expired),sum(x.claim.amount for x in expired),foregone,top))
        waterfall.extend((*key,*x) for x in groups)
        if key[0]==3 and key[2:]==(30,7):
            for e in sorted(events,key=lambda x:x.claim.code):
                a = e.claim
                ledger.append((*key,a.code,a.day,a.group,a.amount,a.day+30,e.filed,e.decision,
                               e.paid,e.status))
    save(out,'HF-03.csv',KEY+'denied paid_age30 paid_age60 paid_age90 coding_unpaid60 '
         'documents_unpaid60 eligibility_unpaid60 cash_day90 final_cash expired_count '
         'expired_usd foregone_usd largest_unpaid',summary)
    save(out,'waterfall.csv',KEY+'category denied expired pending due failure paid unpaid',waterfall)
    save(out,'claims_example.csv',KEY+'claim day category usd last_filing filed decision paid status60',ledger)
