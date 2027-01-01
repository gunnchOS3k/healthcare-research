"""Offline deterministic rebuild. Study outputs only."""
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_STORED
import argparse
import csv
import prior
import handoff
import families
import files
import prototype


def build(path):
    t,p,w,g,f=prior.load()
    tables={'controls':prior.replay(t,p,w,g,f)}
    tables.update(handoff.study(t))
    tables.update(families.study(p,w))
    tables.update(files.study(g,f))
    path.mkdir(exist_ok=True)
    for key,data in tables.items():
        with (path/(key+'.csv')).open('w',newline='') as stream:
            out=csv.DictWriter(stream,fieldnames=list(data[0]),lineterminator='\n')
            out.writeheader()
            out.writerows(data)
        print(key,len(data),'x',len(data[0]))
    (path/'family_options.html').write_text(prototype.page(tables),encoding='utf-8')
    with ZipFile(path/'practice.zip','w',compression=ZIP_STORED) as archive:
        for key,name,_ in prior.FILES:
            item=ZipInfo(key+'/'+name+'.csv',date_time=(2027,1,1,0,0,0))
            item.external_attr=0o600<<16
            archive.writestr(item,(prior.PREV/key/'inputs'/(name+'.csv')).read_bytes())


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--new',type=Path)
    args=parser.parse_args()
    if args.new and args.new.exists():
        parser.error('--new requires an unused folder')
    build(args.new or prior.HERE/'results')
