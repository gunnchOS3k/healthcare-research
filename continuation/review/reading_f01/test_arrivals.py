import unittest,collections
from arrivals import D,data,score,build,policies
def shadow(rule,phase,delta):
    # Service events merged on a single release-time calendar.
    width=1 if rule=='single' else 2
    cap=120 if width==1 else 30
    missing={1+((i+phase)%60) for i in list(range(6))+list(range(30,36))}
    hits=collections.defaultdict(list)
    for m in missing:hits[((m-1)//width+1)*width].append(60*m)
    q=[]
    for m in range(width,61,width):
        q.append((60*m+delta,1,m,15+width*5+25*len(hits[m])))
    for t in range(360,3601,360):
        q.extend([(t,0,t,cap)]*(120//cap))
    q.sort()
    done={};finish=work=idle=rest=0
    held=[];clock=[];recv=[]
    # Every step chooses from the sorted release list and any report inside lookahead.
    while q:
        finish=max(finish,q[0][0])
        pick=0
        if rule!='single':
            for j,(when,is_report,tag,secs) in enumerate(q):
                if when>finish+(rule=='lookahead')*5:break
                if is_report:pick=j;break
        release,kind,tag,secs=q.pop(pick)
        idle+=max(release-finish,0)
        finish=max(finish,release)
        if not kind and tag in done and done[tag]!=finish:
            secs+=5;rest+=1
        work+=secs;finish+=secs
        if kind:
            for t in hits[tag]:
                held.append(finish-t);clock.append(finish-60*tag);recv.append(finish-release)
        else:done[tag]=finish
    jobs=[v-t for t,v in done.items()]
    a,b,c=[sum(v>180 for v in z) for z in (held,clock,recv)]
    d=sum(v>360 for v in jobs)
    good=(d==0 and finish<=3960 and work<=3600)
    return [work,rest,a,max(held),d,max(jobs),finish,int(good and not a),b,c,a-b,b-c,int(good and not c),idle]
class Delivery(unittest.TestCase):
    def test_separate_dispatch(self):
        for p in policies:
            for t in range(121):
                for i in range(60):
                    self.assertEqual(score(p,i,t),shadow(p,i,t),(p,i,t))
    def test_first_breaks(self):
        rows=data(D/'delays.csv')
        for p,passes in zip(policies,[range(31),range(21),[*range(11),*range(16,26)]]):
            self.assertEqual([int(r['delay_s']) for r in rows if r['policy']==p and r['pass_phases']=='60'],list(passes))
    def test_clock_origins(self):
        rows=[r for r in data(D/'delays.csv') if r['delay_s']=='60']
        self.assertEqual([(r['true_late'],r['batch_late'],r['receipt_late']) for r in rows[:2]],[('312','312','0'),('320','0','0')])
        for r in data(D/'delays.csv'):
            self.assertEqual(int(r['true_late']),sum(int(r[k]) for k in ('hidden_by_batch','hidden_by_receipt_after_batch','receipt_late')))
    def test_errors(self):
        for args in [('early',0,0),('single',60,0),('paired',0,121),('paired',0,-1)]:
            with self.assertRaises(ValueError):score(*args)
    def test_paper_denominators(self):
        self.assertEqual([round(a/b*100,1) for a,b in [(88,155),(68,88),(42,68),(42,155),(32,34)]],[56.8,77.3,61.8,27.1,94.1])
    def test_tables(self):
        for f,b in build().items():self.assertEqual((D/f).read_bytes(),b.encode())
