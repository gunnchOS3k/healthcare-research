"""Package only the raw fictional tables and problem statement."""
from zipfile import ZipFile,ZipInfo
import run

def build(path):
    run.verify()
    files={"START_HERE.md":run.ROOT/"learn.md","cohorts.csv":run.COHORT,"openings.csv":run.VACANCIES}
    with ZipFile(path,"x") as z:
        for name,source in sorted(files.items()):
            member=ZipInfo(name,(2027,1,1,0,0,0))
            member.create_system=3
            member.external_attr=0o100644<<16
            z.writestr(member,source.read_bytes())

if __name__=="__main__":
    build(run.ROOT/"Practice.zip")
