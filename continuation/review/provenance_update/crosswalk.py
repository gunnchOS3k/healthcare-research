"""Read pinned local training materials as bytes. No execution of study code."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import re
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SESSION = "records/ai-20270101.md"
FIELDS = ("paper_id,date,tool,version_if_known,task,affected_material,prior_or_new_use,"
          "source_history_location,allowed_by_target,policy_url,verification_and_edits,"
          "disclosure_location,reviewer,status").split(",")
EXPORTS = ("index.csv", "tasks.csv", "files.csv", "members.csv", "venue_links.csv")
IDS = [f"{letter}{i:02}" for letter, n in zip("ABCDEFG", (7, 5, 5, 4, 5, 4, 20))
       for i in range(1, n+1)]
# Combined notes, inclusive end of venue section and beginning of research section.
COMBINED = {"A02": (3, 5), "C03": (12, 14), "D01": (5, 7), "G12": (11, 13)}
RELATED = {"F01": "D04", "F04": "G18", "G06": "G01", "G17": "A07"}
OVERVIEW = {"D02": "7-40", "G05": "5-21", "G20": "7-33"}
# These are local selections of source values. Upstream publication or data
# creation, license, collection method and any use of tools there are outside scope.
EXTRACTS = {
    "A02": "external.csv validation.csv", "A03": "hours.csv", "A04": "public.csv",
    "B03": "aggregates.csv", "B04": "external.csv", "C01": "bench.csv sensitivity.csv",
    "D02": "flow.csv inputs.csv", "D03": "ny_detail.csv ny_summary.csv",
    "E01": "external.csv", "F03": "public_counts.csv", "F04": "ratings.csv",
    "G08": "printed.csv", "G09": "b25044.csv", "G11": "public_numbers.csv",
    "G14": "lead.csv", "G15": "wards.csv checks.json", "G16": "cohort.csv practice_counts.csv",
    "G20": "counts.csv",
}
CLASSES = {
    "source": "Locate and compare evidence or record provenance",
    "venue": "Record route, authorship and AI restrictions",
    "extract": "Select or transcribe public values locally",
    "design": "Specify the technical comparison",
    "change": "Document an additional test, revision or limitation",
    "code": "Implement local calculations or checks",
    "tests": "Specify automated checks",
    "run_log": "Retain technical check output",
    "snapshot": "Record local file integrity or timing",
    "table": "Tabulate local inputs, outputs or numerical comparisons",
    "explain": "Explain a technical comparison",
    "lesson": "Provide an exercise, worked check or key",
    "packet": "Assemble or package practice materials",
    "practice_page": "Implement an offline practice page",
    "drawing_code": "Plot the synthetic trace in code",
    "illustration": "Display the local teaching trace",
}
TIMES = set(("freeze frozen refinement_utc aligned extra_time request_time lead_freeze "
             "extended close_lock practice_time dependency change encoding").split())
TEACHING = set("learn answers answer START key first update exercise rubric".split())
CHANGES = set(("refinement alignment sensitivity request_design extension close_design timing "
               "amendments paired change dependency encoding aggregate_design").split())
SOURCE = set("sources search attribution lead_check practice_check".split())
MEMBERS = {
    "first.md": "prompt", "update.md": "staged prompt", "START.md": "prompt",
    "learn.md": "prompt", "design.md": "technical rules", "sources.md": "source notes",
    "practice_key.csv": "labeled exercise examples", "blank.csv": "worksheet",
    "worksheet.csv": "worksheet", "wards.csv": "public aggregate selection",
    "checks.json": "public aggregate selection", "training.csv": "practice data",
    "evaluation/paths.csv": "evaluation data", "challenge.csv": "challenge data",
    "signals.csv": "practice data", "masks.csv": "practice data",
    "traces.csv": "practice data", "requests.csv": "practice data",
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def joined(values):
    return "|".join(sorted(set(values)))


def read_scope():
    with (HERE / "scope.tsv").open(encoding="utf-8", newline="") as f:
        scope = list(csv.DictReader(f, delimiter="\t"))
    require([r["paper_id"] for r in scope] == IDS, "review candidate list")
    for r in scope:
        k = r["paper_id"]
        expected = {"standalone": k, "no_text": "", "component_only": "QI01"}.get(r["history"])
        require(r["document_id"] == expected and (k == "G20") == (expected == "QI01"),
                "review historical status " + k)
    return scope


def inventory():
    paths = []
    for k in IDS:
        base = ROOT / "review" / ("reading_" + k.lower())
        require(base.is_dir() and not base.is_symlink(), "missing reading folder " + k)
        for p in base.rglob("*"):
            if p.name == ".DS_Store" or "__pycache__" in p.parts:
                continue
            require(not p.is_symlink(), "unexpected link " + str(p))
            if p.is_file():
                paths.append(p)
    return {p.relative_to(ROOT).as_posix(): p.read_bytes() for p in sorted(paths)}


def check_pin(data):
    pinned = "".join(f"{digest(data[p])}  {p}\n" for p in sorted(data))
    require(pinned.encode() == (HERE / "reading.sha256").read_bytes(),
            "Reading inventory changed. Reconcile the version and roles before a new audit.")


def role(k, name):
    p = PurePosixPath(name)
    if name in EXTRACTS.get(k, "").split():
        return "extract"
    if name == "README.md":
        return "explain"
    if name in {"source.txt", "authority.csv", "references.csv"}:
        return "source"
    if name == "routes.md":
        return "venue"
    if name == "design.md":
        return "design"
    if p.suffix == ".md":
        if p.stem in SOURCE:
            return "source"
        if p.stem in TEACHING:
            return "lesson"
        if p.stem in CHANGES:
            return "change"
    if name in {"chart.py", "results/pulse.svg"}:
        require(k == "C01", "inspect illustration " + k)
        return "drawing_code" if name == "chart.py" else "illustration"
    if p.suffix == ".zip" or name in {"pack.py", "packet.py", "practice.py"}:
        return "packet"
    if p.suffix == ".html":
        return "practice_page"
    if name == "browser.cjs" or name.startswith("test_"):
        return "tests"
    if p.suffix == ".py":
        return "code"
    if name in {"checks.txt", "tests.txt", "verification.txt", "browser.json"}:
        return "run_log"
    if p.suffix == ".sha256" or (p.suffix == ".txt" and p.stem in TIMES):
        return "snapshot"
    if k == "G17" and name in {"practice_key.csv", "answer.csv"}:
        return "lesson"
    if p.suffix == ".csv":
        return "table"
    raise ValueError(f"unmapped {k} {name}")


def package_rows(k, path, raw, hashes):
    rows, seen = [], set()
    with ZipFile(io.BytesIO(raw)) as z:
        for info in z.infolist():
            name = info.filename
            require(name not in seen and name in MEMBERS and not info.is_dir()
                    and (info.external_attr >> 16) & 0o170000 != 0o120000,
                    "unrecognized or duplicate packet item " + name)
            seen.add(name)
            payload = z.read(info)
            sha = digest(payload)
            rows.append(dict(paper_id=k, archive=path, archive_sha256=digest(raw), member=name,
                             role=MEMBERS[name], bytes=len(payload), sha256=sha,
                             same_folder_identical=joined(hashes.get(sha, [])),
                             scope="packaging only, upstream creation unknown"))
    return rows


def audit(scope, data):
    check_pin(data)
    index, tasks, files, members, links = [], [], [], [], []
    for r in scope:
        k = r["paper_id"]
        prefix = "review/reading_" + k.lower() + "/"
        local = {path[len(prefix):]: raw for path, raw in data.items() if path.startswith(prefix)}
        hashes, groups = {}, {}
        for name, raw in sorted(local.items()):
            hashes.setdefault(digest(raw), []).append(prefix + name)
        def section(name, span=None):
            lines = local[name].decode("utf-8").splitlines()
            lo, hi = (map(int, span.split("-")) if span else (1, len(lines)))
            require(1 <= lo <= hi <= len(lines), "section " + prefix + name)
            return f"{prefix}{name}#L{lo}-L{hi}"
        def add(key, item):
            groups.setdefault(key, []).append(item)
        route = "sources.md" if k in COMBINED else "routes.md"
        lines = local[route].decode("utf-8").splitlines()
        end, start = COMBINED.get(k, (len(lines), 1))
        venue = section(route, f"1-{end}")
        linked = ""
        if k in RELATED:
            shared = "reading_" + RELATED[k].lower() + "/routes.md"
            require("../" + shared in "\n".join(lines), "missing shared reference " + k)
            linked = "review/" + shared
            require(linked in data, linked)
        # Only index URLs *in* the relevant route section. No requests or policy interpretation.
        for n, line in enumerate(lines[:end], 1):
            for pos, url in enumerate(re.findall(r"\]\((https?://[^\s()]+)\)", line), 1):
                links.append(dict(paper_id=k, note=prefix+route, line=n, position=pos, url=url,
                                  status="recorded link only"))
        use_line = r["local_use_line"]
        evidence = ""
        level = "session_only"
        if use_line:
            line = lines[int(use_line)-1]
            require(int(use_line) <= end and re.search(r"\bCodex\b|AI (supported|assisted|assistance)", line),
                    "assistance note " + k)
            evidence = prefix + route + "#L" + use_line
            level = "local_codex" if "Codex" in line else "local_ai"
        worked = section("README.md", r["worked_lines"])
        add("lesson", worked)
        if k in OVERVIEW:
            add("source", section("README.md", OVERVIEW[k]))
        run_record, browser_record = [], []
        for name, raw in sorted(local.items()):
            path = prefix + name
            key = role(k, name)
            keys = [key]
            if name == route:
                add("venue", venue)
                if k in COMBINED:
                    keys.append("venue")
                    add("source", section(name, f"{start}-{len(lines)}"))
            elif key == "source" and name.endswith(".md"):
                add(key, section(name))
            else:
                add(key, path)
            if name == "README.md":
                keys.append("lesson")
                if k in OVERVIEW:
                    keys.append("source")
            if name.endswith(".zip"):
                members.extend(package_rows(k, path, raw, hashes))
            if key == "run_log" and name.endswith(".txt"):
                log = raw.decode().splitlines()
                if len(log) > 1 and log[1].startswith("Python "):
                    run_record.append(path + "#L1-L2 " + " ".join(log[:2]))
            if name == "browser.json":
                browser_record.append(path + " " + json.loads(raw)["browser"])
            scope_note = {"extract": "local selection only", "snapshot": "integrity evidence only",
                          "run_log": "execution record only", "packet": "assembly only",
                          "illustration": "technical teaching graphic only"}.get(key, "local material only")
            files.append(dict(paper_id=k, path=path, task_classes=joined(keys), bytes=len(raw),
                              sha256=digest(raw), attribution_boundary=scope_note))
        required = {"venue", "source", "design", "code", "tests", "lesson", "explain"}
        require(required <= groups.keys(), "incomplete trail " + k)
        require(set(EXTRACTS.get(k, "").split()) <= local.keys(), "missing extract " + k)
        def pick(*keys):
            return joined(v for key in keys for v in groups.get(key, ()))
        index.append(dict(paper_id=k, pilot=r["pilot"], history=r["history"], document_id=r["document_id"],
                          activity=r["activity"], use_scope=level, use_note=evidence, session_record=SESSION,
                          venue_note=venue, shared_venue_note=linked, source_notes=pick("source"),
                          local_extracts=pick("extract"), design=pick("design","change"),
                          program=pick("code","drawing_code"), checks=pick("tests"), worked=worked,
                          additional_lessons=joined(x for x in groups["lesson"] if x != worked),
                          packets=pick("packet"), practice_pages=pick("practice_page"),
                          teaching_figure=pick("illustration"), teaching_plot_code=pick("drawing_code"),
                          dated_python_log=joined(run_record), browser_record=joined(browser_record),
                          files=len(local), task_classes=len(groups), status="no release"))
        for key, paths in sorted(groups.items()):
            # The historical date, tool and family fields apply only to the January session.
            ledger = [k, "2027-01-01", "OpenAI Codex", "GPT-6", CLASSES[key], joined(paths),
                      "new", joined([SESSION] + ([evidence] if evidence else [])),
                      "not cleared", "", "file inventory only, human checks and edits unverified",
                      "undetermined", "unassigned in this audit", "no release"]
            tasks.append(dict(zip(FIELDS, ledger), task_class=key, activity=r["activity"],
                              use_scope=level, venue_note=venue, shared_venue_note=linked,
                              attribution="session context only, no per-file tool attribution",
                              date_and_version="UTC session day and family only, exact build unavailable",
                              prompt_and_edit_chain="not established", personal_credit="not assessed",
                              historical_use="not resolved" if r["document_id"] else "not assessed"))
    return dict(zip(EXPORTS, (index, tasks, files, members, links)))


def csv_bytes(rows):
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode()


def export(dest=None):
    tables = audit(read_scope(), inventory())
    if dest is not None:
        dest = Path(dest)
        require(dest.parent.resolve() == HERE and not dest.exists() and not dest.is_symlink(),
                "use a fresh direct child directory here")
        dest.mkdir()
    for name, rows in tables.items():
        raw = csv_bytes(rows)
        if dest is None:
            require((HERE/"export"/name).read_bytes() == raw, "export drift " + name)
        else:
            (dest/name).write_bytes(raw)
    return {name: len(rows) for name, rows in tables.items()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--export", metavar="NEW_SUBFOLDER",
                        help="build a fresh copy adjacent to this script")
    opt = parser.parse_args()
    print(export(HERE/opt.export if opt.export else None))
