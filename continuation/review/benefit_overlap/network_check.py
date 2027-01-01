"""Separate integral flow calculation built from retained rounded minutes. No planning code imports."""
import argparse
import csv
from collections import deque
from io import StringIO
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parents[2]/'projects'/'CP-02'


def rows(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


def check(ok, detail):
    if not ok:
        raise ValueError(detail)


def network(demand, access, caps):
    """Integral maximum flow via shortest augmenting levels and repeated depth-first pushes."""
    src, sink = ('start',), ('end',)
    residual = {src:{},sink:{}}
    def add(a,b,amount):
        residual.setdefault(a,{})[b] = amount
        residual.setdefault(b,{})[a] = 0
    for s,amount in caps.items():
        add(s,sink,amount)
    active = []
    for k, weight in demand.items():
        options = sorted(s for s in caps if k in access[s])
        if weight and options:
            active.append(k)
            add(src,k,weight)
            for s in options:
                add(k,s,weight)
    total = 0
    while True:
        level = {src:0}
        queue = deque([src])
        while queue:
            v = queue.popleft()
            for w, c in residual[v].items():
                if c and w not in level:
                    level[w] = level[v]+1
                    queue.append(w)
        if sink not in level:
            break
        def push(v,amount):
            if v == sink:
                return amount
            sent = 0
            for w,c in residual[v].items():
                if c and level.get(w) == level[v]+1:
                    moved = push(w,min(amount-sent,c))
                    residual[v][w] -= moved
                    residual[w][v] += moved
                    sent += moved
                    if sent == amount:
                        break
            return sent
        delta = push(src,sum(caps.values()))
        check(delta>0,'Augmenting path lost')
        total += delta
    assigned = {(k,s):residual[s].get(k,0) for k in active for s in caps if residual[s].get(k,0)}
    check(total==sum(assigned.values()),'Lost assigned units')
    check(all(sum(assigned.get((k,s),0) for s in caps)<=demand[k] for k in active),'Double credit')
    check(all(sum(assigned.get((k,s),0) for k in active)<=caps[s] for s in caps),'Capacity')
    check(all(k in access[s] for k,s in assigned),'Unreachable origin')
    return total, assigned


def inputs():
    weight = {r['GEO_ID']:int(r['B08201_E002']) for r in rows(SOURCE/'tracts.csv') if int(r['B08201_E001'])}
    minutes = rows(SOURCE/'results'/'minutes.csv')
    sites = rows(SOURCE/'partners.csv')
    costs = {r['id']: int(r['cost_usd']) for r in sites if r['role']=='option'}
    elig = {}
    for win in ('day','evening'):
        existing = [r['id'] for r in sites if r['role']=='existing' and r[win]=='1']
        opened = [r['id'] for r in sites if r['role']=='option' and r[win]=='1']
        for t in (20,30,45):
            avail = {s:set() for s in opened}
            for r in minutes:
                if any(float(r[h])<=t for h in existing):
                    continue
                for s in opened:
                    if float(r[s])<=t:
                        avail[s].add(r['tract'])
            elig[(win,t)]=avail
    return weight,costs,elig


def verify():
    weight,costs,elig = inputs()
    run_count = 0
    def alternatives(frame,caps):
        nonlocal run_count
        window,cutoff,budget = frame
        avail = elig[window,cutoff]
        result = {}
        for size in range(len(avail)+1):
            for sites in combinations(sorted(avail),size):
                price = sum(costs[s] for s in sites)
                if price > budget:
                    continue
                run_count += 1
                value,_ = network(weight,avail,{s:caps[s] for s in sites})
                naive = sum(min(caps[s],sum(weight[k] for k in avail[s])) for s in sites)
                result['+'.join(sites) or 'none'] = value,naive,price
        return result
    def frame(r):
        return r['window'],int(r['cutoff']),int(r['budget'])
    def order(result,j=0):
        return min(result,key=lambda p:(-result[p][j],result[p][2],p))
    frontier = rows(ROOT/'tables'/'frontier.csv')
    for r in frontier:
        for edge in ('low','high'):
            c = int(r['cap_'+edge])
            options = alternatives(frame(r),{s:c for s in costs})
            best,naive = order(options),order(options,1)
            check(best==r['winner'] and naive==r['naive'],r)
            check(options[best][0]==int(r['winner_at_'+edge]) and
                  options[naive][0]==int(r['naive_actual_at_'+edge]) and
                  options[naive][1]==int(r['naive_reported_at_'+edge]),r)
    scenarios = rows(ROOT/'tables'/'settings.csv')
    outages = rows(ROOT/'tables'/'interruptions.csv')
    for r in scenarios:
        f = frame(r)
        caps = {s:3000 for s in costs}
        base = alternatives(f,caps)
        chosen = order(base)
        check(chosen==r['nominal'] and base[chosen][0]==int(r['nominal_value']),r)
        worst = {p:v[0] for p,v in base.items()}
        for loss in [a for a in outages if frame(a)==f]:
            scenario = alternatives(f,{**caps,loss['site']:2400})
            next_choice = order(scenario)
            check(next_choice==loss['new_winner'] and scenario[chosen][0]==int(loss['original_after_loss'])
                  and scenario[next_choice][0]==int(loss['best_after_loss']),loss)
            worst = {p:min(v,scenario[p][0]) for p,v in worst.items()}
        chosen = min(base,key=lambda p:(-worst[p],-base[p][0],base[p][2],p))
        check(chosen==r['protected'] and worst[chosen]==int(r['protected_worst']),r)
    changes = rows(ROOT/'tables'/'reversals.csv')
    f = ('day',30,90000)
    for row in changes:
        for offset in (0,-1):
            caps = {s:3000 for s in costs}
            caps[row['site']] -= int(row['first_loss'])+offset
            comparison = alternatives(f,caps)
            top = order(comparison)
            strict_change = comparison[top][0] > comparison[row['incumbent']][0]
            triggered = top!=row['incumbent'] if row['reversal']=='tie_rule' else strict_change
            check(triggered==(offset==0),row)
            if offset==0:
                check(top==row['challenger'] and comparison[top][0]==int(row['winning_value']) and
                      comparison[row['incumbent']][0]==int(row['original_value']),row)
    return len(frontier),len(outages),len(changes),run_count


def witness():
    weight,costs,elig = inputs()
    example = []
    for plan in (('A','C'),('B','C')):
        for c in (3000,2400):
            cap = {s:c if s=='A' else 3000 for s in plan}
            val, assigned = network(weight,elig['day',30],cap)
            for (k,s),amount in sorted(assigned.items()):
                example.append(dict(A_slots=c, plan='+'.join(plan),GEO_ID=k,site=s,
                                    assigned=amount,tract_limit=weight[k],plan_value=val))
    stream = StringIO()
    w = csv.DictWriter(stream, list(example[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(example)
    return stream.getvalue().encode()


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--new-witness',type=Path,help='Save the aggregate flow witness in a new local file')
    args = parser.parse_args()
    print('Checked frontier bands, losses, reversal edges and network solves',*verify())
    content = witness()
    if args.new_witness:
        with args.new_witness.open('xb') as out:
            out.write(content)
    else:
        check(content==(ROOT/'tables'/'witness.csv').read_bytes(),'Stored allocation witness differs')
    print('Aggregate witness rows',content.count(b'\n')-1)
