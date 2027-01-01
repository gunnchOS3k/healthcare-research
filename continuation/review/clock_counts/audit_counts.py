"""C1. Compatibility of published integer margins, without any participant rows."""
import csv
from decimal import Decimal
from hashlib import sha256
from itertools import product
from pathlib import Path

ROOT=Path(__file__).resolve().parent
SITES=('Banda','Bwaise','Makindye')


def check(condition,message):
    if not condition:
        raise ValueError(message)


def rows(path):
    with path.open(encoding='utf8',newline='') as f:
        return list(csv.DictReader(f))


def freeze():
    manifest=ROOT/'inputs.sha256'
    check(sha256(manifest.read_bytes()).hexdigest()=='4da7521a78e2e947e29fc2d1574bfb162ae02ed3cd087df2bede48a7faa4322e',
          'input manifest changed')
    for line in manifest.read_text().splitlines():
        digest,file=line.split('  ',1)
        check(sha256((ROOT/file).read_bytes()).hexdigest()==digest,file)


def counts():
    fresh=rows(ROOT/'counts.csv')
    values={}
    for r in fresh:
        d=values.setdefault(r['location'],{})
        k=r['field']
        check(k not in d,'duplicate field')
        d[k]=Decimal(r['value']) if '.' in r['value'] else int(r['value'])
    old=rows(ROOT/'../reading_b03/aggregates.csv')
    earlier={(r['location'],r['metric']):int(r['count']) for r in old}
    mapping={'tn':'present_as_present','tp':'missing_as_missing',
             'fp':'present_as_missing','fn':'missing_as_present'}
    comparison=dict(gee0_rf0='neither',gee0_rf1='forest_only',gee1_rf0='gee_only',gee1_rf1='both')
    for table in ('Table3','Table5','Table6'):
        for k,prior in (comparison if table=='Table6' else mapping).items():
            check(values[table][k]==earlier[table,prior],f'{table} differs from earlier extraction')
    return values


def margins(c):
    a,g,t=c['Table3'],c['Table5'],c['Table6']
    n=c['Methods']['returned']*5
    missing=c['Results']['all_missing_nights']
    recorded=n-missing
    for row in (a,g):
        check((row['tp']+row['fn'],row['tn']+row['fp'])==(missing,recorded),'truth imbalance')
    check(sum(t.values())==n and t['gee1_rf0']+t['gee1_rf1']==g['tp']+g['fp'],'GEE mismatch')
    check(t['gee0_rf0']+t['gee1_rf1']==c['ComparisonText']['agreement'],'agreement mismatch')
    return missing,recorded


def rounds(num,den,target):
    """Conservative interval includes both exact half-unit boundaries."""
    check(type(den) is int and 0<den and 0<=num<=den,'invalid ratio')
    center=target*100
    check(center==int(center),'need hundredths')
    return abs(200*num-2*int(center)*den)<=den


def compatible(c):
    missing,recorded=margins(c)
    pair=c['Table6']
    out=[]
    for label,text,reference,joint in (
        ('forest','ForestText','Table3',pair['gee1_rf1']+pair['gee0_rf1']),
        ('GEE','GEEText','Table5',pair['gee1_rf1']+pair['gee1_rf0'])):
        rates=c[text]
        tps=[i for i in range(missing+1) if rounds(i,missing,rates['sensitivity'])]
        tns=[i for i in range(recorded+1) if rounds(i,recorded,rates['specificity'])]
        for tp,tn in product(tps,tns):
            if not rounds(tp+tn,missing+recorded,rates['accuracy']):
                continue
            pos=tp+recorded-tn
            out.append(dict(model=label,tp=tp,tn=tn,fp=recorded-tn,fn=missing-tp,correct=tn+tp,
                            predicted_missing=pos,table6_positive=joint,delta=pos-joint,
                            matches_matrix=int((tp,tn)==(c[reference]['tp'],c[reference]['tn']))))
    check(sum(r['matches_matrix'] for r in out)==2,'published summary mismatch')
    return out


def interval(n,a,b):
    check(all(type(i) is int for i in (a,b,n)) and 0<=a<=n and 0<=b<=n,'count outside margins')
    return max(0,a+b-n),min(a,b)


def difference(n,a,b):
    """Symmetric difference of two positive sets in one truth class."""
    low,high=interval(n,a,b)
    return a+b-2*high,a+b-2*low


