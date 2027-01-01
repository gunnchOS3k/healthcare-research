"""Create a deterministic two-page offline packet from the approved candidate sheets."""
from pathlib import Path
from zipfile import ZipFile, ZipInfo
import sys

HERE = Path(__file__).resolve().parent
SHEETS = ('01-Brief.html', '02-Change.html')


def write_packet(target):
    with ZipFile(target, 'x') as archive:
        for name in SHEETS:
            info = ZipInfo(name, date_time=(2027, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, (HERE / 'case' / name).read_bytes())


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('Usage: python3 -B build.py new-archive.zip')
    write_packet(sys.argv[1])
