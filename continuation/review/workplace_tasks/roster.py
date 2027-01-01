"""Balanced assignments, output loss and uninterrupted assignment time."""
from itertools import combinations,product
from common import numeric,WORK,match,export


def templates(work,swaps):
    # Positive run lengths for each worker must sum to fourteen productive blocks apiece.
    n1,n2 = (swaps+2)//2,(swaps+1)//2
    blocks = [b for b,off,a,r in work if not off]
    if len(blocks)!=28:
        raise ValueError('Unexpected productive block count')
    def parts(n):
        for cuts in combinations(range(1,14),n-1):
            seq = (0,*cuts,14)
            yield [y-x for x,y in zip(seq,seq[1:])]
    for p,q in product(parts(n1),parts(n2)):
        position = 0
        changes = []
        for i in range(swaps):
            position += (p if i%2==0 else q)[i//2]
            changes.append(blocks[position])
        yield tuple(changes)


def shift(work,changes,loss):
    owner = 1
    planned = actual = queued = waiting = productive = 0
    for b,off,jobs,reviews in work:
        swap = int(b in changes)
        if off and swap:
            raise ValueError('Break exchange')
        if swap:
            owner = 3-owner
        available = 0 if off else 15-loss*swap
        productive += 1-off
        queued += jobs
        waiting += reviews
        done,checked = min(queued,available),min(waiting,available)
        queued -= done
        waiting -= checked
        planned = available if off or swap else planned+available
        actual = done if off or swap else actual+done
        yield (b,0 if off else owner,swap,available,planned,done,checked,queued,waiting,actual,productive)
        if done<available:
            actual = 0


def control():
    work = numeric('HW-05/work.csv')
    grid,trace = [],[]
    for period,cost in product((0,2,4,8),(2,0,5)):
        key = f'{period}-{cost}'
        active = [b for b,p,a,r in work if not p]
        swaps = tuple(active[period::period]) if period else ()
        daily = list(shift(work,swaps,cost))
        grid.append((key,max(t[4] for t in daily),len(swaps),sum(t[5] for t in daily),
                     2*len(swaps)*cost,*daily[-1][7:9]))
        trace.extend((key,*r[:9]) for r in daily)
    return [match(WORK,'HW-05',grid),match(WORK,'roster',trace)]


def run(out,weights):
    work = numeric('HW-05/work.csv')
    grid,trace,overlay = [],[],[]
    for n,cost in product(range(1,7),(0,2,5)):
        top = {}
        count = 0
        for changes in templates(work,n):
            count += 1
            rows = list(shift(work,changes,cost))
            longest = max(r[4] for r in rows)
            pending = sum(rows[-1][7:9])
            one,two = [sum(r[5] for r in rows if r[1]==i) for i in (1,2)]
            for priority,order in [('throughput',(pending,longest)),('short_run',(longest,pending))]:
                rank = (*order,abs(one-two),changes)
                if priority not in top or rank<top[priority][0]:
                    top[priority] = rank,rows,one,two,longest,pending
        for priority,(rank,rows,one,two,longest,pending) in top.items():
            controls = (n,cost,priority)
            grid.append((*controls,longest,max(r[9] for r in rows),pending,*rows[-1][7:9],one,two,
                         n*cost*2,count,'+'.join(map(str,rank[-1]))))
            trace.extend((*controls,*r) for r in rows)
            for sequence,(setting,counts) in product(('AB','BA'),weights.items()):
                truth1,truth2,estimate1,estimate2 = (
                    sum(r[5]*counts[j+(int(r[10]>14) if sequence=='AB' else int(r[10]<=14))]
                        for r in rows if r[1]==operator)
                    for j in (0,2) for operator in (1,2))
                overlay.append((*controls,sequence,*setting,truth1,truth2,estimate1,estimate2,
                                int((truth1-truth2)*(estimate1-estimate2)<0),
                                int(truth1==truth2),int(estimate1==estimate2)))
    prefix = 'handoffs loss_min priority '
    export(out,'HW-05',prefix+'assigned_run_min active_run_min pending scheduling_left review_left '
           'worker1_min worker2_min handoff_labor schedules change_blocks',grid)
    export(out,'calendar',prefix+'block owner swap capacity assigned_run scheduled reviewed '
           'scheduling_left review_left active_run productive',trace)
    export(out,'transfer',prefix+'sequence pace pause_s separation_s truth1 truth2 estimate1 estimate2 '
           'reversal truth_tie estimate_tie',overlay)
