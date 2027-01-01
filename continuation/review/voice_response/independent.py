"""Independent optimization checks from historical rows, without importing the extension models."""
import csv
from collections import defaultdict
from functools import lru_cache
from itertools import product
from math import lcm
from fractions import Fraction as F
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parents[1]


def rows(p):
    with p.open(newline='') as f:
        return list(csv.DictReader(f))


def check(test,reason):
    if not test:
        raise ValueError(reason)


def survey_bound():
    # Dynamic programming over whole cells, with all resolution counts tried per cell.
    original = rows(BASE/'outcomes'/'results'/'representation.csv')
    tested = 0
    for wave,weight in product(('1','2','Both'),('Equal','Pooled')):
        cells = [r for r in original if r['wave']==wave]
        denominators = [2*int(r['invited']) if weight=='Equal' else
                        sum(int(c['invited']) for c in cells if c['site']==r['site']) for r in cells]
        unit = lcm(*denominators)
        dp = [0]
        for r,d in zip(cells,denominators):
            m = int(r['absent'])
            next_dp = [0]*(len(dp)+m)
            for b,prior in enumerate(dp):
                for take in range(m+1):
                    next_dp[b+take] = max(next_dp[b+take], prior+take*(unit//d))
            dp=next_dp
        for r in rows(ROOT/'results'/'survey.csv'):
            if (r['wave'],r['weighting'],r['policy'])!=(wave,weight,'max_width'):
                continue
            spent=int(r['used'])
            check(f'{100*(dp[-1]-dp[spent])/unit:.6f}'==r['remaining_width_pp'],'Survey width')
            check(next(i for i,x in enumerate(dp) if 2*x>=dp[-1])==int(r['checks_to_half']),'Half threshold')
            tested+=1
    return tested


def recovery_bound():
    old = rows(BASE/'escalation'/'results'/'PE-04-trace.csv')
    tested = 0
    for record in rows(ROOT/'results'/'recovery.csv'):
        label = f"{record['route']} A starts {record['A_start']} transfer {record['transfer']}"
        jobs = tuple((int(r['response']),int(r['due'])+int(record['extra_window'])) for r in old
                     if r['setting']==label and int(r['late_min'])>0)
        @lru_cache(None)
        def search(time,tasks):
            valid = tuple(q for q in tasks if time+20<=q[1] and q[0]+20<=q[1])
            top = 0
            for pos,(release,deadline) in enumerate(valid):
                finish = max(time,release)+20
                top = max(top,1+search(finish,valid[:pos]+valid[pos+1:]))
                if top==len(valid):
                    break
            return top
        check(len(jobs)==int(record['first_late']) and search(0,jobs)==int(record['oracle_on_time']),
              'Follow-up scheduling bound')
        tested+=1
    return tested


def board_bound():
    # Use old flags and enumerate feasible week choices separately for each labeled episode.
    traces = rows(BASE/'escalation'/'results'/'HS-05-trace.csv')
    windows = rows(BASE/'escalation'/'HS-05'/'inputs'/'context.csv')
    tested=0
    for row in rows(ROOT/'results'/'board.csv'):
        label = row['view']+' '+row['trigger']+('' if row['trigger']=='spike' else ' 3 weeks')
        options=[]
        for w in windows:
            if w['first_week']=='0':
                continue
            flags=[int(t['week'])+int(row['report_lag']) for t in traces if t['setting']==label and
                   t['series']==w['series'] and t['review']=='1' and t['in_window']=='1']
            latest=int(w['last_week'])
            options.append([0,*range(min(flags,default=9),latest+1)])
        best=max(sum(week>0 for week in schedule) for schedule in product(*options)
                 if all(schedule.count(week)<=int(row['slots']) for week in set(schedule)-{0}))
        check(best==int(row['ceiling']),'Executive review ceiling')
        tested+=1
    return tested


if __name__=='__main__':
    print('Matched optimal survey rows, complaint ceilings and board ceilings',
          survey_bound(),recovery_bound(),board_bound())
