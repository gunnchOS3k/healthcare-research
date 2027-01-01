"""Independent decimal audit of five-year procurement outputs. No model imports."""
import csv
from decimal import Decimal as D
from pathlib import Path
from itertools import product
import hashlib
import json
import argparse

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parents[1]/'finance'
PARAMS = json.loads((SOURCE/'HF-01/inputs.json').read_text(),parse_float=D,parse_int=D)
HOURS = PARAMS['annual_coordination_tasks']*PARAMS['minutes_released_per_task']/60
WAGE = PARAMS['overtime_cost_per_hour']
POOL = PARAMS['annual_overtime_hours']
Q = 1/(1+PARAMS['discount_rate'])
REST = sum(Q**i for i in range(2,6))


def terms(key, initial, steady, months, downtime, conversion, premium=0):
    option = PARAMS['options'][key]
    if key=='subscribe':
        initial, steady, months, downtime, premium = D('.50'), D('.80'), D(0), D(0), D(0)
    if not (0<=months<=12 and premium>=0 and
            all(0<=x<=1 for x in (initial,steady,downtime,conversion))):
        raise ValueError('Outside declared domain')
    year_one = option['annual_fee']+option['training']
    upfront = option['capital']+premium
    available = HOURS*conversion*(1-downtime)
    first = WAGE*min(POOL, available*initial*(12-months)/12)
    recurring = WAGE*min(POOL, available*steady)
    value = Q*(first-year_one) + REST*(recurring-option['annual_fee'])-upfront
    return value, upfront, year_one, first, recurring


def crossover(steady, lag, down, extra):
    values = (steady,D(lag),down,D('.55'),extra)
    base, capital, operating, *_ = terms('purchase',0,*values)
    sub = terms('subscribe',0,*values)[0]
    target = max(0,sub)
    needed = (target-base)/Q/WAGE
    capacity = HOURS*D('.55')*(1-down)*(12-lag)/12
    if capital>90000 or operating>35000:
        return 'barred', ''
    if needed >= min(POOL,capacity):
        return 'no_strict_win', ''
    if needed < 0:
        return 'always', ''
    return 'tie', needed/capacity


def run(out):
    assert (ROOT/'freeze.sha256').read_text().split()[0] == hashlib.sha256((ROOT/'design.md').read_bytes()).hexdigest()
    out.mkdir(exist_ok=True,parents=True)
    with (SOURCE/'results/HF-01.csv').open() as f:
        records = list(csv.DictReader(f))
    assert len(records)==len(set(tuple(r.values())[:7] for r in records))==384
    with (out/'board.csv').open('w',newline='') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow('case choice capital_space_usd best_other_usd purchase_advantage_usd upfront_room_usd'.split())
        for index, r in enumerate(records,1):
            args = tuple(D(r[k]) for k in ('initial','steady','months','downtime','conversion'))
            capital, annual = D(r['capital']),D(r['annual'])
            eligible = {'manual':D(0)}
            for k in ('subscribe','purchase'):
                value, cost, fee, *_ = terms(k,*args)
                feasible = cost<=capital and fee<=annual
                assert round(value,2)==D(r[k+'_usd']) and feasible==int(r[k+'_permitted'])
                if feasible:
                    eligible[k] = round(value,2)
            choice = max(eligible,key=eligible.get)
            assert choice==r['choice']
            alternative = max(0,eligible.get('subscribe',0))
            advantage = round(value,2)-alternative
            room = max(0,min(capital-cost,advantage)) if feasible else 0
            writer.writerow([index,choice,capital-cost,alternative,advantage,room])
    with (out/'threshold.csv').open('w',newline='') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow('steady lag_months downtime extra_usd status tie_uptake'.split())
        for key in product((D('.80'),D('.65')),(0,6),(D(0),D('.1')),(0,2000,2001)):
            flag, cut = crossover(*key)
            writer.writerow([*key,flag,round(cut,10) if flag=='tie' else ''])
    with (out/'nominal.csv').open('w',newline='') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow('contract year spend_usd offset_usd incremental_outlay_usd'.split())
        for k in ('subscribe','purchase'):
            _, upfront, operating, first, later = terms(k,D('.30'),D('.80'),D(0),D(0),D('.55'))
            for i in range(6):
                spend = [upfront, operating, *[PARAMS['options'][k]['annual_fee']]*4][i]
                offset = [0,first,*[later]*4][i]
                writer.writerow([k,i,spend,offset,spend-offset])


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--output',type=Path,default=ROOT/'results')
    run(p.parse_args().output)
