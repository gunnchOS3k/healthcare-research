"""Reproducible practice bundle. Input summaries are intentionally visible."""
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_STORED
from evidence import HERE, LAB, PROJ, freeze

FILES={'practice.md':HERE/'practice.md',
       'EX-01.csv':LAB/'EX-01/comparison.csv','HI-03.csv':LAB/'HI-03/comparison.csv',
       'assumptions.json':PROJ/'EX-01/assumptions.json','clean.csv':PROJ/'HI-03/clean.csv'}


def build(path):
    freeze()
    with ZipFile(path,'w',compression=ZIP_STORED) as out:
        for name,file in sorted(FILES.items()):
            member=ZipInfo(name,(2027,1,1,0,0,0))
            member.create_system=3
            member.external_attr=0o100644<<16
            out.writestr(member,file.read_bytes())


if __name__=='__main__':
    build(HERE/'practice.zip')
