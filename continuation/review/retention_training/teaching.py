"""A session can satisfy a skill only for roles that can attend."""
from itertools import product
from controls import check

NAMES={('desk','amend'):'Correction',('analyst','audit'):'Assurance',
       ('desk','export'):'DeskExport',('analyst','export'):'AnalystExport'}
LINKS={('desk','book'):'D1',('desk','amend'):'D2',('desk','export'):'D3',
       ('analyst','filter'):'A1',('analyst','audit'):'A2',('analyst','export'):'A3'}


def plan(tasks,shared,selected):
    check(shared in (0,1) and set(selected)<=set(NAMES),'Invalid session')
    label='+'.join(sorted(NAMES[p] for p in selected)) or 'Baseline'
    rows=[]
    participants=0
    export=[]
    for role in ('desk','analyst'):
        for t in tasks:
            check(t[role] in ('0','1') and t['lesson'] in ('0','1') and t['drill'] in ('0','1'),
                  'Missing skill status')
            if t[role]=='0':
                continue
            pair=role,t['skill']
            attending=pair in selected
            time=int(t['add_minutes']) if attending else 0
            participants+=time
            if attending and pair[1]=='export':
                export.append(time)
            lesson=int(t['lesson']=='1' or attending)
            drill=int(t['drill']=='1' or attending)
            rows.append(dict(shared=shared,plan=label,role=role,skill=t['skill'],card=LINKS[pair],
                             lesson=lesson,drill=drill,assessment=1,additional_minutes=time,
                             incomplete=1-lesson*drill,exam_only=int(not (lesson or drill))))
    check(len({r['card'] for r in rows})==len(rows)==6,'Role map is incomplete')
    instructor=participants-(min(export) if shared and len(export)==2 else 0)
    desk,analyst=[sum(r['incomplete'] for r in rows if r['role']==role) for role in ('desk','analyst')]
    return dict(shared=shared,plan=label,instructor=instructor,participants=participants,
                incomplete=desk+analyst,exam_only=sum(r['exam_only'] for r in rows),
                worst=max(desk,analyst),desk=desk,analyst=analyst),rows


def choose(plans,shared,budget,priority):
    check(priority in ('coverage','exam') and shared in (0,1) and budget>=0,'Invalid objective')
    fields=('worst','incomplete','exam_only') if priority=='coverage' else ('exam_only','worst','incomplete')
    candidates=[p for p in plans if p['shared']==shared and p['instructor']<=budget]
    score=lambda p:tuple(p[k] for k in fields)
    minimum=min(map(score,candidates))
    ties=sorted((p for p in candidates if score(p)==minimum),key=lambda p:(p['instructor'],p['plan']))
    head=dict(shared=shared,budget=budget,priority=priority)
    top=ties[0]
    summary=dict(**head,incomplete=top['incomplete'],exam_only=top['exam_only'],worst=top['worst'],
                 instructor=top['instructor'],participants=top['participants'],desk=top['desk'],
                 analyst=top['analyst'],tied=len(ties),plan=top['plan'])
    return summary,[dict(**head,plan=p['plan'],instructor=p['instructor'],selected=int(p==top)) for p in ties]


def schedules(tasks):
    plans,coverage,decisions,ties=[],[],[],[]
    for shared in (0,1):
        for bits in product((0,1),repeat=len(NAMES)):
            active={key for key,on in zip(NAMES,bits) if on}
            p,rows=plan(tasks,shared,active)
            plans.append(p)
            coverage.extend(rows)
        for budget,policy in product(range(39),('coverage','exam')):
            summary,eligible=choose(plans,shared,budget,policy)
            decisions.append(summary)
            ties.extend(eligible)
    return dict(training=decisions,plans=plans,coverage=coverage,ties=ties)
