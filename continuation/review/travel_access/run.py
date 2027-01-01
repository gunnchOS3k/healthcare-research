"""Offline rebuild of the preserved controls and new comparisons."""
from argparse import ArgumentParser
from csv import DictWriter
from pathlib import Path
from zipfile import ZipFile,ZipInfo
from records import HERE,PACKET,load,areas,flexible,fixed
from walkin import exercise
from household import combine


def build(folder):
    trips,hours,region,*geo=load()
    original=areas(region)
    earlier=flexible(trips,hours)
    windows,settings,minimum=fixed(trips,hours)
    controls=[dict(areas=len(original),timetable=earlier,lab=earlier,
                   fixed_windows=windows,fixed_settings=settings,fixed_minima=minimum)]
    tables=dict(controls=controls,areas=original,**combine(region,*geo),**exercise(trips,hours))
    folder.mkdir(exist_ok=False,parents=True)
    for key,rows in tables.items():
        with (folder/(key+'.csv')).open('w',newline='',encoding='utf-8') as f:
            w=DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
            w.writeheader()
            w.writerows(rows)
    with ZipFile(folder/'practice.zip','w') as z:
        for name,path in PACKET.items():
            e=ZipInfo(name,date_time=(2027,1,1,0,0,0))
            e.create_system=3
            e.external_attr=0o100644<<16
            z.writestr(e,path.read_bytes())
    return tables


if __name__=='__main__':
    ap=ArgumentParser()
    ap.add_argument('--new',type=Path,default=HERE/'results')
    for k,v in build(ap.parse_args().new).items():
        print(k,len(v),'x',len(v[0]))
