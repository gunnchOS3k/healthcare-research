import unittest,itertools,collections
import clocks as c
class TimeResolution(unittest.TestCase):
    def test_bounds_exhaustive(self):
        # Treat only floored stamps as observed. Re-enumerate possible exact visits.
        for w in (1,2,3,4):
            for a,g,x,p,y in itertools.product(range(2),range(3),range(1,3),range(3),range(1,4)):
                first=a+g;end=first+x
                z=end+p;finish=z+y
                raw=[a,first,end,z,finish]
                bins=[(t//w)*w for t in raw]
                b,u,v,r,t=bins
                cases=[]
                for i,j,k in itertools.product(range(b,b+w),range(u,u+w),range(r,r+w)):
                    if i<=j and j+x<=k and v<=j+x<v+w and t<=k+y<t+w:cases.append(k-i-x)
                stamps=[[(u,0),(v,x)],[(r,0),(t,y)]]
                self.assertEqual(c.bounds(b,stamps,w),(min(cases),max(cases)))
    def test_primary_records_independent(self):
        # Check complete feasible start sets for every visit at 15-minute resolution.
        w=15
        for row in c.rows(c.D/'visits.csv'):
            d,i,h,b,w0,approx,low,high,collision,a,s,f,p,q,z,x=map(int,row.values())
            choices=lambda v:range(v//w*w,v//w*w+w)
            intervals=[(s,[f]+([f+8] if h else []))]
            if h and b:intervals.append((p,[q]))
            intervals.append((z,[x]))
            work=0
            spans=[(a//w*w,(a//w+1)*w-1,0)]
            for start,ends in intervals:
                feasible=[j for j in choices(start) if all(j+e-start in choices(e) for e in ends)]
                spans.append((min(feasible),max(feasible),ends[-1]-start));work+=ends[-1]-start
            def earliest(when):
                for l,r,duration in spans[1:]:
                    when=max(when,l)
                    if when>r:return None
                    when+=duration
                return when
            waits=[end-arrive-work for arrive in choices(a) for end in [earliest(arrive)] if end is not None]
            self.assertEqual((low,high),(min(waits),spans[-1][1]+spans[-1][2]-min(choices(a))-work))
            self.assertEqual(x-a-work,w0)
    def test_impossible(self):
        self.assertEqual(c.bounds(0,[[(0,0),(15,1)]],15),(0,14))
        for stages in [[[(0,0),(30,1)]],[[(30,0),(30,1)],[(15,0),(15,5)]],[[(4,0),(15,1)]],[]]:
            with self.assertRaises(ValueError):c.bounds(0,stages,15)
    def test_strict(self):
        for i in (59,60,61):
            v=c.assess((0,i,i+4,i+4,i+4,i+4,i+14),0,0,1)
            self.assertEqual((v[2],v[7],v[8]),(int(i>60),)*3)
    def test_identification(self):
        r={(v['width'],v['form_group']):v for v in c.rows(c.D/'paired.csv') if v['staff']=='2' and v['space']=='0'}
        self.assertEqual([(x['count_change'],x['lower'],x['upper']) for x in (r['15','all'],r['15','0'],r['15','1'])],[('-1254','-1998','-292'),('-213','-664','253'),('-1041','-1334','-545')])
        a=c.rows(c.D/'visits.csv')
        self.assertEqual(sum(int(x['same_bin_desk_starts']) for x in a),2)
        self.assertEqual(len(a),7200)
    def test_representative_day(self):
        days=c.requests()
        for staff in (2,3):
            for space,back in itertools.product(range(2),repeat=2):
                for d in days.values():
                    paths=c.timeline(d,staff,space,back)
                    desk=collections.Counter();room=collections.Counter()
                    for i,(a,s,f,p,q,z,x) in paths.items():
                        desk.update(range(s,f));desk.update(range(p,q))
                        room.update(range(z,x))
                        self.assertGreaterEqual(p,f+d[i][1]*8)
                        self.assertEqual(q-p,back*d[i][1]*d[i][3])
                    self.assertLessEqual(max(desk.values()),1)
                    self.assertLessEqual(max(room.values()),staff)
    def test_reproduction(self):
        for name,body in c.build().items():self.assertEqual((c.D/name).read_bytes(),body.encode())

class TeachingExample(unittest.TestCase):
    def test_independent_case(self):
        trials=[(194,249,255,255,255,258,270),(194,253,259,259,259,260,272),(180,249,255,255,255,269,281)]
        self.assertEqual(c.timeline(c.requests()[2],2,0,1)[38],list(trials[1]))
        for trace,wait in zip(trials,(58,60,83)):
            output=c.assess(trace,0,1,15)
            self.assertEqual((output[0],*output[-2:]),(wait,58,83))
            self.assertEqual((trace[-1]//15-trace[0]//15)*15-18,72)
        x=c.timeline(c.requests()[19],2,0,1)[6]
        self.assertEqual((x[1],x[3]),(45,59))
