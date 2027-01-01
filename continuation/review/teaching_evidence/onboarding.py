"""Practice, demonstrated skill and apparent closure in a fictional queue."""
from itertools import product
from common import data,control,export

TICKETS = data('HE-03/queue.csv')
COURSES = {r['course']:{k for k,y in r.items() if y=='1'} for r in data('HE-03/practice.csv')}
PATTERNS = {'day':('01','02'),'balanced':('01','10'),'night':('10','14')}
BLOCKS = {'neither':(),'day':('day',),'night':('night',),'both':('day','night')}
KEYS = 'course day_slots failures verification'


def route(course,day,night,misses=(),verified=(),priority=True,legacy_failure=False):
    rehearsed = COURSES[course]-{'permission'}
    decisions = []
    for shift,cap in (('day',day),('night',night)):
        group = [r for r in TICKETS if r['shift']==shift]
        practiced = [r['ticket'] for r in group if r['topic'] in rehearsed]
        failed = practiced[:1] if legacy_failure else misses
        waiting = []
        for r in group:
            ticket,topic = r['ticket'],r['topic']
            if topic=='permission':
                reason = 'mandatory'
            elif topic not in rehearsed:
                reason = 'unpracticed'
            elif ticket in failed and shift in verified:
                reason = 'extra help'
            else:
                decisions.append((ticket,shift,topic,'practiced','course',int(ticket in failed)))
                continue
            waiting.append((ticket,shift,topic,reason))
        if priority:
            waiting.sort(key=lambda r:(r[3]!='mandatory',r[0]))
        decisions.extend((*r,'desk' if i<cap else 'open',0) for i,r in enumerate(waiting))
    return decisions


def replay():
    summary,log = [],[]
    for c,d,n,s,p in product(COURSES,range(4),range(4),(0,1),(0,1)):
        key = f'{c} day {d} night {n} stress {s} priority {p}'
        rows = route(c,d,n,verified=BLOCKS['both'],priority=p,legacy_failure=s)
        day,night = (sum(r[1]==k and r[4]=='open' for r in rows) for k in ('day','night'))
        desk = sum(r[4]=='desk' for r in rows)
        waiting = day+night
        required = sum(r[3:5]==('mandatory','open') for r in rows)
        summary.append((key,waiting,desk+waiting,len(rows)-desk-waiting,night,day,desk,required))
        log.extend((key,*r[:5]) for r in rows)
    return [control('HE-03',summary),control('routing',log)]


def run(out):
    cases,log = [],[]
    for k in product(COURSES,range(5),PATTERNS,BLOCKS):
        c,d,f,v = k
        rows = route(c,d,4-d,PATTERNS[f],BLOCKS[v])
        visible = sum(r[4]=='open' for r in rows)
        hidden = sum(r[-1] for r in rows)
        mandatory = sum(r[2]=='permission' and r[4]=='open' for r in rows)
        unresolved = [r for r in rows if r[-1] or r[4]=='open']
        day = sum(r[1]=='day' for r in unresolved)
        cases.append((*k,visible,hidden,len(unresolved),day,len(unresolved)-day,mandatory,
                      sum(r[4]=='desk' for r in rows),len(BLOCKS[v]),4-d))
        log.extend((*k,*r,int(r[0] in PATTERNS[f]),int(r in unresolved)) for r in rows)
    export(out,'HE-03',KEYS+' visible_open hidden unresolved day_unresolved night_unresolved mandatory_open desk_used blocks night_slots',cases)
    export(out,'tickets',KEYS+' ticket shift topic reason disposition hidden failed unresolved',log)
