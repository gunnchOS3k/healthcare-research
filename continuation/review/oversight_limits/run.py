"""Rebuild the local tabletop, including the existing-input-only exercise packet."""
import argparse
import csv
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_STORED
import briefing
import review
import evidence
import cases
from controls import HERE,BASE,load,replay


def packet(folder):
    with ZipFile(folder/'practice.zip','w',compression=ZIP_STORED) as out:
        for path in sorted(BASE.glob('*/inputs/*.csv')):
            name=path.relative_to(BASE).as_posix()
            item=ZipInfo(name,date_time=(2027,1,1,0,0,0))
            item.external_attr=0o600<<16
            out.writestr(item,path.read_bytes())


def build(folder):
    b,s,c,h,l=load()
    tables={'controls':replay(b,s,c,h,l)}
    tables.update(briefing.study(b,s))
    tables.update(review.study(b,s,c))
    tables.update(evidence.study(b,s,h,l))
    folder.mkdir(exist_ok=True)
    for name,rows in tables.items():
        with (folder/(name+'.csv')).open('w',newline='') as f:
            out=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
            out.writeheader()
            out.writerows(rows)
        print(name,len(rows),'x',len(rows[0]))
    template=BASE/'HG-05'/'inputs'/'record.csv'
    with template.open(newline='') as f:
        header=next(csv.reader(f))
    extra=('area','decision_purpose','input_scope','history_evidence','authorized_build','recorded_rule',
           'original_recommendation','change_fields','revised_output_reference','recomputed_action',
           'reviewer_authority','independent_check_evidence','appeal_reference','current_status')
    with (folder/'decision_record.csv').open('w',newline='') as f:
        csv.writer(f,lineterminator='\n').writerow([*header,*extra])
    packet(folder)
    (folder/"cases.html").write_text(cases.make(b,s,c,h,l,tables),encoding="utf-8")


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--new',type=Path)
    args=parser.parse_args()
    if args.new and args.new.exists():
        parser.error('Choose an unused directory')
    build(args.new or HERE/'results')
