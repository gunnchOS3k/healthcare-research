"""DH-01 competing deadlines. Deterministic, fictional, no prior code imports."""
import argparse
import csv
import hashlib
import itertools
from pathlib import Path
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
RAW = HERE/'../../../projects/DH-01/results/sessions.csv'
PRIOR = HERE/'../../extensions/tech/results/DH-01.csv'
WIDTHS = (1, 2, 4)
DURATIONS = (120, 240)
END = 3960
CAP = 3600


class Job(NamedTuple):
    kind: str
    key: int
    ready: int
    work: int
    due: int
    held: tuple = ()


class Event(NamedTuple):
    job: Job
    start: int
    restart: int
    finish: int


def verify_inputs():
    for line in (HERE/'freeze.sha256').read_text().splitlines():
        digest, name = line.split('  ', 1)
        if hashlib.sha256((HERE/name).read_bytes()).hexdigest() != digest:
            raise ValueError(f'Changed input: {name}')


def reviews(width, phase):
    if width not in WIDTHS or phase not in range(60):
        raise ValueError('Unknown batch width or phase')
    packets = {1 + (i+phase)%60: (55 if 30 <= i < 36 else 60) for i in range(6,60)}
    jobs = []
    for last in range(width, 61, width):
        held = tuple(60*m for m in range(last-width+1, last+1) if packets.get(m,0) < 57)
        jobs.append(Job('review',last//width,60*last,15+5*width+25*len(held),
                        held[0]+180 if held else END, held))
    return jobs


