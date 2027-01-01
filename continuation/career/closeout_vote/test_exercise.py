import csv,zipfile,unittest
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
import exercise as e
class Vote(unittest.TestCase):
    def test_all(self):
        with (e.D/'results/sensitivity.csv').open() as f:rows=list(csv.DictReader(f))
        self.assertEqual(len(rows),1359)
        self.assertEqual(len(set(tuple(list(q.values())[:3]) for q in rows)),1359)
        for q in rows:
            hours,limit,premium=[int(q[k]) for k in ['deadline_h','advance_limit','premium_cents_h']]
            plans=[(142500+10*premium,3915,10)]
            if hours>=81.5:plans.append((161000,4890,8))
            if hours>=105:plans.append((150700,6300,4))
            advance,when,shift=min(plans)
            ok=advance<=limit*100
            self.assertEqual(q['shift'],str(shift) if ok else 'hold')
            self.assertEqual(q['last_min'],str(when) if ok else '')
            self.assertEqual(q['total_cents'],str(advance+180000) if ok else '')
            self.assertEqual(int(q['additional_cents']),max(0,advance-limit*100))
            self.assertEqual(int(q['feasible']),sum(x<=limit*100 for x,_,_ in plans))
    def test_inputs(self):
        for row in e.sources():
            self.assertEqual(int(row['advance30'])+1800,int(row['total_cost']))
            self.assertEqual(int(row['total_cost']),2219+int(row['extra_cost']))
            self.assertEqual([int(row[q]) for q in ['unplaced48','unposted48','audits48','audits_final']],[1,9,15,28])
    def test_threshold(self):
        a=e.sources()
        self.assertEqual([e.vote(a,108,1650,i)['shift'] for i in (819,820,821)],[10,10,4])
        self.assertEqual(e.vote(a,96,1510,1200)['additional_cents'],3500)
        self.assertEqual(e.vote(a,96,1510,850)['shift'],10)
        self.assertEqual(e.vote(a,96,1510,851)['shift'],'hold')
        self.assertEqual(e.vote(a,65,1650,0)['additional_cents'],'')
        with self.assertRaises(ValueError):e.vote(a,96,1510,-1)
    def test_candidate_packet(self):
        with TemporaryDirectory() as tmp:
            out=Path(tmp)/'fresh';e.build(out)
            for p in out.iterdir():self.assertEqual(p.read_bytes(),(e.D/'results'/p.name).read_bytes())
            with zipfile.ZipFile(out/'Three-votes.zip') as z:
                self.assertEqual(z.namelist(),['01-Vote.html','02-Vote.html','03-Vote.html'])
                for n in z.namelist():
                    page=z.read(n).decode()
                    for v in ('href=', '<script','src=','$3,225','$1,425','65.25','$8.20','$35','$8.50'):
                        self.assertNotIn(v,page)
