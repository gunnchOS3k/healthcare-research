import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from decimal import Decimal as D
from collections import Counter
import recalc
import audit
HERE=Path(__file__).resolve().parent

def load(name):
    return recalc.rows(HERE/'results'/(name+'.csv'))

class Check(unittest.TestCase):
    def test_regeneration(self):
        with TemporaryDirectory(dir=HERE) as tmp:
            out=Path(tmp)/'audit'
            audit.save(out)
            self.assertEqual(sorted(f.name for f in out.iterdir()),sorted(f.name for f in (HERE/'results').iterdir()))
            for f in out.iterdir():
                self.assertEqual(f.read_bytes(),(HERE/'results'/f.name).read_bytes())

    def test_cells_and_digest(self):
        a=load('tables')
        self.assertEqual((len(a),sum(int(r['rows']) for r in a),sum(int(r['all_cells']) for r in a)),(15,10097,129762))
        for r in a:
            self.assertEqual(r['sha256'],recalc.digest(recalc.BASE/r['source']))
            self.assertEqual(r['verdict'],'matched')

    def test_inventory_alignment(self):
        a=load('inventory')
        b=recalc.rows(HERE.parent/'number_inventory.csv')
        expected=[(str(n),str(j),t) for n,r in enumerate(b,2) if r['paper'] in recalc.IDS.values()
                  for j,t in enumerate(r['tokens_requiring_review'].split(),1)]
        self.assertEqual([(r['inventory_line'],r['token_position'],r['printed']) for r in a],expected)
        self.assertEqual(len(load('lines')),121)
        self.assertEqual(len(a),534)
        self.assertEqual([r['inventory_line'] for r in a if r['status']=='difference'],['111'])
        self.assertTrue(all(x['human_review']=='open' for x in a))
        for row in load('lines'):
            self.assertEqual(int(row['tokens']),sum(int(row[k]) for k in ('matched','protocol','unresolved','rounding_review')))

    def test_earlier_comparisons(self):
        selected=load('prior')
        self.assertEqual(Counter(r['prior'] for r in selected),{'abstract':4,'selected':125})
        self.assertTrue(all(r['status']=='matched' for r in selected))
        self.assertEqual(len({r['inventory_line'] for r in selected if r['prior']=='selected'}),36)

    def test_paired_rounding(self):
        # No early rounding of year-end operating differences.
        delta=sum(D(22000)/D('1.05')**t for t in range(1,6))-83000
        a=load('precision')
        self.assertEqual(round(delta,2),D(a[1]['cents']))
        self.assertEqual(D(a[0]['reported']),D(a[0]['cents']))
        self.assertEqual(round(delta,2)-D(a[0]['reported']),D('.01'))

    def test_first_cash_receipt(self):
        records=[r for f,k,r in recalc.vc() if f=='cash' and r[:4]==('linked',3,50,100)]
        self.assertEqual(records[3][8],D(980)*14*D('0.96'))
        self.assertEqual(records[3][-1]-records[2][-1],D('-28.80'))
        self.assertEqual(records[-1][-2],0)

    def test_single_lot_bound(self):
        maximum=12000//400
        split=12000//420
        self.assertEqual((maximum,split),(30,28))
        self.assertTrue(all(r[-4]<=12000 for f,k,r in recalc.sc() if f=='trials' and r[0]==12000))

    def test_calendar_witness(self):
        p={r['id']:r for r in recalc.rows(recalc.PROJECTS/'RA-02/proposals.csv')}
        self.assertEqual(sum(int(p[c]['hours']) for c in 'BC')-84,24)
        self.assertEqual(sum(int(p[c]['award_usd']) for c in 'CEG'),560000)
        self.assertEqual(sum(int(p[c]['award_usd']) for c in 'ACDF'),755000)

if __name__=='__main__':unittest.main()
