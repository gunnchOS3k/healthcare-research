"""Offline check of source roles and fixed-label administrative contrasts."""
import csv
from decimal import Decimal as Dec
from itertools import permutations, product
from pathlib import Path
from collections import defaultdict
from hashlib import sha256
from io import StringIO
import sys

D=Path(__file__).resolve().parent
ARMS=(1,2,3,4)
LAGS=(0,1,5,6,15,30)


def check(ok,msg):
    if not ok:
        raise ValueError(msg)


def read(path):
    with (D/path).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))


def encode(data):
    out=StringIO()
    w=csv.DictWriter(out,list(data[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(data)
    return out.getvalue().encode()


def notice():
    rows=[r for r in read('../citation_paths/positions.csv') if r['candidate']=='G08'
          and r['direction']=='reference' and r['linked']=='MED/31593271']
    check(len(rows)==1 and rows[0]['position']=='4' and rows[0]['seed']=='42644762','citation position')
    refs=[r for r in read('../citation_paths/metadata_check.csv') if r['pmid']=='31593271']
    check(len(refs)==1 and refs[0]['doi']=='10.1001/jama.2019.11982' and
          'Retractedand republished from MED/31593257' in refs[0]['relations'],'metadata changed')
    papers=read('reports.csv')
    check([(r['pmid'],r['status']) for r in papers]==[('30419103','retracted'),('31593271','corrected')],
          'version roles')
    return papers


def counts(mean,n):
    # Closed half-width of 0.005 events per participant, integer arithmetic.
    x=int(100*Dec(mean))
    return [v for v in range(n*(x//100+2)) if abs(200*v-2*x*n)<=n]


def audit_paper(r):
    possible=[counts(r['mean_'+k],int(r['n_'+k])) for k in ('i','u')]
    check(all(len(v)==1 for v in possible),'no unique count')
    i,u=[v[0] for v in possible]
    total=int(r['hospital'])+int(r['ed'])
    check(total==int(r['total']),'event total')
    score=Dec(r['score_i'])-Dec(r['score_u'])
    return dict(pmid=r['pmid'],status=r['status'],mean_i_minus_u=Dec(r['mean_i'])-Dec(r['mean_u']),
                compatible_i=i,compatible_u=u,implied=i+u,reported=total,
                arithmetic_residual=i+u-total,score_n=int(r['score_n_i'])+int(r['score_n_u']),
                score_raw_i_minus_u=score,score_adjusted=r['adjusted'],
                score_adjusted_interval_contains_zero=int(Dec(r['low'])<=0<=Dec(r['high'])))


def key(r):
    return int(r['fallback']), int(r['stagger']), r['rule']


def gap(primary,backup,due,lag):
    timely=[s for s in (primary,backup) if s is not None and s<=due]
    return not timely or (len(timely)==2 and max(timely)+lag>due)


def operational():
    traces=defaultdict(dict)
    for row in read('../care_coordination/results/transition_map.csv'):
        w=int(row['workers_per_desk'])
        for lag in LAGS:
            tasks=traces[key(row)+(lag,w)]
            check(row['task'] not in tasks,'duplicate task')
            first,second=[int(row[x]) if row[x] else None for x in ['primary_at','reply']]
            tasks[row['task']]=gap(first,second,int(row['due']),lag)
    check(len(traces)==288 and all(set(v)=={f'J{n}' for n in range(1,11)} for v in traces.values()),'task set')
    counts={k:sum(v.values()) for k,v in traces.items()}
    seen=set()
    for r in read('../reading_g08/results/deadlines.csv'):
        k=key(r)+(int(r['release_minutes']),int(r['workers_per_desk']))
        flags={t for t,v in traces[k].items() if v}
        check(k not in seen and counts[k]==int(r['all_gaps']) and
              flags==set(filter(None,r['gap_ids'].split('|'))),'gap identity')
        seen.add(k)
    check(seen==counts.keys(),'deadline groups')
    pairs=set()
    for r in read('../reading_g08/results/adjacent.csv'):
        g=key(r)+(int(r['release_minutes']),)
        a,b=int(r['from_workers']),int(r['to_workers'])
        check((g,a) not in pairs and b==a+1 and int(r['verified_change'])==
              counts[g+(b,)]-counts[g+(a,)],'pair orientation')
        pairs.add((g,a))
    check(len(pairs)==216,'adjacent groups')
    return traces


def order_test(traces,order):
    check(sorted(order)==list(ARMS),'one-to-one map')
    n=swapped=case_conflicts=total=actual=changed=flips=ties_broken=ties_created=0
    for g in sorted({k[:4] for k in traces}):
        base=[traces[g+(w,)] for w in ARMS]
        real=[sum(v.values()) for v in base]
        labels=[real[t-1] for t in order]
        for i,w in enumerate(order):
            n+=int(real[i]!=labels[i])
            swapped+=int(w!=i+1)
            case_conflicts+=sum(base[i][j]!=base[w-1][j] for j in base[i])
        total+=sum(labels)
        actual+=sum(real)
        for a in range(3):
            ref=real[a+1]-real[a]
            wrong=labels[a+1]-labels[a]
            changed+=ref!=wrong
            flips+=ref*wrong<0
            ties_broken+=ref==0 and wrong!=0
            ties_created+=ref!=0 and wrong==0
    check(total==actual,'internal sum')
    return dict(source_for_labels_1_to_4='-'.join(map(str,order)),sum_gaps=total,wrong_source_cells=swapped,
                changed_totals=n,changed_task_flags=case_conflicts,changed_deltas=changed,
                opposite_signs=flips,ties_broken=ties_broken,ties_created=ties_created)


def build():
    for line in (D/'inputs.sha256').read_text().splitlines():
        h,path=line.split()
        check(sha256((D/path).read_bytes()).hexdigest()==h,'version drift '+path)
    trial=encode([audit_paper(r) for r in notice()])
    traces=operational()
    labels=encode([order_test(traces,p) for p in permutations(ARMS)])
    return {'arithmetic.csv':trial,'labels.csv':labels}


if __name__=='__main__':
    check(sys.argv[1:] in ([],['--write']),'usage: python3 -B run.py [--write]')
    for name,contents in build().items():
        if sys.argv[1:]:
            with (D/name).open('xb') as f:
                f.write(contents)
        check(contents==(D/name).read_bytes(),name)
    print('Both trial versions and 24 relabelings matched')
