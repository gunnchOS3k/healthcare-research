"""Read only private technical artifacts. Never copy draft text into a result."""
import csv
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
C = HERE.parents[1]
ROOT = C.parent
HS, JOS = "Health Systems", "Journal of Simulation"
CODES = {HS: "thss20", JOS: "tjsm20"}
REV = "9597141ce32c8f0aab545a1689c85c310b323ff9"
LABELS = ["Introduction", "Objectives", "Methodology", "Results", "Practical Implication"]
LOCK = {
    "snapshot": "af7c525f602622528aa58809732cd275c216c69efe0b9ea4e0132020ec8cc995",
    "rebuild": "99fe5b581e06c862c1cb975fac8b696eb92b7128d766b40036a9802088047829",
}


def require(value, message):
    if not value:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def verified(path, expected):
    data = path.read_bytes()
    require(digest(data) == expected, f"Changed file {path.name}")
    return data


def read(path):
    with path.open(newline="", encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream, delimiter="\t" if path.suffix == ".tsv" else ","))


def index(items, key):
    result = {}
    for row in items:
        require(row[key] and row[key] not in result, f"Invalid or repeated {key}")
        result[row[key]] = row
    return result


def serialize(rows):
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), delimiter="\t", lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue().encode()


def join(items):
    return "|".join(str(x) for x in items) or "-"


def local_links(md):
    links = []
    for name in re.findall(r"\]\(([^)\n]+)\)", md):
        if name.startswith(("https://", "http://", "#")):
            continue
        path = PurePosixPath(name)
        require(name == str(path) and not path.is_absolute() and ".." not in path.parts
                and re.fullmatch(r"[\w./-]+", name), "Unresolved relative link")
        if name not in links:
            links.append(name)
    return links


def metadata(md):
    pieces = re.findall(r"(?ms)^## Abstract[ \t]*\n(.*?)(?=^## )", md)
    require(len(pieces) == 1, "Require one abstract")
    block = pieces[0]
    pattern = r"(?m)^\*\*([^*\n]+)\*\*\s*"
    labels = [a.strip().rstrip(".:") for a in re.findall(pattern, block)]
    plain = re.sub(pattern, "", block)
    matches = [label for label in LABELS if label.lower() in [s.lower() for s in labels]]
    n, body = len(block.split()), len(plain.split())
    lines = list(enumerate(md.splitlines(), 1))
    author = [i for i, l in lines if "McGee" in l and "Gunn" in l]
    ai = [i for i, l in lines if re.search(r"\bAI\b(?!-\d)", l)]
    return dict(abstract_tokens=n, excluding_bold_labels=body,
                screen_200="both over" if body > 200 else "recount" if n > 200 else "neither over",
                hs_exact_labels=join(matches), hs_ordered_set="yes" if
                [x.lower() for x in labels] == [x.lower() for x in LABELS] else "no",
                keyword_marker="yes" if re.search(r"\bkey\s*words?\b", md, re.I) else "no",
                tables=len(re.findall(r"(?m)^\|[: -]+\|", md)),
                inline_images=md.count("!["), named_lines=join(author), ai_marker_lines=join(ai),
                availability_heading="yes" if re.search(r"(?im)^#+ .*availability", md) else "no")


def packet(code, required, links):
    require(all(PurePosixPath(p).name == p and p not in {".", ".."} for p in required),
            "Unexpected program or input path")
    require(set(code) == required, "Unverified packet inventory")
    missing = required - set(links)
    return missing


def compare_results(expected, observed):
    require(set(expected) == set(observed), "Missing or extra output")
    for path in sorted(expected):
        require(expected[path] == observed[path], f"Different output {path}")


def execute(code, expected):
    # Only inputs and the snapshotted entry point are staged. The child has
    # no document, answer table, later extension, or other project module.
    with tempfile.TemporaryDirectory(dir=HERE, prefix="trial-") as folder:
        temp = Path(folder)
        for name, data in code.items():
            (temp/name).write_bytes(data)
        subprocess.run([sys.executable, "-I", "-B", "run.py"], cwd=temp, check=True,
                       timeout=120, capture_output=True)
        generated = {p.relative_to(temp).as_posix(): digest(p.read_bytes())
                     for p in temp.rglob("*") if p.is_file() and p.relative_to(temp).as_posix() not in code}
        compare_results(expected, generated)
        for name, data in code.items():
            require((temp/name).read_bytes() == data, f"Modified input {name}")
        return generated


def check_doc(k, venue, pilot, case, prior, snapshot, history):
    name = venue["document"]
    prefix = f"projects/{pilot}/"
    loc = prefix + name + ".md"
    require(prior["prior_path"] == loc and prior["digest"] == snapshot[loc], "Version mismatch")
    require(case["series_entry"] == k and case["draft"] == name, "Component mismatch")
    md = verified(ROOT/loc, prior["digest"]).decode()
    links = local_links(md)
    for link in links:
        verified(ROOT/prefix/link, snapshot[prefix+link])
    expected = {p[len(prefix):]: h for p, h in history.items() if p.startswith(prefix)}
    require(expected and all(p.startswith("results/") for p in expected), "Result namespace")
    for p, h in expected.items():
        require(snapshot[prefix+p] == h, "Frozen records disagree")
        verified(ROOT/prefix/p, h)
    declared = set(case["inputs"].split("|"))
    generated = declared & set(expected)
    require(generated == ({"results/visits.csv"} if pilot == "HA-01" else set()), "Input vs output")
    required = (declared - generated) | {"run.py"}
    code = {p: verified(ROOT/prefix/p, snapshot[prefix+p]) for p in required}
    missing = packet(code, required, links)
    stage = "folder repair" if missing else "direct"
    replay = execute(code, expected)
    tags = metadata(md)
    if HS not in (venue["primary"], venue["alternate"]) or venue["role"] != "teaching draft":
        for field in ("screen_200", "hs_exact_labels", "hs_ordered_set"):
            tags[field] = "n/a"
    record = dict(candidate=k, role=venue["role"], path=loc, digest=snapshot[loc],
                  **tags, local_links=len(links), required=join(sorted(required)),
                  missing_from_direct=join(sorted(missing)), generated_input=join(sorted(generated)),
                  stage=stage, direct_result_links=len(set(links) & set(expected)), matched=len(replay))
    outputs = [dict(candidate=k, document=name, path=prefix+p, direct_link="yes" if p in links else "no",
                    stage=stage, sha256=replay[p]) for p in sorted(replay)]
    return record, outputs


