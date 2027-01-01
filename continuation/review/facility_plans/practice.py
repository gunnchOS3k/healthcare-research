"""Write the fixed exercise and four input tables, keeping answers separate."""
from zipfile import ZipFile, ZipInfo
import run


def build(path):
    run.verify()
    with ZipFile(path,"x") as archive:
        for name,source in sorted({"START_HERE.md":run.ROOT/"learn.md",**run.INPUTS}.items()):
            entry=ZipInfo(name,(2027,1,1,0,0,0))
            entry.create_system=3
            entry.external_attr=0o100644 << 16
            archive.writestr(entry,source.read_bytes())


if __name__=="__main__":
    build(run.ROOT/"Practice.zip")
