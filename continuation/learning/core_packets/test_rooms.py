"""Private instructor cross-check. Independent minute clock using only three learner packets.

No source program, historical table or study register is read. The clock implements the
guided 300 m, standard-shift examples. It deliberately rejects unrelated settings.
"""
from collections import defaultdict, Counter
import csv
from io import StringIO
from pathlib import Path
import re
from itertools import product
import unittest
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent


def extract(packet):
    with ZipFile(HERE / (packet+'.zip')) as z:
        def source(name):
            rows = list(csv.DictReader(StringIO(z.read('inputs/'+name+'.csv').decode())))
            result = {r['visit']:{k:int(v) for k,v in r.items() if k!='visit'} for r in rows}
            if len(result)!=len(rows) or any(min(r.values())<0 for r in result.values()):
                raise ValueError('Malformed input')
            return result
        return source('discharges'), source('requests'), z.read('lesson.md').decode()


def comparisons(text):
    pairs={}
    for section in text.split('\n## ')[1:]:
        lab=section.split(' / ',1)[1].split(' • ',1)[0]
        rows=re.findall(r'^- ([AB]) · (.+)$',section,re.M)
        if [k for k,_ in rows]!=['A','B']:
            raise ValueError('Paired prompts required')
        measures=re.findall(r'Retain both values of (\w+)',section)
        if len(measures)!=1:
            raise ValueError('A single metric required')
        choices=[]
        for _,raw in rows:
            choices.append(dict(part.lower().split(' = ',1) for part in raw.split(' · ')))
        if set(choices[0])!=set(choices[1]) or sum(choices[0][k]!=choices[1][k] for k in choices[0])!=1:
            raise ValueError('Exactly one control must change')
        pairs[lab]=(measures[0],choices)
    return pairs


