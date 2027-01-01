"""Two resources with separate denominators, backup acceptance and update posting."""
from itertools import product
from common import data,match,export


def accepted(src,review,slots,dispatch):
    replies = {}
    for ticket,liaison,day,delay in sorted(src):
        if liaison not in ('yes','no') or (liaison=='yes')!=bool(day) or int(delay)<0:
            raise ValueError('Invalid referral')
        replies[ticket] = int(day) if day else None
    reserved = [t for t,d in replies.items() if d is None or d>review][:slots]
    backup = [t for t in reserved if replies[t] is None or replies[t]>review+1]
    recycle = []
    if dispatch=='recycle':
        recycle = [t for t,d in replies.items() if t not in reserved and (d is None or d>review+1)][:slots-len(backup)]
    result = []
    for ticket,_,_,delay in sorted(src):
        d = replies[ticket]
        owner = 'Original' if d is not None else 'School'
        if ticket in backup+recycle:
            d,owner = review+1,'Backup'
        result.append((ticket,int(ticket in reserved),owner,d,d+int(delay) if d is not None else None,
                       int(ticket in recycle)))
    return result


def control():
    src = data('CP-03')
    grid,log = [],[]
    for target in (3,5):
        for review,slots in [(0,0),*product((2,4),(1,2,4))]:
            label = f'Target {target} review {review} slots {slots}'
            rows = accepted(src,review,slots,'reserve')
            misses = [(int(r[3] is None or r[3]>target),int(r[4] is None or r[4]>target)) for r in rows]
            grid.append((label,sum(x for x,y in misses),sum(y for x,y in misses),
                         sum(r[1] for r in rows),sum(r[2]=='Backup' for r in rows),sum(r[2]=='School' for r in rows)))
            log.extend((label,*r[:5],*miss) for r,miss in zip(rows,misses))
    return [match('CP-03',grid),match('handoff',log)]


def posts(rows,capacity):
    if capacity<1:
        raise ValueError('Posting capacity')
    queue = sorted((r[4],r[0]) for r in rows if r[4] is not None)
    last = available = 0
    posted = {}
    for ready,ticket in queue:
        if ready>last:
            last,available = ready,capacity
        if not available:
            last,available = last+1,capacity
        available -= 1
        posted[ticket] = last
    return posted


def status(accepted,eligible,posted,limit):
    if accepted is None or accepted>limit:
        return 'await_acceptance'
    if eligible>limit:
        return 'await_lag'
    if posted>limit:
        return 'await_desk'
    return 'logged'


def run(out):
    src = data('CP-03')
    grid,log = [],[]
    for key in product((3,5),(2,4),(1,2,4),('reserve','recycle'),(1,2,4)):
        target,review,slots,dispatch,c = key
        rows = accepted(src,review,slots,dispatch)
        dates = posts(rows,c)
        ref = posts(accepted(src,review,slots,'reserve'),c)
        timely = {k for k,d in dates.items() if d<=target}
        before = {k for k,d in ref.items() if d<=target}
        flags = []
        for ticket,reserved,owner,d,ready,reused in rows:
            posted = dates.get(ticket)
            reason = status(d,ready,posted,target)
            flags.append(reason)
            log.append((*key,ticket,reserved,reused,d,owner,owner if d is not None and d<=target else 'School',
                        ready,posted,reason,int(ticket in timely-before),int(ticket in before-timely)))
        pending,waiting,delayed,logged = (flags.count(k) for k in ('await_acceptance','await_lag','await_desk','logged'))
        filled = sum(r[2]=='Backup' for r in rows)
        grid.append((*key,8-pending,logged,pending,waiting,delayed,filled,slots-filled,sum(r[5] for r in rows),
                     len(timely-before),len(before-timely)))
    prefix = 'target review slots dispatch update_capacity '
    export(out,'CP-03',prefix+'accepted updates await_acceptance await_lag await_desk filled unused recycled '
           'gained displaced',grid)
    export(out,'tickets',prefix+'ticket reserved recycled accepted_day final_owner owner_at_target '
           'ready_day posted_day status gained displaced',log)
