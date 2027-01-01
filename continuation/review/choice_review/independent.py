"""Independent finite-set, capacity recurrence and discrete-clock checks."""
from functools import lru_cache
from prior import HERE,load,read,check


def output(name):
    return read(HERE/'results'/(name+'.csv'))


def group(name,n):
    index={}
    for row in output(name):
        index.setdefault(tuple(list(row.values())[:n]),[]).append(row)
    return index


def check_claims(claims):
    attached={'count':set('123456789'),'accuracy':set('38'),'purpose':set('69'),'audience':{'9'}}
    asked={'count':set('123456789'),'accuracy':set('235689'),'purpose':set('5689'),'audience':set('369')}
    groups={'row':list('123456789'),'wording':['1','23','4','56','7','89'],
            'screen':['123','456','789'],'collection':['123456789']}
    items=group('checklist',3)
    for row in output('claims'):
        key=tuple(list(row.values())[:3])
        missing,borrowed=[],[]
        for q in items[key]:
            i,k=q['id'],q['topic']
            check(i in asked[k],'Unexpected prompt')
            allowed=set(next(g for g in groups[key[0]] if i in g))
            providers=allowed & attached[k]-{key[2]}
            if k=='accuracy' and key[1]=='1':
                providers=set()
            check(q['candidate_source_ids']==(' '.join(sorted(providers)) or 'none'),'Incorrect donor')
            if not providers:
                missing.append(i)
            elif i not in providers:
                borrowed.append(i)
        expected=[22,len(set(missing)),len(missing),len(borrowed),len(set(borrowed)-set(missing))]
        check(list(map(int,list(row.values())[3:]))==expected,'Checklist summary')
    return len(items),sum(map(len,items.values()))


def check_appeals():
    log=group('appeal_log',4)
    choices={'a':'w','b':'p','c':'p','d':'p','e':'','f':'p','g':'wp','h':'p'}
    names={'w':'web','p':'phone','-':'none'}
    @lru_cache(None)
    def solve(i,w,p,rule):
        if i==8:
            return 0,0,(),(),()
        k='abcdefgh'[i]
        candidates=[]
        for channel in ('p','w','-'):
            if channel!='-' and (channel not in choices[k] or not (p if channel=='p' else w)):
                continue
            score=solve(i+1,w-(channel=='w'),p-(channel=='p'),rule)
            skipped=int(channel=='-')
            candidates.append((score[0]+skipped,score[1]+int(skipped and k in 'bcfh'),
                               (skipped,)+score[2],('wp-'.index(channel),)+score[3],(names[channel],)+score[4]))
            if rule=='phone_first':
                break
        return min(candidates)
    for row in output('appeals'):
        key=tuple(list(row.values())[:4])
        web,phone,limit=map(int,key[:3])
        fills=solve(0,web,phone,key[3])[4]
        check(tuple(r['receipt'] for r in log[key])==fills,'Channel assignment')
        received=[i for i,c in zip('abcdefgh',fills) if c!='none']
        known=[i for i in received if i in 'abcdeg']
        assign=known[:limit]
        check(assign==[x['id'] for x in log[key] if x['review_order']],'Review order')
        expected=[len(received),sum(i in 'bcfh' for i in received),len(assign),sum(i in 'bcfh' for i in assign),
                  2,len(received)-len(known),len(known)-len(assign),8-len(received)]
        check(list(map(int,list(row.values())[4:]))==expected,'Appeal summary')
    return len(log)


def check_sharing(history,jobs):
    # Accumulate minute by minute instead of searching timestamps at each job.
    timeline={}
    for person in 'ABCDE':
        active=None
        tick={int(r['minute']):r['choice'] for r in history if r['person']==person}
        for m in range(-10,31):
            if m in tick:
                if tick[m]=='allow':
                    active=active if active is not None else m
                else:
                    active=None
            timeline[person,m]=active
    cases=group('jobs',3)
    receipts=group('copies',4)
    for key,rows in cases.items():
        sent_delay,use_delay=map(int,key[:2])
        for source,r in zip(jobs,rows):
            person=source['person']
            q,s,u=[int(source[k]) for k in ('queued','sent','used')]
            a=timeline[person,q]
            send_seen=timeline[person,s-sent_delay]
            use_seen=timeline[person,u-use_delay]
            current_s=timeline[person,s]
            current_u=timeline[person,u]
            can_send=a is not None and send_seen is not None
            if key[2]=='continuous':
                can_send &= send_seen==a
            can_use=can_send and use_seen is not None and (key[2]=='current' or use_seen==a)
            expected=[can_send,can_use,can_send and current_s is None,can_use and current_u is None,
                      can_send and current_s not in (None,a),can_use and current_u not in (None,a),
                      not can_use and a is not None and a==current_s==current_u]
            check(list(map(int,list(r.values())[-8:-1]))==list(map(int,expected)),'Propagation path')
            withdrawal=next((m for m in range(q+1,31) if timeline[person,m] is None),None)
            followup=str(max(s,withdrawal)) if can_send and withdrawal else ''
            check(r['followup_at']==followup,'Copy review')
    for row in output('recipient_summary'):
        key=tuple(list(row.values())[:4])
        sent={r['job']:r['followup_at'] for r in cases[key[:3]] if r['send']=='1'}
        check(set(sent)=={r['job'] for r in receipts.get(key,[])},'Copy inventory')
        deadline=-1 if key[3]=='never' else 30-int(key[3])
        expected=[len(sent),sum(bool(x) for x in sent.values()),sum(bool(x) and int(x)>deadline for x in sent.values())]
        check(list(map(int,list(row.values())[4:]))==expected,'Pending at minute 30')
    return sum(map(len,cases.values())),sum(map(len,receipts.values()))


if __name__=='__main__':
    a,b,h,j=load()
    print('Attachment scopes and questions',check_claims(a))
    print('Intake plans',check_appeals())
    print('Job stages by setting and recipient entries',check_sharing(h,j))
