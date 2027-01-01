"""Two independent raw-input checks without importing either study model."""
import csv
from collections import Counter, defaultdict
from itertools import permutations, product
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1]


def rows(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


def check(ok, message):
    if not ok:
        raise ValueError(message)


def pe_check():
    daily = defaultdict(dict)
    for r in rows(BASE/'queues'/'PE-02'/'inputs'/'requests.csv'):
        daily[int(r['day'])][int(r['id'])] = {f:int(v) for f,v in r.items()}
    retained = {int(r['day']):r for r in rows(HERE/'results'/'pe_days.csv') if r['tie_policy']=='ascending'}
    total = {0:[],1:[]}
    for d,requests in daily.items():
        forms = {}
        for spaced in (0,1):
            arrival = {i:15+req['deviation']+(6*(i-1) if spaced else ((i-1)//10)*60)
                       for i,req in requests.items()}
            todo = set(requests)
            at_desk, appointments = {},{}
            free_desk = 0
            reviewers = [0,0]
            # One-minute dispatch. No duplicate desk task in the frozen main contrast.
            for t in range(2000):
                if free_desk<=t:
                    eligible = [i for i in todo if arrival[i]<=t]
                    if eligible:
                        k = min(eligible,key=lambda i:(arrival[i],i))
                        todo.remove(k)
                        free_desk = t+requests[k]['desk']
                        at_desk[k] = free_desk + 8*requests[k]['repeat']
                for z in range(2):
                    if reviewers[z]>t:
                        continue
                    ready = [i for i in at_desk if at_desk[i]<=t]
                    if ready:
                        k = min(ready,key=lambda i:(at_desk[i],i))
                        del at_desk[k]
                        reviewers[z] = t+requests[k]['review']
                        appointments[k] = reviewers[z]
                if len(appointments)==60:
                    break
            check(len(appointments)==60,'Day unfinished')
            outcomes = {}
            for i,p in requests.items():
                elapsed = appointments[i]-arrival[i]
                waiting = elapsed-p['desk']-8*p['repeat']-p['review']
                outcomes[i] = waiting,elapsed,appointments[i]
                total[spaced].append(outcomes[i])
            forms[spaced] = outcomes
        prev,after = forms[0],forms[1]
        dq = [after[i][0]-prev[i][0] for i in requests]
        dx = [after[i][2]-prev[i][2] for i in requests]
        record = retained[d]
        check(record['queue_change']==f'{sum(dq)/60:.6f}' and
              record['absolute_exit_change']==f'{sum(dx)/60:.6f}' and
              int(record['later_exit'])==sum(x>0 for x in dx) and
              int(record['later_despite_less_queue'])==sum(x>0 and q<0 for q,x in zip(dq,dx)),d)
    for r in rows(HERE/'results'/'pe.csv'):
        if (r['reviewers'],r['duplicate'],r['tie_policy'])==('2','0','ascending'):
            estimates = total[int(r['spaced'])]
            check([f'{sum(vals)/3600:.6f}' for vals in zip(*estimates)]==
                  [r[k] for k in ('mean_queue','mean_elapsed','mean_exit')],'Main means')
    return len(daily),sum(map(len,total.values()))


def hi_check():
    forms = rows(BASE/'informatics'/'HI-04'/'inputs'/'forms.csv')
    multiplicity = Counter(q['intake_id'] for q in forms)
    result = rows(HERE/'results'/'hi.csv')
    orders = [''.join(p) for p in permutations('CDI')]
    n = 0
    for row in result:
        subset = row['order_evidence']
        allowed = {'all':orders,'intake_before_desk':['IDC','ICD','CID'],
                   'confirmation_first':['CID','CDI'],'confirmation_last':['IDC','DIC']}[subset]
        rule = row['rule']
        tally = []
        for choices in product(allowed,repeat=len(forms)):
            stats = Counter()
            for q,seq in zip(forms,choices):
                if row['masked_visit']=='1' and multiplicity[q['intake_id']]!=1:
                    stats['attribution_holds'] += 1
                    continue
                if rule=='require_timestamp':
                    stats['policy_holds'] += 1
                    continue
                sources = dict(I=q['intake_language'],D=q['desk_language'],C=q['confirmed_language'])
                final = ''
                conflicts = False
                for stage in seq:
                    candidate = sources[stage]
                    if candidate and final and candidate!=final:
                        conflicts=True
                    if rule=='confirmed':
                        if stage=='C':
                            final=candidate
                    elif rule=='last' or candidate:
                        final=candidate
                if rule=='hold_conflict' and conflicts:
                    stats['policy_holds']+=1
                elif not final:
                    stats['missing']+=1
                elif final!=q['confirmed_language']:
                    stats['discrepant']+=1
                else:
                    stats['matches']+=1
            check(sum(stats.values())==4,'Missing visit')
            tally.append(stats)
        n+=len(tally)
        check(int(row['joint_orders'])==len(tally),'Order count')
        for key in ('matches','missing','discrepant'):
            for prefix,fn in [('min',min),('max',max)]:
                check(int(row[prefix+'_'+key])==fn(r[key] for r in tally),'Form boundary')
        for key in ('policy_holds','attribution_holds'):
            check({r[key] for r in tally}=={int(row[key])},'Unexpected disposition')
    return len(result),n


if __name__=='__main__':
    print('PE-02 matched synthetic days and journey runs',*pe_check())
    print('HI-04 checked summaries and complete order assignments',*hi_check())
