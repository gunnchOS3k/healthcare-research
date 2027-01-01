"""Offline B02. Local edition comparison with hidden effective times."""
import csv
import hashlib
import sys
from collections import Counter,defaultdict
from decimal import Decimal as D,ROUND_HALF_EVEN
from itertools import permutations
from pathlib import Path

ROOT=Path(__file__).resolve().parent
OLD='../reading_b02/results/'
NAMES=('base','count','loss','speed')
TOKEN=dict(zip(NAMES,('R4','K3','A8','Z1')))
RULES=('labels','bucket','order','boundary','both','exact','reference','last_label','early_stamp')


def rows(name):
    with (ROOT/name).open(encoding='utf8',newline='') as f:
        return list(csv.DictReader(f))


def require(ok,label):
    if not ok:
        raise ValueError(label)


def frozen():
    manifest=ROOT/'inputs.sha256'
    require(hashlib.sha256(manifest.read_bytes()).hexdigest()==(ROOT/'frozen.txt').read_text().splitlines()[1].split()[0],'manifest')
    for line in manifest.read_text().splitlines():
        digest,name=line.split('  ',1)
        require(hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name)


def catalog():
    raw=rows('../../../projects/HI-05/windows.csv')
    require([int(r['end_min']) for r in raw]==list(range(1,13)),'minute')
    base=tuple((int(r['received_packets']),D(r['mean_abs_gyro_dps']) if r['mean_abs_gyro_dps'] else None) for r in raw)
    links={(r['stream'],r['series'],r['trial']):r['matching_hypothetical']
           for r in rows(OLD+'catalog_link.csv') if r['stream'] in ('A','B')}
    versions={}
    for stream in ('A','B'):
        out={v:list(base) for v in NAMES}
        for r in rows(OLD+'substitutions.csv'):
            if r['stream']!=stream:
                continue
            v=links[stream,r['series'],r['trial']]
            i=int(r['row'])-1
            j=('received','speed').index(r['field'])
            item=list(out[v][i])
            require(item[j]==D(r['before']),'before')
            item[j]=None if r['after']=='null' else (int if j==0 else D)(r['after'])
            out[v][i]=tuple(item)
        out={v:tuple(a) for v,a in out.items()}
        require(not versions or versions==out,'layouts')
        versions=out
    require(len(set(versions.values()))==4,'editions')
    combo=list(base)
    combo[1]=(versions['count'][1][0],versions['speed'][1][1])
    return versions,dict(versions,**{'count+speed':tuple(combo)}),links


def control(versions,candidates,links):
    def round2(x):
        return x.quantize(D('0.01'),rounding=ROUND_HALF_EVEN)
    data=rows(OLD+'motion.csv')
    for r in data:
        snap=versions[links[r['stream'],r['series'],r['trial']]]
        z=[v for _,v in snap if v is not None]
        total=sum(z)
        expected=(sum(n for n,_ in snap),len(z),sum(bool(x) for x in z),total,
                  round2(total/len(z)),round2(total/len(snap)),round2(total/sum(bool(x) for x in z)))
        require(expected==tuple(D(r[k]) for k in ('received','known','positive','speed_sum',
                'known_mean','scheduled_mean','positive_mean')),'projection')
    old=[r for r in rows(OLD+'revisions.csv') if r['schema']=='motion']
    for r in old:
        c=candidates[r['candidate']]
        possible=list(versions.values())
        answers=(c==versions[r['export']],c==versions[r['current_snapshot']],c in possible,
                 all(any(p[i]==v for p in possible) for i,v in enumerate(c)),
                 all(any(p[i][j]==v for p in possible) for i,pair in enumerate(c) for j,v in enumerate(pair)))
        require(answers==tuple(int(r[k]) for k in ('agrees_export','current','any_snapshot','any_row','any_field'))
                and r['missing_export']=='undecided','old comparison')
    require((len(data),len(old))==(18,80),'prior rows')
    return [dict(source='motion',rows=len(data),differences=0),dict(source='revisions',rows=len(old),differences=0)]


def actual(times):
    return NAMES[max([0]+[j for j,t in enumerate(times,1) if t<=5],key=lambda j:(0,*times)[j])]


