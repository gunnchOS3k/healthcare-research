import unittest
from decimal import Decimal as N
from itertools import permutations
import run as audit


class Trial(unittest.TestCase):
    def test_bytes_and_citation(self):
        for name,payload in audit.build().items():
            self.assertEqual(payload,(audit.D/name).read_bytes())
        self.assertEqual([r['pmid'] for r in audit.notice()],['30419103','31593271'])

    def test_integer_feasibility(self):
        for r in audit.read('reports.csv'):
            n=int(r['total'])
            possible=[]
            for i in range(n+1):
                if all(abs(N(k)/N(r['n_'+label])-N(r['mean_'+label]))<=N('0.005')
                       for k,label in ((i,'i'),(n-i,'u'))):
                    possible.append((i,n-i))
            self.assertEqual(possible,[(157,81)] if r['pmid']=='31593271' else [])
        self.assertEqual(audit.counts('0.50',200),[99,100,101])

    def test_direction_and_score(self):
        old,now=audit.read('arithmetic.csv')
        self.assertEqual([r['mean_i_minus_u'] for r in [old,now]],['-0.68','0.68'])
        self.assertEqual(N('2.81')-N('-2.69'),N(now['score_raw_i_minus_u']))
        self.assertNotEqual(-N(old['score_adjusted']),N(now['score_adjusted']))
        self.assertEqual([r['score_n'] for r in (old,now)],['188','179'])

    def test_permutation_independent(self):
        # Look up contrasts from the earlier ledger, independent of replayed reply times.
        counts={}
        for row in audit.read('../reading_g08/results/deadlines.csv'):
            k=tuple(row[f] for f in ('fallback','stagger','rule','release_minutes'))
            counts[k,int(row['workers_per_desk'])]=int(row['all_gaps'])
        def contrasts(p):
            return [(counts[g,b]-counts[g,a]) for g in sorted(set(k for k,w in counts))
                    for a,b in zip(p,p[1:])]
        actual=contrasts(range(1,5))
        self.assertEqual(len(actual),216)
        table=audit.read('labels.csv')
        self.assertEqual(len(table),24)
        for row,p in zip(table,permutations([1,2,3,4])):
            mapped=contrasts(p)
            self.assertEqual(sum(x*y<0 for x,y in zip(mapped,actual)),int(row['opposite_signs']))
            self.assertEqual(sum(x!=y for x,y in zip(mapped,actual)),int(row['changed_deltas']))
            self.assertEqual(sum(counts.values()),int(row['sum_gaps']))
        self.assertEqual(int(table[1]['opposite_signs']),11)

    def test_task_identity_and_deadline(self):
        groups=audit.operational()
        self.assertEqual([{t for t,v in groups[30,0,'fifo',15,w].items() if v}
                          for w in (3,4)],[{'J7','J8'},{'J5','J7','J8','J10'}])
        self.assertFalse(audit.gap(70,70,75,5))
        self.assertTrue(audit.gap(70,70,75,6))
        self.assertFalse(audit.gap(70,100,75,15))
        self.assertTrue(audit.gap(None,None,75,15))
        with self.assertRaises(ValueError):audit.order_test(groups,[1,2,3,3])


if __name__=='__main__':unittest.main()
