"""Offline coverage, counting and rubric demonstrations."""
from pathlib import Path
from itertools import product
from collections import defaultdict
import argparse,csv,hashlib
ROOT=Path(__file__).resolve().parent


def load(key,file):
    with (ROOT/key/'inputs'/(file+'.csv')).open() as f:
        return list(csv.DictReader(f))


def put(out,key,header,rows):
    with (out/(key+'.csv')).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header.split())
        w.writerows(rows)


def curriculum(out):
    tasks=load('HE-01','tasks')
    blocks=['Correction','Assurance','Export']
    settings=[]
    detail=[]
    plans=[]
    for mask in product((0,1),repeat=3):
        chosen=[block for block,on in zip(blocks,mask) if on]
        minutes=sum(int(t['add_minutes']) for t in tasks if t['block'] in chosen)
        for role in ['desk','analyst','union']:
            key=role+' '+('+'.join(chosen) or 'baseline')
            gaps=[]
            for t in tasks:
                if role!='union' and int(t[role])==0:
                    continue
                l,d=(int(t[c]=='0' and t['block'] not in chosen) for c in ('lesson','drill'))
                gaps.append((l,d))
                detail.append([key,t['skill'],l,d])
            missing=sum(max(pair) for pair in gaps)
            exam=sum(min(pair) for pair in gaps)
            settings.append([key,missing,sum(x for x,y in gaps),sum(y for x,y in gaps),minutes,exam])
            if role=='union':
                plans.append((missing,exam,minutes,key))
    best=[]
    for budget in (0,10,20,30):
        eligible=[p for p in plans if p[2]<=budget]
        choice=min(eligible)
        best.append([budget,*choice,sum(p[:2]==choice[:2] for p in eligible)])
    put(out,'HE-01','setting incomplete_tasks missing_lessons missing_drills minutes exam_only',settings)
    put(out,'map','setting skill missing_lesson missing_drill',detail)
    put(out,'minutes','budget incomplete_tasks exam_only minutes setting tied_plans',best)


def count_cards(cards):
    groups=defaultdict(set)
    rows=0
    people=set()
    for visit,person,status in cards:
        if status not in ('attended','canceled'):
            raise ValueError('Unknown status')
        groups[visit].add(status)
        if status=='attended':
            rows+=1
            people.add(person)
    conflict=sum(len(g)>1 for g in groups.values())
    unique=sum('attended' in g for g in groups.values())
    return [rows,unique,len(people),unique-conflict],conflict


def dashboard(out):
    original=[(r['visit'],r['person'],r['status']) for r in load('HE-02','attendance')]
    truth=count_cards(original)[0][1]
    settings=[]
    for repeat,wrong,missing,conflict in product((0,1),repeat=4):
        cards=[(k,p,'attended' if k=='D' and wrong else s) for k,p,s in original if not (k=='C' and missing)]
        cards+=original[1:2]*repeat+[('B','P2','canceled')]*conflict
        counts,flags=count_cards(cards)
        for rule,n in zip(('Rows','Visits','People','Unanimous'),counts):
            key=f'{rule} repeat {repeat} wrong {wrong} missing {missing} conflict {conflict}'
            settings.append([key,n-truth,n,len(cards),int(n==truth and cards!=original),flags])
    put(out,'HE-02','setting count_error reported_visits input_rows hidden_errors conflicts',settings)


def route(tickets,course,day,night,stress,priority):
    if min(day,night)<0:
        raise ValueError('Negative slots')
    trace=[]
    for shift,capacity in [('day',day),('night',night)]:
        waiting=[]
        fails=stress
        for t in sorted(tickets,key=lambda x:x['ticket']):
            if t['shift']!=shift:
                continue
            topic=t['topic']
            if topic=='permission':
                reason='mandatory'
            elif not int(course[topic]):
                reason='unpracticed'
            elif fails:
                reason='extra help'
                fails-=1
            else:
                trace.append([t['ticket'],shift,topic,'practiced','course'])
                continue
            waiting.append([t['ticket'],shift,topic,reason])
        if priority:
            waiting.sort(key=lambda t:t[3]!='mandatory')
        for i,entry in enumerate(waiting):
            trace.append([*entry,'desk' if i<capacity else 'open'])
    unserved=[t for t in trace if t[-1]=='open']
    covered=sum(t[-1]=='course' for t in trace)
    routed=len(trace)-covered
    n=len(unserved)
    late=sum(t[1]=='night' for t in unserved)
    return [n,routed,covered,late,n-late,routed-n,sum(t[3]=='mandatory' for t in unserved)],trace


def helpdesk(out):
    rows=[]
    detail=[]
    tickets=load('HE-03','queue')
    for course,day,night,stress,priority in product(load('HE-03','practice'),range(4),range(4),(0,1),(0,1)):
        setting=f"{course['course']} day {day} night {night} stress {stress} priority {priority}"
        counts,trace=route(tickets,course,day,night,stress,priority)
        rows.append([setting,*counts])
        detail.extend([[setting,*r] for r in trace])
    put(out,'HE-03','setting uncovered routed covered night_uncovered day_uncovered desk_handled mandatory_uncovered',rows)
    put(out,'routing','setting ticket shift topic reason disposition',detail)


def rating(key,script,linked,style,threshold,gate):
    evidence=int(key['evidence'])
    trade=max(int(key['initial_trade']),linked*int(key['revised_trade']))
    carry=linked*int(key['carryover'])
    bonus=style*int('|' in script['first'])
    supported=int(evidence and trade and (not linked or carry))
    total=2*(evidence+trade+carry)+bonus
    passed=int(total>=threshold and (not gate or supported))
    return [evidence,trade,carry,bonus,supported,total,passed]


def leadership(out):
    with (ROOT/'features.csv').open() as f:
        features={r['code']:r for r in csv.DictReader(f)}
    scripts=load('HE-04','responses')
    if len(scripts)!=len(features) or {s['code'] for s in scripts}!=set(features):
        raise ValueError('Incomplete feature table')
    rows=[]
    trace=[]
    for linked,style,threshold,gate in product((0,1),(0,2,4),(4,5,6),(0,1)):
        setting=f'linked {linked} style {style} threshold {threshold} gate {gate}'
        scores={}
        for s in scripts:
            code=s['code']
            scores[code]=rating(features[code],s,linked,style,threshold,gate)
            trace.append([setting,code,*scores[code]])
        rows.append([setting,scores['A'][-2]-scores['C'][-2],sum(t[-1] for t in scores.values()),
                     scores['C'][-1],1-scores['A'][-1],
                     sum(t[-1]>t[-3] for t in scores.values()),sum(t[-1]<t[-3] for t in scores.values())])
    put(out,'HE-04','setting supported_margin passes slogan_pass supported_fail unsupported_passes missed_supported',rows)
    put(out,'scores','setting code evidence trade carry style_points supported score passed',trace)


def run(dest):
    for line in (ROOT/'freeze.txt').read_text().splitlines()[1:]:
        digest,path=line.split()
        if hashlib.sha256((ROOT/path).read_bytes()).hexdigest()!=digest:
            raise ValueError('Changed source '+path)
    dest.mkdir(parents=True,exist_ok=True)
    for fn in (curriculum,dashboard,helpdesk,leadership):
        fn(dest)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--output',type=Path,default=ROOT/'results')
    run(p.parse_args().output)
