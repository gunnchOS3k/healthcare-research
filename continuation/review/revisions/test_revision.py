from pathlib import Path
import unittest,tempfile,itertools,csv
import revisions as m
def records(p):
    with (m.D/'results'/p).open() as f:return list(csv.DictReader(f))
truth={1:(51,21,0,0),2:(56,21,1,0),3:(51,51,0,1)}
def reconstruct(ds,r,rule,t):
    # Each expected result is a fresh as-of lookup, independent of the running receiver.
    pairs=[(at+int(d),n) for n,(d,at) in enumerate(zip(ds,[0,4,8]),1) if d!='missing' and at+int(d)<=t]
    if not pairs:return 0
    if rule=='arrival':
        if t>=12 and (r==1 or r==2) and any(i==r and at<=12 for at,i in pairs) and max(pairs)[0]<=12:return r
        return max(pairs)[1]
    latest=max(i for a,i in pairs)
    if rule=='highest':return latest
    tick=t-(rule=='notice_lag3')*3
    return latest if latest>=1+(tick>=4)+(tick>=8) else 0
class Versions(unittest.TestCase):
    def test_each_as_of(self):
        seen=set()
        for row in records('cases.csv'):
            d=tuple(row['delay_'+str(k)] for k in (1,2,3));r=int(row['repeat_edition']);rule=row['rule']
            seen.add((*d,r,rule))
            path=list(m.play(d,r,rule,truth))
            self.assertEqual(len(path),20)
            for t,z in enumerate(path):
                v=reconstruct(d,r,rule,t)
                now=1+(t>=4)+(t>=8)
                self.assertEqual(z[4],v)
                self.assertEqual(z[5],'held' if not v else 'current' if v==now else 'stale')
                self.assertEqual(z[6:],(int(v>0 and (v==2)!=(now==2)),int(v>0 and (v==3)!=(now==3)),int(v==1 and now==3)))
            self.assertEqual(int(row['current'])+int(row['held'])+int(row['stale']),20)
        self.assertEqual(len(seen),768)
    def test_preservation(self):
        real,checks=m.snapshots()
        self.assertEqual(real,truth)
        self.assertEqual([z[2] for z in checks],['match']*6+['held']*4+['content_disagrees'])
    def test_absence(self):
        absent=('missing',)*3
        for rule in m.RULES:
            self.assertEqual(m.summarize(list(m.play(absent,1,rule,truth))),[0,0,20,0,0,0,0,20,'held'])
        gap=('0','missing','0')
        self.assertEqual(m.summarize(list(m.play(gap,0,'notice',truth))),[16,0,4,0,0,0,0,4,'current'])
        self.assertEqual(m.summarize(list(m.play(('0','0','missing'),0,'notice_lag3',truth)))[1:3],[3,9])
    def test_controls(self):
        immediate=('0',)*3
        self.assertEqual(m.summarize(list(m.play(immediate,1,'arrival',truth))),[12,8,0,0,8,8,8,0,'stale'])
        for rule in m.RULES:
            self.assertEqual(m.summarize(list(m.play(immediate,0,rule,truth)))[0],20)
        self.assertEqual(m.events(('0','9','missing'),2),[(0,0,1),(13,0,2)])
        self.assertRaises(ValueError,m.events,('0','-1','0'),0)
        self.assertRaises(ValueError,m.events,immediate,3)
        self.assertRaises(ValueError,list,m.play(immediate,0,'invented',truth))
    def test_repeat(self):
        with tempfile.TemporaryDirectory() as t:
            m.run(Path(t))
            compare=lambda q:{f.name:f.read_bytes() for f in q.glob('*.csv')}
            self.assertEqual(compare(m.D/'results'),compare(Path(t)))
