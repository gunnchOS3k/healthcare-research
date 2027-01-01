"""Finite intake with separate human-review slots. No personal outcomes."""
from itertools import product
from prior import check

ROUTES=('web','phone','none')


def allocate(ids,options,phone_only,web,phone,rule):
    check(web>=0 and phone>=0 and rule in ('phone_first','protect'),'Invalid intake plan')
    if rule=='phone_first':
        slots={'web':web,'phone':phone}
        sequence=[]
        for i in ids:
            channel=next((k for k in ('phone','web') if k in options[i] and slots[k]),'none')
            sequence.append(channel)
            if channel!='none':
                slots[channel]-=1
        return tuple(sequence)
    feasible=product(*[tuple(k for k in ROUTES if k=='none' or k in options[i]) for i in ids])
    def rank(seq):
        missing=tuple(int(v=='none') for v in seq)
        return (sum(missing),sum(v for i,v in zip(ids,missing) if i in phone_only),missing,
                tuple(ROUTES.index(v) for v in seq))
    return min((seq for seq in feasible if seq.count('web')<=web and seq.count('phone')<=phone),key=rank)


def study(notices):
    cases={r['id']:r for r in notices}
    ids=sorted(cases)
    options={i:(set(cases[i]['channels'].split())|{'phone'}) & set(cases[i]['usable'].split()) for i in ids}
    phone_only={i for i in ids if cases[i]['usable']=='phone'}
    outcomes,log=[],[]
    for web,phone,slots,rule in product((0,2,3),range(5),(3,5),('phone_first','protect')):
        key=dict(web=web,phone=phone,review_slots=slots,rule=rule)
        assigned=allocate(ids,options,phone_only,web,phone,rule)
        valid=[i for i,ch in zip(ids,assigned) if ch!='none' and cases[i]['recorded'] in ('time','full')]
        booked=valid[:slots]
        stage=[]
        for i,ch in zip(ids,assigned):
            r=cases[i]
            reason=r['recorded'] or r['shown']
            has_reason=reason in ('time','full') and reason==r['recorded']
            capacity={'web':web,'phone':phone}
            if not options[i]:
                result='no listed usable route'
            elif not any(capacity[k] for k in options[i]):
                result='channel outage'
            elif ch=='none':
                result='intake full'
            elif not has_reason:
                result='clarification'
            elif i not in booked:
                result='review wait'
            else:
                result='review slot'
            stage.append(dict(**key,id=i,action=r['action'],reason=reason or 'missing',
                              missing_reason=int(not has_reason),reachable=' '.join(sorted(options[i])) or 'none',
                              phone_only=int(i in phone_only),receipt=ch,status=result,
                              review_order=booked.index(i)+1 if i in booked else ''))
        outcomes.append(dict(**key,receipts=len(ids)-assigned.count('none'),
                             phone_only_received=sum(x['phone_only'] for x in stage if x['receipt']!='none'),
                             review_assigned=len(booked),phone_only_assigned=sum(i in phone_only for i in booked),
                             missing_reasons=sum(x['missing_reason'] for x in stage),
                             clarification_queue=sum(x['status']=='clarification' for x in stage),
                             waiting_review=len(valid)-len(booked),no_receipt=assigned.count('none')))
        log.extend(stage)
    return dict(appeals=outcomes,appeal_log=log)
