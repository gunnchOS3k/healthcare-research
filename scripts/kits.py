"""Create a self-contained reference and input-only download for each teaching case."""
import base64
import io
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def package(case, independent=False):
    key = case["project"]
    base = ROOT / "projects" / key
    files = case["inputs"].split("|") + ["challenge.md"]
    if not independent:
        files.extend(["README.md", "answers.md", "learn.md", "memo.md", case["draft"]+".md",
                      "run.py"])
        files.extend(p.name for p in base.glob("test_*.py"))
        files.extend(name for name in ["starter.py","starter.csv","limits.md","features.ipynb","Grant-budget.xlsx","practice.md","results.csv",
                                      "calculator.html","extract.py","generate.py","protocol.md","A05-protocol.md"]
                     if (base/name).is_file())
        files.extend("results/"+p.name for p in (base/"results").iterdir()
                     if p.suffix in (".csv", ".json") and ".private" not in p.name)
    archive = io.BytesIO()
    with zipfile.ZipFile(archive,"w") as z:
        for name in sorted(set(files)):
            path=base/name
            if base not in path.resolve().parents or not path.is_file():
                raise ValueError(f"Missing case file {name} in {key}")
            data=path.read_bytes()
            z.writestr(zipfile.ZipInfo(key+"/"+name),data)
        if independent:
            note=("Begin with challenge.md. This folder has original inputs only.\n"
                  "Write your own analysis in a new file and keep track of assumptions.\n"
                  "Save a dated result before opening the answer key in the learning studio.\n")
        else:
            note=("Begin with README.md and learn.md. Run in this folder using Python 3.9 or newer.\n"
                  "Check the supplied snapshot with python3 -B -m unittest discover -v\n"
                  "Regenerate results in a copy with python3 run.py\n"
                  "The independent assignment is in challenge.md. Save your attempt separately.\n")
        z.writestr(zipfile.ZipInfo(key+"/START.txt"),note)
    return base64.b64encode(archive.getvalue()).decode("ascii")


def study_set(cases, offset):
    """Group assignments and inputs, with a blank record to copy for each attempt."""
    content = io.BytesIO()
    prefix = f"Healthcare-{offset+1:02d}-{offset+len(cases):02d}/"
    order = [f"{i:02d}  {c['project']}  {c['scope']}" for i, c in enumerate(cases, offset+1)]
    intro = ("Independent practice in healthcare research\n\n" + "\n".join(order) +
             "\n\nStart in the first project folder and open challenge.md in a text editor.\n"
             "Keep the inputs unchanged. Make a copy of My-attempt.md for each project.\n"
             "Save a dated output before comparing it with the project in the studio.\n"
             "Use only these teaching data. Keep private information out of your record.\n")
    attempt = """# Independent attempt

Project and date

## Before opening the data

- Who must make a decision?
- Which option do I expect to win, and what could change my mind?

## What I built

- What was the unit of observation?
- Which input, assumption and calculation did I verify by hand?
- What did I do without help? What assistance did I use?
- Where did I save the original code or formulas and first result?
- How can a second person recreate the result?

## After saving my attempt

- What matched the reference? What differed, and why?
- What happened on the new scenario?
- What would I recommend, and what evidence would I still need?
"""
    with zipfile.ZipFile(content, "w") as target:
        target.writestr(zipfile.ZipInfo(prefix+"START.txt"), intro)
        target.writestr(zipfile.ZipInfo(prefix+"My-attempt.md"), attempt)
        for case in cases:
            raw = base64.b64decode(package(case, independent=True))
            with zipfile.ZipFile(io.BytesIO(raw)) as source:
                for entry in source.namelist():
                    target.writestr(zipfile.ZipInfo(prefix+entry), source.read(entry))
    return base64.b64encode(content.getvalue()).decode("ascii")
