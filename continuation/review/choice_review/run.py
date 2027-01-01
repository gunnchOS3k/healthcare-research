"""Rebuild the three private simulations offline."""
import argparse
import csv
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_STORED
import prior
import claims
import appeals
import propagation
from prototype import compose


def build(out):
    a,b,c,d=prior.load()
    data={'controls':prior.replay(a,b,c,d)}
    data.update(claims.study(a))
    data.update(appeals.study(b))
    data.update(propagation.study(c,d))
    out.mkdir(exist_ok=True)
    for k,rows in data.items():
        with (out/(k+'.csv')).open('w',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)
        print(k,len(rows),'x',len(rows[0]))
    (out/'choice.html').write_text(compose(data),encoding='utf-8')
    with ZipFile(out/'practice.zip','w',compression=ZIP_STORED) as z:
        for key,name in prior.FILES:
            item=ZipInfo(key+'/'+name+'.csv',date_time=(2027,1,1,0,0,0))
            item.external_attr=0o600<<16
            z.writestr(item,(prior.PREV/key/'inputs'/(name+'.csv')).read_bytes())


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--new',type=Path)
    args=p.parse_args()
    if args.new and args.new.exists():
        p.error('Choose an unused destination')
    build(args.new or prior.HERE/'results')
