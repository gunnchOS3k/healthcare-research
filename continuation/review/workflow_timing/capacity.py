"""Post-run diagnostic. Relax all order constraints and allow unlimited cost-free pauses."""
import argparse
from pathlib import Path
import timing


def strongest(jobs):
    """A positive excess is an impossibility certificate even with preemption."""
    best = None
    for start in sorted({j.ready for j in jobs}):
        for end in sorted({j.due for j in jobs if j.due>=start}):
            required = [j for j in jobs if j.ready>=start and j.due<=end]
            load = sum(j.work for j in required)
            excess = load-(end-start)
            if best is None or excess>best[0]:
                best = (excess,start,end,load,
                        '|'.join(str(j.key) for j in required if j.kind=='review'),
                        '|'.join(str(j.key) for j in required if j.kind=='task'))
    return best


def run(out):
    timing.verify_inputs()
    rows = []
    for w in timing.WIDTHS:
        for d in timing.DURATIONS:
            for p in range(60):
                jobs = timing.reviews(w,p)+timing.assignments(d,d)
                rows.append((w,d,p,*strongest(jobs)))
    timing.save(out,'width_min task_s phase excess_s start_s end_s required_s reviews tasks',rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('new_file',type=Path)
    run(parser.parse_args().new_file)
