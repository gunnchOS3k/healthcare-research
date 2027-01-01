"""Run separate fixed-case construction, extraction, guard and reference checks offline."""
from collections import defaultdict
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile,ZipInfo
import argparse
import csv
import json
import subprocess
import sys

from source import truth,table,score,read,require

ROOT = Path(__file__).resolve().parent
GUARD = ROOT.parent/'guard12'
INFO = ROOT.parents[1]/'informatics'
BUNDLES = ROOT.parents[2]/'projects/HI-05/results'
PIN = INFO/'HI-05/inputs/session.json'
KIT = {
    'wire/A.json':BUNDLES/'bundle-A.json',
    'wire/B.json':BUNDLES/'bundle-B.json',
    'wire/visits.json':INFO/'results/visits.json',
    'pin/session.json':PIN,
    'reference/windows.csv':INFO/'HI-05/inputs/windows.csv',
    'reference/people.csv':INFO/'HI-02/inputs/people.csv',
    'reference/visits.csv':INFO/'HI-02/inputs/visits.csv',
}
FIELDS = ('family stream intervention target guard receiver reader_agreement compared_cells changed_rows '
          'changed_cells columns_equal tuples_equal guard_hold receiver_hold class_gap')


def verify():
    for row in (ROOT/'freeze.sha256').read_text().splitlines():
        digest,file = row.split('  ')
        require(sha256((ROOT/file).read_bytes()).hexdigest()==digest,'changed '+file)


def archive(folder):
    with ZipFile(folder/'inputs.zip','x') as z:
        for key,path in KIT.items():
            item = ZipInfo(key,(2027,1,1,0,0,0))
            item.create_system = 3
            item.external_attr = 0o100644<<16
            z.writestr(item,path.read_bytes())


def write(out,name,header,rows):
    fields = header.split()
    with (out/(name+'.csv')).open('x',encoding='utf-8',newline='') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(fields)
        for row in rows:
            require(len(row)==len(fields),'width')
            w.writerow(row)


def independent(raw_batches):
    # Only configuration and raw wires. No source rows, intervention names or target labels.
    pin = json.dumps(json.loads(PIN.read_text()))
    lines = subprocess.check_output([sys.executable,'-I','-B','-S',str(ROOT/'extract.py')],
             input='\n'.join([pin,*raw_batches])+'\n',text=True,cwd=ROOT).splitlines()
    require(len(lines)==len(raw_batches),'lost reader batch')
    return [json.loads(line,parse_float=Decimal) for line in lines]


def baseline(raw):
    proc = subprocess.run([sys.executable,'-I','-B','-S',str(GUARD/'receiver12.py')],
                           input=raw,text=True,capture_output=True,cwd=ROOT)
    if proc.returncode:
        require(proc.returncode==1 and proc.stderr.strip()=='batch held: duplicate key in batch',proc.stderr)
        return [{'error':proc.stderr.strip()}]
    return json.loads(proc.stdout,parse_float=Decimal)


def measure():
    batches = [json.loads(line) for line in subprocess.check_output([sys.executable,'-B',str(ROOT/'batches.py')],
               text=True,cwd=ROOT).splitlines()]
    labels,raw = zip(*batches)
    observed = independent(raw)
    controls = [baseline(r) for r in raw]
    # Reference and historical labels are joined only after both sets of replies have returned.
    source = truth()
    old = read(GUARD/'results/paired.csv')
    prior = read(ROOT.parent/'source_match/results/cases.csv')
    seen = set()
    for group,r3,v12 in zip(labels,observed,controls):
        require(len(group)==len(r3)==len(v12),'misaligned replies')
        for meta,current,earlier in zip(group,r3,v12):
            family,stream,name,target = meta
            key = family,stream,name
            require(key not in seen,'repeated intervention')
            seen.add(key)
            guard,_,guard_metrics = score(source[stream],earlier)
            receiver,changes,metrics = score(source[stream],current)
            agree = int(table(earlier['rows'])==table(current['rows'])) if metrics and guard_metrics else ''
            gap = int(guard!=target or receiver!=target or agree==0)
            values = metrics or (0,'','','','')
            if len(seen)<=102:
                i = len(seen)-1
                require(tuple(list(old[i].values())[:4])==tuple(meta),'prior request label')
                require(tuple(list(prior[i].values())[:3])==key,'prior request identity')
                require(guard==old[i]['v12']==prior[i]['prior'],'changed control')
                guard_counts = (guard_metrics[0],guard_metrics[2]) if guard_metrics else (0,0)
                require(guard_counts==(int(prior[i]['compared_fields']),int(prior[i]['changed_fields'])),'changed guard totals')
            yield (len(seen)<=102,(*meta,guard,receiver,agree,*values,earlier.get('error',''),current.get('error',''),gap),
                   [(*key,*r) for r in changes])
    require(len(seen)==367,'incomplete corpus')


def run(out):
    verify()
    history,addition,detail = [],[],[]
    grouped = defaultdict(list)
    for existing,record,cells in measure():
        (history if existing else addition).append(record)
        grouped[('prior' if existing else record[0],record[1])].append(record)
        detail.extend(cells)
    summary = []
    for k,rows in grouped.items():
        changed = [r for r in rows if r[5]=='mismatch']
        summary.append((*k,len(rows),sum(r[5]=='reject' for r in rows),sum(r[5]=='match' for r in rows),
                        len(changed),sum(r[10] for r in changed),sum(r[11] for r in changed),
                        sum(r[7] for r in rows),sum(r[9] for r in changed),sum(r[-1] for r in rows)))
    out.mkdir(parents=True,exist_ok=False)
    write(out,'history',FIELDS,history)
    write(out,'B02',FIELDS,addition)
    write(out,'cells','family stream intervention row field source_type source_value reader_type reader_value',detail)
    write(out,'summary','family stream cases held equivalent different falsely_clear_columns falsely_clear_tuples compared_cells changed_cells gaps',summary)
    archive(out)
    return summary


if __name__=='__main__':
    arg = argparse.ArgumentParser()
    arg.add_argument('--output',type=Path,default=ROOT/'results')
    for summary in run(arg.parse_args().output):
        print(*summary)
