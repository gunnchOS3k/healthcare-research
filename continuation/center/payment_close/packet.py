"""Assemble a deterministic offline exercise with operating inputs only."""
from pathlib import Path
from zipfile import ZipInfo,ZipFile
import csv,io

ROOT=Path(__file__).resolve().parent


def packet(folder,target):
    sample={}
    with (folder/"streams.csv").open(newline="") as f:
        for r in csv.DictReader(f):
            key=(r["gate"],r["plan"],r["seed"])
            pair=(r["wait_total"],r["last_audit"])
            if sample.setdefault(key,pair)!=pair:
                raise ValueError("Operating result differs across receipt terms")
    output=io.StringIO()
    writer=csv.writer(output,lineterminator="\n")
    writer.writerow(["gate","plan","seed","wait_total","last_audit"])
    writer.writerows((*key,*v) for key,v in sample.items())
    files={"learn.md":(ROOT/"learn.md").read_bytes(),"service.csv":output.getvalue().encode(),
           "operations.csv":(folder/"operations.csv").read_bytes(),"events.csv":(folder/"events.csv").read_bytes()}
    with ZipFile(target,"x") as z:
        for name,data in files.items():
            info=ZipInfo(name,(2027,1,1,0,0,0))
            info.create_system=3
            info.external_attr=0o100644<<16
            z.writestr(info,data)


if __name__=="__main__":
    import sys
    packet(ROOT/"results",Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/"Practice.zip")
