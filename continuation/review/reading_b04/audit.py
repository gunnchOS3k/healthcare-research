"""A fixed-card appeal exercise. Local aggregate arithmetic only."""
import csv
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OLD = HERE.parents[1] / 'oversight'
PREV = HERE.parent / 'oversight_limits/results'
ROLES = ('first','peer','specialist')
VIEWS = ('direct','peer','specialist')
ORDERS = ('disputes','cues')
SPLITS = {'whole':(1,6,60),'early':(1,4,40),'late':(5,6,20)}
SCOPE = {'pilot','partial','complete'}


def require(ok, why):
    if not ok:
        raise ValueError(why)


def pin():
    for line in (HERE/'inputs.sha256').read_text().splitlines():
        digest,name = line.split('  ',1)
        require(sha256((HERE/name).read_bytes()).hexdigest()==digest, name)


def read(path):
    with (HERE/path).open(newline='') as stream:
        return list(csv.DictReader(stream))


def write(folder,name,rows):
    with (folder/(name+'.csv')).open('x',newline='') as stream:
        writer = csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        for r in rows:
            writer.writerow({k:f'{float(v):.8f}' if isinstance(v,F) else v for k,v in r.items()})


def key(rows,*keys):
    result = {tuple(str(r[k]) for k in keys):r for r in rows}
    require(len(result)==len(rows) and all(all(k) for k in result),'ambiguous key')
    return result


def action(r,strict=False):
    numerator,denominator = int(r['late']),int(r['scheduled'])
    require(0<=numerator<=denominator and denominator>0, 'invalid counts')
    return 'review' if 5*numerator >= denominator+int(strict) else 'monitor'


def gap(b,r,strict=False):
    fields = [f for f in ('scheduled','late','scope') if r[f]!=b[f]]
    return fields + (['rule'] if b['recommendation']!=action(r,strict) else [])


def bind(register,briefs,cards):
    source = key(register,'period','area')
    texts = key(briefs,'brief')
    by_month = key(briefs,'period','area')
    labels = key(cards,'brief')
    require(source.keys()==by_month.keys()==set(product((f'M{m:02}' for m in range(1,7)),('East','West')))
            and labels.keys()==texts.keys()=={(f'D{i:02}',) for i in range(1,13)}, 'unpaired')
    obs, truth, score = {}, {}, {}
    for (i,), b in sorted(texts.items()):
        r = source[b['period'],b['area']]
        require(r['priority'] in ('high','low') and r['scope'] in SCOPE and b['scope'] in SCOPE|{''}
                and b['recommendation'] in ('review','monitor'), 'invalid category')
        votes = {role:labels[i,][role] for role in ROLES}
        require(set(votes.values())<={'hold','pass'},'invalid card')
        obs[i] = dict(month=int(b['period'][1:]),high=r['priority']=='high',
                      cue=not b['scope'] or b['recommendation']!=action(b),**votes)
        truth[i] = (b,r)
        score[i] = bool(gap(b,r))
    return obs,truth,score


def inputs():
    base = OLD/'AI-05/inputs'
    for name in ('briefs.csv','register.csv'):
        require((base/name).read_bytes()==(OLD/'AI-04/inputs'/name).read_bytes(), 'divergent copy')
    return bind(*(read(base/(name+'.csv')) for name in ('register','briefs','cards')))


def rubric(truth):
    result,checks,detail = [],[],[]
    for i,(b,r) in truth.items():
        errors = gap(b,r)
        fields = {'scheduled':r['scheduled'],'late':r['late'],'scope':r['scope'],'rule':action(r)}
        for field,reference in fields.items():
            value = b['recommendation'] if field=='rule' else b[field] or 'missing'
            cell = dict(brief=i,period=b['period'],area=b['area'],field=field,expected=reference,recorded=value)
            result.append(dict(**cell,exact_match=int(reference==value),priority=r['priority'],
                rule_left=5*int(r['late']),rule_right=int(r['scheduled'])))
            if field in errors:
                detail.append(dict(**cell,effect=('context lost' if field=='scope' else
                    'wrong action' if field=='rule' else 'changes implied action'
                    if action(b)!=action(r) else 'count only')))
        checks.append(dict(brief=i,period=b['period'],area=b['area'],registered_late=r['late'],
            registered_scheduled=r['scheduled'],brief_late=b['late'],brief_scheduled=b['scheduled'],
            source_scope=r['scope'],brief_scope=b['scope'] or 'missing',expected=action(r),
            reported=b['recommendation'],from_brief=action(b),correct_fields=4-len(errors),
            wrong_action=int('rule' in errors),masked=int('rule' in errors and action(b)==b['recommendation']),
            scope_gap=int('scope' in errors),faulty=int(bool(errors))))
    return result,checks,detail


