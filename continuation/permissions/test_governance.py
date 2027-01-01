import tempfile,unittest
from pathlib import Path
import run
class Checks(unittest.TestCase):
    def test_duties(self):
        summary,trace=run.roles()
        self.assertEqual([x["tasks_possible"] for x in summary if x["setting"].endswith(" none")],[8,3,8,8])
        self.assertEqual([x["task"] for x in trace if x["setting"]=="task omit token" and x["missing"]],["reschedule","remind","translate"])
    def test_payload(self):
        summary,trace=run.motion()
        avg=next(r for r in trace if r["setting"]=="summary for coverage" and r["field"]=="weighted")
        self.assertEqual(avg["observed"],run.D("6.6"))
        self.assertEqual([r["payload_bytes"] for r in summary if r["setting"].endswith("for coverage")],[743,140,133,100,181])
        with self.assertRaises(ValueError):run.aggregate([])
    def test_documents(self):
        main,trace=run.vendor()
        self.assertEqual([r["documented"] for r in main if r["setting"].startswith("all")],[0]*6+[1]*3)
        self.assertTrue(any(r["strict_gaps"]=="commitment" for r in trace if r["item"]=="A3"))
    def test_export(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/"new"
            run.build(out)
            self.assertEqual(len(list(out.iterdir())),6)
            for p in out.iterdir():self.assertEqual(p.read_bytes(),(run.ROOT/"results"/p.name).read_bytes())
if __name__=="__main__":unittest.main()
