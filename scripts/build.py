"""Bundle the catalogue, exercises and selected results for offline use."""
from pathlib import Path
import base64
import csv
import json
import re
from kits import package, study_set
from html import escape

ROOT = Path(__file__).resolve().parent.parent


def records(file):
    with (ROOT / file).open(encoding="utf8", newline="") as source:
        return list(csv.DictReader(source))


def read(file):
    return (ROOT / file).read_text(encoding="utf8")


def article(path, files):
    """Small Markdown subset used by the local case guides. Keep data links local."""
    parts, code = [], False
    table = False
    for line in read(path).splitlines() + [""]:
        if table and not line.startswith("|"):
            parts.append("</table></div>")
            table = False
        if line.startswith("```"):
            parts.append("</pre>" if code else "<pre>")
            code = not code
        elif code:
            parts.append(escape(line) + "\n")
        elif line:
            def link(m):
                label, url = m.groups()
                if url.startswith("https://"):
                    return f'<a href="{url}" target="_blank" rel="noreferrer">{label} ↗</a>'
                target = Path(path).parent / url.split("#")[0]
                if not (ROOT / target).is_file() or ROOT not in (ROOT / target).resolve().parents:
                    raise ValueError(f"Missing guide link {target}")
                if target.suffix == ".md":
                    return f'<button class="inline" data-article="{target.parent.name}/{target.stem}">{label}</button>'
                if target.name == "calculator.html":
                    return f'<button class="inline" data-finance>{label}</button>'
                if target.suffix == ".xlsx":
                    files[target.as_posix()] = {"binary": base64.b64encode((ROOT/target).read_bytes()).decode("ascii")}
                    return f'<button class="inline" data-file="{target}">{label} ↓</button>'
                if target.suffix not in {".json", ".csv", ".py", ".ipynb"}:
                    raise ValueError(f"Check download {target}")
                files[target.as_posix()] = read(target)
                return f'<button class="inline" data-file="{target}">{label} ↓</button>'
            # Protect code from Markdown, especially ** exponentiation, * and |.
            segments = escape(line).split("`")
            for idx, part in enumerate(segments):
                if idx % 2:
                    segments[idx] = "<code>" + part.replace("|", "&#124;") + "</code>"
                    continue
                part = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', link, part)
                part = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', part)
                segments[idx] = re.sub(r'(?<!\w)\*([^*]+)\*', r'<em>\1</em>', part)
            line = "".join(segments)
            if line.startswith("|"):
                if not re.search("[^|: -]", line):
                    continue
                cell = "td" if table else "th"
                if not table:
                    parts.append('<div class="scroll"><table>')
                    table = True
                parts.append("<tr>" + "".join(f"<{cell}>{v.strip()}</{cell}>" for v in
                                              line.strip("|").split("|")) + "</tr>")
            elif line.startswith("#"):
                tag = "h4" if line.startswith("###") else "h3"
                parts.append(f"<{tag}>" + line.lstrip("# ") + f"</{tag}>")
            else:
                parts.append("<p>" + re.sub(r"^[-*] ", "• ", line) + "</p>")
    return "".join(parts)


def build():
    projects = records("registry/projects.csv")
    cases, files, packs, charts = {}, {}, {}, {}
    manifest=records("registry/cases.csv")
    for case in manifest:
        key=case["project"]
        base=Path("projects")/key
        docs=["README","learn","challenge","answers","memo","limits",case["draft"],"practice","protocol","A05-protocol"]
        cases[key]={name:article(base/(name+".md"),files) for name in docs if (ROOT/base/(name+".md")).is_file()}
        packs[key]=[package(case),package(case,True)]
        charts[key]={name:records(base/"results"/(name+".csv")) for name in case["charts"].split("|")}
    # Draw the same four-second trace and use the exact loss masks from the exercise.
    for raw in ("traces", "masks"):
        charts["WR-01"][raw]=records("projects/WR-01/"+raw+".csv")
    practice = [study_set(manifest[i:i+6], i) for i in range(0, len(manifest), 6)]
    data = dict(manifest=manifest, practice=practice, packs=packs, charts=charts, downloads=files, sources=records("registry/sources.csv"),
                projects=projects, papers=records("registry/manuscripts.csv"),
                learn=article(Path("LEARN.md"), files), career=article(Path("docs/career.md"), files),
                template=article(Path("docs/case-template.md"), files),
                designs=records("registry/study_designs.csv"),
                flow=records("projects/HA-01/results/case_mix.csv"), guides=cases,
                finance=read("projects/HF-01/calculator.html"))
    # A file:// page needs no local server, requests, packages or bundled telemetry.
    content = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
    return (read("studio/shell.html").replace("/*STYLE*/", read("studio/style.css"))
            .replace("/*APP*/", read("studio/labs.js")+"\n"+read("studio/app.js")).replace("/*DATA*/", content))


if __name__ == "__main__":
    (ROOT / "index.html").write_text(build(), encoding="utf8")
