"""HI-04. Enumerate undated script delivery permutations, without making up timestamps."""
from collections import Counter
from itertools import permutations, product

from common import CONT,read,require

SOURCE = CONT/'informatics'
ORDERS = tuple(''.join(x) for x in permutations('IDC'))
SCOPES = {
    'all':ORDERS,
    'intake_before_desk':tuple(o for o in ORDERS if o.index('I')<o.index('D')),
    'confirmation_last':tuple(o for o in ORDERS if o[-1]=='C'),
    'confirmation_first':tuple(o for o in ORDERS if o[0]=='C')}
RULES = ('last','last_nonempty','confirmed','hold_conflict','require_timestamp')


def checked_forms():
    forms = read(SOURCE/'HI-04'/'inputs'/'forms.csv')
    prior = read(CONT/'labs'/'HI-04'/'comparison.csv')
    original = [dict(list(r.items())[1:]) for r in read(SOURCE/'results'/'audit.csv') if r['project']=='HI-04']
    require(prior==original and len(prior)==16,'Original HI discrepancy')
    require(len({r['visit'] for r in forms})==len(forms)==4,'Source visit IDs')
    recovered = []
    for r in forms:
        require(r['intake_id'] and r['intake_id']==r['desk_id'] and r['intake_route'] and
                r['intake_route']==r['desk_route'] and r['confirmed_language'],'Source prerequisite')
        for trial in ('dual','prefill','confirm','identity absent'):
            if trial=='identity absent':
                outcome,field = 'hold','missing ID'
            else:
                initial = r['intake_language']
                check = trial=='confirm'
                chosen = r['confirmed_language'] if check else r['desk_language'] if trial=='dual' else initial
                changes = int(check and chosen!=initial)
                typed = 2+bool(initial)+changes+3*(trial=='dual')
                outcome = 'complete' if chosen==r['confirmed_language'] else 'language discrepancy'
                field = f'{typed} entries + {int(check)} checks'
            recovered.append(dict(stream=r['visit'],trial=trial,outcome=outcome,field=field))
    require(recovered==prior,'Reconstructed outcomes differ')
    return forms


def classify(r,order,rule,masked,frequency):
    require(order in ORDERS and rule in RULES,'Unknown delivery case')
    if (not r['intake_id'] or r['intake_id']!=r['desk_id'] or
        not r['intake_route'] or r['intake_route']!=r['desk_route'] or not r['confirmed_language']):
        return 'attribution_hold'
    if masked and frequency[r['intake_id']]!=1:
        return 'attribution_hold'
    if rule=='require_timestamp':
        return 'policy_hold'
    data = {'I':r['intake_language'],'D':r['desk_language'],'C':r['confirmed_language']}
    values = [data[s] for s in order]
    if rule=='hold_conflict' and len(set(values)-{''})>1:
        return 'policy_hold'
    if rule=='confirmed':
        final = data['C']
    elif rule=='last':
        final = values[-1]
    else:
        final = next((v for v in reversed(values) if v),'')
    if not final:
        return 'missing'
    return 'match' if final==data['C'] else 'discrepant'


def study():
    forms = checked_forms()
    frequency = Counter(r['intake_id'] for r in forms)
    rows, detail = [],[]
    for scope,masked,rule in product(SCOPES,(0,1),RULES):
        control = dict(order_evidence=scope,masked_visit=masked,rule=rule)
        orders = SCOPES[scope]
        statuses = {}
        for r in forms:
            key = r['visit']
            statuses[key] = {order:classify(r,order,rule,masked,frequency) for order in orders}
            for order,outcome in statuses[key].items():
                detail.append(dict(**control,visit=key,delivery=order,outcome=outcome))
        groups = [set(d.values()) for d in statuses.values()]
        def interval(label):
            return sum(v=={label} for v in groups),sum(label in v for v in groups)
        low,high = interval('match')
        dmin,dmax = interval('discrepant')
        mmin,mmax = interval('missing')
        def witness(best):
            return ' '.join(f'{k}={min(v,key=lambda o:((v[o]=="match")!=best,o))}' for k,v in statuses.items())
        rows.append(dict(**control,visits=len(forms),joint_orders=len(orders)**len(forms),
                         min_matches=low,max_matches=high,min_discrepant=dmin,max_discrepant=dmax,
                         min_missing=mmin,max_missing=mmax,attribution_holds=interval('attribution_hold')[0],
                         policy_holds=interval('policy_hold')[0],order_sensitive=sum(len(v)>1 for v in groups),
                         min_witness=witness(False),max_witness=witness(True)))
    return rows,detail
