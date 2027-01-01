"""Store the raw fictional inputs and standalone tasks only. No solutions or links."""
from pathlib import Path
from zipfile import ZipFile,ZipInfo
import sys

HERE=Path(__file__).resolve().parent

def package(target):
    with ZipFile(target,'x') as zipfile:
        for p in [HERE/'learn.md', HERE/'../../../projects/VC-01/months.csv']:
            info=ZipInfo(p.name,(2027,1,1,0,0,0))
            info.create_system=3
            info.external_attr=0o600 << 16
            zipfile.writestr(info,p.read_bytes())

if __name__=='__main__':
    package(Path(sys.argv[1]))
