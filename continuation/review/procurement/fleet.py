"""Exact discounted costs, with one retain-or-replace choice per cart."""
from fractions import Fraction as F
from itertools import product
from common import data,control,export


CARTS = {r['cart']:int(r['age']) for r in data('SC-03/fleet')}
COST = {int(r['age']):tuple(map(int,list(r.values())[1:])) for r in data('SC-03/costs')}
PRICE = sum(map(int,data('SC-03/terms')[0].values()))
KEYS = 'annual_usd total_usd hour_usd install_h'


def ledger(cart,when,hour,install,rate=5):
    factor = F(100,100+rate)
    for y in range(1,6):
        age = (y-when) if when and y>=when else (CARTS[cart]+y-1)
        paid = PRICE * (when==y)
        repairs,down,_ = COST[age]
        outage = install * (when==y)
        resale = COST[age+1][-1] if y==5 else 0
        pv = factor**(y-1)*paid + factor**y*(repairs+(down+outage)*hour-resale)
        yield (cart,y,age,paid,repairs,down,outage,resale,pv)


def replay():
    scores,log = [],[]
    for rate,hour,cap in product((5,0),(60,0),(26000,22000)):
        block = []
        for y in range(6):
            k = f'{rate}-{hour}-{cap}-{y}'
            rows = [r for c in CARTS for r in ledger(c,y,hour,0,rate)]
            log.extend((k,*r[:6],*r[7:]) for r in rows)
            pv,h,paid = (sum(r[i] for r in rows) for i in (-1,5,3))
            block.append((k,pv,h,paid,int(paid<=cap)))
        choice = min((b for b in block if b[-1]),key=lambda b:b[1])
        scores.extend((*r,int(r==choice)) for r in block)
    return [control('SC-03',scores),control('lifecycle',log)]


def optimize(annual,total,hour,install,carts=None):
    # Scale exact dollar costs to whole multiples of 1/21**5.
    scale = 21**5
    active = {(0,)*5:(0,())}
    for c in (CARTS if carts is None else carts):
        costs = [sum(r[-1] for r in ledger(c,y,hour,install))*scale for y in range(6)]
        if any(p.denominator!=1 for p in costs):
            raise ValueError('Incorrect scale')
        choices = {}
        for counts,(cost,prefix) in active.items():
            slots = sum(counts)
            for y,price in enumerate(costs):
                if y and (counts[y-1]>=annual//PRICE or slots>=total//PRICE):
                    continue
                new = counts if not y else counts[:y-1]+(counts[y-1]+1,)+counts[y:]
                candidate = (cost+price.numerator,prefix+(y,))
                if new not in choices or candidate<choices[new]:
                    choices[new] = candidate
        active = choices
    best,plan = min(active.values())
    return F(best,scale),plan


def run(out):
    cases,schedule,details = [],[],[]
    for k in product((3000,6000,12000),(12000,18000,24000),(0,60),(0,8,24)):
        annual,total,hour,install = k
        pv,plan = optimize(*k)
        ref = sum(r[-1] for c in CARTS for r in ledger(c,0,hour,0))
        rows = [r for c,when in zip(CARTS,plan) for r in ledger(c,when,hour,install)]
        paid,down,outages = (sum(r[i] for r in rows) for i in (3,5,6))
        cases.append((*k,pv,ref-pv,paid,total-paid,down+outages,outages,*plan))
        details.extend((*k,*r) for r in rows)
        for year in range(1,6):
            due = [r for r in rows if r[1]==year]
            names = ''.join(r[0] for r in due if r[3]) or 'none'
            spending = sum(r[3] for r in due)
            schedule.append((*k,year,names,spending,annual-spending,*[sum(r[i] for r in due) for i in range(4,9)]))
    export(out,'SC-03',KEYS+' cost_pv_usd below_keep_usd capital_usd unused_usd lost_h commissioning_h A B C D E F G H',cases)
    columns = ' repairs_usd service_h commissioning_h resale_usd pv_usd'
    export(out,'schedule',KEYS+' year carts capital_usd annual_unused_usd'+columns,schedule)
    export(out,'lifecycle',KEYS+' cart year start_age capital_usd'+columns,details)
