"""Control tests for the private room decision exercise, without importing past models."""
from fractions import Fraction
import importlib.util
from itertools import product
import json
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("room_clock", HERE/"run.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


def independent(day, beds, buf):
    """Walk minutes from prior release, using occupied bed-minute sets."""
    closed = 0
    taken = [set() for _ in range(beds)]
    accepted = []
    for j,(p,r) in enumerate(day):
        t = j*(80+buf)
        while t < closed:
            t += 1
        if t > min(410, j*(80+buf)+45):
            continue
        transfer = t+p
        while all(transfer in busy for busy in taken):
            transfer += 1
        choices = [k for k,busy in enumerate(taken) if transfer not in busy]
        k = min(choices, key=lambda i:max(taken[i],default=-1))
        taken[k].update(range(transfer,transfer+r))
        accepted.append((j+1,t,transfer,k+1,transfer+r))
        closed = transfer+10
    return accepted


class RoomTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files,cls.samples=m.calculate()
        cls.by={(r["sample"],r["pairing"],r["beds"],r["buffer"]):r for r in cls.files["totals"]}

    def test_regenerate_and_reconcile(self):
        # Re-running verifies the frozen input and all historical table keys.
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)
            m.build(path)
            files=list((path/"results").glob("*.csv"))+[path/"index.html", path/"practice.zip"]
            self.assertEqual(len(files),7)
            with ZipFile(path/"practice.zip") as packet:
                self.assertEqual(packet.namelist(), ["learn.md","cases.csv","new_cases.csv"])
            for p in files:
                self.assertEqual(p.read_bytes(),(HERE/p.relative_to(path)).read_bytes(),p.name)
        page=(HERE/"index.html").read_text()
        payload=json.loads(page.split('id="payload" type="application/json">')[1].split("</script>")[0])
        self.assertEqual(payload["rows"],self.files["totals"])
        for word in ["https://","fetch(","localStorage","sessionStorage","document.cookie"]:
            self.assertNotIn(word,page)
        self.assertEqual(len(self.files["earlier_controls"]),72)

    def test_occupied_minute_probe(self):
        for s,k,b in product(m.SAMPLES,m.BEDS,m.BUFFERS):
            for d in [1,17,88,143,200]:
                day=self.samples[s][d-1]
                for perm in (day,[(p,day[(j+1)%len(day)][1]) for j,(p,_) in enumerate(day)]):
                    r,events=m.simulate(perm,k,b)
                    expected=independent(perm,k,b)
                    self.assertEqual(expected,[(e["position"],e["candidate"],e["transfer"],e["bed"],e["release"])
                                               for e in events if e["status"]=="done"])
                    self.assertEqual(r["overtime"],max(0,expected[-1][2]-470))

    def test_cutoff_and_exact_equality(self):
        # Before position 2, the first transfer plus cleaning uses exactly 125.
        for p,expected in [(115,"done"),(116,"late")]:
            r,t=m.simulate([(p,1),(1,1)],1,0)
            self.assertEqual(t[1]["status"],expected)
            self.assertEqual(r["completed"],2 if p==115 else 1)
        for p,expected in [(80,"done"),(81,"cutoff")]:
            r,t=m.simulate([(1,1)]*4+[(p,1),(10,1)],1,0)
            self.assertEqual(t[-1]["status"],expected)
        r,t=m.simulate([(50,80),(50,1)],1,0)
        self.assertEqual(t[-1]["finish"],130)
        self.assertEqual(t[-1]["transfer"],130)
        self.assertEqual(r["blocked"],0)
        # A canceled booking cannot clean, move the clock or consume a bed.
        r,t=m.simulate(self.samples["original"][0],1,15)
        self.assertEqual((r["blocked"],r["delay"],r["moved"],r["displacement"]),(187,26,60,86))
        self.assertEqual(t[2]["ready_after"],292)
        self.assertEqual((t[3]["candidate"],t[3]["transfer"],t[3]["release"]),(292,424,479))

    def test_exact_lower_envelope(self):
        # Independently probe all 241 integer weights and every pairwise crossing,
        # plus one midpoint between each two consecutive crossing points.
        grouped={}
        for r in self.files["thresholds"]:
            key=tuple(r[k] for k in ["sample","pairing","beds","clock","block_weight","start_weight"])
            grouped.setdefault(key,[]).append(r)
        self.assertEqual(len(grouped),216)
        for (s,p,k,clock,w,v),rows in grouped.items():
            lines=[]
            for r in rows:
                x=self.by[s,p,k,r["buffer"]]
                lines.append((4*x["overtime"]+int(4*w)*x["blocked"]+int(4*v)*x[clock],4*x["cancelled"]))
            crossings={Fraction(0),Fraction(240)}
            for a,b in lines:
                for c,d in lines:
                    if b!=d and 0 <= Fraction(a-c,d-b) <=240:
                        crossings.add(Fraction(a-c,d-b))
            ordered=sorted(crossings)
            probe=crossings.union((x+y)/2 for x,y in zip(ordered,ordered[1:]))
            probe.update(map(Fraction,range(241)))
            for c in probe:
                totals=[a*c.denominator+b*c.numerator for a,b in lines]
                best=min(totals)
                for r,t in zip(rows,totals):
                    self.assertEqual(bool(r["can_win"] and r["low"]<=c<=r["high"]),t==best)
        self.assertEqual(m.bounds({0:(1,1),5:(0,2),10:(2,0)},0),(1,1))
        self.assertIsNone(m.bounds({0:(3,2),5:(0,2)},0))

    def test_displacement_and_selection(self):
        n=0
        for key,row in self.by.items():
            base=self.by[(*key[:3],0)]
            self.assertEqual(row["displacement"],row["delay"]+row["moved"])
            self.assertEqual(row["completed"],row["common"]+row["gained"])
            self.assertEqual(base["completed"],row["common"]+row["lost"])
            self.assertEqual(row["scheduled"],row["completed"]+row["cancelled"])
            self.assertEqual(row["cancelled"],row["cutoff"]+row["late"])
            n+=1
        self.assertEqual(n,72)
        r=self.by["original","linked",1,15]
        self.assertEqual((r["common"],r["common_shift"],r["common_lateness"]),(650,8526,-5244))
        self.assertEqual((r["gained"],r["lost"]),(121,87))

    def test_transfer(self):
        self.assertEqual(len(self.files["transfer"]),324)
        found={}
        for r in self.files["transfer"]:
            self.assertEqual(sum(r[k+"_days"] for k in ["better","same","worse"]),200)
            self.assertEqual(r["new_bookings"],1003)
            def points(buf):
                row=self.by["new",r["pairing"],r["beds"],buf]
                return row["overtime"]+r["block_weight"]*row["blocked"]+r["start_weight"]*row[r["clock"]]+r["cancel_weight"]*row["cancelled"]
            expected=points(r["original_pick"])-min(points(k) for k in m.BUFFERS)
            self.assertEqual(expected*4,r["regret_quarters"])
            if (r["pairing"],r["beds"],r["block_weight"],r["start_weight"],r["cancel_weight"])==("linked",1,0,.25,60):
                found[r["clock"]]=(r["original_pick"],r["new_pick"],r["regret_quarters"])
        self.assertEqual(found,{"delay":(15,20,454),"displacement":(0,0,0)})


if __name__=="__main__":
    unittest.main()
