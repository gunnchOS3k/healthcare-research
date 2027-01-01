"""Conditional permission simulation on fictional minute stamps."""
from itertools import product
from prior import check


def choices(history):
    states={}
    for r in sorted(history,key=lambda x:int(x['minute'])):
        choice=r['choice']
        at=int(r['minute'])
        check(at>=0 and choice in ('allow','decline','withdraw'),'Invalid event')
        series=states.setdefault(r['person'],[])
        check(not series or series[-1][0]<at,'Simultaneous events')
        episode=(series[-1][2] if series and series[-1][1]=='allow' else at) if choice=='allow' else None
        series.append((at,choice,episode))
    return states


def latest(events,time):
    return next(((v,e) for t,v,e in reversed(events) if t<=time),('unknown',None))


def evaluate(job,events,s_lag,u_lag,policy):
    q,s,u=[int(job[k]) for k in ('queued','sent','used')]
    check(0<=q<=s<=u and min(s_lag,u_lag)>=0 and policy in ('current','continuous'),'Invalid checkpoint')
    at_queue=latest(events,q)
    at_send=latest(events,s)
    at_use=latest(events,u)
    visible_send=latest(events,s-s_lag)
    visible_use=latest(events,u-u_lag)
    def qualifies(stage):
        return (stage[0]=='allow' and (policy=='current' or stage[1]==at_queue[1]))
    send=at_queue[0]=='allow' and qualifies(visible_send)
    use=send and qualifies(visible_use)
    valid=at_queue[0]=='allow' and at_queue==at_send==at_use
    def renewed(stage):
        return stage[0]=='allow' and stage[1]!=at_queue[1]
    def display(stage):
        return 'allow@'+str(stage[1]) if stage[0]=='allow' else stage[0]
    withdrawal=next((t for t,v,_ in events if t>q and v=='withdraw'),None)
    return dict(**job,at_queue=display(at_queue),at_send=display(at_send),send_seen=display(visible_send),
                at_use=display(at_use),use_seen=display(visible_use),
                send=int(send),use=int(use),wrong_send=int(send and at_send[0]!='allow'),
                wrong_use=int(use and at_use[0]!='allow'),renewed_send=int(send and renewed(at_send)),
                renewed_use=int(use and renewed(at_use)),blocked_continuous=int(valid and not use),
                followup_at=max(s,withdrawal) if send and withdrawal is not None else '')


def study(history,jobs):
    states=choices(history)
    main,details,pending,copies=[],[],[],[]
    for send_lag,use_lag,policy in product((0,5,10),(0,5,10),('current','continuous')):
        key=dict(send_lag=send_lag,use_lag=use_lag,policy=policy)
        trace=[evaluate(job,states.get(job['person'],[]),send_lag,use_lag,policy) for job in jobs]
        names=('send','use','wrong_send','wrong_use','renewed_send','renewed_use','blocked_continuous')
        main.append(dict(**key,**{name:sum(r[name] for r in trace) for name in names},
                         followups=sum(r['followup_at']!='' for r in trace)))
        details.extend(dict(**key,**row) for row in trace)
        for lag in ('0','5','10','never'):
            ledger=[]
            for r in trace:
                if not r['send']:
                    continue
                opened=r['followup_at']
                ack=opened+int(lag) if opened!='' and lag!='never' else ''
                unresolved=opened!='' and opened<=30 and (ack=='' or ack>30)
                ledger.append(dict(**key,ack_lag=lag,job=r['job'],person=r['person'],sent=r['sent'],
                                   followup_at=opened,ack_at=ack,pending_at_30=int(unresolved)))
            pending.append(dict(**key,ack_lag=lag,copies=len(ledger),
                                requests=sum(r['followup_at']!='' for r in ledger),
                                pending_at_30=sum(r['pending_at_30'] for r in ledger)))
            copies.extend(ledger)
    return dict(sharing=main,jobs=details,recipient_summary=pending,copies=copies)
