"""Separate edits to source groups from errors in contribution to a total."""
from itertools import product
from common import data,control,export

TRUTH = {r['visit']:[r['status']] for r in data('HE-02/attendance.csv')}
WHO = {r['visit']:r['person'] for r in data('HE-02/attendance.csv')}
TOTAL = sum(x==['attended'] for x in TRUTH.values())
KEYS = 'packet count_rule order checks'


def packets():
    for d,w,m,x in product((0,1),repeat=4):
        packet = '_'.join(k for k,f in zip(('copy','swap','drop','mix'),(d,w,m,x)) if f) or 'clean'
        groups = {k:list(v) for k,v in TRUTH.items()}
        groups['B'] += ['attended']*d+['canceled']*x
        if w:
            groups['D'] = ['attended']
        if m:
            groups['C'] = []
        yield packet,(d,w,m,x),groups


def replay():
    comparisons = []
    for _,(d,w,m,x),groups in packets():
        ids = [k for k,v in groups.items() for s in v if s=='attended']
        conflict = sum(len(set(v))>1 for v in groups.values())
        values = len(ids),len(set(ids)),len({WHO[k] for k in ids}),sum(set(v)=={'attended'} for v in groups.values())
        for method,n in zip(('Rows','Visits','People','Unanimous'),values):
            k = f'{method} repeat {d} wrong {w} missing {m} conflict {x}'
            comparisons.append((k,n-TOTAL,n,sum(map(len,groups.values())),int(n==TOTAL and groups!=TRUTH),conflict))
    return [control('HE-02',comparisons)]


def inspect(groups,rule,order,checks):
    queue = sorted(groups,key=lambda k:(order=='flagged' and len(groups[k])==1,k))
    trace = []
    for k,original in groups.items():
        rank = queue.index(k)+1
        final = TRUTH[k] if rank<=checks else original
        qty = final.count('attended')
        shown = min(qty,1) if rule=='visits' else qty
        expected = TRUTH[k].count('attended')
        trace.append((k,rank,int(rank<=checks),len(original),len(final),int(len(set(final))>1),
                      int(final!=TRUTH[k]),expected,shown,shown-expected))
    return trace


def run(out):
    cases,log = [],[]
    for packet,_,groups in packets():
        for method,order,n in product(('rows','visits'),('alphabetical','flagged'),(0,1,2,4)):
            k = packet,method,order,n
            rows = inspect(groups,method,order,n)
            plus = sum(max(r[-1],0) for r in rows)
            minus = sum(max(-r[-1],0) for r in rows)
            mismatches = sum(r[6] for r in rows)
            conflict = sum(r[5] for r in rows)
            cases.append((*k,TOTAL+plus-minus,plus-minus,plus+minus,plus,minus,
                          int(plus==minus and plus>0),mismatches,conflict))
            log.extend((*k,*r) for r in rows)
    export(out,'HE-02',KEYS+' reported signed_error absolute_error extra missing masked changed_ids conflicts',cases)
    export(out,'visits',KEYS+' visit position checked input_rows final_rows conflicting changed expected shown delta',log)
