"""Retrospective lower bound using printed code counts only."""
from hashlib import sha256
from itertools import combinations
from audit import HERE,RANGES,table,save,check


def subset(row):
    return row['threshold']=='0.45' and row['window_ms']=='500'


def build(out):
    for line in (HERE/'request_inputs.sha256').read_text().splitlines():
        digest,filename=line.split('  ')
        check(sha256((HERE/filename).read_bytes()).hexdigest()==digest,filename)
    baseline={r['amplitude']:r for r in table(HERE/'results/transfer.csv')
              if subset(r) and r['method']=='either5' and r['test_fold']=='both'}
    target=[int(baseline[g]['auto_intended']) for g in RANGES]
    auto=[0,0]
    mixed={}
    for r in table(HERE/'results/codes.csv'):
        if not subset(r) or r['word']=='empty':
            continue
        n=[int(r[g+'_intended']) for g in RANGES]
        idle=sum(int(r[g+'_idle']) for g in RANGES)
        if not idle:
            auto=[a+b for a,b in zip(auto,n)]
        elif sum(n)>0:
            mixed[r['word']]=n+[idle]
    plans=[]
    for size in range(len(mixed)+1):
        for group in combinations(sorted(mixed),size):
            full,small,idle=(sum(mixed[w][i] for w in group) for i in range(3))
            plans.append((full+small+idle,idle,'|'.join(group),full,small))
    output=[]
    for d in range(max(int(baseline[g]['misses_without_response']) for g in RANGES)+1):
        possible=[]
        for p in plans:
            worst=[a+max(0,n-d) for a,n in zip(auto,p[3:])]
            if all(w>=t for w,t in zip(worst,target)):
                possible.append(p+tuple(worst))
        winner=min(possible) if possible else (None,)*7
        output.append((d,*auto,*target,len(possible),*winner))
    save(out,'denied_per_range auto_full auto_small target_full target_small feasible_sets '
         'requests idle_requests words ask_full_intended ask_small_intended '
         'guaranteed_full guaranteed_small',output)


if __name__=='__main__':
    build(HERE/'results/requests.csv')
