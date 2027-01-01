"""Standalone kit with the frozen fictional controls and directions only."""
from zipfile import ZIP_STORED, ZipFile, ZipInfo
from renewal import ROOT,INPUT,freeze


def build(path):
    freeze()
    with ZipFile(path,'w',compression=ZIP_STORED) as z:
        for p in (INPUT/'assumptions.csv',INPUT/'profiles.csv',ROOT/'learn.md'):
            meta=ZipInfo(p.name,(2027,1,1,0,0,0))
            meta.create_system=3
            meta.external_attr=0o100644<<16
            z.writestr(meta,p.read_bytes())


if __name__=='__main__':
    build(ROOT/'Practice.zip')
