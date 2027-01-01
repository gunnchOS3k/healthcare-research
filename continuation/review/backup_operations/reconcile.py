"""Scripted calendar review. No automatic changes or real systems."""
from collections import defaultdict
from itertools import product
from common import data,control,export


def group(rows):
    actions = defaultdict(set)
    ids = defaultdict(list)
    for r in rows:
        actions[r['slot']].add((int(r['base']),r['request']))
        ids[r['slot']].append(r['ticket'])
    return actions,ids


def classify(requests,revision):
    if revision is None:
        return 'absent'
    if len(requests)>1:
        return 'conflict'
    if any(v!=revision for v,request in requests):
        return 'version'
    return 'eligible'


def replay():
    rows = data('HG-03/paper')
    restored = data('HG-03/restored')
    summary,detail = [],[]
    for n,unit,rev,omit in product((4,8),('East','West'),(0,1),(0,1)):
        label = f'{unit} tickets {n} reverse {rev} missingB {omit}'
        events,_ = group(rows[:n][::-1 if rev else 1])
        current = {r['slot']:int(r[unit]) for r in restored if not (r['slot']=='B' and omit)}
        eligible = stale = 0
        for slot in sorted(events):
            version = current.get(slot)
            reason = classify(events[slot],version)
            ok = reason=='eligible'
            eligible += ok
            stale += int(ok and any(v!=version for v,r in events[slot]))
            detail.append((label,slot,version,reason,'Verifier' if ok else 'Review lead'))
        summary.append((label,len(events)-eligible,eligible,n-sum(map(len,events.values())),stale))
    return [control('HG-03',summary),control('ledger',detail)]


def simulate(raw,current,b_return,c_edit,staff,order,target):
    actions,tickets = group(raw)
    def version(slot,minute):
        if slot=='B' and b_return=='late' and minute<8:
            return None
        value = current.get(slot)
        if slot=='C' and c_edit and c_edit<=minute:
            return value+1
        return value
    def sequence(slot):
        valid = classify(actions[slot],version(slot,0))=='eligible'
        return (0 if order=='alphabetic' else int(valid!=(order=='eligible_first')),slot)
    states = defaultdict(int)
    stale = 0
    log = []
    for i,slot in enumerate(sorted(actions,key=sequence)):
        finish = 4*(i//staff+1)
        latest = version(slot,target)
        reason = classify(actions[slot],latest)
        reviewed = version(slot,finish) if finish<=target else None
        first = classify(actions[slot],reviewed) if finish<=target else ''
        result = ('unreviewed' if finish>target else 'changed' if reviewed!=latest else
                  'eligible' if reason=='eligible' else 'exception')
        states[result] += 1
        stale += first=='eligible' and reason!='eligible'
        log.append((slot,'+'.join(tickets[slot]),'+'.join(f'{v}-{r}' for v,r in sorted(actions[slot])),
                    i%staff+1,finish,reviewed,first,latest,reason,result,
                    'Verifier' if result=='eligible' else 'Review lead'))
    original_end = 4*((len(actions)+staff-1)//staff)
    latest_end = (max(target,original_end)+4*((states['changed']+staff-1)//staff)
                  if states['changed'] else original_end)
    return (states['eligible'],states['exception'],states['unreviewed'],states['changed'],stale,
            original_end,latest_end,sum(x[8]!='eligible' for x in log)),log


def run(out):
    paper = data('HG-03/paper')
    restored = data('HG-03/restored')
    grid,trace = [],[]
    for key in product(('East','West'),('immediate','late'),(0,6),(1,2),
                       ('alphabetic','eligible_first','exception_first'),(12,24)):
        unit = key[0]
        current = {r['slot']:int(r[unit]) for r in restored}
        result,ledger = simulate(paper,current,*key[1:])
        grid.append((*key,*result))
        trace.extend((*key,*row) for row in ledger)
    prefix = 'unit b_return c_edit_min verifiers order target_min '
    export(out,'HG-03',prefix+'eligible exceptions unreviewed changed stale_eligible initial_end '
           'checked_end unresolved_after_review',grid)
    export(out,'reconciliation',prefix+'slot tickets requests reviewer finish reviewed_revision first_status '
           'current_revision current_status disposition next_role',trace)
