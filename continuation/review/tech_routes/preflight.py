"""Private file-level preflight. No remote actions or document preparation."""
import csv
from collections import defaultdict
import hashlib
import io
from itertools import groupby
from pathlib import Path
import re
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
C = HERE.parents[1]
ACCESS = "IEEE Access"
IOT = "IEEE Internet of Things Journal"
SPECS = {
    "E01": ("HG-02", ("replay.py", "results"), ["frozen.txt", "extended.txt", "extension.sha256",
                                                  "extension.md", "split.py"]),
    "E02": ("HC-01", ("reports.py",), []),
    "E03": ("HC-03", ("compare.py", "results"), []),
    "E04": ("HC-04", ("audit.py",), []),
    "E05": ("HG-03", ("audit.py", "--new", "results"), []),
}
# Explicit inspection of the entry points, excluding the earlier test programs.
INPUTS = {"E01": ["motion.csv", "external.csv"], "E02": ["report.csv"],
          "E03": ["changes.csv", "practice.zip"], "E04": ["demand.csv"],
          "E05": ["paper.csv", "restored.csv"]}
CONTROLS = {"E01": ["HG-02.csv", "transfers.csv", "comparison.csv"],
            "E02": ["HC-01.csv", "curves.csv", "frames.csv"], "E03": [],
            "E04": ["HC-04.csv", "hourly.csv"], "E05": ["HG-03.csv"]}


def check(ok, message):
    if not ok:
        raise ValueError(message)


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t" if path.suffix == ".tsv" else ","))


def keyed(rows, key):
    d = {}
    for row in rows:
        check(row[key] and row[key] not in d, f"Duplicate or empty {key}")
        d[row[key]] = row
    return d


def sha(data):
    return hashlib.sha256(data).hexdigest()


def manifest(path):
    files = {}
    for line in path.read_text().splitlines():
        h, name = line.split("  ", 1)
        f = (path.parent/name).resolve()
        check(C in f.parents and re.fullmatch("[0-9a-f]{64}", h) and f not in files, "Manifest path")
        check(sha(f.read_bytes()) == h, f"Changed {name}")
        files[f] = h
    return files


def table(rows):
    f = io.StringIO()
    w = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter="\t", lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return f.getvalue().encode()


def identify(candidate, path):
    if path.name in INPUTS[candidate]:
        return "input"
    if path.name in CONTROLS[candidate]:
        return "comparison"
    return "hash only"


def run(cwd, args, missing=None):
    # -E and -s keep the sibling import replay.py usable for split.py.
    proc = subprocess.run([sys.executable, "-E", "-s", "-B", *args], cwd=cwd, timeout=120,
                          capture_output=True, text=True)
    if missing:
        check(proc.returncode and "FileNotFoundError" in proc.stderr and missing in proc.stderr,
              "Unexpected result of folder-only control")
        check(not (cwd/"results").exists(), "Results created before verification")
    else:
        check(proc.returncode == 0, f"Replay failed for {cwd.name}: {proc.stderr[-280:]}")


