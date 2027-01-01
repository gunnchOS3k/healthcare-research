"""Create three self-contained exercise archives without altering earlier work."""
from pathlib import Path
from zipfile import ZipFile, ZipInfo
import hashlib
import sys

ROOT=Path(__file__).resolve().parent
SOURCE=ROOT.parents[1]
DATA={
    "population_capacity":("SP-01/inputs/routes.csv","SP-02/inputs/schedule.csv","SP-04/inputs/schedule.csv"),
    "office_limits":("RA-01/inputs/startups.csv","RA-03/inputs/quarter.csv","RA-04/inputs/documents.csv"),
    "arrival_audit":("HI-01/inputs/slots.csv","HI-01/inputs/visits.csv","AI-02/inputs/events.csv","AI-03/inputs/areas.csv"),
}


def verify():
    for line in (ROOT/"sources.sha256").read_text().splitlines():
        digest,name=line.split("  ",1)
        if hashlib.sha256((ROOT/name).read_bytes()).hexdigest()!=digest:
            raise ValueError("Changed source "+name)


def pilot(folder):
    if folder=="population_capacity":
        return (SOURCE/"populations/protocol.md").read_bytes()
    if folder=="office_limits":
        return (SOURCE/"researchoffice/protocol.md").read_bytes()
    # Informatics also covers unrelated projects and gives hints about results.
    # Include only the HI-01 rules, with anticipated findings removed.
    hi="""# Historical administrative controls

## HI-01 · Appointment linkage

Use the booked slots only. For each compare the imported indicator with a completed visit linked by encounter identifier, counting an encounter at most once. Preserve excluded slots outside the denominator. For a repeated claim, an unknown nonblank identifier or a missing denominator, withhold the linked point and report why. A booked slot with no encounter value has no documented link. Keep any disagreements visible without inferring attendance. These are synthetic checks only. The precise variants and historical cutoff are in [the reconstruction notes](START_HERE.md).

The original AI-02 and AI-03 protocol follows.

"""
    return hi.encode()+(SOURCE/"forecast/protocol.md").read_bytes()


def members(folder):
    prior=ROOT.parent/folder/"Practice.zip"
    with ZipFile(prior) as z:
        allowed=sorted(["design.md","lesson.md",*DATA[folder]])
        if sorted(z.namelist())!=allowed or z.testzip() is not None:
            raise ValueError("Archive inventory changed")
        out={name:z.read(name) for name in allowed}
    # Preserve the source tables and teaching prompts byte-for-byte. Mark
    # corrections to the copy of the design, never the original frozen file.
    text=out["design.md"].decode()
    if folder=="population_capacity":
        old="Use all 84 early and late shifts in the same 84-day calendar."
        new="Use both early and late shifts on each of the 84 days. Follow the paired absence rule in [the notes](START_HERE.md)."
    elif folder=="office_limits":
        old="Rebuild the original five snapshots under both use-scope lags."
        new="Rebuild the original snapshots on days 5, 10, 15, 20 and 30 under both use-scope lags."
    else:
        old="Rebuild the original strict misses, forecasts and sensitivity intervals with the original seed."
        new="Rebuild the original strict misses, forecasts and sensitivity intervals using seed 12003 and the [weekly draw schedule](START_HERE.md)."
    if text.count(old)!=1:
        raise ValueError("Missing revision point")
    prefix="Learner copy with a timing clarification. Read [the reconstruction notes](START_HERE.md) and [historical rules](pilot.md) before reproducing the earlier controls.\n\n"
    out["design.md"]=(prefix+text.replace(old,new)).encode()
    out["START_HERE.md"]=(ROOT/(folder+".md")).read_bytes()
    out["pilot.md"]=pilot(folder)
    return out


def build(out):
    verify()
    out.mkdir(parents=True,exist_ok=True)
    if any((out/(k+".zip")).exists() for k in DATA):
        raise FileExistsError("Choose a fresh destination")
    for folder in DATA:
        content=members(folder)
        with ZipFile(out/(folder+".zip"),"x") as archive:
            for name,data in sorted(content.items()):
                info=ZipInfo(name,(2027,1,1,0,0,0))
                info.create_system=3
                info.external_attr=0o100644<<16
                archive.writestr(info,data)


if __name__=="__main__":
    build(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT)
