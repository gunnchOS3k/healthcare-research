"""Package the three existing fictional input files, prompt and design only."""
from zipfile import ZipFile,ZipInfo
import run


def build(out):
    run.verify()
    materials = {"design.md":(run.ROOT/"design.md").read_bytes(),
                 "lesson.md":(run.ROOT/"lesson.md").read_text().replace("../../researchoffice/","").encode()}
    for name in ("RA-01/inputs/startups.csv","RA-03/inputs/quarter.csv","RA-04/inputs/documents.csv"):
        materials[name] = (run.SOURCE/name).read_bytes()
    with ZipFile(out,"x") as archive:
        for name,data in sorted(materials.items()):
            meta = ZipInfo(name,(2027,1,1,0,0,0))
            meta.create_system = 3
            meta.external_attr = 0o100644<<16
            archive.writestr(meta,data)


if __name__=="__main__":
    build(run.ROOT/"Practice.zip")