def stage(k, lock):
    _, args, extra = SPECS[k]
    origin = HERE.parent/("reading_" + k.lower())
    path = origin/("proof.sha256" if k in ("E01", "E05") else "checks.sha256")
    check(path in lock, "Outer lock")
    proof = manifest(path)
    check(origin/"inputs.sha256" in proof, "Unpinned inputs")
    inputs = manifest(origin/"inputs.sha256")
    expected = {p.relative_to(origin).as_posix(): h for p, h in proof.items()
                if p.parent == origin/"results" or p == origin/"mixed.csv"}
    supplied = {p.relative_to(origin).as_posix() for p in (origin/"results").iterdir()}
    check(supplied | ({"mixed.csv"} if k == "E01" else set()) == expected.keys(), "Unlisted output")
    deps = [(p, identify(k, p), h) for p, h in inputs.items()]
    for name in [args[0], "inputs.sha256", *extra]:
        f = origin/name
        if k == "E01" and name == "extension.md":
            check(f in manifest(origin/"extension.sha256"), "Split metadata")
        else:
            check(f in proof, "Unpinned execution file")
        deps.append((f, "program" if f.suffix == ".py" else "execution lock", sha(f.read_bytes())))
    outside = [p for p in inputs if origin not in p.parents]
    check(outside and len({p for p, _, _ in deps}) == len(deps), "Dependency inventory")
    files = []
    for p, role, h in deps:
        check(p.parent != origin/"results" and p != origin/"mixed.csv", "Answer copied")
        files.append(dict(candidate=k, path=p.relative_to(C).as_posix(), role=role,
                          location="sibling" if p in outside else "local", size=p.stat().st_size,
                          sha256=h))
    with tempfile.TemporaryDirectory(dir=HERE, prefix="check-") as tmp:
        dest = Path(tmp)/origin.relative_to(C)
        for location in ("local", "sibling"):
            for row in files:
                if row["location"] == location:
                    payload = (C/row["path"]).read_bytes()
                    check(sha(payload) == row["sha256"], "Changed dependency")
                    f = Path(tmp)/row["path"]
                    f.parent.mkdir(parents=True, exist_ok=True)
                    f.write_bytes(payload)
            run(dest, args, missing=outside[0].name if location == "local" else None)
        if k == "E01":
            run(dest, ("split.py", "mixed.csv"))
        fresh = {p.relative_to(dest).as_posix(): sha(p.read_bytes())
                 for p in dest.rglob("*") if p.is_file() and (p.parent == dest/"results"
                                                              or p.name == "mixed.csv")}
        check(expected == fresh, "Output set or bytes differ")
        out = [dict(candidate=k, output=(origin/name).relative_to(C).as_posix(),
                    rows=len(read(dest/name)), sha256=fresh[name]) for name in sorted(expected)]
    return files, out, outside[0].relative_to(C).as_posix()


def slice_cases(key):
    root = HERE.parent/("reading_" + key.lower())/"results"

    def take(file, **controls):
        return [r for r in read(root/(file+".csv")) if all(r[k] == str(v) for k, v in controls.items())]

    # Unique case key, retained group, binary outcome.
    if key == "E01":
        for r in take("intervals", width=4, local_minutes=0):
            a, b = int(r["start"]), int(r["stop"])
            check(r["refreshed"] in ("exact", "empty", "hold"), "Unknown amendment")
            yield f"{a}:{b}", str(b-a), r["refreshed"] != "hold"
    elif key == "E02":
        rows = take("examples", shape="Burst", grace=12, hidden_notices=4, failed_slot="last")
        def sortkey(r):
            return r["loss_start"], r["notice_start"]
        for (loss, notice), grp in groupby(sorted(rows, key=sortkey), key=sortkey):
            g = keyed(grp, "rule")
            check(set(g) == {"certified", "oldest", "provisional", "fallback"}, "Retry rules")
            yield f"{loss}:{notice}", loss, int(g["certified"]["rescues"]) > int(g["oldest"]["rescues"])
    elif key == "E03":
        for r in take("register"):
            desks = [r["left"], r["right"]]
            slots = [" ".join(token[:3] for token in desk.split()) for desk in desks]
            yield "/".join(desks), "/".join(slots), int(r["review_slots"]) > 2
    elif key == "E04":
        for r in take("campaign", link="satellite", dispatch="priority"):
            yield r["loss_order"], r["overlap"]+":"+r["early"], int(r["net_usd"]) > 0
    elif key == "E05":
        rows = take("notices", verifiers=2, target_min=24)
        def sortkey(r):
            return r["unit"], r["order"], r["b_return"], r["c_edit_min"]
        for fields, grp in groupby(sorted(rows, key=sortkey), key=sortkey):
            g = keyed(grp, "notice_min")
            check(set(g) == {"0", "4", "8"}, "Verifier settings")
            yield ":".join(fields), ":".join(fields[:2]), g["4"]["current_by_24"] > g["0"]["current_by_24"]
    else:
        raise KeyError(key)


