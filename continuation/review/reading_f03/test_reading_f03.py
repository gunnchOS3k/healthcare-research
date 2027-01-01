"""Independent counts by supersets and an exact lower bound for unknown service."""
from datetime import date,timedelta
from fractions import Fraction
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
import csv,importlib.util,unittest

HERE=Path(__file__).resolve().parent
def read(k):
    with (HERE/'results'/(k+'.csv')).open(newline='') as f:
        return list(csv.DictReader(f))

FRAMES={('entry','shared'):('ABCDE','ABCF'),
        ('entry','split'):('ACDEH','ACFI'),
        ('supplement','shared'):('ABCDEG','ABCF'),
        ('supplement','split'):('ACDEGH','ACFI')}

def size(s,needed):
    return 2**(len(s)-len(set(needed)))

def tally(s,target,rule):
    both=size(s,target+rule)
    return size(s,rule)-both,size(s,target)-both

def masks(s):
    for i in range(2**len(s)):
        yield ''.join(k for j,k in enumerate(sorted(s)) if (i>>j)&1)

class F03(unittest.TestCase):
    def test_counts_and_bound(self):
        summary=read('comparison')
        tests=read('profiles')
        self.assertEqual((len(summary),len(tests)),(24,576))
        for frame,(v,h) in FRAMES.items():
            s=set(v+h)
            profile={r['marks']:r for r in tests if (r['scope'],r['identity'])==frame}
            self.assertEqual(set(profile),set(masks(s)))
            disagreement=0
            for bits,row in profile.items():
                first=all(k in bits for k in v)
                second=all(k in bits for k in h)
                self.assertEqual([int(first),int(second),int(first!=second)],list(map(int,list(row.values())[3:])))
                disagreement+=min(int(first)+int(second),2-int(first)-int(second))
            self.assertEqual(disagreement,size(s,v)+size(s,h)-2)
            policy={r['rule']:r for r in summary if (r['scope'],r['identity'])==frame}
            self.assertEqual(len(policy),6)
            for key,r in policy.items():
                left=tally(s,v,r['vha_checks'])
                right=tally(s,h,r['helsinki_checks'])
                x,y=left[0]+right[0],left[1]+right[1]
                expected=(2**(len(s)+1),size(s,v)+size(s,h),x,y,x+y,disagreement)
                self.assertEqual(expected,tuple(map(int,list(r.values())[6:])))
            self.assertEqual(int(policy['union']['errors']),disagreement)
            self.assertEqual(int(policy['routed']['errors']),0)
            self.assertEqual(int(policy['both_swapped']['errors']),2*disagreement)
        self.assertEqual(sum(r['conflict']=='1' for r in tests if r['scope']=='entry' and r['identity']=='shared'),4)

    def test_all_short_cards(self):
        lookup={(r['scope'],r['identity'],int(r['max_checks'])):r for r in read('budgets')}
        for frame,(v,h) in FRAMES.items():
            codes=set(v+h)
            for n in range(len(codes)+1):
                r=lookup.pop((*frame,n))
                scores=[]
                for card in masks(codes):
                    if len(card)>n:
                        continue
                    a,b=tally(codes,v,card)
                    c,d=tally(codes,h,card)
                    scores.append((a+b+c+d,a+c,len(card),card))
                expected=min(scores)
                self.assertEqual(expected,(int(r['minimum_errors']),int(r['unsupported']),int(r['checks']),r['best']))
                self.assertEqual(int(r['ties']),sum(s[0]==expected[0] for s in scores))
                self.assertEqual(int(r['cards']),len(scores))
                self.assertEqual(int(r['excess_holds']),expected[0]-expected[1])
        self.assertFalse(lookup)

    def test_one_missing(self):
        schemes={(r['scope'],r['identity'],r['rule']):(r['vha_checks'],r['helsinki_checks']) for r in read('comparison')}
        expected={(a,b,rule,side,cue) for (a,b,rule) in schemes for j,side in enumerate(['VHA','Helsinki'])
                  for cue in ['none',*FRAMES[a,b][j]]}
        for row in read('omissions'):
            a,b,rule,side,missing=tuple(row.values())[:5]
            expected.remove((a,b,rule,side,missing))
            which=int(side=='Helsinki')
            active=FRAMES[a,b][which].replace(missing,'')
            ok=missing=='none'
            accept=all(k in active for k in schemes[a,b,rule][which])
            self.assertEqual((active,int(ok),int(accept),int(accept!=ok)),
                             (row['marked'],int(row['complete']),int(row['passed']),int(row['error'])))
        self.assertFalse(expected)

    def test_recency_and_unsuitable_denominators(self):
        times={int(r['max_age_days']):r for r in read('recency')}
        for n,r in times.items():
            cutoff=date(2027,1,1)-timedelta(days=n)
            ok=[date(2026,10,22)>=cutoff,date(2026,9,1)>=cutoff]
            self.assertEqual( [int(z) for z in ok]+[int(all(ok))],list(map(int,list(r.values())[4:7])))
            self.assertEqual(r['entry_profiles'],'128' if all(ok) else '')
        self.assertEqual((times[121]['pair_count'],times[122]['pair_count']),('0','1'))
        published={r['basis']:r for r in read('denominators')}
        values={'abstract':(342,627),'item':(342,342+272),'all_missing_no':(342,627),
                'all_missing_yes':(342+13,627),'table_mentions':(65,2178)}
        for key,(a,b) in values.items():
            v=published[key]
            self.assertEqual(Fraction(v['percent']),round(Fraction(100*a,b),4))
        self.assertEqual([published[k]['agrees_at_printed_precision'] for k in ('abstract','item','table_mentions')],
                         ['0','1','1'])

    def test_rebuild(self):
        spec=importlib.util.spec_from_file_location('run_f03',HERE/'run_f03.py')
        run=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(run)
        with TemporaryDirectory(dir=HERE) as folder:
            run.save(Path(folder))
            snapshot=lambda p:{v.name:v.read_bytes() for v in p.glob('*.csv')}
            self.assertEqual(snapshot(Path(folder)),snapshot(HERE/'results'))
        self.assertEqual([int(r['checked']) for r in read('controls')],[16,33,165,120,600,210,6])

if __name__=='__main__':
    unittest.main()
