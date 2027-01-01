"""Offline build, with no third-party Python dependencies."""
import argparse
import csv
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_STORED
from controls import HERE,PREV,FILES,load,replay
import models
import views


def build(folder):
    steps,labels,controls=load()
    tables={'prior':replay(steps,labels,controls)}
    tables.update(models.sequence(steps))
    tables.update(models.language_study(labels))
    tables.update(models.portal_study())
    tables.update(models.combined(tables))
    folder.mkdir(exist_ok=True)
    for key,rows in tables.items():
        with (folder/(key+'.csv')).open('w',encoding='utf-8',newline='') as stream:
            out=csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator='\n')
            out.writeheader()
            out.writerows(rows)
        print(key,len(rows),'x',len(rows[0]))
    for name,html in [('booking',views.practice(False)),('guide',views.guide(labels)),('portal',views.practice(True))]:
        (folder/(name+'.html')).write_text(html,encoding='utf-8')
    with ZipFile(folder/'practice.zip','w',compression=ZIP_STORED) as archive:
        for key,name in FILES.items():
            item=ZipInfo(key+'/'+name+'.csv',date_time=(2027,1,1,0,0,0))
            item.external_attr=0o600<<16
            archive.writestr(item,(PREV/key/'inputs'/(name+'.csv')).read_bytes())


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--new',type=Path)
    args=parser.parse_args()
    if args.new and args.new.exists():
        parser.error('--new requires an unused directory')
    build(args.new or HERE/'results')
