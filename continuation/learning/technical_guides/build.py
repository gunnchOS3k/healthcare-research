"""Repackage a strict selection of original inputs with new offline exercises."""
from pathlib import Path
import argparse
import hashlib
import io
import re
from zipfile import ZipFile, ZipInfo

HERE = Path(__file__).resolve().parent
REVIEW = HERE.parents[1]/"review"
# The source archives remain outside the output folder. Read only named members.
FILES = {
    "service_lifecycle": "DH-03/week.csv DH-05/features.csv DH-05/changes.csv RA-05/dossier.csv RA-05/additions.csv",
    "oversight_limits": "AI-04/inputs/briefs.csv AI-04/inputs/register.csv AI-05/inputs/cards.csv HG-05/inputs/decisions.csv HG-05/inputs/history.csv",
    "workplace_tasks": "HW-05/work.csv EX-03/entries.csv",
    "choice_review": "HP-02/copy.csv HP-03/notices.csv HP-05/history.csv HP-05/jobs.csv",
    "backup_operations": "HC-04/demand.csv HC-05/reports.csv HG-03/paper.csv HG-03/restored.csv",
    "receiver_trial": "wire/A.json wire/B.json wire/visits.json pin/session.json reference/windows.csv reference/people.csv reference/visits.csv",
    "signal_reference": "traces.csv coefficients.csv credit.txt",
}
TOPICS = {
    "service_lifecycle": "Feed Owners Horizon",
    "oversight_limits": "Exchange Agreement Proof",
    "workplace_tasks": "RotationTime ResumeTask",
    "choice_review": "Borrowed Appeal Withdraw",
    "backup_operations": "LinkCost Buffer Recheck",
    "receiver_trial": "Sender",
    "signal_reference": "Mount"
}
NOTE = {
    "receiver_trial": "Keep inputs/reference closed until your decoded records are saved. IDs and URLs in the example messages are local labels only. Never connect to them.",
    "signal_reference": "Read inputs/credit.txt for the source and license of the coefficient rows. You can complete the entire mechanical simulation offline. The motion traces are fictional.",
    "oversight_limits": "Use the AI-04 register and briefs for all three cases. The other folders add independent card and history inputs. Never propagate your edited register to the next case."
}
def sha(data):
    return hashlib.sha256(data).hexdigest()

def original(name):
    mode = "practice" if name in ("oversight_limits", "choice_review") else "inputs"
    return REVIEW/name/"results"/(mode+".zip")

def materials(name):
    text = (HERE/"sections"/(name+".md")).read_text(encoding="utf-8")
    parts = re.split(r"(?m)^## ", text)[1:]
    if [p.split()[0] for p in parts] != TOPICS[name].split():
        raise ValueError(name)
    design = ["# Rules and data definitions", "All clocks and decisions are local examples. Keep different cases separate. Use the exact assumptions below. Blank values require an explicit missingness rule."]
    guide = ["# Independent reconstruction", "Complete each case in order. Save the prediction first. For every guided pair use the original inputs twice, change only the named setting and calculate B minus A before rounding. Preserve unresolved cases."]
    for part in parts:
        title, rest = part.strip().split("\n", 1)
        rules, steps = rest.split("### Seven stages")
        if re.findall(r"(?m)^(\d+)\. ", steps) != list("1234567"):
            raise ValueError("Expected seven stages for "+title)
        design.extend(["## "+title,rules.strip()])
        guide.extend(["## "+title,steps.strip()])
    return ("\n\n".join(design)+"\n").encode(), ("\n\n".join(guide)+"\n").encode()

def sources(name):
    original_path = original(name)
    with ZipFile(original_path) as z:
        members = z.namelist()
        result = {}
        for src in FILES[name].split():
            if members.count(src) != 1:
                raise ValueError(src)
            dst = "inputs/" + src.replace("/inputs/", "/")
            result[dst] = z.read(src)
        if name == "oversight_limits":
            for f in ("briefs.csv","register.csv"):
                if z.read("AI-05/inputs/"+f) != result["inputs/AI-04/"+f]:
                    raise ValueError("Input panels no longer identical")
        return result

def packet(name):
    files = sources(name)
    intro = ["# Private decision workshop", " · ".join(TOPICS[name].split()),
             "Work offline using only these files. Each exercise models a fictional decision. No personal records, system access or institutional action is needed.",
             NOTE.get(name,"Keep the original data untouched and save your work in a new folder."),
             "Open lesson.md and record your initial prediction. Then read the matching section in design.md. Use a worksheet or a program of your own. Submit nothing externally.",
             "## Data files", "\n".join("- "+k for k in sorted(files)),
             "## Your record", "For each case keep an input inventory, a hand ledger, the paired settings and outcomes, a second calculation, a failed assumption and a short oral defense. Distinguish unknown values from measured zero. files.sha256 identifies the original contents for an optional integrity check."]
    files["START.md"] = ("\n\n".join(intro)+"\n").encode()
    files["design.md"], files["lesson.md"] = materials(name)
    files["files.sha256"] = "".join(f"{sha(blob)}  {path}\n" for path,blob in sorted(files.items())).encode()
    buf = io.BytesIO()
    with ZipFile(buf,"w") as archive:
        for label,data in sorted(files.items()):
            info = ZipInfo(label,(2027,1,1,0,0,0))
            info.create_system = 3
            info.external_attr = 0o100600 << 16
            archive.writestr(info, data)
    return buf.getvalue()

def generate(write=False):
    for name in FILES:
        result = packet(name)
        dest = HERE/(name+".zip")
        if write:
            dest.write_bytes(result)
        elif dest.read_bytes() != result:
            raise ValueError("Archive differs: "+name)
        print(name, len(result), sha(result))

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write",action="store_true",help="Regenerate seven companion ZIP files in this folder")
    generate(parser.parse_args().write)
