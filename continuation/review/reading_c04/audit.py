"""C04. Preserve the two historical controls and audit ambiguity on opaque inputs."""
from collections import Counter,defaultdict
import csv
from decimal import Decimal
from hashlib import sha256
from io import StringIO
from itertools import product
from pathlib import Path
from zipfile import ZipFile,ZipInfo
from policy import evidence,counts,decide

HERE=Path(__file__).resolve().parent
PRIOR=HERE.parent/'movement_tasks'
ORIGINAL=HERE/'../../movement'
CUTS=('0.45','0.75')
DELAYS=(350,500,700)
RULES=('either5','support1','support3','ask_all')
RANGES=('full','small')


def check(valid,detail):
    if not valid:
        raise ValueError(detail)


def table(path):
    return list(csv.DictReader(StringIO(path.read_text(encoding='utf8'))))


def save(path,fields,rows):
    with path.open('w',encoding='utf8',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        header=fields.split()
        writer.writerow(header)
        for row in rows:
            check(len(header)==len(row),row)
            writer.writerow(row)


def source():
    with ZipFile(PRIOR/'Practice.zip') as z:
        return z.read('WR-04/signals.csv')


def signals(rows):
    values=defaultdict(list)
    for r in rows:
        trace=values[r['trace']]
        v=Decimal(r['value'])
        check(len(trace)==int(r['sample']) and v.is_finite(),r)
        trace.append(v)
    check(len(values)==240 and all(len(v)==40 for v in values.values()),'script coverage')
    return values


def fixtures():
    blind=signals(csv.DictReader(StringIO(source().decode())))
    check(set(blind)=={f'T{i:03d}' for i in range(1,241)},'opaque keys')
    encoded={(cut,ms):{i:evidence(v,Decimal(cut),ms) for i,v in blind.items()}
             for cut,ms in product(CUTS,DELAYS)}
    truth={r['trace']:r for r in table(PRIOR/'scoring_key.csv') if r['project']=='WR-04'}
    raw=signals(table(ORIGINAL/'WR-04/inputs/signals.csv'))
    labels={r['trace']:int(r['truth']) for r in table(ORIGINAL/'WR-04/inputs/labels.csv')}
    check(set(truth)==set(blind) and {row['original'] for row in truth.values()}==set(raw)==set(labels),'keys')
    for name,r in truth.items():
        k=r['original']
        check(raw[k]==blind[name] and r['group']==k.split('-')[0] and labels[k]==int(r['truth']),k)
    return blind,truth,encoded,raw,labels


def pilot(flags,method):
    if method=='once':
        return flags.find('1')
    if method=='hold':
        start=flags.find('111')
        return start+2 if start>=0 else -1
    first=flags.find('1')
    index=flags.find('001',first) if first>=0 else -1
    return index+2 if index>=0 else -1


def attempt(flags,duration,method):
    first=flags.find('1')
    if first<0:
        return (-1,-1,-1,'no_attempt',0,0)
    last=min(first+duration//50,len(flags)-1)
    active=flags[first:last+1]
    choices=[]
    if method!='repeat':
        n=int(method[-1])
        if active.startswith('1'*n):
            choices.append((n-1,'hold'))
    if not method.startswith('hold') and '001' in active:
        choices.append((active.index('001')+2,'repeat'))
    if choices:
        index,path=min(choices)
        trigger=first+index
        active=active[:index+1]
    else:
        trigger,path=-1,'expired'
    return first,last,trigger,path,active.count('1'),1+active.count('01')


def controls(raw,labels):
    # Test both original decision series, including per-event fields.
    counts_out=[]
    for old in (True,False):
        root=(ORIGINAL if old else PRIOR)/'results'
        recorded=table(root/('triggers.csv' if old else 'attempts.csv'))
        summary=table(root/'WR-04.csv')
        groups=defaultdict(list)
        seen=set()
        for r in recorded:
            name=r['trace']
            check(labels[name]==int(r['intent']),name)
            if old:
                group,cut,method=r['setting'].split('-')
                key=r['setting']
            else:
                group,cut,ms,method=key=tuple(r.values())[:4]
            check(name.startswith(group+'-') and (key,name) not in seen,key)
            seen.add((key,name))
            flags=''.join('1' if a>=Decimal(cut) else '0' for a in raw[name])
            if old:
                at=pilot(flags,method)
                check(at==int(r['trigger_sample']),(name,key))
                groups[key].append((labels[name],at,'',0,0))
            else:
                values=attempt(flags,int(ms),method)
                check(tuple(map(str,values))==tuple(r.values())[6:],(name,key,values))
                groups[key].append((labels[name],*values[2:]))
        for r in summary:
            key=r['setting'] if old else tuple(r.values())[:4]
            rows=groups[key]
            right=[(at-5)*50 for t,at,*_ in rows if t and at>=0]
            unexpected=sum(not t and at>=0 for t,at,*_ in rows)
            mean=sum(right)/len(right) if right else -1
            check(len(rows)==120 and sum(v[0] for v in rows)==60,key)
            check(abs(float(r['latency_ms'])-mean)<0.00000051,key)
            if old:
                check(tuple(map(int,tuple(r.values())[1:6]))==(60,60,len(right),unexpected,60-len(right)),key)
                check(int(r['evaluable'])==int(bool(right)),key)
            else:
                paths=Counter(row[2] for row in rows)
                expected=[len(right),60-len(right),unexpected,60-unexpected,
                          *(paths[x] for x in ('no_attempt','expired','hold','repeat'))]
                check(list(map(int,tuple(r.values())[4:12]))==expected,key)
                check([int(r['intended_high']),int(r['intended_rises'])]==
                      [sum(x[j] for x in rows if x[0]) for j in (3,4)],key)
        check(len(summary)==len(groups)==(12 if old else 60),'historical settings')
        counts_out.append(('pilot' if old else 'finite',len(groups),len(recorded)))
    return counts_out


def oracle(words,truth,blind,cut,ms):
    for diagnostic in (False,True):
        codes=defaultdict(list)
        for i,word in words.items():
            index=next((k for k,x in enumerate(blind[i]) if x>=Decimal(cut)),-1)
            key=(word,index if diagnostic and word else None)
            codes[key].append(i)
        missed=checks=maximum=errors=mixed=0
        for (word,_),ids in codes.items():
            good=sum(int(truth[i]['truth']) for i in ids)
            bad=len(ids)-good
            if not word:
                missed=good
            elif not bad:
                maximum+=good
            elif good:
                checks+=len(ids)
                mixed+=1
                errors+=min(good,bad)
        yield cut,ms,'absolute_index' if diagnostic else 'relative',sum(bool(k[0]) for k in codes),mixed,missed,maximum,120-maximum,missed+errors,checks


def fold(name):
    return 'odd' if int(name[1:])%2 else 'even'


def decisions(words,truth):
    for held_out in ('odd','even'):
        tally=counts((w,int(truth[i]['truth'])) for i,w in words.items() if fold(i)!=held_out)
        for i,word in words.items():
            if fold(i)!=held_out:
                continue
            idle,intended=tally.get(word,(0,0))
            for method in RULES:
                action,elapsed=decide(word,method,tally)
                yield method,i,intended,idle,action,elapsed


def compare(rows,controls):
    trials=Counter((label,action) for label,action,_ in rows)
    positive,negative=[trials[b,'auto'] for b in (1,0)]
    offered,extra=[trials[b,'ask'] for b in (1,0)]
    target,cap=controls
    need=max(0,target-positive)
    free=cap-negative
    feasible=int(need<=offered and free>=0)
    times=[t for label,action,t in rows if label and t is not None]
    return (positive,negative,offered,extra,trials[1,'suppress'],trials[0,'suppress'],
            offered+trials[1,'suppress'],target,cap,need,free,min(free,extra) if free>=0 else None,
            feasible,len(times),round(sum(times)/len(times),6) if times else None)


def build(out):
    for line in (HERE/'inputs.sha256').read_text().splitlines():
        h,path=line.split('  ')
        check(sha256((HERE/path).read_bytes()).hexdigest()==h,path)
    blind,truth,encoded,raw,labels=fixtures()
    out.mkdir(exist_ok=True)
    save(out/'controls.csv','series settings triggers',controls(raw,labels))
    save(out/'scoring.csv','trace amplitude intended',
         ((i,truth[i]['group'],truth[i]['truth']) for i in sorted(truth)))
    floors,actions,groups,classes=[],[],[],[]
    for (cut,ms),words in encoded.items():
        floors.extend(oracle(words,truth,blind,cut,ms))
        for word in sorted(set(words.values())):
            by_group=Counter((truth[i]['group'],truth[i]['truth']) for i,w in words.items() if w==word)
            classes.append((cut,ms,'b'+word if word else 'empty',
                            *(by_group[g,b] for g,b in product(RANGES,('1','0')))))
        results=defaultdict(list)
        for method,i,good,bad,a,t in decisions(words,truth):
            group=truth[i]['group']
            label=int(truth[i]['truth'])
            actions.append((cut,ms,method,i,fold(i),'b'+words[i] if words[i] else 'empty',
                            good,bad,a,t,group,label))
            for subset in ('both',fold(i)):
                results[subset,group,method].append((label,a,t))
        for subset,group in product(('both','odd','even'),RANGES):
            control=results[subset,group,'either5']
            targets=[sum(label==b and a=='auto' for label,a,t in control) for b in (1,0)]
            for method in RULES:
                groups.append((cut,ms,group,subset,method,*compare(results[subset,group,method],targets)))
    key='threshold window_ms '
    save(out/'bounds.csv',key+'representation detected_codes mixed undetected_intended max_correct_zero_idle '
         'min_missed_zero_idle best_total_errors min_external_checks',floors)
    save(out/'codes.csv',key+'word full_intended full_idle small_intended small_idle',classes)
    save(out/'decisions.csv',key+'method trace test_fold word train_intended train_idle result stage_ms amplitude intended',actions)
    save(out/'transfer.csv',key+'amplitude test_fold method auto_intended auto_idle ask_intended ask_idle '
         'blocked_intended blocked_idle misses_without_response target_intended target_idle need_accepted_intended '
         'idle_room allowed_accepted_idle feasible timed_intended mean_stage_ms',groups)
    with ZipFile(out/'Practice.zip','w') as z:
        for name,data in [('START.md',(HERE/'learn.md').read_bytes()),('signals.csv',source())]:
            item=ZipInfo(name,(2027,1,1,0,0,0))
            item.create_system=3
            item.external_attr=0o100644<<16
            z.writestr(item,data)


if __name__=='__main__':
    build(HERE/'results')