def earlier(obs,score,truth):
    log = []
    def compare(table,rows,*ids):
        previous = key(read(table),*ids)
        expected = key(rows,*ids)
        require(previous.keys()==expected.keys(), str(table)+' rows')
        for ident,before in previous.items():
            now = {k:str(v) for k,v in expected[ident].items()}
            require(before==now, (ident,before,now))
        log.append(dict(file=table.name,matched_rows=len(rows),columns=len(rows[0])))
    fields,checks,errors = rubric(truth)
    compare(PREV/'scored_tasks.csv',checks,'brief')
    compare(PREV/'factual_log.csv',errors,'brief','field')
    rollup,trace = [],[]
    for scope,role,cap in [('none','none',0), *product(('high','all'),ROLES[1:],(3,12))]:
        heading = f'{scope} {role} up to {cap}' if cap else 'first only'
        chosen = [i for i in obs if scope=='all' or obs[i]['high']][:cap]
        count = Counter()
        for i,o in obs.items():
            second = o[role] if i in chosen else 'unread'
            held = 'hold' in (o['first'],second)
            miss = score[i] and not held
            clean = held and not score[i]
            count.update(dict(high_missed=int(miss and o['high']),all_missed=int(miss),
                false_holds=int(clean),high_defects=int(score[i] and o['high'])))
            trace.append(dict(setting=heading,brief=i,high=int(o['high']),faulty=int(score[i]),
                first=o['first'],second=second,held=int(held),escaped=int(miss),false_hold=int(clean),
                disagree=int(i in chosen and o['first']!=second)))
        rollup.append(dict(setting=heading,second_reads=len(chosen),extra_minutes=4*len(chosen),**count))
    compare(OLD/'results/AI-05.csv',rollup,'setting')
    compare(OLD/'results/AI-05-trace.csv',trace,'setting','brief')
    compare(HERE/'../../labs/AI-05/comparison.csv',rollup,'setting')
    routes, rows, costs = [],[],[]
    for role,order,minutes,c in product(ROLES[1:],('priority','visible'),(0,12,20,28,40,72),(0,2,4,8)):
        ids = sorted([i for i in obs if obs[i]['first']=='pass'],
                     key=lambda i:(not obs[i]['high'],order=='visible' and not obs[i]['cue'],i))
        spent, appointments = 0,{}
        for i in ids:
            if spent+4+c>minutes:
                break
            second = obs[i][role]
            audit = second=='pass' and c>0
            spent += 4+c*int(audit)
            appointments[i] = (second,audit,spent)
        cols = dict(role=role,order=order,minutes=minutes,check_cost=c)
        counters = Counter()
        for i,o in obs.items():
            second,audit,at = appointments.get(i, ('unread',False,''))
            source_flag = audit and score[i]
            hold = 'hold' in (o['first'],second) or source_flag
            miss, clean = score[i] and not hold, hold and not score[i]
            counters.update(dict(disagreements=int(second=='hold'),source_checks=int(audit),
                agreement_catches=int(source_flag),high_missed=int(o['high'] and miss),
                all_missed=int(miss),clean_holds=int(clean)))
            if c in (0,4):
                reason = ('original hold' if o['first']=='hold' else 'unread' if second=='unread'
                    else 'disagreement' if second=='hold' else 'source mismatch' if source_flag
                    else 'reference matches' if audit else 'unchecked agreement')
                rows.append(dict(**cols,brief=i,priority='high' if o['high'] else 'low',
                    cue=int(o['cue']),position=ids.index(i)+1 if i in ids else 0,
                    first=o['first'],second=second,source_checked=int(audit),minutes_after=at,
                    reason=reason,held=int(hold),faulty=int(score[i]),miss=int(miss),clean_hold=int(clean)))
        (routes if c in (0,4) else costs).append(dict(**cols,spent=spent,reads=len(appointments),
            unread_passes=len(ids)-len(appointments),**counters))
    keys = ('role','order','minutes','check_cost')
    compare(PREV/'routing.csv',routes,*keys)
    compare(PREV/'source_cost.csv',costs,*keys)
    compare(PREV/'tabletop.csv',rows,*keys,'brief')
    return fields,log


def agreement(a,b,c,d):
    n = a+b+c+d
    require(n>0,'empty table')
    po = F(a+d,n)
    pe = F((a+b)*(a+c)+(c+d)*(b+d),n*n)
    return dict(n=n,pass_pass=a,pass_hold=b,hold_pass=c,hold_hold=d,
                agreement=po,chance=pe,kappa=(po-pe)/(1-pe) if pe!=1 else '')


def metrics(obs,score):
    paired = []
    for left,right in combinations(ROLES,2):
        cells = Counter((o[left],o[right]) for o in obs.values())
        counts = [cells[a,b] for a,b in product(('pass','hold'),repeat=2)]
        paired.append(dict(left=left,right=right,**agreement(*counts),
            faulty_both_pass=sum(score[i] and o[left]==o[right]=='pass' for i,o in obs.items()),
            clean_both_hold=sum(not score[i] and o[left]==o[right]=='hold' for i,o in obs.items())))
    data = {r['measure']:int(r['count']) for r in read('external.csv')}
    a,b,c,d = (data[k] for k in ('both_usable','ai_only_usable','human_only_usable','neither_usable'))
    counts = agreement(a,b,c,d)
    flags = data['broad_flags']
    retained = data['broad_overlap_human_fail']
    return paired, [dict(**counts,three_way_equal=data['three_class_equal'],
        collapsed_mismatches=a+d-data['three_class_equal'],human_fail=b+d,strict_flags=c+d,
        strict_missed=b,broad_flags=flags,broad_missed=b+d-retained,
        extra_flags=flags-c-d,extra_overlap=retained-d)]


