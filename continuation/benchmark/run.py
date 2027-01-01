"""Read the checked-in CMS extract and saved paired days. No network unless --fetch is specified."""
import argparse
import csv
import hashlib
import io
import json
import math
from pathlib import Path
import statistics
import urllib.request

ROOT = Path(__file__).resolve().parent
ORIGINAL = 'c89470bb1fa175dbe4765c4f61609cc02d14bf321006eb2408886a8173b029d7'
FIELDS = ['Facility ID','State','Measure ID','Denominator','Score','Lower Estimate','Higher Estimate',
          'Footnote','Start Date','End Date']
FLOW = ROOT.parent/'operations'/'HA-01'


def extract(data):
    if hashlib.sha256(data).hexdigest() != ORIGINAL:
        raise ValueError('Different CMS bytes. Review version before use.')
    rows = csv.DictReader(io.StringIO(data.decode('utf-8-sig')))
    selected = [[r[f] for f in FIELDS] for r in rows
                if r['State']=='IN' and r['Measure ID'] in ('Hybrid_HWR','READM_30_HF')]
    out = io.StringIO()
    csv.writer(out,lineterminator='\n').writerows([FIELDS]+sorted(selected))
    return out.getvalue().encode()


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def write(path, header, rows):
    with path.open('w',newline='') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(header.split())
        writer.writerows(rows)


def screen(r, minimum, partial):
    if r['State']!='IN' or r['Measure ID']!='READM_30_HF':
        return 'other_scope'
    if (r['Start Date'],r['End Date'])!=('07/01/2023','06/30/2025'):
        return 'other_window'
    code = r['Footnote']
    if code in ('1','5'):
        return 'small' if code=='1' else 'unavailable'
    if code=='29' and not partial:
        return 'partial'
    if code not in ('','29'):
        raise ValueError('Unknown footnote')
    if not r['Denominator'].isdigit() or int(r['Denominator'])<=0 or not 0<=float(r['Score'])<=100:
        raise ValueError('Invalid measure')
    return 'included' if int(r['Denominator'])>=minimum else 'floor'


def hospitals(out, rows):
    keys = {(r['Facility ID'],r['Measure ID']) for r in rows}
    sites = {x[0] for x in keys}
    if len(rows)!=228 or len(keys)!=228 or len(sites)!=114 or not all(
            (s,k) in keys for s in sites for k in ('READM_30_HF','Hybrid_HWR')):
        raise ValueError('Mismatched panel')
    report, log = [], []
    for name, minimum, partial in [('Strict',1,False),('Partial',1,True),('N100',100,False),('N300',300,False)]:
        flags = [screen(r,minimum,partial) for r in rows]
        included = []
        for r, flag in zip(rows,flags):
            log.append([name,r['Facility ID'],r['Measure ID'],r['Footnote'],flag])
            if flag=='included':
                included.append(r)
        x = [float(r['Score']) for r in included]
        bounds = sum(all(r[c] not in ('Not Available','') for c in ('Lower Estimate','Higher Estimate'))
                     for r in included)
        report.append([name,len(x),flags.count('small'),flags.count('unavailable'),flags.count('partial'),
                       flags.count('floor'),flags.count('other_scope'),bounds,
                       round(statistics.median(x),2),min(x),max(x)])
    write(out/'HQ-01.csv','setting included small unavailable partial below_floor other_measure complete_intervals median_pct minimum_pct maximum_pct',report)
    write(out/'exclusions.csv','setting facility measure footnote disposition',log)


def paired(values):
    count = len(values)
    avg = math.fsum(values)/count
    se = math.sqrt(math.fsum((v-avg)**2 for v in values)/((count-1)*count))
    return [avg,avg-1.96*se,avg+1.96*se]


def audit(out):
    reports = read(FLOW/'results.csv')
    days = read(FLOW/'daily.csv')
    key = lambda r: (r['rate'],r['shape'],r['scale'])
    rows = []
    assert len({key(r) for r in reports})==len(reports)==12 and len(days)==10800
    for report in reports:
        selected = [r for r in days if key(r)==key(report)]
        assert sorted(int(r['day']) for r in selected)==list(range(1,901))
        for r in selected:
            for plan in ['current','bay','desk']:
                assert int(r[plan+'_done'])+int(r[plan+'_active'])==int(r['visits'])
        values = [statistics.mean(float(r[x+'_mean_min']) for r in selected)
                  for x in ('current','desk','bay')]
        for suffix in ('_mean_min','_long_pct'):
            values.extend(paired([float(r['bay'+suffix])-float(r['desk'+suffix]) for r in selected]))
        labels = 'current_min desk_min bay_min diff_min lo_min hi_min diff_pp lo_pp hi_pp'.split()
        error = max(abs(v-float(report[k])) for k,v in zip(labels,values))
        assert error <= 3e-6
        sign = 1 if values[5]<-3 else -1 if values[4]>3 else 0
        harm = int((sign==1 and values[7]>2) or (sign==-1 and values[8]<-2))
        rows.append(['-'.join(key(report)),len(selected),round(error,10),sign,harm])
    write(out/'HA-01.csv','setting paired_days max_rounding_error direction tail_warning',rows)


def run(out):
    assert hashlib.sha256((ROOT/'design.md').read_bytes()).hexdigest()==(ROOT/'freeze.sha256').read_text().split()[0]
    out.mkdir(exist_ok=True,parents=True)
    hospitals(out,read(ROOT/'input.csv'))
    audit(out)


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,default=ROOT/'results')
    parser.add_argument('--fetch',action='store_true')
    args = parser.parse_args()
    if args.fetch:
        url=json.loads((ROOT/'metadata.json').read_text())['distribution'][0]['downloadURL']
        if not url.startswith('https://data.cms.gov/provider-data/sites/default/files/resources/'):
            raise ValueError('Unexpected domain')
        with urllib.request.urlopen(url,timeout=60) as f:
            if extract(f.read())!=(ROOT/'input.csv').read_bytes():
                raise ValueError('Different extract')
        print('National CMS distribution and Indiana subset verified')
    run(args.output)
