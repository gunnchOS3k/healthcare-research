"""Build the isolated allocation reconstruction packet without loading analytical outputs."""
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_STORED
import hashlib
import sys

ROOT = Path(__file__).resolve().parent
RAW = ROOT.parents[1]/"planning"
INPUTS = ("HF-05/inputs/districts.csv","HS-01/inputs/phases.csv",
          "HS-04/inputs/calendar.csv","HS-04/inputs/partners.csv")


def build(path):
    frozen = {name:digest for digest,name in (line.split("  ",1)
              for line in (ROOT/"freeze.sha256").read_text().splitlines())}
    files = {"START_HERE.md":(ROOT/"practice_schema.md").read_bytes()}
    for name in INPUTS:
        data = (RAW/name).read_bytes()
        if hashlib.sha256(data).hexdigest()!=frozen["../../planning/"+name]:
            raise ValueError("Changed practice input "+name)
        files[name]=data
    with ZipFile(path,"x") as archive:
        for name,data in sorted(files.items()):
            entry = ZipInfo(name,(2027,1,1,0,0,0))
            entry.create_system = 3
            entry.external_attr = 0o100644<<16
            entry.compress_type = ZIP_STORED
            archive.writestr(entry,data)


if __name__=="__main__":
    build(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/"Practice.zip")
