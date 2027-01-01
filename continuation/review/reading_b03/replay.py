"""Private HI-03 sensitivity. No device or network access."""
from collections import defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import product, combinations
from pathlib import Path
import csv
import math
import sys

HERE=Path(__file__).resolve().parent
INPUT=Path('../../../projects/HI-03')
GATES=('rows8','strict8','reconcile8','reconcile9','slot_zero','value_zero')
TOLERANCE=(F(3,2),F(9,4),F(5,2),F(3))
SCALE=10**6


def read(name):
    with (HERE/name).open(newline='') as f:
        return list(csv.DictReader(f))


def require(ok,label):
    if not ok:
        raise ValueError(label)


def show(x):
    return f'{float(x):.8f}'


def pct(x,n):
    return f'{100*x/n:.6f}' if n else ''


def reading():
    groups=defaultdict(dict)
    for r in read('aggregates.csv'):
        groups[r['group']][r['metric']]=int(r['count'])
    n=groups['nights']
    total=5*n['per_night']
    absent=sum(n['night'+str(i)] for i in range(1,6))
    shared=n['all_missing']*5
    denoms=[]
    for label,removed in [('all',0),('without_all_missing',shared)]:
        denoms.append(dict(group=label,people=(total-removed)//5,
            ever_missing=n['ever_missing']-removed//5,missing=absent-removed,
            nights=total-removed,missing_pct=pct(absent-removed,total-removed)))
    margins=[]
    for model in ('forest','gee'):
        x=groups[model]
        tn,fn,fp,tp=(x[k] for k in ('present_as_present','missing_as_present','present_as_missing','missing_as_missing'))
        require(fn+tp==absent and sum(x.values())==total,'classification totals')
        a=groups['comparison']
        predicted=tp+fp
        listed=a['both']+a[model+'_only']
        margins.append(dict(model=model,missing_detected=tp,missing_missed=fn,
            present_correct=tn,present_missed=fp,missing_sensitivity_pct=pct(tp,tp+fn),
            present_specificity_pct=pct(tn,tn+fp),accuracy_pct=pct(tp+tn,total),
            predicted_missing=predicted,comparison_missing=listed,difference=predicted-listed))
    a=groups['comparison']
    agreement=a['neither']+a['both']
    require(sum(a.values())==total,'comparison total')
    forest,gee=[m['predicted_missing'] for m in margins]
    def overlaps(k,n):
        u,v=[m[k] for m in margins]
        return range(max(0,u+v-n),min(u,v)+1)
    feasible=[]
    for missing,present in product(overlaps('missing_detected',absent),overlaps('present_missed',total-absent)):
        both=missing+present
        neither=total-forest-gee+both
        if both+neither==agreement:
            feasible.append(dict(shared_on_missing=missing,shared_on_present=present,
                both=both,neither=neither,forest_only=forest-both,gee_only=gee-both,
                agreement=agreement,matrix_matches_printed=int(both==a['both'])))
    return dict(denominators=denoms,classification=margins,overlaps=feasible)