def replay(packet,setting):
    """Sweep each minute. Book cleaners forward and use a separate terminal-slot ledger."""
    initial,raw,_=extract(packet)
    office=packet!='ward_chain'
    limited=packet=='desk_window'
    if setting.get('metres','300')!='300' or setting.get('roster','standard')!='standard':
        raise ValueError('Use standard 300 m settings')
    n=int(setting.get('early count',setting.get('early requests')))
    reserve=int(setting.get('reserve','0'))
    cut=int(setting.get('task cut %','0'))
    clean=int(setting.get('cleaning minutes','45'))
    requests={v:r for v,r in raw.items() if v.startswith('L') or int(v[1:])<=n}
    count=len(initial)+len(requests)
    if len(initial)!=8 or len(requests)!=n+4 or set(initial)&set(requests):
        raise ValueError('Unexpected census')
    rooms={r['room']:v for v,r in initial.items()}
    depart=defaultdict(list)
    gain=0
    for v,r in initial.items():
        longest=max(r['forms'],r['transport'])
        # The same monotone rounding function on both tasks commutes with max.
        saved=longest*cut//100
        gain+=saved
        depart[r['clear']+longest-saved].append(v)

    # Label every calendar minute by duty. Blank areas are unpaid.
    slots={}
    if office:
        hour=int(setting.get('relief hour',setting.get('start hour')))
        duty=int(setting.get('duty minutes',setting.get('desk minutes')))
        offset=int(setting.get('offset minutes','0' if setting.get('desk duty')=='first' else str(120-duty)))
        outage=int(setting['outage minutes'])
        if not (0<=offset<=120-duty) or offset%15 or duty%15 or hour not in (16,19):
            raise ValueError('Bad reservation')
        for day in range(2 if limited else 6):
            base=day*1440
            relief=base+hour*60
            for t in range(base+480,base+960):
                slots[t]='break' if 720<=t-base<750 else 'outage' if day==1 and 540<=t-base<540+outage else 'idle'
            for t in range(relief,relief+120):
                slots[t]='desk' if offset<=t-relief<offset+duty else 'idle'
    def fits(t,span):
        return all(slots.get(i)=='idle' for i in range(t,t+span))

    # 07:00–15:00 and 15:00–23:00 every day. Reserve the first whole
    # interval at or after each crew's last booking. No gap filling.
    next_free=[0,0]
    predecessor={}
    end_clean=defaultdict(list)
    def schedule(t,duration):
        options=[]
        for crew,opening in enumerate((420,900)):
            u=max(t,next_free[crew])
            while True:
                d,m=divmod(u,1440)
                if m<opening:
                    u=d*1440+opening
                if u+duration<=d*1440+opening+480:
                    options.append((u,crew))
                    break
                u=(d+1)*1440+opening
        start,c=min(options)
        next_free[c]=start+duration
        return start,c

    arrival=defaultdict(list)
    for v,r in requests.items():
        arrival[r['arrival']].append(v)
    waiting=[]
    released=set()
    placed={}
    posted={}
    clean_files=[]
    teaching={}
    audited=set()
    completed={}
    wait_area=0
    snapshots={}
    day_limit=2 if limited else 6
    for t in range(1440*day_limit+1):
        for v in sorted(depart[t]):
            duration=clean if v in initial else 45
            start,crew=schedule(t,duration)
            end_clean[start+duration].append(v)

        if t in completed:
            kind,v=completed[t]
            if kind=='post':
                released.add(v)
                posted[v]=t
            elif kind=='teach':
                teaching[(t-1)//1440]=v
            else:
                audited.add(v)
        for v in sorted(end_clean[t]):
            if office:
                clean_files.append(v)
            else:
                released.add(v)
        waiting.extend(sorted(arrival[t]))
        empty=sorted(rm for rm,v in rooms.items() if v in released)
        if t<1140 and reserve:
            empty=empty[:-reserve]
        if t==1140 and reserve:
            promote=sorted(arrival[t])[:reserve]
            waiting=promote+[v for v in waiting if v not in promote]
        for rm in empty:
            if not waiting:
                break
            v=waiting.pop(0)
            predecessor[v]=rooms[rm]
            rooms[rm]=v
            placed[v]=t
            r=requests[v]
            depart[t+r['stay']+max(r['forms'],r['transport'])].append(v)
        if office and t%15==0 and slots.get(t)=='idle':
            day,minute=divmod(t,1440)
            teachable=[v for v in posted if v not in teaching.values()]
            remaining=[v for v in posted if v not in audited]
            if 780<=minute<=840 and day not in teaching and teachable and fits(t,60):
                kind,v,span='teach',teachable[0],60
            elif clean_files and fits(t,15):
                kind,v,span='post',clean_files.pop(0),15
            elif remaining and fits(t,30):
                kind,v,span='audit',remaining[0],30
            else:
                kind=None
            if kind:
                for i in range(t,t+span):
                    slots[i]=kind
                completed[t+span]=(kind,v)

        if t in (1440,2880):
            snapshots[t]=(len(waiting),len(posted),len(audited),len(teaching),wait_area)
        if not office and len(released)==count:
            break
        if office and t>=2880 and t%1440==0 and (limited or len(posted)==count):
            break
        wait_area+=len(waiting)
    else:
        raise ValueError('Did not drain before guard')
    early,late=[sum(placed.get(v,t)-r['arrival'] for v,r in requests.items() if v[0]==prefix)
                for prefix in ('E','L')]
    if early+late!=wait_area:
        raise ValueError('Queue area differs from individual waits')
    if office:
        for v,at in placed.items():
            if at<posted.get(predecessor[v],t+1):
                raise ValueError('Unauthorized admission')
        minutes=Counter(k for i,k in slots.items() if i<t)
        if (sum(minutes.values())!=t//1440*600 or minutes['post']!=15*len(posted)
                or minutes['audit']!=30*len(audited) or minutes['teach']!=60*len(teaching)
                or minutes['desk']!=t//1440*duty):
            raise ValueError('Paid time mismatch')
    return dict(wait_min=wait_area,early=early,late=late,departure_advance_min=gain,
                board=snapshots[1440][0],posts48=snapshots.get(2880,(0,)*4)[1],
                audits48=snapshots.get(2880,(0,)*4)[2],classes48=snapshots.get(2880,(0,)*4)[3],
                wait48=snapshots.get(2880,(0,)*5)[4],stop_min=t,placed=len(placed),
                final_posts=len(posted),final_audits=len(audited))


class RoomPackets(unittest.TestCase):
    def pair(self, packet, lab, expected_metric):
        metric,settings=comparisons(extract(packet)[2])[lab]
        self.assertEqual(metric,expected_metric)
        a,b=[replay(packet,setting) for setting in settings]
        return a,b,b[metric]-a[metric]

    def test_reserve(self):
        a,b,diff=self.pair('ward_chain','Reserve','wait_min')
        self.assertEqual((a['early'],a['late'],a['board']),(1255,110,0))
        self.assertEqual((b['early'],b['late'],b['board']),(2950,980,1))
        self.assertEqual((a['wait_min'],b['wait_min'],diff),(1365,3930,2565))

    def test_overlap(self):
        a,b,diff=self.pair('ward_chain','Overlap','departure_advance_min')
        self.assertEqual((a['departure_advance_min'],b['departure_advance_min'],diff),(0,230,230))
        self.assertEqual(a['wait_min']-b['wait_min'],182)
        # Recompute the physical change from both tasks, independently of the clock.
        visits=extract('ward_chain')[0]
        durations=[(r['forms']//2,r['transport']//2) for r in visits.values()]
        self.assertEqual(sum(x+y for x,y in durations)-sum(min(x,y) for x,y in durations),diff)

    def test_reuse(self):
        a,b,diff=self.pair('ward_chain','Reuse','wait_min')
        self.assertEqual((a['wait_min'],b['wait_min'],diff),(3748,2826,-922))
        self.assertEqual((a['board'],b['board'],b['placed']),(1,0,13))
        self.assertEqual((b['early'],b['late']),(2486,340))

    def test_relief(self):
        a,b,diff=self.pair('capacity','Relief','wait_min')
        self.assertEqual((a['wait_min'],b['wait_min'],diff),(15105,11145,-3960))
        self.assertEqual((a['audits48'],b['audits48'],a['posts48'],b['posts48']),(16,13,21,28))
        self.assertEqual((a['stop_min'],b['stop_min']),(4320,2880))
        self.assertEqual((a['final_posts'],b['final_posts']),(28,28))

    def test_offset(self):
        a,b,diff=self.pair('desk_window','Offset','audits48')
        self.assertEqual((a['audits48'],b['audits48'],diff),(13,12,-1))
        self.assertEqual((a['wait_min'],b['wait_min'],a['late'],b['late']),(11025,10995,3810,3810))
        for r in (a,b):
            self.assertEqual((r['stop_min'],r['placed'],r['posts48'],r['classes48']),(2880,20,28,2))
            self.assertLessEqual(r['wait_min'],600*r['placed'])

    def test_common_endpoint_rules(self):
        # Check that the two separate instructions agree through the common horizon.
        for early,hour,minutes,order,outage in product((9,16),(16,19),(30,60),('first','last'),(0,120)):
            base={'early requests':early,'start hour':hour,'desk minutes':minutes,
                  'desk duty':order,'outage minutes':outage}
            paired={'early count':early,'relief hour':hour,'duty minutes':minutes,
                    'offset minutes':0 if order=='first' else 120-minutes,'outage minutes':outage}
            a,b=replay('capacity',base),replay('desk_window',paired)
            for key in ('wait48','board','posts48','audits48','classes48'):
                self.assertEqual(a[key],b[key],(key,base))
            self.assertEqual(b['wait48'],b['wait_min'])

    def test_boundary_and_single_control(self):
        text=extract('desk_window')[2]
        pair=comparisons(text)['Offset'][1]
        with self.assertRaisesRegex(ValueError,'reservation'):
            replay('desk_window',dict(pair[1],**{'offset minutes':105}))
        bad=text.replace('Duty minutes = 30','Duty minutes = 60',1)
        with self.assertRaisesRegex(ValueError,'one control'):
            comparisons(bad)


if __name__=='__main__':
    unittest.main()
