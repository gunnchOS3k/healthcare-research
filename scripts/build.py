"""Bundle the catalogue, exercises and selected results for offline use."""
from pathlib import Path
import csv
import json
import re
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
                if not (ROOT / target).is_file():
                    raise ValueError(f"Missing guide link {target}")
                if target.suffix == ".md":
                    return f'<button class="inline" data-article="{target.parent.name}/{target.stem}">{label}</button>'
                if target.name == "calculator.html":
                    return f'<button class="inline" data-finance>{label}</button>'
                if target.suffix not in {".json", ".csv", ".py"}:
                    raise ValueError(f"Check download {target}")
                files[target.as_posix()] = read(target)
                return f'<button class="inline" data-file="{target}">{label} ↓</button>'
            line = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', link, escape(line))
            line = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', line)
            line = re.sub(r'`([^`]+)`', r'<code>\1</code>', line)
            line = re.sub(r'(?<!\w)\*([^*]+)\*', r'<em>\1</em>', line)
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
                parts.append("<h3>" + line.lstrip("# ") + "</h3>")
            else:
                parts.append("<p>" + re.sub(r"^[-*] ", "• ", line) + "</p>")
    return "".join(parts)


def build():
    projects = records("registry/projects.csv")
    cases, files = {}, {}
    for p in projects:
        if p["priority"]:
            base = "projects/" + p["id"] + "/"
            cases[p["id"]] = {path.stem: article(path.relative_to(ROOT), files) for path in
                              sorted((ROOT / base).glob("*.md"))}
    data = dict(downloads=files, sources=records("registry/sources.csv"),
                projects=projects, papers=records("registry/manuscripts.csv"),
                career=article(Path("docs/career.md"), files),
                template=article(Path("docs/case-template.md"), files),
                designs=records("registry/study_designs.csv"),
                flow=records("projects/HA-01/results/case_mix.csv"), guides=cases,
                finance=read("projects/HF-01/calculator.html"))
    # A file:// page needs no local server, requests, packages or bundled telemetry.
    content = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
    return (read("studio/shell.html").replace("/*STYLE*/", read("studio/style.css"))
            .replace("/*APP*/", read("studio/app.js")).replace("/*DATA*/", content))


if __name__ == "__main__":
    (ROOT / "index.html").write_text(build(), encoding="utf8")