def source():
    windows=defaultdict(dict)
    for r in read(INPUT/'clean.csv'):
        seq=int(r['seq'])
        key=(r['device'],1+seq//10)
        delta=int(r['time_ms'])-3000-6000*seq
        require(r['unit'] in ('deg/s','rad/s') and abs(delta)<=250 and seq%10 not in windows[key],key)
        value=float(r['value'])
        speed=round(SCALE*(math.degrees(value) if r['unit']=='rad/s' else value))
        windows[key][seq%10]=(speed,seq,delta,r['unit'])
    require(set(windows)==set(product('ABCD',range(1,13))),'source clock')
    for k,w in windows.items():
        require(set(w)==set(range(10)) and w[0][0]==0 and all(w[i][0]<w[i+1][0] for i in range(9)),k)
    return windows


def strict(w,slots):
    return sum(w[j][3]=='deg/s' and abs(w[j][2])<=50 for j in slots)


def controls(windows):
    """Direct accounting per slot rather than packet injection."""
    faults={(x['device'],int(x['minute'])):x for x in read(INPUT/'faults.csv')}
    counts=defaultdict(list)
    audit=read(INPUT/'results/audit.csv')
    for r in audit:
        key=r['device'],int(r['minute'])
        plan=faults[key]
        active=r['scenario'].split('+')
        delivered=valid=credited=0
        for j,(_,seq,delta,unit) in windows[key].items():
            if 'gap' in active and j<int(plan['gap']):
                continue
            if 'clock' in active:
                delta+=seq*int(plan['drift_step_ms'])
            copy=plan['copy'] if 'copy' in active and j==7 else 'none'
            edit=plan['unit_edit'] if 'unit' in active and j==8 else 'none'
            if edit=='flip':
                unit='deg/s' if unit=='rad/s' else 'rad/s'
            delivered+=1+(copy!='none')
            valid+=abs(delta)<=250 and copy!='conflict' and edit=='none'
            if r['rule']=='strict':
                credited+=abs(delta)<=50 and copy=='none' and edit!='unknown' and unit=='deg/s'
            if r['rule']=='reconcile':
                credited+=abs(delta)<=250 and edit!='unknown' and copy!='conflict'
        if r['rule']=='rows':
            credited=delivered
        require((delivered,valid,credited)==tuple(int(r[name]) for name in ('delivered','valid','credited')),r)
        counts[r['scenario'],r['rule']].append((valid,credited))
    quality=read(INPUT/'results/quality.csv')
    require(len(audit)==2304 and len(counts)==48 and len(quality)==144,'control dimensions')
    for r in quality:
        cut=int(r['minimum'])
        pairs=counts[r['scenario'],r['rule']]
        scores=score([(a>=cut,b>=cut) for a,b in pairs])
        for k in ('windows','usable','released','correct_release','false_release','false_hold','correct_hold'):
            require(scores[k]==int(r[k]),(k,r))
        require(pct(scores['usable'],scores['windows'])==r['usable_pct'],r)
    previous=read('../signal_gaps/results/HI_summary.csv')[:3]
    for r in previous:
        n=held=0
        for w in windows.values():
            for lost in combinations(range(10),2):
                n+=1
                held+=r['rule']=='strict' and strict(w,set(w)-set(lost))<8
        require((n,held,n-held)==tuple(int(r[x]) for x in ('agreeing','false_hold','correct_release')),r)
    return [dict(control='original_delivery_valid_credit',rows=len(audit)),
            dict(control='original_eligibility',rows=len(quality)),
            dict(control='earlier_agreeing_source',rows=len(previous))]


def score(pairs):
    n=len(pairs)
    usable=sum(x for x,y in pairs)
    releases=sum(y for x,y in pairs)
    wrong=sum(y and not x for x,y in pairs)
    held=sum(x and not y for x,y in pairs)
    return dict(windows=n,usable=usable,unusable=n-usable,released=releases,holds=n-releases,
        correct_release=releases-wrong,false_release=wrong,false_hold=held,correct_hold=n-releases-held,
        false_release_pct_of_unusable=pct(wrong,n-usable),false_hold_pct_of_usable=pct(held,usable),
        wrong_pct_of_releases=pct(wrong,releases),hold_pct=pct(n-releases,n),release_pct=pct(releases,n))


def views(k,w):
    series=[w[i][0] for i in range(10)]
    for size in (1,2):
        for start in range(11-size):
            level='low' if start==0 else 'high' if start==10-size else 'interior'
            yield example(k,w,series,size,start,level,'original',0)
        for start in range(0,10,size):
            for shift in (0,5):
                for label,rank in [('low',0),('high',10-size)]:
                    rotated=[series[(i+rank-start)%10]+shift*SCALE for i in range(10)]
                    yield example(k,w,rotated,size,start,label,'matched' if not shift else 'offset',shift)


def example(k,w,values,size,start,label,layout,shift):
    visible=[i for i in range(10) if i<start or i>=start+size]
    full=F(sum(values),10*SCALE)
    shown=F(sum(values[i] for i in visible),len(visible)*SCALE)
    credit=len(visible)  # Clean identifiers, synchronized and no duplicate after deletion.
    decisions=dict(rows8=int(len(visible)>=8),strict8=int(strict(w,visible)>=8),reconcile8=int(credit>=8),
                   reconcile9=int(credit>=9),slot_zero=int(credit>=8 and 0 in visible),
                   value_zero=int(credit>=8 and any(values[i]==0 for i in visible)))
    row=dict(layout=layout,lost=size,block=label,device=k[0],minute=k[1],start=start,offset_deg_s=shift,
             unit=w[0][3],remaining=credit,full_mean_deg_s=show(full),visible_mean_deg_s=show(shown),
             signed_error_deg_s=show(shown-full),**decisions)
    return row,shown-full


def challenge(windows):
    rows,groups,paired=[],defaultdict(list),defaultdict(dict)
    for k,w in windows.items():
        for r,e in views(k,w):
            rows.append(r)
            groups[r['layout'],r['lost'],r['block']].append((r,e))
            if r['layout']!='original':
                paired[r['layout'],r['lost'],k,r['start']][r['block']]=(r,e)
    summary=[]
    for (layout,lost,block),values in groups.items():
        avg=sum(e for r,e in values)/len(values)
        for t,g in product(TOLERANCE,GATES):
            scores=score([(r['remaining']>=8 and abs(e)<=t,r[g]) for r,e in values])
            summary.append(dict(layout=layout,lost=lost,block=block,tolerance_deg_s=float(t),
                rule=g,mean_signed_error_deg_s=show(avg),**scores))
    contrasts=[]
    for layout,lost,t,g in product(('matched','offset'),(1,2),TOLERANCE,GATES):
        pairs=[p for (name,size,_,_),p in paired.items() if name==layout and size==lost]
        n=len(pairs)
        low_only=high_only=agree_e=agree_i=same_answer=0
        for pair in pairs:
            a,b=[abs(pair[k][1])<=t for k in ('low','high')]
            x,y=[pair[k][0][g] for k in ('low','high')]
            low_only+=a and not b
            high_only+=b and not a
            agree_e+=a and b
            agree_i+=not (a or b)
            same_answer+=(a!=b and x==y)
        contrasts.append(dict(layout=layout,lost=lost,tolerance_deg_s=float(t),rule=g,
            pairs=n,low_only_eligible=low_only,high_only_eligible=high_only,both_eligible=agree_e,
            neither_eligible=agree_i,unchanged_decision_despite_different_truth=same_answer))
    return dict(windows=rows,summary=summary,paired=contrasts)


def run(out):
    for line in (HERE/'inputs.sha256').read_text().splitlines():
        digest,name=line.split(maxsplit=1)
        require(sha256((HERE/name).read_bytes()).hexdigest()==digest,name)
    w=source()
    tables={'controls':controls(w),**reading(),**challenge(w)}
    out.mkdir()
    for name,rows in tables.items():
        with (out/(name+'.csv')).open('w',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)
        print(name,len(rows))


if __name__=='__main__':
    run(HERE/(sys.argv[1] if len(sys.argv)==2 else 'fresh'))
