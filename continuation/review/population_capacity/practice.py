"""Answer-free portable teaching material."""
from zipfile import ZipFile,ZipInfo
import run


def make(path):
    run.verify()
    items = {"design.md":(run.ROOT/"design.md").read_bytes(),
             "lesson.md":(run.ROOT/"lesson.md").read_text().replace("../../populations/","").encode()}
    for name in ("SP-01/inputs/routes.csv","SP-02/inputs/schedule.csv","SP-04/inputs/schedule.csv"):
        items[name]=(run.SOURCE/name).read_bytes()
    with ZipFile(path,"x") as output:
        for name,data in sorted(items.items()):
            info = ZipInfo(name,(2027,1,1,0,0,0))
            info.create_system = 3
            info.external_attr = 0o100644<<16
            output.writestr(info,data)


if __name__=="__main__":
    make(run.ROOT/"Practice.zip")
