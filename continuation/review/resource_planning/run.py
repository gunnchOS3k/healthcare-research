"""Run separate fictional OR-02 and OR-03 exercises. Standard library only."""
import argparse
import csv
import hashlib
from pathlib import Path
import laboratory
import appointment

HERE = Path(__file__).resolve().parent
ROOT = HERE/'../../queues'
LKEY = 'spacing_min extra_stage start_min '
AKEY = 'risk_pct notice_h reply_h calendar lead_h '
LFIELDS = 'request_p95_min release_p95_min request_mean_min release_mean_min held_mean_min extra_busy_min finish_min longer_count tail_overlap diff_min'
AFIELDS = 'absent unreachable no_reply replies reply_late review_late above_cap filled empty'


def read(filename):
    with (ROOT/'results'/filename).open() as f:
        return list(csv.DictReader(f))


def check(reference,skip,values):
    old = list(reference.values())[skip:]
    if len(old)!=len(values) or any(not abs(float(a)-b)<=.00000051 for a,b in zip(old,values)):
        raise ArithmeticError((reference,values))


def inputs(project,n):
    groups = {d:{} for d in range(1,61)}
    with (ROOT/project/'inputs/requests.csv').open() as f:
        for r in csv.DictReader(f):
            d,i,*args = map(int,r.values())
            if d not in groups or i in groups[d] or not 1<=i<=n:
                raise ValueError('Duplicate or missing request')
            groups[d][i] = args
    if any(len(day)!=n for day in groups.values()):
        raise ValueError('Incomplete days')
    return groups


def save(out,name,fields,data):
    with (out/name).open('x',newline='') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(fields.split())
        w.writerows([[f'{v:.8f}' if isinstance(v,float) else v for v in r] for r in data])


def run(out):
    for line in (HERE/'freeze.sha256').read_text().splitlines():
        digest,name = line.split('  ',1)
        if hashlib.sha256((HERE/name).read_bytes()).hexdigest()!=digest:
            raise ValueError('Prior input changed')
    lab = inputs('OR-02',80)
    bookings = inputs('OR-03',40)
    old_lab = laboratory.original(lab,read,check)
    old_appointments = appointment.original(bookings,read,check)
    out.mkdir(parents=True,exist_ok=False)
    save(out,'OR-02-controls.csv','setting p95_min mean_min diff_min',old_lab)
    save(out,'OR-03-controls.csv','setting empty absent unreachable released filled',old_appointments)
    summary,daily,trace = laboratory.experiment(lab)
    save(out,'OR-02.csv',LKEY+LFIELDS+' se_min lo_min hi_min',summary)
    save(out,'lab_days.csv',LKEY+'day '+LFIELDS,daily)
    save(out,'lab_example.csv',LKEY+'id origin release reception_start reception_end reception_server '
         'processing_start processing_end processing_server review_start review_end review_server',trace)
    summary,daily,trace = appointment.experiment(bookings)
    save(out,'OR-03.csv',AKEY+AFIELDS+' empty_per_day monday_empty friday_empty active_min selected',summary)
    save(out,'booking_days.csv',AKEY+'day '+AFIELDS,daily)
    save(out,'booking_example.csv',AKEY+'day id appointment reply cutoff start end status',trace)


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('new_directory',type=Path)
    run(parser.parse_args().new_directory)
