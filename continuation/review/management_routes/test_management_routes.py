import unittest,csv,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def read(p):
    with (HERE/p).open() as f:return list(csv.DictReader(f))
class CheckManagement(unittest.TestCase):
    def test_replay(self):
        subprocess.run([sys.executable,"-B",str(HERE/"preflight.py")],check=True)
    def test_choices(self):
        rows=read("../reading_a07/contracts.csv")
        pairs=[(set(a["choose"].split()),set(b["choose"].split())) for a,b in zip(rows[::2],rows[1::2])]
        self.assertEqual((len(pairs),sum(a!=b for a,b in pairs),sum(not a&b for a,b in pairs)),(42,28,20))
        metrics={x["check"]:x for x in read("counts.csv")}
        self.assertEqual(int(metrics["A07_forced"]["numerator"]),20)
    def test_traces(self):
        trace=read("trace.csv")
        for metric in read("counts.csv"):
            rows=[x for x in trace if x["check"]==metric["check"]]
            for col in ("denominator","numerator"):
                self.assertEqual(int(metric[col]),sum(int(x["units"])*int(x["in_"+col]) for x in rows))