def observe(times,rule):
    require(rule in RULES and len(times)==3 and len(set(times))==3 and
            all(type(t) is int and 1<=t<=9 for t in times),'evidence')
    if rule in ('labels','last_label'):
        return 'labels'
    if rule=='exact':
        return 'times '+' '.join(map(str,times))
    labels='b'+''.join(str((t+2)//3) for t in times)
    order='o'+''.join(str(j+1) for j in sorted(range(3),key=times.__getitem__))
    flags='f'+''.join(str(int(t<=5)) for t in times)
    if rule=='reference':
        return labels+' '+TOKEN[actual(times)]
    return ' '.join([labels]+([order] if rule in ('order','both') else [])+
                    ([flags] if rule in ('boundary','both') else []))


def resolve(allowed,available,reference=None):
    if set(available)!=set(NAMES) or not allowed or not set(allowed)<=set(NAMES):
        return ()
    if reference is not None:
        return (reference,) if reference in allowed else ()
    return tuple(sorted(allowed))


def response(possible,versions,candidate):
    if not possible:
        return 'invalid'
    matches={versions[i]==candidate for i in possible}
    return 'hold' if len(matches)>1 else ('agree' if True in matches else 'differ')


def build():
    frozen()
    versions,candidates,links=catalog()
    controls=control(versions,candidates,links)
    hist={t:actual(t) for t in permutations(range(1,10),3)}
    summary,patterns=[],[]
    by_bucket=defaultdict(set)
    for times,v in hist.items():
        by_bucket[observe(times,"bucket")].add(v)
    for rule in RULES:
        groups=defaultdict(Counter)
        for t,edition in hist.items():
            groups[observe(t,rule)][edition]+=1
        totals=Counter()
        for key,evidence in sorted(groups.items()):
            possible=resolve(evidence,versions)
            if rule=='reference':
                log,token=key.split()
                ref=next(v for v in NAMES if TOKEN[v]==token)
                possible=resolve(by_bucket[log],versions,ref)
            elif rule=='last_label':
                possible=(max(NAMES,key=TOKEN.get),)
            elif rule=='early_stamp':
                bins=(0,*map(int,key[1:]))
                ix=max((j for j,b in enumerate(bins) if b<=2),key=lambda j:(bins[j],TOKEN[NAMES[j]]))
                possible=(NAMES[ix],)
            n=sum(evidence.values())
            require(possible,'unexpected invalid')
            unique=len(possible)==1
            if unique:
                totals['correct']+=evidence[possible[0]]
                totals['wrong']+=n-evidence[possible[0]]
            else:
                totals['ambiguous']+=n
                totals['count_known']+=n*(len({versions[v][1][0] for v in possible})==1)
                totals['speed_known']+=n*(len({versions[v][1][1] for v in possible})==1)
            patt=dict(rule=rule,log=key,histories=n,actual=' '.join(sorted(evidence)),
                      compared=' '.join(possible))
            for name,candidate in candidates.items():
                answer=response(possible,versions,candidate)
                yes=evidence[name]
                no=n-yes
                patt[name]=answer
                for field,num in (('true_agree',yes if answer=='agree' else 0),
                                  ('true_differ',no if answer=='differ' else 0),
                                  ('false_agree',no if answer=='agree' else 0),
                                  ('false_differ',yes if answer=='differ' else 0),
                                  ('hold_true',yes if answer=='hold' else 0),
                                  ('hold_other',no if answer=='hold' else 0)):
                    totals[field]+=num
            patterns.append(patt)
        summary.append(dict(rule=rule,patterns=len(groups),histories=len(hist),
                            **{k:totals[k] for k in ('correct','wrong','ambiguous','count_known','speed_known',
                               'true_agree','true_differ','false_agree','false_differ','hold_true','hold_other')}))
    return dict(controls=controls,summary=summary,patterns=patterns)


def generate(path):
    tables=build()
    path.mkdir(exist_ok=False)
    for name,records in tables.items():
        with (path/(name+'.csv')).open('w',encoding='utf8',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(records[0]),lineterminator='\n')
            w.writeheader()
            w.writerows(records)


if __name__=='__main__':
    if len(sys.argv)!=2 or Path(sys.argv[1]).name!=sys.argv[1] or sys.argv[1] in ('','..'):
        sys.exit('Supply a new local folder name')
    generate(ROOT/sys.argv[1])