def assignments(duration, checkpoint):
    if min(duration,checkpoint) <= 0 or duration % checkpoint:
        raise ValueError('Cannot partition this task')
    return [Job('task',i,360*i,checkpoint,360*(i+1)) for i in range(1,11)
            for _ in range(duration//checkpoint)]


def schedule(rev, tasks, policy, overhead):
    """Use only releases and the fragment currently served. Charge a resume on return."""
    if policy not in ('fifo','review') or overhead < 0:
        raise ValueError('Invalid rule')
    i = j = now = 0
    log = []
    while i < len(rev) or j < len(tasks):
        r = rev[i].ready if i < len(rev) else float('inf')
        a = tasks[j].ready if j < len(tasks) else float('inf')
        now = max(now, min(r,a))
        extra = 0
        if (policy == 'review' and r <= now) or (policy == 'fifo' and r < a):
            job = rev[i]
            i += 1
        else:
            job = tasks[j]
            if j and tasks[j-1].key == job.key and log[-1].job.kind == 'review':
                extra = overhead
            j += 1
        finish = now + extra + job.work
        log.append(Event(job,now,extra,finish))
        now = finish
    return log


def possible(rev, tasks, budget=CAP, end=END):
    """Earliest finish at every ordered prefix. No overhead. Deliberate waiting allowed."""
    if sum(j.work for j in rev+tasks) > budget:
        return False
    inf = end+1
    f = [inf]*(len(tasks)+1)
    f[0] = 0
    for i in range(len(rev)+1):
        for j in range(len(tasks)+1):
            if i == j == 0:
                continue
            best = inf
            if i:
                r = rev[i-1]
                finish = max(f[j],r.ready) + r.work
                if finish <= r.due:
                    best = min(best,finish)
            if j:
                a = tasks[j-1]
                finish = max(f[j-1],a.ready) + a.work
                if finish <= a.due:
                    best = min(best,finish)
            f[j] = best
        if min(f) > end:
            return False
    return f[-1] <= end


class Outcome(NamedTuple):
    active_s: int
    restarts: int
    late_holds: int
    max_hold_s: int
    late_tasks: int
    max_task_s: int
    finish_s: int
    passed: int


def evaluate(log):
    previous = 0
    seen = set()
    task_end = {}
    active = resumes = 0
    held = {}
    for job, start, extra, finish in log:
        if start < max(previous, job.ready) or finish != start + extra + job.work:
            raise ValueError('Service clock does not reconcile')
        active += finish - start
        previous = finish
        if job.kind == 'review':
            if job.key in seen:
                raise ValueError('Duplicate review')
            seen.add(job.key)
            held.update((m,finish-m) for m in job.held)
        else:
            if job.key in task_end and task_end[job.key] != start:
                resumes += 1
            task_end[job.key] = finish
    task_lags = [t-360*k for k,t in task_end.items()]
    if len(held) != 12 or len(task_end) != 10:
        raise ValueError('Missing held windows or assignments')
    h = sum(x>180 for x in held.values())
    a = sum(x>360 for x in task_lags)
    return Outcome(active,resumes,h,max(held.values()),a,max(task_lags),previous,
                   int(not h and not a and previous<=END and active<=CAP))


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def controls():
    records = [r for r in read(RAW) if (r['pattern'],r['threshold_pct'],r['setup_sec'])
               == ('mixed','95','15')]
    old = {(int(r['width_min']),int(r['shift'])): r for r in records}
    prior = read(PRIOR)
    if len(records) != 180 or len(old) != 180 or len(prior) != 27:
        raise ValueError('Unexpected control grid')
    results = []
    for w,d in itertools.product(WIDTHS,(0,120,240)):
        levels = []
        for phase in range(60):
            seq = schedule(reviews(w,phase), assignments(d,d) if d else [], 'fifo',0)
            done = [e for e in seq if e.job.kind=='review']
            h = {m//60:e.finish-m for e in done for m in e.job.held}
            work = sum(e.job.work for e in done)
            if d == 0:
                r = old[w,phase]
                lags = [e.finish-e.job.ready+60*x for e in done for x in range(w)]
                targets = [int(r[k]) for k in ('reviews','work_sec','held','breaches',
                                              'worst_hold_sec','overrun_sec')]
                metrics = [len(done),work,len(h),sum(x>180 for x in h.values()),
                           max(h.values()), done[-1].finish-3600]
                if metrics != targets or abs(sum(lags)/60-float(r['mean_lag_sec'])) > .000051:
                    raise ArithmeticError(('session',w,phase))
            if len(h)!=12 or work != 600+900//w:
                raise ArithmeticError('Control accounting')
            levels.append(h)
        actual = [sum(t>180 for t in group.values()) for group in levels]
        for drift in (0,-1,1):
            observed = sum(t-m*drift>180 for group in levels for m,t in group.items())
            results.append([f'batch{w} task{d}s drift{drift:+d}',work,10*d,720,sum(actual),
                            observed,observed-sum(actual),min(actual),max(actual),
                            max(max(h.values()) for h in levels)])
    if [list(map(str,r)) for r in results] != [list(r.values()) for r in prior]:
        raise ArithmeticError('Prior logger grid mismatch')
    return results


def save(path, names, rows):
    with path.open('x',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow(names.split())
        out.writerows(rows)


def rows_by_policy(d):
    yield 'fifo', d, 0
    yield 'review', d, 0
    for q, overhead in itertools.product((60,30),(0,5,15)):
        yield 'review', q, overhead


def run(out):
    verify_inputs()
    checked = controls()
    phases, summary, examples, bounds = [], [], [], []
    for w,d in itertools.product(WIDTHS,DURATIONS):
        rev = [reviews(w,s) for s in range(60)]
        jobs = {q:assignments(d,q) for q in (d,60,30)}
        oracle = {q:[possible(r,jobs[q]) for r in rev] for q in jobs}
        for q, ok in oracle.items():
            bounds.append((w,d,q,600+900//w+10*d,sum(ok),60-sum(ok),int(all(ok))))
        for policy,q,cost in rows_by_policy(d):
            key = w,d,policy,q,cost
            grid = []
            for phase,r in enumerate(rev):
                log = schedule(r,jobs[q],policy,cost)
                m = evaluate(log)
                if (m.active_s != 600+900//w+10*d+cost*m.restarts or
                        (m.passed and not oracle[q][phase])):
                    raise ArithmeticError((key,phase))
                grid.append(m)
                phases.append((*key,phase,*m,int(oracle[q][phase])))
                if w==2 and phase==0 and (policy=='fifo' or (q==30 and cost==5)):
                    for e in log:
                        j = e.job
                        examples.append((*key,phase,j.kind,j.key,j.ready,e.start,e.restart,j.work,
                                         e.finish,j.due,'|'.join(map(str,j.held))))
            summary.append((*key, sum(x.passed for x in grid),int(all(x.passed for x in grid)),
                            max(x.active_s for x in grid),max(x.restarts for x in grid),
                            sum(x.late_holds for x in grid),max(x.max_hold_s for x in grid),
                            sum(x.late_tasks for x in grid),max(x.max_task_s for x in grid),
                            max(x.finish_s for x in grid),sum(x.active_s>CAP for x in grid),
                            sum(x.finish_s>END for x in grid),sum(oracle[q])))
    out.mkdir(parents=True,exist_ok=False)
    key = 'width_min task_s policy checkpoint_s resume_s '
    save(out/'controls.csv','setting review_sec competing_sec held_minutes late_actual '
         'late_reported reporting_error low_per_shift high_per_shift max_hold_sec',checked)
    save(out/'phases.csv',key+'phase '+' '.join(Outcome._fields)+' oracle',phases)
    save(out/'summary.csv',key+'passing_phases all_pass max_active_s max_restarts late_holds '
         'max_hold_s late_tasks max_task_s latest_finish_s over_budget_phases over_drain_phases '
         'oracle_passes',summary)
    save(out/'oracle.csv','width_min task_s checkpoint_s active_s feasible_phases '
         'impossible_phases all_feasible',bounds)
    save(out/'examples.csv',key+'phase kind id ready_s start_s restart_s work_s finish_s '
         'deadline_s held_endpoints_s',examples)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('new_directory',type=Path)
    run(parser.parse_args().new_directory)
