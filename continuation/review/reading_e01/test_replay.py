"""Independent expressions for occupancy, byte charge, eligibility and reported ranges."""
import csv
import tempfile
import unittest
from fractions import Fraction as F
from pathlib import Path

import replay
import split

HERE = Path(__file__).resolve().parent
X = (0, 5, 10, 20, 0, 0, 0, 0, 10, 21, None, None, None, None, None, None)


def read(file):
    with (HERE/file).open(newline='', encoding='utf8') as f:
        return list(csv.DictReader(f))


def estimate(blocks, minutes, a, b):
    # Use end points and explicit counts. No protocol functions or JSON encoding.
    def charge(rows):
        return 0 if not rows else 1+sum(len('{"block":%d,"count":%d,"sum":%d},'%r) for r in rows)
    base, patches, gaps = [], [], []
    thin = 0
    expired = 16-4*minutes
    for k, (l,r) in enumerate(blocks):
        data = [v for v in X[l:r] if v is not None]
        base.append((k,len(data),sum(data)))
        if a>=r or b<=l or not data or a<=l and b>=r:
            continue
        left = l if l<a else b
        if left<expired:
            gaps.append(k)
        else:
            remain = X[l:min(a,r)] + X[max(b,l):r]
            thin += len(remain)==1
            used = [v for v in remain if v is not None]
            patches.append((k,len(used),sum(used)))
    return (gaps, thin, charge(base), charge(patches),
            charge(base)+charge(patches)+3+len(str(a))+len(str(b)))


