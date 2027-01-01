"""Verify the new kits in isolation. Do not import any simulation or answer code."""
import csv
import io
import math
from pathlib import Path
import random
import re
import tempfile
import unittest
from zipfile import ZipFile
import build

ROOT=Path(__file__).resolve().parent


def rows(folder,member):
    with ZipFile(ROOT/(folder+".zip")) as z:
        return list(csv.reader(io.StringIO(z.read(member).decode())))[1:]


def document(folder,name="START_HERE.md"):
    with ZipFile(ROOT/(folder+".zip")) as z:
        return z.read(name).decode()


class Standalone(unittest.TestCase):
    def test_input_equivalence_and_inventory(self):
        sources={"SP":"populations","RA":"researchoffice","HI":"informatics","AI":"forecast"}
        count=0
        for folder in build.DATA:
            with ZipFile(ROOT/(folder+".zip")) as z, ZipFile(ROOT.parent/folder/"Practice.zip") as prior:
                self.assertIsNone(z.testzip())
                self.assertEqual(z.comment,b"")
                self.assertEqual(sorted(z.namelist()),sorted(prior.namelist()+["pilot.md","START_HERE.md"]))
                self.assertEqual(z.read("lesson.md"),prior.read("lesson.md"))
                for entry in z.infolist():
                    self.assertFalse(entry.extra or entry.comment)
                    n=entry.filename
                    if n in ("pilot.md","lesson.md","START_HERE.md","design.md"):
                        continue
                    self.assertRegex(n,r"^[A-Z]{2}-\d\d/inputs/[a-z]+\.csv$")
                    self.assertEqual(z.read(n),prior.read(n))
                    self.assertEqual(z.read(n),(ROOT.parents[1]/sources[n[:2]]/n).read_bytes())
                    count+=1
        self.assertEqual(count,10)

    def test_no_external_or_answer_links(self):
        for folder in build.DATA:
            with ZipFile(ROOT/(folder+".zip")) as z:
                links=[]
                for n in z.namelist():
                    if not n.endswith(".md"):
                        continue
                    text=z.read(n).decode()
                    self.assertNotRegex(text,r"\.\./|https?://|answers\.md|results/|run\.py|scoring_key|despite aggregate agreement")
                    links+=re.findall(r"\]\(([^)]+)\)",text)
                self.assertTrue(set(z.namelist())<=set(links))
                self.assertTrue(set(links)<=set(z.namelist()))

    def test_population_chronology_and_absence(self):
        f="population_capacity"
        start=document(f)
        for term in ["two shifts","larger of 1 and its own listed absence","42002","42004","y = 0","days 2, 3, 4 and 5"]:
            self.assertIn(term,start)
        self.assertNotIn("all 84 early and late shifts",document(f,"design.md"))
        rng=random.Random(42002)
        beds=[]
        for d in range(1,121):
            size=rng.randint(2,5)+2*(41<=d<=80)
            beds.extend([str(d),str(k+1),str(rng.randint(2,4))] for k in range(size))
        self.assertEqual(beds,rows(f,"SP-02/inputs/schedule.csv"))
        rng=random.Random(42004)
        shifts=[]
        for d in range(1,85):
            for name in ("early","late"):
                absent=rng.choice([0]*7+[1,1,2])
                count=rng.randint(3,6)-int(name=="late")
                for k in range(1,count+1):
                    shifts.append([str(d),name,str(absent),str(k),str(rng.choice([20,30,45,60]))])
        self.assertEqual(shifts,rows(f,"SP-04/inputs/schedule.csv"))
        self.assertEqual(len({(d,s) for d,s,*_ in shifts}),168)
        def paired(x,y):
            return (max(int(y>0),x),max(int(x>0),y))
        self.assertEqual([paired(0,0),paired(2,0),paired(0,1)],[(0,0),(2,1),(1,1)])

    def test_office_controls(self):
        f="office_limits"
        for name in ("START_HERE.md","design.md","pilot.md"):
            self.assertIn("5, 10, 15, 20 and 30",document(f,name))
        self.assertIn("0 or 12 hours",document(f))
        docs={r[0]:r[3:] for r in rows(f,"RA-04/inputs/documents.csv") if r[1]=="1"}
        self.assertEqual(docs,{r[0]:r[1:4] for r in rows(f,"RA-01/inputs/startups.csv")})
        self.assertEqual(len(rows(f,"RA-03/inputs/quarter.csv")),13)

    def test_forecast_generation_and_draws(self):
        f="arrival_audit"
        intro=document(f)
        for term in ("12002","12004","seed 12003","1,000 draws","randrange(12)","25 and 975","3 May 2026 at 00:00 UTC"):
            self.assertIn(term,intro)
        rng=random.Random(12002)
        events=[]
        for d in range(1,301):
            for i in range(1,11):
                b=rng.randrange(2)
                y=int(rng.randrange(100)<(10,30)[b]+10*(d>230))
                flag=int(rng.randrange(10)<(1,9)[y])
                events.append(list(map(str,[d,i,b,d+31,flag,y])))
        self.assertEqual(events,rows(f,"AI-02/inputs/events.csv"))
        rng=random.Random(12004)
        series=[]
        for w in range(1,29):
            common=rng.randint(-2,2)
            for site,n,base,inc in [("Atlas",7,45,2),("Birch",5,12,3),("Cove",2,6,2),("Delta",1,3,0)]:
                for j in range(n):
                    value=base+inc*(w>=17)+common+j%3+rng.randint(-3,3)
                    series.append([str((w-1)*7+j+1),site,str(max(0,value))])
        self.assertEqual(series,rows(f,"AI-03/inputs/areas.csv"))
        rng=random.Random(12003)
        draws=[[rng.randrange(12) for _ in range(12)] for _ in range(1000)]
        check=random.Random(12003)
        self.assertEqual([j for draw in draws for j in draw],[check.randint(0,11) for _ in range(12000)])
        self.assertEqual([math.ceil(len(draws)*q) for q in (.025,.975)],[25,975])

    def test_exact_rebuild(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as d:
            path=Path(d)
            build.build(path)
            for name in build.DATA:
                self.assertEqual((ROOT/(name+".zip")).read_bytes(),(path/(name+".zip")).read_bytes())
            with self.assertRaises(FileExistsError):
                build.build(path)


if __name__=="__main__":
    unittest.main()