def project_rows(members):
    projects = index(read(C/"records/projects.csv"), "id")
    reruns = index(read(C/"audit/applied_rebuild.csv"), "project")
    result = []
    for p, candidates in sorted(members.items()):
        row = reruns[p]
        art = Path(row["module"])
        if art.name != "operations":
            art /= "results"
        art /= row["primary"]
        require(row["status"] == "identical" and row["stored_sha256"] == row["rerun_sha256"],
                f"Prior pilot check {p}")
        verified(C/art, row["rerun_sha256"])
        body = read(C/art)
        shared = row["module"] == "informatics"
        selection = [r for r in body if r["project"] == p] if shared else body
        require(len(selection) == int(row["records"]), f"Pilot count {p}")
        result.append(dict(project=p, candidates=join(candidates), basis=projects[p]["basis"],
                           kind=row["kind"], continuation_result=art.as_posix(),
                           selector=f"project={p}" if shared else "whole table",
                           selected_rows=len(selection), file_rows=len(body), sha256=row["rerun_sha256"]))
    return result


def build():
    snapshot, history = [json.loads(verified(C/f"audit/initial/{f}.json", h)) for f, h in LOCK.items()]
    verified(ROOT/"registry/manuscripts.csv", snapshot["registry/manuscripts.csv"])
    verified(ROOT/"registry/cases.csv", snapshot["registry/cases.csv"])
    candidates = index(read(ROOT/"registry/manuscripts.csv"), "id")
    papers = index(read(C/"review/papers.csv"), "id")
    venues = index(read(C/"review/venue_status.csv"), "candidate")
    questions = index(read(HERE/"questions.tsv"), "candidate")
    require(candidates.keys() == papers.keys() == venues.keys() and len(venues) == 50, "Roster")
    old = index([r for r in read(C/"records/prior_versions.csv") if r["revision"] == REV], "object")
    require(old["paper titles"]["digest"] == snapshot["registry/manuscripts.csv"], "Titles")
    case = index(read(ROOT/"registry/cases.csv"), "project")
    uses = read(C/"review/AI_use.csv")
    routes, docs, outputs, members = [], [], [], {}
    for k, v in sorted(venues.items()):
        paper = papers[k]
        require((v["primary"], v["alternate"], v["document"]) ==
                (paper["outlet"], paper["alternate"], paper["draft"]), "Route mismatch")
        titles = [(pos, v[pos]) for pos in ("primary", "alternate") if v[pos] in CODES]
        if not titles:
            continue
        pilot = paper["pilot"]
        linked = candidates[k]["project_ids"].split("|")
        require(len(set(linked)) == len(linked) and pilot in linked, "Project links")
        for p in linked:
            members.setdefault(p, []).append(k)
        doc = v["document"]
        require((doc == "none") == (v["role"] == "no text"), "Role")
        ai = {r["prior_or_new_use"] for r in uses if r["paper_id"] == k}
        require(ai == ({"new", "inherited"} if doc != "none" else {"new"}), "AI ledger")
        if doc != "none":
            row, items = check_doc(k, v, pilot, case[pilot], old[doc], snapshot, history)
            docs.append(row)
            outputs.extend(items)
        later = f"review/reading_{k.lower()}/README.md"
        q = questions[k]
        for pos, title in titles:
            hs = title == HS
            scope = q["HS_area"] if hs else "simulation mechanism"
            decision = q["HS_decision" if hs else "JOS_decision"]
            require(all(x and x != "-" for x in (scope, decision)), "Missing decision")
            routes.append(dict(candidate=k, position=pos, code=CODES[title], pilot=pilot,
                               linked_projects=join(linked), role=v["role"], document=doc,
                               ai_register=join(sorted(ai)), scope_probe=scope, human_question=decision,
                               reading=later, reading_sha256=digest((C/later).read_bytes()),
                               decision_status="hold"))
    require(set(questions) == {r["candidate"] for r in routes}, "Selection")
    return {"routes.tsv": routes, "documents.tsv": docs, "replay.tsv": outputs,
            "projects.tsv": project_rows(members)}


def verify(tables):
    for name, rows in tables.items():
        require((HERE/name).read_bytes() == serialize(rows), f"Review changed table {name}")


if __name__ == "__main__":
    require(sys.argv[1:] in ([], ["--initial"]), "Unknown argument")
    tables = build()
    if sys.argv[1:]:
        for name, rows in tables.items():
            with (HERE/name).open("xb") as stream:
                stream.write(serialize(rows))
    verify(tables)
    print({name: len(rows) for name, rows in tables.items()})
