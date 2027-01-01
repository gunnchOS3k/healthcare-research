"""Rebuild without changing any existing directory."""
from argparse import ArgumentParser
from csv import DictWriter
from pathlib import Path
from zipfile import ZipFile, ZipInfo
from controls import HERE, PACKET, load, prior_workforce, prior_teaching
from retention import compare
from teaching import schedules


def build(folder):
    cohorts,tasks=load()
    controls=[prior_workforce(cohorts),*prior_teaching(tasks)]
    results=dict(controls=controls,**compare(cohorts),**schedules(tasks))
    folder.mkdir(parents=True,exist_ok=False)
    for name,rows in results.items():
        with (folder/(name+'.csv')).open('w',encoding='utf-8',newline='') as f:
            w=DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
            w.writeheader()
            w.writerows(rows)
    with ZipFile(folder/'practice.zip','w') as z:
        for label,path in PACKET.items():
            info=ZipInfo(label,date_time=(2027,1,1,0,0,0))
            info.create_system=3
            info.external_attr=0o100644<<16
            z.writestr(info,path.read_bytes())
    return results


if __name__=='__main__':
    cli=ArgumentParser()
    cli.add_argument('--new',type=Path,default=HERE/'results')
    for name,rows in build(cli.parse_args().new).items():
        print(name,len(rows),'x',len(rows[0]))
