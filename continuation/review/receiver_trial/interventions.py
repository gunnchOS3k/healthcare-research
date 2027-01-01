"""Build additional cases from pristine messages only. No receiver or reference-table imports."""
from copy import deepcopy
from datetime import datetime,timedelta,timezone
from itertools import combinations
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
INFO = HERE.parents[1]/'informatics'
WRITER = HERE.parents[2]/'projects/HI-05/results'
PIN = INFO/'HI-05/inputs/session.json'
BUNDLES = {'A':WRITER/'bundle-A.json','B':WRITER/'bundle-B.json','visits':INFO/'results/visits.json'}


def objects(wire):
    return {e['resource']['id']:e['resource'] for e in wire['entry']}


def exchange(x,y,fields):
    for f in fields:
        a,b = x.pop(f,None),y.pop(f,None)
        if a is not None:
            y[f] = a
        if b is not None:
            x[f] = b


def received(obs,delta):
    for part in obs['component']:
        if part['code']['coding'][0]['code']=='received-packets':
            part['valueInteger'] += delta
            return
    raise ValueError('Missing component')


def extras_motion(base):
    for mode,fields,pool in [('payload',('component','valueQuantity','dataAbsentReason'),range(1,13)),
                             ('speed',('valueQuantity',),[i for i in range(1,13) if i!=7])]:
        for a,b in combinations(pool,2):
            wire = deepcopy(base)
            by_id = objects(wire)
            exchange(by_id[f'lab-12-{a:03}'],by_id[f'lab-12-{b:03}'],fields)
            yield mode,f'{a}-{b}','match' if (a,b)==(1,10) else 'mismatch',wire
    for trial,target in [('rotate','match'),('offset','match'),('boolean','reject'),
                         ('reused target','reject'),('decimal packet','reject'),('balanced','mismatch')]:
        wire = deepcopy(base)
        resources = objects(wire)
        targets = resources['lab-12']['target']
        if trial=='rotate':
            wire['entry'] = wire['entry'][4:]+wire['entry'][:4]
            targets.reverse()
            for r in resources.values():
                if r['resourceType']=='Observation':
                    r['component'].reverse()
        elif trial=='offset':
            p = resources['lab-12-001']['effectivePeriod']
            for key,s in p.items():
                value = datetime.fromisoformat(s.replace('Z','+00:00'))
                p[key] = value.astimezone(timezone(timedelta(minutes=-210))).isoformat(timespec='milliseconds')
        elif trial=='reused target':
            targets[-1] = deepcopy(targets[0])
        elif trial=='balanced':
            received(resources['lab-12-002'],-1)
            received(resources['lab-12-004'],1)
        else:
            leaf = 'received-packets' if trial=='boolean' else 'expected-packets'
            for comp in resources['lab-12-002']['component']:
                if comp['code']['coding'][0]['code']==leaf:
                    comp['valueInteger'] = True if trial=='boolean' else 60.0
        yield 'audit',trial,target,wire


def extras_visits(base):
    for mode,fields in [('subject',('subject',)),('payload',('subject','period','length'))]:
        for a,b in combinations(('v1','v2','v3'),2):
            wire = deepcopy(base)
            records = objects(wire)
            exchange(records[a],records[b],fields)
            equivalent = mode=='subject' and (a,b)==('v1','v3')
            yield mode,f'{a}-{b}','match' if equivalent else 'mismatch',wire
    for trial,target in [('flags','mismatch'),('balanced clocks','mismatch'),('UTC order','match'),
                         ('numeric flag','reject'),('encounter link','reject')]:
        wire = deepcopy(base)
        r = objects(wire)
        if trial=='flags':
            exchange(r['sim-a'],r['sim-b'],('active',))
        elif trial in ('balanced clocks','UTC order'):
            if trial=='UTC order':
                wire['entry'].reverse()
            for i,step in enumerate((1,-1,0),1):
                p = r[f'v{i}']['period']
                for key,val in p.items():
                    stamp = datetime.fromisoformat(val.replace('Z','+00:00'))
                    if trial=='balanced clocks':
                        if step:
                            p[key] = (stamp+timedelta(minutes=step)).isoformat()
                    else:
                        p[key] = stamp.astimezone(timezone.utc).isoformat().replace('+00:00','Z')
        elif trial=='numeric flag':
            r['sim-b']['active'] = 0
        else:
            r['v1']['subject']['reference'] = 'https://example.org/fhir/Encounter/v2'
        yield 'audit',trial,target,wire


def generate():
    for stream,p in BUNDLES.items():
        source = json.loads(p.read_text())
        session = None if stream=='visits' else json.loads(PIN.read_text())
        for family,case,target,wire in (extras_visits if stream=='visits' else extras_motion)(source):
            yield (family,stream,case,target),{'wire':wire,'session':session}
