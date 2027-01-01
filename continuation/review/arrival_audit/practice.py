"""Answer-free fictional fixtures and teaching prompts."""
from zipfile import ZipFile, ZipInfo
import run


def build(path):
    materials = {}
    run.verify()
    text = (run.ROOT/"lesson.md").read_text()
    for root,project,filename in ((run.INFO,"HI-01","slots.csv"),(run.INFO,"HI-01","visits.csv"),
                                  (run.FORE,"AI-02","events.csv"),(run.FORE,"AI-03","areas.csv")):
        name = f"{project}/inputs/{filename}"
        materials[name] = (root/name).read_bytes()
        text = text.replace("../../"+root.name+"/"+name,name)
    materials["design.md"] = (run.ROOT/"design.md").read_bytes()
    materials["lesson.md"] = text.encode()
    with ZipFile(path,"x") as archive:
        for name,data in sorted(materials.items()):
            entry = ZipInfo(name,(2027,1,1,0,0,0))
            entry.create_system = 3
            entry.external_attr = 0o100644<<16
            archive.writestr(entry,data)


if __name__=="__main__":
    build(run.ROOT/"Practice.zip")
