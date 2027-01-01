"""One vehicle, two fictional desks. No production message handling."""
from pathlib import Path
import csv
from itertools import product
D=Path(__file__).resolve().parent
INPUT=D/'../../preparedness/OR-05/inputs/requests.csv'
BASE=D/'../distribution_network/results/slots.csv'
RULES=('local','physical','mapped','confirm','slower')
KEYS='open_h trip_h lag_h gap_h length_h'.split()

def jobs():
    with INPUT.open() as f:
        lines=csv.reader(f)
        next(lines)
        return [(int(i),s,int(t),int(d)) for i,s,t,d in lines]

def settings():
    for b,r,l in product((0,4),(1,2,4,7),(0,2,6)):
        yield b,r,l,0,0
        for g,n in product((0,3,6,9),(1,3,5)):
            yield b,r,l,g,n

def decode(v,unit,amount,staff):
    if type(v)!=int or v not in (1,2) or unit!='slot' or type(amount)!=int or amount not in (0,1):
        return None
    if type(staff)!=int or staff not in (0,1) or (v==2 and amount>staff):
        return None
    return bool(amount and staff)

def replay(s,rule,requests):
    assert rule in (*RULES,'prior')
    b,trip,lag,g,n=s
    def start(x,d):
        return g+n if n and x<g+n and g<x+d else x
    free={'A':0,'B':b}
    messages=[(0,b)]
    back=0
    trace=[]
    for i,origin,t,d in requests:
        local=max(t,free[origin])
        if origin=='B':
            local=start(local,d)
        at=local
        dest=origin
        depart=eta=seen=empty=staff=held=''
        checked=failed=gap=hidden=both=lost=denied=0
        if origin=='A' and rule!='local':
            seen=max(end for released,end in messages if released<=t)
            leave=max(back,t)
            eta=leave+trip
            empty=int(seen<=eta)
            staff=int(start(eta,d)==eta)
            held=int(free['B']>eta)
            ok=decode(1,'slot',empty,staff)
            assert ok is decode(2,'slot',empty*staff,staff)
            take=eta<local and (empty if rule=='physical' else ok)
            if rule=='prior':
                take=max(seen,eta)<local
            if take and rule in ('confirm','slower'):
                checked=1
                leave+=int(rule=='slower')
                arrival=leave+trip
                take=arrival<local and start(max(free['B'],arrival),d)==arrival
                denied=int(not take)
            if take:
                depart=leave
                arrival=leave+trip
                dest='B'
                at=start(max(free['B'],arrival),d)
                back=leave+2*trip
                failed=int(at>arrival)
                gap=int(start(arrival,d)>arrival)
                hidden=int(free['B']>arrival)
                both=gap*hidden
                if rule=='physical':
                    lost=int(not ok and not failed)
                assert failed==gap+hidden-both
        free[dest]=at+d
        if dest=='B':
            messages.append((t+(lag if origin=='B' else 0),at+d))
        trace.append(dict(id=i,origin=origin,hour=t,duration=d,local=local,reported=seen,
                          first_eta=eta,physical=empty,staff=staff,reserved=held,check=checked,
                          declined=denied,destination=dest,departed=depart,start=at,finish=at+d,
                          wait=at-t,move=int(dest!=origin),failed=failed,gap=gap,hidden=hidden,
                          both=both,valid_removed=lost))
    return trace

def summary(trace):
    row={k:sum(r[k] for r in trace) for k in 'check declined move failed gap hidden both valid_removed wait'.split()}
    row.update(A=sum(r['wait'] for r in trace if r['origin']=='A'),maximum=max(r['wait'] for r in trace))
    row.update(B=row['wait']-row['A'])
    return row

def save(path,rows):
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def build(folder):
    requests=jobs()
    table=[]
    detail=[]
    for s in settings():
        for rule in RULES:
            key=dict(zip(KEYS,s),rule=rule)
            rows=replay(s,rule,requests)
            table.append({**key,**summary(rows)})
            if s==(0,1,2,3,3):
                detail.extend({**key,**r} for r in rows)
    save(folder/'schedules.csv',table)
    save(folder/'example.csv',detail)

if __name__=='__main__':
    build(D)
