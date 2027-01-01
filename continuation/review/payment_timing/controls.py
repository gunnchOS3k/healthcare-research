"""Read-only recheck of fictional prior results without importing either original implementation."""
import csv
from decimal import Decimal
from hashlib import sha256
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[2] / 'projects' / 'VC-01'
HIST = HERE.parents[1] / 'extensions' / 'people'
OPEN = 3000000


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def read(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


def service(rows):
    keys = ['month','members','visits','process_pct','outside_dollars']
    check(len(rows) == 12, 'Month count')
    records = []
    for m, row in enumerate(rows,1):
        check(list(row) == keys and all(v and v.isdigit() for v in row.values()), 'Invalid service record')
        i, members, visits, process, outside = map(int,row.values())
        check(i == m and members > 0 and process <= 100, 'Invalid sequence or process')
        records.append((members, visits, process, outside))
    return records


def flows(records, plan='linked', share=50, scale=100, delta=0, collection=100, downside=None):
    check(plan in ('linked','visit'), 'Unknown plan')
    expenses, payments = [], []
    for members, visits, process, _ in records:
        visits += delta
        check(visits >= 0, 'Negative visits')
        expenses.append((6000 + 75*visits)*100)
        amount = 14000*visits if plan == 'visit' else members*(1456 if process >= 90 else 1344)
        payments.append((amount * collection + 50)//100)
    gap = sum(1000*m - scale*s for m, _, _, s in records)
    fraction = share if gap >= 0 or downside is None else downside
    adjustment = (1 if gap >= 0 else -1)*((abs(gap)*fraction+50)//100)
    return payments, expenses, adjustment if plan == 'linked' else 0


def check_money(row, **fields):
    for k, v in fields.items():
        check(Decimal(row[k])*100 == v, 'Historical amount differs ' + k)


def cumulative(pay, cost, adj, lag, settle, month):
    return sum(pay[:max(0,month-lag)]) - sum(cost[:month]) + (adj if month >= settle else 0)


def reconcile():
    for line in (HERE/'design.sha256').read_text().splitlines():
        digest, path = line.split()
        check(sha256((HERE/path).read_bytes()).hexdigest() == digest, 'Input differs ' + path)
    records = service(read(PROJECT/'months.csv'))
    summaries = read(PROJECT/'results'/'summary.csv')
    ledger = read(PROJECT/'results'/'cash.csv')
    check(len(summaries) == 28 and len(ledger) == 448, 'Control rows missing')
    ids = []
    for block,row in enumerate(summaries):
        plan = row['plan']
        lag, share, scale = [int(row[k]) for k in ('lag','share_pct','outside_pct')]
        ids.append((plan,lag,share,scale))
        pay, cost, adj = flows(records,plan,share,scale)
        settle = 13+lag
        closes = []
        for m, r in enumerate(ledger[16*block:16*(block+1)],1):
            check(int(r['month'])==m and all(row[k]==r[k] for k in ('plan','lag','share_pct','outside_pct')),
                  'Historical keys differ')
            ordinary = pay[m-1] if m<=12 else 0
            expense = cost[m-1] if m<=12 else 0
            received = pay[m-lag-1] if 1<=m-lag<=12 else 0
            earned = adj if m==12 else 0
            paid = adj if m==settle else 0
            pending = sum(pay[:m])-sum(pay[:max(0,m-lag)])+(adj if 12<=m<settle else 0)
            close = OPEN+cumulative(pay,cost,adj,lag,settle,m)
            check_money(r,ordinary=ordinary,cost=expense,ordinary_paid=received,adj_earned=earned,
                        adj_paid=paid,net_earned=ordinary+earned-expense,pending=pending,closing=close)
            closes.append(close)
        revenue, expense = sum(pay)+adj, sum(cost)
        margin = revenue-expense
        check_money(row,ordinary=sum(pay),adjustment=adj,revenue=revenue,cost=expense,margin=margin,
                    close12=closes[11],pending12=OPEN+margin-closes[11],low_cash=min(closes),close16=closes[-1])
        check(int(row['low_month']) == closes.index(min(closes))+1 and
              float(row['margin_pct']) == round(100*margin/revenue,6), 'Historical summary mismatch')
    check(len(set(ids))==28, 'Repeated control')
    prior = read(HIST/'results'/'VC-01.csv')
    check(len(prior)==162 and prior==read(HERE.parents[1]/'labs'/'VC-01'/'comparison.csv'), 'Lab mismatch')
    grid = product((0,-20,20),(100,90,0),(4,12),(50,0,100),(100,120,200))
    for r, (delta,collection,lag,down,scale) in zip(prior, grid):
        label = f'visits {delta:+d} pay {collection}% lag {lag} downside {down}% outside {scale}%'
        check(label == r['setting'], 'Extension setting')
        for plan, normal in [('visit',1),('linked',3)]:
            p,c,a = flows(records, plan,50,scale,delta,collection,down)
            closes = [OPEN+cumulative(p,c,a,normal,12+lag,m) for m in range(1,25)]
            check_money(r, **{f'{plan}_net_usd':closes[-1]-OPEN, f'{plan}_low_usd':min(closes),
                              f'{plan}_m16_usd':closes[15]})
            if plan=='linked':
                check_money(r, settlement_usd=a)
    return records


if __name__ == '__main__':
    reconcile()
    print('Matched 28 summaries, 448 monthly records, 162 extension settings and their practice copy')
