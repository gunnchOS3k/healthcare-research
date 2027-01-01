"""Optional CMS-only, read-only verification. Never save the national file or names."""

import csv
import hashlib
import io
import json
from pathlib import Path
import sys
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
BASELINE = ROOT.parents[1] / "benchmark"
API = "https://data.cms.gov/provider-data/api/1/metastore/schemas/dataset/items/632h-zaca"
URL = ("https://data.cms.gov/provider-data/sites/default/files/resources/"
       "30edc1d0417a34b58affcc2495a02b0a_1792599927/Unplanned_Hospital_Visits-Hospital.csv")
SHA = "c89470bb1fa175dbe4765c4f61609cc02d14bf321006eb2408886a8173b029d7"
FIELDS = ["Facility ID","State","Measure ID","Denominator","Score","Lower Estimate",
          "Higher Estimate","Footnote","Start Date","End Date"]


def inspect(data):
    if hashlib.sha256(data).hexdigest() != SHA:
        raise ValueError("Different public release. Do not substitute.")
    rows = csv.DictReader(io.StringIO(data.decode("utf-8-sig")))
    retained = []
    companion = []
    for r in rows:
        if r["State"] == "IN" and r["Measure ID"] in ("READM_30_HF","Hybrid_HWR"):
            retained.append([r[k] for k in FIELDS])
            if r["Measure ID"] == "READM_30_HF":
                companion.append([r["Facility ID"],r["Measure ID"],r["Compared to National"]])
    output = io.StringIO()
    csv.writer(output,lineterminator="\n").writerows([FIELDS]+sorted(retained))
    if len(retained)!=228 or output.getvalue().encode()!=(BASELINE/"input.csv").read_bytes():
        raise ValueError("Public extract differs from preserved panel")
    if len(companion)!=114 or len({x[0] for x in companion})!=114:
        raise ValueError("Target identities")
    output = io.StringIO()
    csv.writer(output,lineterminator="\n").writerows(
        [["Facility ID","Measure ID","Compared to National"]]+sorted(companion))
    return output.getvalue().encode()


def fetch(url):
    if url not in (URL,API):
        raise ValueError("Unrecognized CMS resource")
    with urlopen(url,timeout=45) as response:
        if response.url != url:
            raise ValueError("Unexpected redirect")
        return response.read()


if __name__ == "__main__":
    if sys.argv[1:] not in (["--compare"],["--initial"]):
        raise SystemExit("Choose --compare to check the saved extract against the public release.")
    old=json.loads((BASELINE/"metadata.json").read_text())
    if old["distribution"][0]["downloadURL"] != URL or old["accessLevel"] != "public":
        raise ValueError("Wrong source")
    current=json.loads(fetch(API))
    print("Catalog",current["identifier"], current["modified"], current["released"],
          current["accessLevel"], "same distribution", current["distribution"][0]["downloadURL"]==URL)
    print("Pinned distribution",URL)
    field=inspect(fetch(URL))
    print("Pinned SHA-256 verified",SHA)
    print("All 228 rows match byte for byte. 114 target comparisons checked.")
    p=ROOT/"agency.csv"
    if sys.argv[1:] == ["--initial"]:
        with p.open("xb") as f:
            f.write(field)
    elif field != p.read_bytes():
        raise ValueError("Companion changed")
    print("Companion SHA-256",hashlib.sha256(field).hexdigest())