def group_audit(k, cases):
    bins = defaultdict(lambda: [[], []])
    used = set()
    for ident, group, outcome in cases:
        check(ident and ident not in used and group and type(outcome) is bool, "Ambiguous key or endpoint")
        used.add(ident)
        bins[group][outcome].append(ident)
    check(used, "Empty slice")
    results = []
    for name, (neg, pos) in sorted(bins.items()):
        pairs = list(zip(sorted(neg), sorted(pos)))
        results.append(dict(candidate=k, group=name, negatives=len(neg), positives=len(pos),
                            max_wrong=2*len(pairs), first_negative=pairs[0][0] if pairs else "-",
                            first_positive=pairs[0][1] if pairs else "-"))
    return results


def build():
    lock = manifest(HERE/"freeze.sha256")
    roster = keyed(read(C/"review/venue_status.csv"), "candidate")
    papers = keyed(read(C/"review/papers.csv"), "id")
    check(roster.keys() == papers.keys() and len(roster) == 50, "Roster")
    decisions = {(r["candidate"], r["venue"]): r for r in read(HERE/"questions.tsv")}
    check(len(decisions) == len(read(HERE/"questions.tsv")) == 9, "Decision keys")
    uses = read(C/"review/AI_use.csv")
    summary, groups, recover, deps, outputs, routes = [], [], [], [], [], []
    for k, v in sorted(roster.items()):
        slots = [(role, v[role]) for role in ("primary", "alternate") if v[role] in (ACCESS, IOT)]
        if not slots:
            continue
        pilot = SPECS[k][0]
        check((papers[k]["outlet"], papers[k]["alternate"], papers[k]["pilot"], papers[k]["draft"]) ==
              (v["primary"], v["alternate"], pilot, "none") and v["document"] == "none" and
              v["role"] == "no text", "Changed roster")
        check({r["prior_or_new_use"] for r in uses if r["paper_id"] == k} == {"new"}, "AI history")
        files, out, missing = stage(k, lock)
        deps.extend(files)
        outputs.extend(out)
        ext = [r for r in files if r["location"] == "sibling"]
        recover.append(dict(candidate=k, folder_only="missing file", first_missing=missing,
                            external_files=len(ext), hash_only_external=sum(r["role"]=="hash only" for r in ext),
                            staged_files=len(files), staged_bytes=sum(r["size"] for r in files),
                            output_files=len(out), output_rows=sum(r["rows"] for r in out)))
        cases = list(slice_cases(k))
        check(len(cases) == dict(E01=136, E02=144, E03=324, E04=720, E05=24)[k], "Slice size")
        parts = group_audit(k, cases)
        groups.extend(parts)
        exact = group_audit(k, [(a, a, y) for a, g, y in cases])
        row = dict(candidate=k, cases=len(cases), positives=sum(y for _, _, y in cases),
                   groups=len(parts), mixed_groups=sum(r["max_wrong"] > 0 for r in parts),
                   in_mixed_groups=sum(r["positives"]+r["negatives"] for r in parts if r["max_wrong"]),
                   max_wrong=sum(r["max_wrong"] for r in parts),
                   full_key_max_wrong=sum(r["max_wrong"] for r in exact))
        summary.append(row)
        for position, venue in slots:
            note = decisions[k, venue]
            routes.append(dict(candidate=k, position=position, venue=venue, pilot=pilot,
                               document=v["document"], evidence=f"review/reading_{k.lower()}/README.md",
                               fit_check=note["fit_check"], next_human_check=note["next_human_check"],
                               status="hold"))
    check(len(routes) == 9 and len(summary) == 5, "Coverage")
    return dict(routes=routes, dependencies=deps, rebuild=recover, outputs=outputs,
                decisions=summary, groups=groups)


def verify(tables):
    for name, rows in tables.items():
        check((HERE/f"{name}.tsv").read_bytes() == table(rows), f"Changed {name}")


if __name__ == "__main__":
    check(sys.argv[1:] in ([], ["--initial"]), "Unsupported argument")
    values = build()
    if sys.argv[1:]:
        for name, rows in values.items():
            with (HERE/f"{name}.tsv").open("xb") as stream:
                stream.write(table(rows))
    verify(values)
    print({name: len(rows) for name, rows in values.items()})