class Check(unittest.TestCase):
    def test_inputs_and_controls(self):
        self.assertEqual(X,replay.raw())
        self.assertEqual([int(q['checked_rows']) for q in read('results/controls.csv')],
                         [15,15,99,396])
        self.assertEqual(list(read('results/sizes.csv')[0].values()),['10','66','743','140','143'])
        # Historical test views retain distinct packet and whole-body accounting.
        q = read('../retention/results/transfers.csv')
        self.assertEqual(sum(int(r['size']) for r in q
                             if r['budget']=='0' and r['priority']=='early' and r['mode']=='summary'),143)

    def test_fixed(self):
        seen=set()
        for r in read('results/intervals.csv'):
            w,m,a,b=(int(r[k]) for k in ('width','local_minutes','start','stop'))
            seen.add((w,m,a,b))
            self.assertTrue(w in (1,2,4,8,16) and 0<=m<=4 and 0<=a<b<=16)
            gaps,_,initial,updates,total=estimate([(t,t+w) for t in range(0,16,w)],m,a,b)
            self.assertEqual((initial,updates,total),
                             tuple(int(r[k]) for k in ('initial_bytes','repair_bytes','total_bytes')))
            self.assertEqual(' '.join(map(str,gaps)),r['unresolved'])
            n=10-max(0,min(b,10)-a)
            s=66-sum(x or 0 for x in X[a:b])
            mean=str(F(s,n)) if n else ''
            self.assertEqual((n,s,mean),(int(r['reference_count']),int(r['reference_sum']),r['reference_mean']))
            self.assertEqual(r['refreshed'],'hold' if gaps else ('exact' if n else 'empty'))
            self.assertEqual(r['released_mean'],'' if gaps else mean)
            self.assertEqual(r['released_count'],'' if gaps else str(n))
            self.assertEqual(int(r['old_pair_matches']),int(a>=10))
            self.assertEqual(r['visible_old_scope_valid'],'0')
        self.assertEqual(len(seen),3400)

    def test_mixed(self):
        mixed=read('mixed.csv')
        self.assertEqual(len({(r['planned_minutes'],r['actual_minutes']) for r in mixed}),25)
        for r in mixed:
            cut = 16-4*int(r['planned_minutes'])
            blocks=[(i,i+1) for i in range(cut)]
            if cut<16:
                blocks.append((cut,16))
            cases=[estimate(blocks,int(r['actual_minutes']),i,j)
                   for i in range(16) for j in range(i+1,17)]
            self.assertEqual(int(r['worst_bytes']),max(v[-1] for v in cases))
            self.assertEqual(int(r['held']),sum(bool(v[0]) for v in cases))
            self.assertEqual(int(r['single_slot_repairs']),sum(v[1] for v in cases))
            self.assertEqual((cut,min(cut,10)),(int(r['single_slots']),int(r['single_readings'])))

    def test_structural_bound(self):
        # For all-observed arbitrary data, even just single-position exclusions
        # force the bound. Check all 2^15 possible contiguous partitions.
        minima={i:17 for i in range(0,17,4)}
        for mask in range(32768):
            cuts=[0]+[i+1 for i in range(15) if mask>>i & 1]+[16]
            single=0
            first_obligation=16
            for start,stop in zip(cuts,cuts[1:]):
                if stop-start==1:
                    single+=1
                else:
                    # Exclude the last tick. First tick must be recoverable.
                    first_obligation=min(first_obligation,start)
            for e in minima:
                if first_obligation>=e:
                    minima[e]=min(minima[e],single)
        self.assertTrue(all(k==v for k,v in minima.items()))

    def test_ambiguity_and_limits(self):
        # Two equal count/sum/minute records with different post-exclusion results.
        y=(5,0)+X[2:]
        self.assertEqual(replay.message(0,X,range(4)),replay.message(0,y,range(4)))
        for data, answer in ((X,'22/3'),(y,'61/9')):
            self.assertEqual(replay.case(data,4,3,0,1)['refreshed'],'hold')
            self.assertEqual(replay.case(data,4,4,0,1)['released_mean'],answer)
        self.assertEqual(replay.case(X,4,0,10,11)['refreshed'],'hold')
        self.assertEqual(replay.case(X,4,0,12,13)['refreshed'],'exact')
        self.assertEqual(replay.case(X,4,0,0,16)['refreshed'],'empty')
        for parms in ((3,1,2,3),(4,-1,2,3),(4,0,2,2),(1,1,0,17)):
            with self.assertRaises(ValueError):
                replay.case(X,*parms)

    def test_summary(self):
        # With no detail, admissible single boundaries in the minute plan are
        # 0,4,8,12,13,14,15,16. Empty final minute can be split freely.
        for r in read('results/counts.csv'):
            if r['scope']=='all' and r['width']=='4':
                n=(8,8,11,14,17)[int(r['local_minutes'])]
                self.assertEqual(int(r['resolved']),n*(n-1)//2)
                self.assertEqual(r['old_pair_matches'],'21')
        for r in read('results/choices.csv'):
            expected=('16','73') if r['local_minutes']=='4' else (
                ('4','130') if r['scope']=='minute_boundaries' else (
                ('1','498') if r['min_width']=='1' else ('none','')))
            self.assertEqual((r['choice'],r['worst_bytes']),expected)

    def test_external_printed_rates(self):
        rates=read('results/published.csv')
        for row, (x,y,printed) in zip(rates,[(450,5360,9160),(380,4484,9152)]):
            value=F(10000*(y-x), y)
            self.assertEqual(round(value),F(row['recalculated_pct'])*100)
            self.assertEqual(printed,F(row['printed_reduction_pct'])*100)
            self.assertLess(F(10000*(2*y-2*x-2),2*y-1),printed+F(1,2))
            self.assertGreater(F(10000*(2*y-2*x+2),2*y+1),printed-F(1,2))
            self.assertEqual(row['rounding_compatible'],'1')
        self.assertEqual([r['recalculated_pct'] for r in rates],['91.60','91.53'])

    def test_exact_rebuild(self):
        with tempfile.TemporaryDirectory(dir=HERE) as td:
            fresh=Path(td)/'results'
            replay.generate(fresh)
            self.assertEqual({p.name:p.read_bytes() for p in fresh.iterdir()},
                             {p.name:p.read_bytes() for p in (HERE/'results').iterdir()})
            split.generate(Path(td)/'mixed.csv')
            self.assertEqual((Path(td)/'mixed.csv').read_bytes(),(HERE/'mixed.csv').read_bytes())


if __name__=='__main__':
    unittest.main()
