"""Offline reproduction. Run here with the standard library."""
import argparse
import csv
from pathlib import Path
from controls import HERE,inputs,replay
import remediation
import staffing
import phased
import dashboard
import packet


def build(destination):
    h,w,d=inputs()
    tables={'controls':replay(h,w,d)}
    tables.update(remediation.experiment(h))
    tables.update(staffing.experiment(w))
    tables.update(phased.experiment(d))
    destination.mkdir(exist_ok=True)
    for key,rows in tables.items():
        with (destination/(key+'.csv')).open('w',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)
        print(key,len(rows),'x',len(rows[0]))
    packet.write(destination,tables)
    (destination/'dashboard.html').write_text(dashboard.html(tables),encoding='utf-8')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--new',type=Path)
    args=parser.parse_args()
    if args.new and args.new.exists():
        parser.error('Choose an unused directory')
    build(args.new or HERE/'results')
