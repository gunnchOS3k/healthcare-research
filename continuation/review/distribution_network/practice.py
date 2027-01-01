"""Build a standalone input-only workshop archive."""
from zipfile import ZipFile,ZipInfo
import run


def build(path):
    run.verify()
    files={"START_HERE.md":run.ROOT/"learn.md",**{s:run.SRC/s for s in run.INPUTS}}
    with ZipFile(path,"x") as archive:
        for name,source in sorted(files.items()):
            info=ZipInfo(name,(2027,1,1,0,0,0))
            info.create_system=3
            info.external_attr=0o100644<<16
            archive.writestr(info,source.read_bytes())


if __name__=="__main__":
    build(run.ROOT/"Practice.zip")
