"""Safety stock, standing split and flagged-day option on fictional orders."""
from collections import Counter
from itertools import product
from common import data, control, export

ORDERS = [tuple(map(int,r.values())) for r in data('SC-02/orders')]
KEYS = 'delay_days shared plan units_b'


def ledger(delay, shared, plan, units):
    if [d for d,*_ in ORDERS] != list(range(1,85)) or not 0 <= units <= 70:
        raise ValueError('Bad schedule')
    receipts = Counter()
    manifests = []
    for d,_,due,flag in ORDERS:
        if not due:
            continue
        b = units if flag or plan=='standing' else 0
        lag = 0 if plan=='standing' else int(plan[6:])
        a_day = d + delay * flag
        b_day = d + max(lag, delay * flag * shared) if b else 0
        receipts[a_day] += due-b
        if b:
            receipts[b_day] += b
        manifests.append((d,flag,due-b,a_day,b,b_day,10*(due-b),12*b,50*bool(b)))
    stock, pending = 20,0
    daily = []
    for d,need,due,_ in ORDERS:
        received = receipts[d]
        pending += due - received
        stock += received
        lost = max(need-stock,0)
        stock = max(stock-need,0)
        daily.append((d,received,need,need-lost,lost,stock,pending))
    return daily,manifests


def summary(rows):
    return sum(r[4]>0 for r in rows),sum(r[4] for r in rows)


def replay():
    scores,logs = [],[]
    for delay,shared,units in product((7,3,14),(0,1),(0,20,35)):
        key = f'{delay}-{shared}-{units}'
        daily,orders = ledger(delay,shared,'standing',units)
        days,lost = summary(daily)
        if not units:
            base = days
        price = sum(sum(o[-3:]) for o in orders)
        scores.append((key,days,base-days,lost,price,price-8400,int(price<=9400),*daily[-1][-2:]))
        logs.extend((key,*r) for r in daily)
    return [control('SC-02',scores),control('inventory',logs)]


def run(out):
    cases,order_log = [],[]
    for k in product((3,7,14),(0,1),('standing','option0','option3','option7'),range(0,36,5)):
        rows,orders = ledger(*k)
        days,lost = summary(rows)
        if k[-1]==0:
            ref_days,ref_lost = days,lost
        a,b,fees = (sum(r[i] for r in orders) for i in (-3,-2,-1))
        spent = a+b+fees
        cases.append((*k,days,ref_days-days,lost,ref_lost-lost,*rows[-1][-2:],
                      a,b,fees,spent,spent-8400,9400-spent,int(spent<=9400)))
        order_log.extend((*k,*o) for o in orders)
    export(out,'SC-02',KEYS+' shortage_days avoided_days lost_units avoided_units closing pending a_usd b_usd fees_usd committed_usd extra_usd headroom_usd fits',cases)
    export(out,'budget',KEYS+' order_day flagged a_units a_day b_units b_day a_usd b_usd fee_usd',order_log)