def queue(obs, reader, order):
    require(reader in VIEWS and order in ORDERS, 'unknown strategy')
    ranks, holds = {},set()
    for i,o in obs.items():
        first = o['first']
        second = o[reader] if reader!='direct' else first
        if 'hold' in (first,second):
            holds.add(i)
        ranks[i] = (not o['high'],order=='cues' and not o['cue'],first==second)
    return ranks, holds


def selections(ranks,slots,appeal='none'):
    """Return the ID-first set and every tied subset. No source results."""
    require(slots>=0 and (appeal in ranks or appeal=='none'),'reservation')
    levels = defaultdict(list)
    for i,k in ranks.items():
        levels[(i!=appeal,k)].append(i)
    prefix = []
    for level in sorted(levels):
        block = sorted(levels[level])
        need = slots-len(prefix)
        if len(block)>need:
            return [tuple(prefix)+tail for tail in combinations(block,need)]
        prefix += block
    return [tuple(prefix)]


def outcome(obs,score,calls,holds,checked):
    seen = set(checked)
    final = (holds-seen) | {i for i in seen if calls[i]}
    wrong = {i for i in obs if score[i] and i not in final}
    clean = {i for i in final if not score[i]}
    return dict(missed=len(wrong),high_missed=sum(obs[i]['high'] for i in wrong),
                clean_holds=len(clean),unexamined_holds=len(holds-seen),
                unexamined_passes=len(obs.keys()-holds-seen),
                newly_held=len(final-holds),reopened=len(holds-final),
                wrong_reopened=len(wrong & holds),
                missed_ids=' '.join(sorted(wrong)),clean_hold_ids=' '.join(sorted(clean)))


def experiment(obs,truth,score):
    runs,appeals,ties,example,baseline = [],[],[],[],[]
    for period,(begin,end,budget) in SPLITS.items():
        batch = {i:o for i,o in obs.items() if begin<=o['month']<=end}
        _,initial = queue(batch,'direct','disputes')
        baseline.append(dict(batch=period,briefs=len(batch),**outcome(batch,score,{},initial,())))
        for reader,order,cost in product(VIEWS,ORDERS,range(1,13)):
            ranks,holds = queue(batch,reader,order)
            second = 0 if reader=='direct' else 4*len(batch)
            slots = (budget-second)//cost
            alternatives = selections(ranks,slots)
            reference = alternatives[0]
            common = dict(batch=period,reader=reader,order=order,cost=cost)
            info = dict(budget=budget,second_minutes=second,source_checks=len(reference),
                        spent=second+cost*len(reference),spare=budget-second-cost*len(reference))
            for rule in ('inclusive','strict_error'):
                calls = {i:bool(gap(*truth[i],strict=(rule=='strict_error'))) for i in batch}
                for appeal in ('none',*sorted(holds)):
                    chosen = selections(ranks,slots,appeal)[0]
                    changes = outcome(batch,score,calls,holds,chosen)
                    controls = dict(**common,rule=rule,appeal=appeal)
                    (runs if appeal=='none' else appeals).append(dict(**controls,**info,
                        checked=' '.join(chosen),examined_appeal=int(appeal in chosen) if appeal!='none' else '',
                        displaced=' '.join(sorted(set(reference)-set(chosen))),**changes))
                    if period=='late' and cost==4 and reader in ('direct','specialist'):
                        for i,o in batch.items():
                            new = calls[i] if i in chosen else i in holds
                            example.append(dict(**controls,brief=i,first=o['first'],
                                second=o.get(reader,'unread'),priority='high' if o['high'] else 'low',
                                cue=int(o['cue']),provisional='hold' if i in holds else 'pass',
                                checked=int(i in chosen),final='hold' if new else 'pass',
                                register='hold' if score[i] else 'pass',match=int(new==score[i])))
            for rank,chosen in enumerate(alternatives,1):
                ties.append(dict(**common,choice=rank,checked=' '.join(chosen),
                                 **outcome(batch,score,score,holds,chosen)))
    return dict(decisions=runs,appeals=appeals,ties=ties,late=example,baseline=baseline)


def run(folder):
    pin()
    obs,truth,score = inputs()
    fields,history = earlier(obs,score,truth)
    paired,external = metrics(obs,score)
    results = dict(fields=fields,history=history,paired=paired,public_check=external,
                   **experiment(obs,truth,score))
    folder = Path(folder).resolve()
    require(HERE in folder.parents,'use a fresh local directory')
    folder.mkdir()
    for name,rows in results.items():
        write(folder,name,rows)


if __name__=='__main__':
    run(sys.argv[1])
