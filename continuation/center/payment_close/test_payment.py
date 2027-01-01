import importlib.util
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from zipfile import ZipFile

HERE=Path(__file__).resolve().parent


def load(name):
    spec=importlib.util.spec_from_file_location("academic_payment_"+name,HERE/(name+".py"))
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


m=load("run")
external=load("independent")


class PaymentTests(unittest.TestCase):
    def test_independent(self):
        self.assertIn("4872 receipts and 1100 balances",external.audit())

    def test_cutoff_weekend_and_control(self):
        fri=4*1440
        self.assertEqual(m.settlement(960,960,2,True),(1,3))
        self.assertEqual(m.settlement(961,960,2,True),(2,4))
        self.assertEqual(m.settlement(fri+960,960,2,True),(5,9))
        self.assertEqual(m.settlement(fri+961,960,2,True),(8,10))
        self.assertEqual(m.settlement(5*1440,960,2,True),(8,10))
        self.assertEqual(m.settlement(6*1440,1439,30,False),(7,37))
        with self.assertRaises(ValueError):
            m.settlement(-1,0,0,False)

    def test_hypothetical_prepay_and_one_time_charge(self):
        v=SimpleNamespace(visit="x",arrival=0,post=5000,audit=5030)
        x,ledger,bills=m.price([v],[100,100,1650,20],m.TERMS["booking_16"],True)
        self.assertEqual((x["need0"],x["need600"],x["settled"]),(50,650,30))
        self.assertEqual(ledger[2]["paid_unposted"],1)
        self.assertEqual(ledger[3]["paid_unposted"],0)
        self.assertEqual(sum(d["workshop"] for d in ledger),600)
        self.assertEqual(len(bills),1)
        with self.assertRaises(ValueError):
            m.price([v,v],[100,100,100],m.TERMS["booking_end"])
        # No tariff is earned twice when payment trails an audit.
        _,tail,_=m.price([v],[1,2,3,4],m.TERMS["prior_30"],True)
        self.assertEqual(sum(r["receipts"] for r in tail),100)
        self.assertEqual(tail[-1]["day"],34)

    def test_screen_equalities(self):
        arm=[dict(seed=i,low_before_day3=-419,low_from_day3=-1500,settled=1200,last_audit=10080,
                  cost=2500,wait_total=0) for i in range(256)]
        self.assertEqual(m.headroom(arm,2100),600)
        self.assertEqual(m.headroom(arm,2300),700)
        self.assertIsNone(m.headroom(arm,418))
        near=[dict(r,wait_total=450,cost=2400) for r in arm]
        self.assertEqual(m.choose({"base":near,"relief":arm},2100,600),"base")
        near[-1]["wait_total"]+=1
        self.assertEqual(m.choose({"base":near,"relief":arm},2100,600),"relief")
        self.assertEqual(m.choose({"base":near,"relief":arm},2100,601),"hold")
        arm[0]["last_audit"]+=1
        self.assertIsNone(m.headroom(arm,2300))

    def test_examples_and_all_whole_dollar_boundaries(self):
        data=external.restate(HERE/"results")
        for line in m.read(HERE/"results/limits.csv"):
            g,t,p,b=line["gate"],line["term"],line["plan"],int(line["reserve"])
            rows=data[g,t,p,True]
            def fits(amount):
                return all(int(r["last_audit"])<=10080 and int(r["settled"])-amount>=500
                           and int(r["low_before_day3"])>=-b and int(r["low_from_day3"])-amount>=-b for r in rows)
            if line["max_deposit"]=="":
                self.assertFalse(fits(0))
            else:
                q=int(line["max_deposit"])
                self.assertTrue(fits(q))
                self.assertFalse(fits(q+1))
        r=data["linked","post_16","relief",False]
        self.assertEqual((sum(int(x["need600"])>2400 for x in r),max(int(x["need600"]) for x in r)),(256,2526))
        self.assertEqual(sum(int(x["need600"])>2400 for x in data["linked","post_end","relief",False]),240)
        self.assertEqual(max(int(x["need600"]) for x in data["linked","post_16","base",False]),2281)

    def test_teaching_packet(self):
        import csv,io
        with tempfile.TemporaryDirectory() as temp:
            out=Path(temp)/'kit.zip'
            load('packet').packet(HERE/'results',out)
            self.assertEqual(out.read_bytes(),(HERE/'Practice.zip').read_bytes())
            with ZipFile(out) as z:
                self.assertEqual(set(z.namelist()),{'learn.md','operations.csv','events.csv','service.csv'})
                rows=list(csv.DictReader(io.StringIO(z.read('service.csv').decode())))
                self.assertEqual(len(rows),3072)
                self.assertEqual(list(rows[0]),['gate','plan','seed','wait_total','last_audit'])
                self.assertNotIn('need600',z.read('operations.csv').decode())

    def test_byte_rebuild(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"run"
            m.build(path)
            expected=HERE/"results"
            self.assertEqual({f.name for f in path.iterdir()},{f.name for f in expected.iterdir()})
            for f in path.iterdir():
                self.assertEqual(f.read_bytes(),(expected/f.name).read_bytes(),f.name)


if __name__=="__main__":
    unittest.main()
