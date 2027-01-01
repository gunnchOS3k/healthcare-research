"""Whole reports, partial progress and usable completions under shared deadlines."""
from itertools import product
from common import data,control,export

DISRUPT = {'clean':set(),'burst':{4,5,6,7},'scattered':{1,6,11,16}}


def replay():
    reports = data('HC-05/reports')
    result = []
    for mode,task,b,r in product(('raw','summary'),('aggregate','trace'),(240,1200,1800,2400),(60,120,600)):
        used = 0
        waits = []
        for row in reports:
            if int(row[mode])<=b-used:
                used += int(row[mode])
                waits.append(240+used/r-int(row['available_second']))
        label = f'{mode} {task} buffer {b} rate {r}'
        n = len(waits)
        result.append((label,sum(int(row[mode]) for row in reports),used,n,4-n,
                       n if task=='aggregate' or mode=='raw' else 0,round(used/r,4),
                       round(sum(waits)/n,4) if n else -1))
    return [control('HC-05',result)]


def simulate(reports,buffer,rate,encoding,loss,retry):
    items = []
    used = 0
    for r in reports:
        raw = r['report'] in ('M2','M4')
        mode = ('raw' if raw else 'summary') if encoding=='mixed' else encoding
        size = int(r[mode])
        kept = used+size<=buffer
        if kept:
            used += size
        items.append([r['report'],int(r['available_second']),int(raw),mode,size,int(kept),0,0,None])
    pending = [x for x in items if x[5]]
    transmitted = 0
    for t in range(20):
        if t in DISRUPT[loss]:
            if retry=='restart' and pending:
                pending[0][7] += pending[0][6]
                pending[0][6] = 0
            continue
        free = rate
        while pending and free:
            item = pending[0]
            count = min(free,item[4]-item[6])
            item[6] += count
            transmitted += count
            free -= count
            if item[6]==item[4]:
                item[8] = 240+t+(rate-free)/rate
                pending.pop(0)
    ledger,waits = [],[]
    completed = wasted = partial = 0
    for name,ready,detail,mode,size,kept,progress,discarded,finish in items:
        ok = finish is not None and (not detail or mode=='raw')
        if ok:
            waits.append(finish-ready)
        completed += int(finish is not None)
        wasted += discarded
        partial += progress if finish is None else 0
        reason = ('usable' if ok else 'storage' if not kept else
                  'incomplete' if finish is None else 'insufficient_detail')
        ledger.append((name,ready,detail,mode,size,kept,progress,discarded,finish,int(ok),reason))
    kept = sum(x[5] for x in items)
    usable = len(waits)
    if transmitted!=sum(x[6]+x[7] for x in items):
        raise ValueError('Byte accounting')
    return (used,kept,4-kept,transmitted,wasted,partial,completed,usable,
            transmitted/usable if usable else None,sum(waits)/usable if usable else None),ledger


def run(out):
    reports = data('HC-05/reports')
    grid,detail = [],[]
    for key in product((240,1200,1800,2400),(60,120,600),('raw','summary','mixed'),DISRUPT,('resume','restart')):
        row,trace = simulate(reports,*key)
        grid.append((*key,*row))
        detail.extend((*key,*x) for x in trace)
    prefix = 'buffer_bytes rate encoding loss retry '
    export(out,'HC-05',prefix+'stored retained omitted sent wasted partial completed usable '
           'bytes_per_usable mean_delay_s',grid)
    export(out,'reports',prefix+'report available detail_required mode size kept progress discarded '
           'completed_second usable disposition',detail)
