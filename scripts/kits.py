"""Create a self-contained reference and input-only download for each teaching case."""
import base64
import io
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
TESTS = {"HA-01":"flow", "HF-01":"budget", "HW-01":"workforce", "HQ-05":"quality",
         "DH-01":"review", "PH-01":"access"}


def package(case, independent=False):
    key = case["project"]
    base = ROOT / "projects" / key
    files = case["inputs"].split("|") + ["challenge.md"]
    if not independent:
        files.extend(["README.md", "answers.md", "learn.md", "memo.md", case["draft"]+".md",
                      "run.py", "test_"+TESTS[key]+".py"])
        files.extend(name for name in ["starter.py","starter.csv","practice.md","results.csv",
                                      "calculator.html","extract.py","protocol.md","A05-protocol.md"]
                     if (base/name).is_file())
        files.extend("results/"+p.name for p in (base/"results").glob("*.csv") if ".private" not in p.name)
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
