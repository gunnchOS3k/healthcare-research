"""Independent typed comparison. The original CSVs supply the source, never writer expectations."""
from collections import Counter
import csv
from datetime import datetime
from decimal import Decimal
from pathlib import Path
import json

INFO = Path(__file__).resolve().parents[2]/'informatics'


def read(p):
    with p.open(encoding='utf-8',newline='') as f:
        return list(csv.DictReader(f))


def require(ok,note):
    if not ok:
        raise ValueError(note)


def truth(info=INFO):
    attendance = info/'HI-02/inputs'
    observation = info/'HI-05/inputs'
    config = json.loads((observation/'session.json').read_text())
    sessions = {}
    for r in read(observation/'windows.csv'):
        k = r['end_min']
        n = int(r['expected_packets'])
        got = int(r['received_packets'])
        value = Decimal(r['mean_abs_gyro_dps']) if r['mean_abs_gyro_dps'] else None
        require(k not in sessions and n==config['packets_per_minute'] and 0<=got<=n,'invalid motion key or packets')
        require((value is None)==(got==0) and (value is None or value>=0),'invalid missing value')
        sessions[k] = dict(expected=n,received=got,speed=value)
    require(set(sessions)==set(map(str,range(1,config['minutes']+1))),'incomplete session')
    visits = {}
    for r in read(attendance/'people.csv'):
        k = 'Patient/'+r['patient']
        require(r['active'] in ('true','false') and k not in visits,'invalid activity or identity')
        visits[k] = dict(active=r['active']=='true')
    require(len(visits)==2,'incomplete patient inventory')
    for r in read(attendance/'visits.csv'):
        k = 'Encounter/'+r['visit']
        require(k not in visits and 'Patient/'+r['patient'] in visits,'duplicate or unresolved encounter')
        a,b = [int(datetime.strptime(r[x],'%Y-%m-%dT%H:%M:%S%z').timestamp()) for x in ('start','end')]
        minutes = int(r['minutes'])
        require(b-a==60*minutes>0,'source duration')
        visits[k] = dict(patient=r['patient'],start=a,end=b,minutes=minutes)
    require(len(visits)==5,'incomplete visit inventory')
    return {'A':sessions,'B':sessions,'visits':visits}


def atom(field,val):
    if field=='speed' and type(val) in (int,Decimal,float):
        return 'decimal',Decimal(str(val))
    return type(val).__name__,val


def table(records):
    return {(key,field):atom(field,value) for key,row in records.items() for field,value in row.items()}


def shortcut(records):
    columns,tuples = Counter(),Counter()
    for k,row in records.items():
        kind = k.split('/')[0] if '/' in k else 'window'
        entry = tuple((f,atom(f,x)) for f,x in sorted(row.items()))
        tuples[kind,entry] += 1
        for f,item in entry:
            columns[kind,f,item] += 1
    return columns,tuples


def score(expected,reply):
    if 'error' in reply:
        return 'reject',(),()
    observed = reply['rows']
    actual,goal = table(observed),table(expected)
    require(set(actual)==set(goal) and set(observed)==set(expected),'unmatched key or incomplete projection')
    changes = [(k,f,*goal[k,f],*actual[k,f]) for k,f in sorted(goal) if goal[k,f]!=actual[k,f]]
    marginal,rows = (int(a==b) for a,b in zip(shortcut(expected),shortcut(observed)))
    return ('mismatch' if changes else 'match'),changes,(len(actual),len({x[0] for x in changes}),len(changes),marginal,rows)
