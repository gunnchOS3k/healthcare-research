"""Read-only Oxford route inspection. Print one CSV or compare the stored evidence."""
import argparse
import csv
import hashlib
import io
import itertools
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REVIEW = HERE.parent
BASE = REVIEW.parent
ROOT = BASE.parent
HANDOFF = BASE / "inputs/handoff/control"
JO = "JAMIA Open"
HAS = "Health Affairs Scholar"
TARGET = {JO: "Research and Applications", HAS: "Research Article"}


def guard(ok, context):
    if not ok:
        raise ValueError(context)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def records(p):
    with p.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t" if p.suffix == ".tsv" else ","))
    guard(rows and all(None not in r and None not in r.values() for r in rows), p)
    return rows


def index(rows, key="id"):
    result = {r[key]: r for r in rows}
    guard(len(result) == len(rows) and all(result), f"missing or duplicate {key}")
    return result


def local(folder, name):
    p = (folder / name).resolve()
    guard(folder.resolve() in p.parents and p.is_file() and p.stat().st_size, name)
    return p


def render(rows):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return buf.getvalue().encode()


def token_count(text):
    visible = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    return len(re.findall(r"\b[\w-]+\b", visible))


def positions(lines, pattern):
    return "|".join(str(i) for i, s in enumerate(lines, 1) if re.search(pattern, s, re.I))


def size_flags(a, body, tables, figures, limits):
    counts = (a, body, tables, figures)
    terms = ("abstract", "text", "tables", "figures")
    if len(limits) == 3:
        counts, terms = (a, body, tables + figures), ("abstract", "text", "displays")
    return "|".join(k for k, v, cap in zip(terms, counts, limits) if v > cap) or "no proxy excess"


def scan(i, venue, path, old):
    text = path.read_text(encoding="utf8")
    lines = text.splitlines()
    abstract, rest = text.split("## Abstract\n", 1)[1].split("\n## ", 1)
    labels = [s.rstrip(".: ").lower() for s in re.findall(r"^\*\*(.*?)\*\*", abstract, re.M)]
    body = rest.split("\n## References")[0]
    if venue == JO:
        words = token_count(abstract)
        total = token_count("\n".join(s for s in body.splitlines()
                                     if not re.match(r"^(\||(?:Table|Figure) \d+\.)", s)))
        guard([str(words), str(total)] == [old["approx_abstract_words"], old["approx_body_words"]], i)
    else:
        words = len(abstract.split())
        total = len(re.split(r"^## (?:References|Transparency and references)", text, flags=re.M)[0].split())
        guard([str(words), str(total)] == [old["abstract_tokens"], old["pre_reference_tokens"]], i)
    headers = [k for k, s in enumerate(lines) if re.fullmatch(r"\|[- :|]+\|", s)]
    guard(all(k > 0 and lines[k-1].startswith("|") for k in headers), i)
    n = len(headers)
    guard(n == int(old.get("table_blocks", old.get("markdown_tables"))), i)
    figures = text.count("![")
    disc = lines.index("## Discussion") + 1
    counts = (words, total, n, figures)
    matches = []
    for line, s in enumerate(lines, 1):
        for ref in re.findall(r"\]\(([^)]+)\)", s):
            if re.match(r"(?:https?://|#|mailto:)", ref):
                continue
            file = local(path.parent, ref)
            matches.append(dict(id=i, line=line, relative_target=ref, bytes=file.stat().st_size,
                                sha256=digest(file)))
    summary = dict(
        id=i, title_line_chars=len(lines[0].removeprefix("# ")), abstract_tokens=words,
        text_proxy=total, research_excess=size_flags(*counts, (250, 4000, 4, 6) if venue == JO else (200, 4000, 4)),
        note_excess=size_flags(*counts, (150, 2000, 2, 3)) if venue == JO else "",
        abstract_labels="|".join(labels) or "none detected",
        table_header_lines="|".join(map(str, headers)), before_discussion=sum(k < disc for k in headers),
        caption_lines=positions(lines, r"^\**Table\s+\d+"),
        body_table_number_lines=positions(lines, r"^(?!\**Table\s+\d+|\|).*?\bTable\s+\d+\b"),
        images=figures, local_links=len(matches), local_data_links=sum(x["relative_target"].endswith((".csv", ".json")) for x in matches),
        repo_url_lines=positions(lines, r"https?://(?:www\.)?(?:github\.com|bitbucket\.org|gitlab\.com|zenodo\.org)/"),
        byline_lines=positions(lines, r"Jordan A\. McGee.*Edmund Gunn, Jr\."),
        ai_markers=positions(lines, r"\bAI\b|artificial intelligence"), contact_lines=positions(lines, r"\bcorresponding author\b|[\w.-]+@[\w.-]+"),
        keywords=positions(lines, r"^(?:#+\s+|\*\*)?key ?words?\b"),
        takeaways=positions(lines, r"^(?:#+\s+|\*\*)?key takeaways\b"),
        conclusion=positions(lines, "^## Conclusion$"),
        background=positions(lines, "^## Background and Significance$"),
        lay=positions(lines, "^## Lay Summary$"),
        dedicated_statements=positions(lines, r"^## (?:Funding|Conflict[s]? of Interest|Acknowledg[e]?ments|Competing Interests|Data Availability(?: Statement)?|Ethics Statement)$"),
        project_word_tex="|".join(sorted(p.name for p in path.parent.iterdir() if p.suffix.lower() in {".doc", ".docx", ".tex"})))
    return summary, matches


