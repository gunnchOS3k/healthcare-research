"""Read-only historical controls. The dated public page records and fictional units remain separate."""
import csv
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PRIOR = ROOT.parents[1]/'community'
FIELDS = ('intake','language','group')


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def read(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


def index(filename, field):
    records = read(PRIOR/filename)
    data = {r[field]:r for r in records}
    require(len(data)==len(records),'Duplicate key '+field)
    return data


def page_control(directory,codes):
    expected = read(PRIOR/'results'/'PH-03.csv')
    require(expected==read(ROOT.parents[1]/'labs'/'PH-03'/'comparison.csv'),'PH-03 lab mismatch')
    require(codes.keys()==directory.keys() and len(codes)==5,'Page keys')
    require(all(r['audited_utc']=='2026-12-27' for r in directory.values()),'Audit dates')
    require(all(code[col] in ('1','0','?') for code in codes.values() for col in FIELDS),'Audit code')
    out = []
    for style in ('Strict','Generous'):
        for omit in (None,*codes):
            sample = [k for k in codes if k!=omit]
            missing = {k:{f for f in FIELDS if codes[k][f]=='0' or
                          (codes[k][f]=='?' and style=='Strict')} for k in sample}
            label = style+(' without '+omit if omit else ' all pages')
            out.append((label,len(sample),*(sum(f in miss for miss in missing.values()) for f in FIELDS),
                        sum(not miss for miss in missing.values())))
    require([tuple(map(str,r)) for r in out]==[tuple(list(r.values())[:6]) for r in expected],'PH-03 mismatch')


def referral_control(units,cases):
    saved = read(PRIOR/'results'/'CP-04.csv')
    require(saved==read(ROOT.parents[1]/'labs'/'CP-04'/'comparison.csv'),'CP-04 lab mismatch')
    trace = read(PRIOR/'results'/'trace.csv')
    require(len(units)==9 and len(cases)==10,'Fixture dimensions')
    for row in units.values():
        require(min(int(row['age_days']),int(row['delay']))>=0 and row['reply'] in ('yes','no'),'Bad record')
    for case in cases.values():
        require(case['first']!=case['backup'] and {case['first'],case['backup']}<=units.keys(),'Invalid route')
    detail,totals = [],[]
    for horizon in (480,120):
        for days in (0,30,90):
            label = (f'Fallback, {days} days' if days else 'Primary only')+f', {horizon} minutes'
            ontime = late = sent = 0
            review = []
            for key,q in cases.items():
                logs = []
                passed = attempts = 0
                received = ''
                for role in (('first','backup') if days else ('first',)):
                    k = q[role]
                    u = units[k]
                    if days and int(u['age_days'])>days:
                        logs.append(k+' stale')
                    elif not q['language'] or not q['group'] or (q['group'],q['language'])!=(u['group'],u['language']):
                        logs.append(k+' incompatible or incomplete')
                    else:
                        attempts += 1
                        passed += int(u['delay'])
                        if u['reply']=='no':
                            logs.append(k+' rejected')
                        elif not u['owner']:
                            logs.append(k+' owner missing')
                        else:
                            received = str(passed)
                            logs.append(k+' accepted by '+u['owner'])
                            break
                timely = bool(received) and passed<=horizon
                sent += attempts
                ontime += timely
                late += bool(received) and passed>horizon
                if not timely:
                    review.append(key)
                detail.append((label,key,str(int(timely)),str(attempts),received,' / '.join(logs)))
            totals.append((label,str(ontime),str(late),str(10-ontime-late),str(sent),'Review '+' '.join(review)))
    require(totals==[tuple(row.values()) for row in saved],'Prior synthetic summaries')
    require(detail==[tuple(row.values()) for row in trace],'Prior synthetic traces')


def inputs():
    for line in (ROOT/'inputs.sha256').read_text().splitlines():
        h,path = line.split()
        require(sha256((ROOT/path).read_bytes()).hexdigest()==h,'Changed input '+path)
    directory,codes = index('directory.csv','page'),index('codes.csv','page')
    units,cases = index('routing.csv','unit'),index('referrals.csv','case')
    page_control(directory,codes)
    referral_control(units,cases)
    return (directory,codes),(units,cases)


if __name__=='__main__':
    inputs()
    print('Matched 12 dated coding comparisons, 6 hypothetical routing summaries, 60 traces and two lab copies')
