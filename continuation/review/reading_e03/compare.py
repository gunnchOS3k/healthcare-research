"""Synthetic office proposals. No messages are sent and no changes are applied."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from io import StringIO
from itertools import combinations, permutations, product
from math import factorial, prod
from pathlib import Path
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "../../transport"
ZIP = HERE / "../../labs/HI-01/practice.zip"
FIELDS = "SLID"
SUBSETS = ["".join(q) for k in range(5) for q in combinations(FIELDS, k)]


def read(path):
    with path.open() as file:
        return list(csv.DictReader(file))


def catalog():
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        check, name = line.split("  ", 1)
        if sha256((HERE/name).read_bytes()).hexdigest() != check:
            raise ValueError("Changed file " + name)
    slots = [(r["site"], r["slot"]) for r in read(SOURCE/"HC-03/inputs/changes.csv")
             if (r["revision"], r["action"]) == ("1","R")]
    with ZipFile(ZIP) as archive:
        member, = [n for n in archive.namelist() if n.endswith("visits.csv")]
        ids = [r["visit"] for r in csv.DictReader(StringIO(archive.read(member).decode()))]
    return slots, ids


def decisions(slots, rows):
    edges = {(r[:2], r[2]) for r in rows}
    states = []
    for slot in slots:
        chosen = [i for s, i in edges if s == slot]
        if not chosen:
            states.append("empty")
        elif len(chosen) == 1 and sum(i == chosen[0] for s, i in edges) == 1:
            states.append(chosen[0])
        else:
            states.append("review")
    return tuple(states)


def arrivals(rows):
    if len(rows) == 4:
        yield rows, factorial(4)
    else:
        for last in sorted(set(rows)):
            prefix = list(rows)
            prefix.remove(last)
            count = factorial(4)//prod(factorial(k) for k in Counter(prefix).values())
            yield tuple(prefix), count


def projection(rows, fields):
    return tuple(sorted("".join(v for k, v in zip(FIELDS, r) if k in fields) for r in rows))


def generate():
    slots, ids = catalog()
    plans = [tuple((s, l, v) for (s, l), v in zip(pair, chosen))
             for pair in combinations(slots, 2) for chosen in permutations(ids, 2)]
    tables = defaultdict(list)
    histories = []
    naive = defaultdict(Counter)
    for serial, (left,right) in enumerate(product(plans, repeat=2), 1):
        source = tuple(r + (desk,) for desk, side in (("L",left),("R",right)) for r in side)
        truth = decisions(slots, source)
        tables["register"].append(dict(case=serial, left=" ".join(projection(source[:2],"SLI")),
                                       right=" ".join(projection(source[2:],"SLI")),
                                       **{site+slot: s for (site,slot),s in zip(slots, truth)},
                                       review_slots=truth.count("review")))
        for copy in range(5):
            whole = source + ((source[copy-1],) if copy else ())
            for early, weight in arrivals(whole):
                histories.append((early, whole, truth, weight, serial))
                guessed = decisions(slots, early)
                count = naive[int(bool(copy))]
                count["histories"] += weight
                count["all_exact"] += weight * (guessed == truth)
                count["wrong_unique"] += weight * sum(p != t and p in ids for p,t in zip(guessed,truth))
                count["missed_holds"] += weight * sum(p != "review" and t == "review" for p,t in zip(guessed,truth))
                count["wrong_empty"] += weight * sum(p != t and p == "empty" for p,t in zip(guessed,truth))
    for repeat, counts in naive.items():
        tables["shortcut"].append(dict(repeat=repeat, rows_seen=4, fields="SLI", bytes=20, **counts))
    for capacity in range(4):
        demand = [r["review_slots"] for r in tables["register"]]
        tables["work"].append(dict(allowance=capacity, source_pairs=len(demand), review_slots=sum(demand),
                                   within_allowance=sum(v<=capacity for v in demand),
                                   excess_slots=sum(max(v-capacity,0) for v in demand)))
    for stage in ("four","closed"):
        for fields in SUBSETS:
            options = defaultdict(dict)
            freq = Counter()
            for early, whole, truth, weight, serial in histories:
                packet = early if stage == "four" else whole
                observed = projection(packet, fields)
                options[observed].setdefault(truth, (serial, projection(whole,FIELDS)))
                freq[observed, int(len(whole)==5)] += weight
            scores = defaultdict(Counter)
            for (observed, repeat), weight in freq.items():
                alternatives = options[observed]
                decisions_seen = [set(s) for s in zip(*alternatives)]
                result = [next(iter(s)) if len(s)==1 else "ambiguous" for s in decisions_seen]
                c = scores[repeat]
                c["histories"] += weight
                c["all_exact"] += (len(alternatives)==1)*weight
                c["ambiguous_slots"] += result.count("ambiguous")*weight
                c["unique_slots"] += sum(v in ids for v in result)*weight
                c["empty_slots"] += result.count("empty")*weight
                c["review_slots"] += result.count("review")*weight
            for repeat, score in scores.items():
                count = 4 + (repeat if stage == "closed" else 0)
                size = sum(len(s.encode("ascii")) for s in projection(histories[0][0][:1], fields))*count
                size += int(stage == "closed")
                tables["decisions"].append(dict(stage=stage, repeat=repeat, fields=fields or "none",
                                               rows_seen=count, bytes=size, with_constants_bytes=size+2*count,
                                               **score))
            if stage=="four" and fields in ("SLI","SLID"):
                # With desk identity a duplicated full row implies five deliveries.
                # Without it the same value could reflect agreement across desks.
                key = next(k for k in sorted(options) if len(options[k])>1 and
                           (fields=="SLID" or len({len(s[1]) for s in options[k].values()})>1))
                pairs = list(options[key].items())
                a = min(pairs,key=lambda x: len(x[1][1]))
                b = next((t,s) for t,s in pairs if len(s[1])==5 and t!=a[0])
                for truth, (serial,whole) in (a,b):
                    tables["witness"].append(dict(fields=fields, four_rows=" ".join(key), case=serial,
                                                  complete=" ".join(whole), states=" ".join(truth)))
    return tables


def build(dest):
    rows = generate()
    dest.mkdir(exist_ok=False)
    for name, data in rows.items():
        with (dest/(name+".csv")).open("w",newline="") as file:
            w = csv.DictWriter(file, fieldnames=list(data[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(data)


if __name__ == "__main__":
    build(Path(sys.argv[1]))
