"""Price and performance with explicit missing-record credit."""
from fractions import Fraction as F
from itertools import product
from common import data,control,export

RAW = data('SC-04/bids')
KEYS = 'months floor_pct credit_a_pct credit_b_pct weight'


def history(months):
    result = {}
    for v in 'ABC':
        source = [r for r in RAW if r['vendor']==v and int(r['month'])>12-months]
        prices = set(int(r['unit_usd']) for r in source)
        if len(prices)!=1 or len(source)!=months:
            raise ValueError('Unexpected contract history')
        result[v] = (prices.pop(),*(sum(int(r[k]) for r in source) for k in ('ordered','on_time','unknown')))
    return result


def rank(hist,floor,weight,credit=(0,0),exclude=False):
    cheapest = min(r[0] for r in hist.values())
    rows = []
    for v,(price,n,on,missing) in hist.items():
        extra = dict(zip('AB',credit)).get(v,0)
        if extra<0 or extra>missing or (exclude and extra):
            raise ValueError('Invalid credit')
        cost = F(100*cheapest,price)
        rate = F(100*(on+extra),n-exclude*missing)
        score = (cost+rate*F(weight))/(1+F(weight))
        rows.append((v,price,n,on,missing,cost,rate,score,int(rate>=floor)))
    eligible = sorted((r for r in rows if r[-1]),key=lambda r:(-r[-2],r[1],r[0]))
    return (eligible[0][0] if eligible else 'none'),len(eligible),rows


def replay():
    scores,logs = [],[]
    for m,e,f,w in product((12,3),(0,1),(85,95,100),(1,2,.5)):
        k = f'{m}-{e}-{f}-{w}'
        winner,n,rows = rank(history(m),f,w,exclude=e)
        scores.append((k,('none','A','B','C').index(winner),n,*(r[-2] for r in rows)))
        logs.extend((k,*r) for r in rows)
    return [control('SC-04',scores),control('scorecard',logs)]


def run(out):
    cases,card,support = [],[],[]
    for m,floor in product((12,3),(85,95,100)):
        h = history(m)
        na,nb = h['A'][3],h['B'][3]
        for a,b,w in product((0,50,100),(0,50,100),(1,2)):
            cr = (F(a*na,100),F(b*nb,100))
            winner,n,rows = rank(h,floor,w,cr)
            k = m,floor,a,b,w
            cases.append((*k,winner,n,*(r[6] for r in rows),*(r[7] for r in rows)))
            for r in rows:
                v,price,total,on,missing,points,delivery,score,qualified = r
                card.append((*k,v,price,total,on,total-on-missing,missing,
                             dict(zip('AB',cr)).get(v,0),delivery,delivery-floor,
                             points,score,qualified,int(v==winner)))
        for w in (1,2):
            bins = {v:[] for v in ('A','B','C','none')}
            for aa,bb in product(range(na+1),range(nb+1)):
                win,_,_ = rank(h,floor,w,(aa,bb))
                bins[win].append((aa,bb))
            for v,counts in bins.items():
                support.append((m,floor,w,v,(na+1)*(nb+1),len(counts),*(counts[0] if counts else ('',''))))
    export(out,'SC-04',KEYS+' winner eligible rate_A rate_B rate_C score_A score_B score_C',cases)
    export(out,'scorecard',KEYS+' vendor unit_usd ordered timely late unknown credited rate_pct margin_pp price_points score qualified leads',card)
    export(out,'support','months floor_pct weight outcome combinations leading_combinations first_a first_b',support)
