"""Check the offline page against the source learner packet, cash arithmetic and integrity."""

from base64 import b64encode
from copy import deepcopy
import csv
from hashlib import sha256
from html.parser import HTMLParser
from importlib.util import module_from_spec, spec_from_file_location
from io import StringIO
import json
from pathlib import Path
import re
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
spec = spec_from_file_location("quarter_close_builder", ROOT / "build.py")
builder = module_from_spec(spec)
spec.loader.exec_module(builder)
PAGE = (ROOT / "index.html").read_text()
PAYLOAD = json.loads(re.search(r"const data = (.+);",PAGE).group(1))


class Inventory(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = []

    def handle_starttag(self, tag, attributes):
        self.tags.append((tag,dict(attributes)))


def source_csv(z,name):
    return list(csv.DictReader(StringIO(z.read(name+".csv").decode("utf-8"))))


class Rehearsal(unittest.TestCase):
    def test_independent_packet_to_page(self):
        with ZipFile(ROOT.parent/"research_office/results/Practice.zip") as z:
            projects = {p["id"]:int(p["internal_usd"]) for p in source_csv(z,"proposals")}
            events = []
            for n,stage in enumerate(PAYLOAD["stages"],1):
                incoming = source_csv(z,f"{n:02d}/activity")
                self.assertEqual(stage["news"],incoming)
                events.extend(incoming)
                statements = source_csv(z,f"{n:02d}/statement")
                lines = {r["id"]:r for r in stage["lines"]}
                self.assertCountEqual(lines,"BCEG")
                check = dict(posted=0,open=0,pending=0,gap=0)
                eligible = {r["event"]:r for r in events if int(r["received"]) <= stage["received"]
                            and int(r["effective"]) <= stage["report"]}
                closed = {r["ref"] for r in eligible.values()}
                for statement in statements:
                    k = statement["id"]
                    records = [r for r in eligible.values() if r["id"] == k]
                    def total(kind):
                        return sum(int(r["dollars"]) for r in records if r["kind"] == kind)
                    spent = total("invoice")-total("credit")
                    held = projects[k]+total("expand")-total("release")-total("invoice")
                    pending = sum(int(r["dollars"]) for r in records
                                  if r["kind"] == "estimate_add" and r["event"] not in closed)
                    difference = int(statement["posted_net_usd"])-spent
                    line = lines[k]
                    self.assertEqual((line["posted"],line["open"],line["pending_add"],line["difference"]),
                                     (spent,held,pending,difference))
                    self.assertEqual(line["note"],statement["source_note"])
                    check["posted"] += spent
                    check["open"] += held
                    check["gap"] += abs(difference)
                    check["pending"] += pending
                check["headroom"] = 130000-check["open"]-check["posted"]-check["pending"]
                check["route"] = "review" if check["gap"] else (
                    "forward" if check["headroom"]>=2500 else "funds")
                self.assertEqual(check,stage["answer"])

    def test_hand_balances_and_receipt_days(self):
        self.assertEqual(PAYLOAD["limit"],130000)
        self.assertEqual(PAYLOAD["quote"],2500)
        stages = PAYLOAD["stages"]
        self.assertEqual([(r["report"],r["received"]) for r in stages],[(71,71),(81,81),(90,90),(90,96)])
        self.assertEqual([r["answer"]["headroom"] for r in stages],[1200,4100,2900,1200])
        self.assertEqual([r["answer"]["route"] for r in stages],["funds","review","forward","funds"])
        self.assertEqual([x["difference"] for x in stages[1]["lines"]],[1400,-1400,0,0])
        self.assertEqual([len(r["news"]) for r in stages],[6,5,4,3])
        self.assertEqual([x["event"] for x in stages[3]["news"]],["E05","E04","B04"])
        self.assertEqual(stages[3]["answer"]["posted"]+stages[3]["answer"]["open"],128800)

    def test_stop_on_malformed_result_or_wrong_referral(self):
        lines=PAYLOAD["stages"][1]["lines"]
        decision=builder.rows(builder.RESULTS/"decisions.csv")[1]
        for field in ("posted","invoice_total","open","exposure","statement","difference","pending_add"):
            bad=deepcopy(lines)
            bad[0][field]+=1
            with self.assertRaises(ValueError):
                builder.reconcile(bad,decision,130000,2500)
        for bad in (lines[1:], lines+[lines[0]]):
            with self.assertRaisesRegex(ValueError,"identities"):
                builder.reconcile(bad,decision,130000,2500)
        with self.assertRaisesRegex(ValueError,"route"):
            builder.reconcile(lines,dict(decision,action=builder.ACTIONS["forward"]),130000,2500)
        with self.assertRaisesRegex(ValueError,"amount"):
            builder.reconcile(lines,dict(decision,absolute_difference="0"),130000,2500)

    def test_offline_guard_and_digest_binding(self):
        parser = Inventory()
        parser.feed(PAGE)
        policy, = [attrs["content"] for tag,attrs in parser.tags
                   if tag=="meta" and attrs.get("http-equiv")=="Content-Security-Policy"]
        for clause in ("default-src 'none'", "connect-src 'none'", "form-action 'none'", "base-uri 'none'"):
            self.assertIn(clause,policy)
        for tag in ("script","style"):
            matched, = re.findall(f"<{tag}>(.*?)</{tag}>",PAGE,re.S)
            digest = b64encode(sha256(matched.encode()).digest()).decode()
            self.assertIn(f"{tag}-src 'sha256-{digest}'",policy)
        for tag,attrs in parser.tags:
            self.assertNotIn("src",attrs)
            self.assertTrue(attrs.get("href","#").startswith("#"))
            self.assertNotIn(tag,("iframe","object","embed"))
            self.assertNotEqual(attrs.get("type"),"file")
        self.assertNotRegex(PAGE,r"fetch\(|XMLHttpRequest|WebSocket|sendBeacon|localStorage|sessionStorage|indexedDB|document\.cookie|\.innerHTML")

    def test_keyboard_structure(self):
        parser = Inventory()
        parser.feed(PAGE)
        ids = [r["id"] for _,r in parser.tags if "id" in r]
        self.assertEqual(len(ids),len(set(ids)))
        for tag,attrs in parser.tags:
            if tag=="a":
                self.assertIn(attrs["href"][1:],ids)
            if tag=="input" and attrs.get("type")=="radio":
                self.assertEqual(attrs["name"],"route")
            if "tabindex" in attrs:
                self.assertLessEqual(int(attrs["tabindex"]),0)
        self.assertEqual(sum(attrs.get("type")=="radio" for _,attrs in parser.tags),3)
        self.assertIn("Private simulation",PAGE)
        self.assertIn("aria-current",PAGE)

    def test_rebuild(self):
        self.assertEqual(builder.render(),(ROOT/"index.html").read_bytes())


if __name__ == "__main__":
    unittest.main()
