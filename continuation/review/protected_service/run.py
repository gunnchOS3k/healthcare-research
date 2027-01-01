"""Offline deterministic rebuild. Existing directories are preserved."""
from argparse import ArgumentParser
from csv import DictWriter
from pathlib import Path
from zipfile import ZipFile,ZipInfo
from history import HERE,PACKET,load,district_controls,office_controls
from service import experiment


def build(folder):
    districts,calendar=load()
    controls=[district_controls(),office_controls(calendar)]
    data=dict(controls=controls,**experiment(districts,calendar))
    folder.mkdir(parents=True,exist_ok=False)
    for key,rows in data.items():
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
    return data


if __name__=='__main__':
    parser=ArgumentParser()
    parser.add_argument('--new',type=Path,default=HERE/'results')
    for k,v in build(parser.parse_args().new).items():
        print(k,len(v),'x',len(v[0]))
