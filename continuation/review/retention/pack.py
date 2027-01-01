from pathlib import Path
from zipfile import ZipInfo,ZipFile
import sys
from measure import D,P,frozen
def pack(path):
    frozen()
    files=[D/'learn.md',D/'design.md',*sorted(P.glob('HG-*/inputs/*.csv'))]
    assert len(files)==7
    with ZipFile(path,'x') as z:
        for f in files:
            item=ZipInfo(f.name);item.create_system=3;item.external_attr=0o100600<<16
            data=f.read_bytes().replace(b'[permission inventories](../../permissions/README.md)',b'permission inventories')
            z.writestr(item,data)
if __name__=='__main__':pack(Path(sys.argv[1]))
