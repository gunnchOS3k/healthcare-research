"""Regenerate three independent administrative comparisons into a new folder."""
import argparse
import hashlib
from pathlib import Path
import claims
import outreach
import network
from common import HERE,BASE,save


def run(out):
    for line in (HERE/'freeze.sha256').read_text().splitlines():
        digest,name = line.split('  ',1)
        if hashlib.sha256((HERE/name).read_bytes()).hexdigest()!=digest:
            raise ValueError('Frozen input changed')
    items = []
    for name,module in [('HF-03',claims),('HF-04',outreach),('VC-02',network)]:
        data = module.inputs()
        rows = module.controls(data)
        header = (BASE/'results'/(name+'.csv')).read_text().splitlines()[0].replace(',',' ')
        items.append((module,data,name,rows,header))
    out.mkdir(parents=True,exist_ok=False)
    for module,data,name,rows,header in items:
        save(out,name+'-controls.csv',header,rows)
        module.run(out,data)


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('new_directory',type=Path)
    run(parser.parse_args().new_directory)