def compare(c):
    missing,recorded=margins(c)
    g,t,a=c['Table5'],c['Table6'],c['Table3']
    pos=t['gee1_rf1']+t['gee0_rf1']
    u,v=interval(g['tp']+g['fp'],g['tp'],t['gee1_rf1'])
    w,z=interval(g['fn']+g['tn'],g['fn'],t['gee0_rf1'])
    result=[]
    all_changes={}
    score_g=g['tp']+g['tn']
    for tp in range(u+w,v+z+1):
        fp=pos-tp
        # Within each GEE stratum, assign that many positives to the missing class.
        start,end=max(u,tp-z),min(v,tp-w)
        check(start<=end,'impossible stratum intersection')
        m= difference(missing,a['tp'],tp)
        r= difference(recorded,a['fp'],fp)
        lo,hi=m[0]+r[0],m[1]+r[1]
        score=tp+recorded-fp
        result.append(dict(table6_tp=tp,table6_fp=fp,gee1_tp_low=start,gee1_tp_high=end,
                           gee0_tp_low=tp-end,gee0_tp_high=tp-start,
                           forest_correct=score,gee_correct=score_g,accuracy_den=missing+recorded,
                           advantage_count=score-score_g,min_changes=lo,max_changes=hi))
        for changed in range(lo,hi+1,2):
            all_changes.setdefault(changed,[]).append((tp,score))
    by_change=[]
    for changed,points in sorted(all_changes.items()):
        xs,scores=zip(*points)
        check(sorted(xs)==list(range(min(xs),max(xs)+1)),'noncontiguous TP set')
        by_change.append(dict(changed=changed,tp_min=min(xs),tp_max=max(xs),
                              correct_min=min(scores),correct_max=max(scores),
                              denominator=missing+recorded,gee_correct=score_g,
                              lower_possible=int(min(scores)<score_g),tie_possible=int(score_g in scores),
                              higher_possible=int(max(scores)>score_g)))
    return result,by_change


def logits(c):
    b=c['Table4']
    out=[]
    for job,night in product((0,1),range(1,6)):
        center=b['intercept']+b['night']*night+b['job']*job
        half=Decimal('0.00005')*(1+night+job)
        lo,hi=center-half,center+half
        label='positive' if lo>0 else ('negative' if hi<0 else 'uncertain')
        out.append(dict(job=job,night=night,logit=center,lower=lo,upper=hi,half_rule=label))
    return out


def crossfoot(c,sites):
    d={(r['section'],int(r['row'])):r for r in sites}
    keys=set(product(['night'],range(1,6)))|set(product(['children'],range(4)))
    check(len(sites)==len(d) and set(d)==keys,'incomplete partition')
    figures={'night':dict.fromkeys(SITES,0),'children':dict.fromkeys(SITES,0)}
    for key,r in d.items():
        unseen=[s for s in SITES if r[s]=='NA']
        residual=int(r['all_missing'])-sum(int(r[s]) for s in SITES if s not in unseen)
        check(residual==0,'a row total does not reconcile')
        check(not unseen or (key==('children',3) and unseen==['Makindye']),'unexpected unavailable cell')
        for site in SITES:
            # Only under the disjoint, exhaustive and same-domain assumption.
            figures[r['section']][site]+=residual if site in unseen else int(r[site])
    for section,sums in figures.items():
        check(sum(sums.values())==c['Results']['all_missing_nights'],'total')
        check(sum(int(r['all_nights']) for r in sites if r['section']==section)==
              5*c['Methods']['returned'],'night denominator')
    totals=[dict(site=s,night_sum=figures['night'][s],children_sum=figures['children'][s],
                 delta=figures['children'][s]-figures['night'][s]) for s in SITES]
    endpoints=[]
    for j in (1,5):
        reported=c['Results'][f'night{j}_missing']
        shown=int(d['night',j]['all_missing'])
        additional=c['Methods']['issued']-int(d['night',j]['all_nights'])
        endpoints.append(dict(night=j,table_missing=shown,table_n=int(d['night',j]['all_nights']),
                              narrative_missing=reported,narrative_n=c['Methods']['issued'],
                              possible_by_addition=int(0<=reported-shown<=additional)))
    return totals,endpoints


def evaluate():
    freeze()
    c=counts()
    states,changes=compare(c)
    geography,dates=crossfoot(c,rows(ROOT/'sites.csv'))
    return {'rounded':compatible(c),'forest':states,'changes':changes,'logits':logits(c),
            'site_totals':geography,'cohorts':dates}


def export(dest):
    results=evaluate()
    dest.mkdir(exist_ok=True)
    for name,table in results.items():
        with (dest/(name+'.csv')).open('w',encoding='utf8',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=table[0].keys(),lineterminator='\n')
            writer.writeheader()
            writer.writerows(table)
    return {k:len(t) for k,t in results.items()}


if __name__=='__main__':
    print(export(ROOT/'results'))