def reuse(drafts, links):
    rows = []
    for ids, filename, key in [(["B02", "F01"], "windows.csv", "end_min"),
                               (["D01", "D02", "G09"], "tracts.csv", "GEO_ID")]:
        paths = {i: local(drafts[i].parent, filename) for i in ids}
        calls = {i: positions(p.with_name("run.py").read_text().splitlines(), re.escape(filename))
                 for i, p in paths.items()}
        direct = {r["id"] for r in links if r["relative_target"] == filename}
        guard(all(calls.values()), filename)
        for l, r in itertools.combinations(ids, 2):
            x, y = (index(records(paths[i]), key) for i in (l, r))
            common = set(x) & set(y)
            fields = sorted((set(next(iter(x.values()))) & set(next(iter(y.values())))) - {key})
            same = [f for f in fields if all(x[k][f] == y[k][f] for k in common)]
            guard(common and fields, filename)
            rows.append(dict(left=l, right=r, input=filename, left_run_lines=calls[l],
                             right_run_lines=calls[r], left_in_text=int(l in direct), right_in_text=int(r in direct),
                             key=key, left_rows=len(x), right_rows=len(y), common_keys=len(common),
                             fields_equal_for_all_common_keys="|".join(same),
                             equal_bytes=int(paths[l].read_bytes() == paths[r].read_bytes()),
                             left_sha256=digest(paths[l]), right_sha256=digest(paths[r])))
    return rows


def build():
    hand = index(records(HANDOFF / "papers_50.csv"))
    statuses = index(records(REVIEW / "venue_status.csv"), "candidate")
    cases = index(records(HERE / "cases.tsv"))
    prior = records(BASE / "records/prior_versions.csv")
    logs = records(REVIEW / "AI_use.csv")
    inventory = index(records(HANDOFF / "draft_inventory_18.csv"), "manuscript")
    earlier = {JO: index(records(REVIEW / "policy_informatics/format.csv")),
               HAS: index(records(REVIEW / "policy_access/preflight.csv"))}
    guard(len(hand) == 50 and set(hand) == set(statuses), "registry size or membership changed")
    routes, texts, links, drafts, snapshots = [], [], [], {}, []
    for i in sorted(hand):
        item, live = hand[i], statuses[i]
        guard((item["primary"], item["alternative"]) == (live["primary"], live["alternate"]), i)
        for col in ("primary", "alternate"):
            venue = live[col]
            if venue not in TARGET:
                continue
            case = cases[i]
            table = local(REVIEW / ("reading_" + i.lower()), case["table"])
            guard((live["package_prepared"], live["full_review"], live["human_review"]) ==
                  ("no", "open", "required"), f"review changed {i}")
            log = [r for r in logs if r["paper_id"] == i]
            guard(log and all(r["allowed_by_target"] == "not cleared" and r["status"] == "no release" for r in log), f"AI {i}")
            versions = [r for r in prior if r["object"] == i]
            src = ""
            if i in inventory:
                entry = inventory[i]
                src = entry["path"]
                p = local(ROOT / "projects", Path(src).relative_to("projects"))
                guard(live["document"] == i and entry["project"] == item["original_draft_project"], i)
                old = earlier[venue][i]
                guard(digest(p) == entry["sha256"] == old.get("digest", old.get("sha256")), i)
                guard(src == old.get("historical_text", old.get("path")) and
                      any(v["digest"] == digest(p) for v in versions), i)
                for v in versions:
                    guard(v["prior_path"] == src, i)
                    snapshots.append(dict(id=i, revision=v["revision"], sha256=v["digest"],
                                          matches_file=int(v["digest"] == digest(p)),
                                          historical_byline_marker=v["byline_in_bytes"]))
                drafts[i] = p
                summary, deps = scan(i, venue, p, old)
                texts.append(summary)
                links.extend(deps)
            else:
                guard(live["document"] == "none" and not item["original_draft_project"] and not versions, i)
            routes.append(dict(id=i, role=col, journal=venue, format_screen=TARGET[venue],
                               other_route=live["alternate" if col == "primary" else "primary"],
                               package="hold", historical_file=src or "none inventoried",
                               prior_snapshots=len(versions), prior_digests=len({r["digest"] for r in versions}),
                               ai_log_rows=len(log), inherited_version_open=sum(r["version_if_known"] == "unresolved" for r in log),
                               local_table=str(table.relative_to(BASE)), rows=len(records(table)), sha256=digest(table)))
    guard(len(routes) == len(cases) == len(index(routes)) == 18 and
          set(cases) == set(index(routes)) and len(texts) == 7, "coverage changed")
    return {name + ".csv": render(rows) for name, rows in [
        ("routes", routes), ("drafts", texts), ("versions", snapshots), ("dependencies", links),
        ("reuse", reuse(drafts, links))]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--emit", help="print one named CSV instead of comparing")
    args = parser.parse_args()
    outputs = build()
    if args.emit:
        sys.stdout.buffer.write(outputs[args.emit])
    else:
        for name, content in outputs.items():
            guard((HERE / name).read_bytes() == content, f"{name} has changed")
        print("Reproduced 5 evidence files for 18 routes. All remain on hold.")
