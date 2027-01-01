"""Window-reset sensitivity. Signal detection is independent of labeled intervals."""
from itertools import product
from collections import Counter
from common import read,FILES,MOVE,match,export

SETTINGS = tuple(product(('fixed','vary'),(0,20),(.25,.55,1.1)))


def read_signals():
    signals = {}
    for r in read(FILES['WR-05/signals.csv']):
        y = signals.setdefault(r['trace'],[])
        if int(r['sample'])!=len(y):
            raise ValueError('Unexpected sample index')
        y.append(float(r['value']))
    return signals


def detect(y,minimum,seconds,offset):
    if minimum<1 or seconds<=0 or not 0<=offset<seconds*20:
        raise ValueError('Bad window parameters')
    start = 0
    while start<len(y):
        stop = min(len(y),offset if not start and offset else start+20*seconds)
        last = start-minimum
        pos = start
        while pos<stop:
            if y[pos]<=0.5:
                pos += 1
                continue
            peak = pos
            while pos<stop and y[pos]>.5:
                if y[pos]>y[peak]:
                    peak = pos
                pos += 1
            if peak-last>=minimum:
                yield peak
                last = peak
        start = stop


def intervals(pace,pause,job):
    lengths = {('fixed','A'):(20,),('fixed','B'):(10,),
               ('vary','A'):(10,30),('vary','B'):(8,12)}[pace,job]
    spans = ((0,400),(800,1200)) if pause and job=='B' else ((0,1200),)
    for begin,end in spans:
        j = 0
        while begin<end:
            n = lengths[j%len(lengths)]
            yield begin,begin+n
            j += 1
            begin += n
        if begin!=end:
            raise ValueError('Partial event')


def control():
    signals = read_signals()
    labels = {r['trace']:int(r['truth']) for r in read(FILES['WR-05/scoring/labels.csv'])}
    summary,detail = [],[]
    for pace,pause,sep in SETTINGS:
        key = f'{pace}-{pause}-{sep}'
        ids = [f'{pace}-{pause}-{job}' for job in 'AB']
        estimates = [list(detect(signals[idx],round(20*sep),60,0)) for idx in ids]
        a,b = [labels[x] for x in ids]
        x,y = map(len,estimates)
        summary.append((key,a,b,x,y,abs(a-x)+abs(b-y),int((a-b)*(x-y)<0),int(x==y)))
        for k,hits in zip(ids,estimates):
            detail.extend((key,k,i) for i in hits)
    return [match(MOVE,'WR-05',summary),match(MOVE,'peaks',detail)]


def run(out):
    signals = read_signals()
    windows = [(60,0),*product((1,5,15),(0,5,10))]
    estimates = {(k,sep,w,offset):list(detect(y,round(20*sep),w,offset))
                 for k,y in signals.items() for sep in (.25,.55,1.1) for w,offset in windows}
    labels = read(FILES['WR-05/scoring/labels.csv'])
    spans,lookups = [],{}
    for r in labels:
        trace = r['trace']
        pace,pause,job = trace.split('-')
        bounds = list(intervals(pace,int(pause),job))
        if len(bounds)!=int(r['truth']) or len(signals[trace])!=int(r['samples']):
            raise ValueError('Reference disagreement')
        mapping = {}
        for i,(start,end) in enumerate(bounds,1):
            spans.append((trace,i,start,end))
            mapping.update((x,i) for x in range(start,end))
        lookups[trace] = (mapping,len(bounds))
    scores,log,weights = [],[],{}
    for (pace,pause,sep),(width,offset) in product(SETTINGS,windows):
        key = pace,pause,sep,width,offset
        counts = []
        for job in 'AB':
            trace = f'{pace}-{pause}-{job}'
            mapping,truth = lookups[trace]
            events = estimates[trace,sep,width,offset]
            labels_hit = Counter(mapping.get(i,0) for i in events)
            quiet = labels_hit.pop(0,0)
            miss = truth-len(labels_hit)
            duplicates = sum(n-1 for n in labels_hit.values())
            counts.append((truth,len(events),miss,duplicates,quiet))
            log.append((*key,trace,truth,len(events),miss,duplicates,quiet))
        (a,x,m1,d1,q1),(b,y,m2,d2,q2) = counts
        scores.append((*key,a,b,x,y,abs(a-x)+abs(b-y),m1+m2,d1+d2,q1+q2,
                       int((a-b)*(x-y)<0),int(x==y)))
        if width==60:
            weights[pace,pause,sep] = (a,b,x,y)
    prefix = 'pace pause_s separation_s window_s offset_samples '
    export(out,'WR-05',prefix+'truth_a truth_b count_a count_b abs_error missed duplicates quiet reversal tied',scores)
    export(out,'errors',prefix+'trace truth counted missed duplicates quiet',log)
    export(out,'event_labels','trace event start stop_exclusive',spans)
    return weights
