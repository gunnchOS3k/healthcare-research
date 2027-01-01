"""Evaluate frozen choices. Use no test outcomes to set the rules."""
from training import D,V,STATES,train,write_bytes,digest
import sys,csv,math,statistics,itertools,importlib.util
def validate():
    for line in (D/'lock.sha256').read_text().splitlines():
        h,p=line.split('  ')
        assert digest(D/p)==h,p
    assert (D/'locked.csv').read_bytes()==write_bytes(train())
validate()
spec=importlib.util.spec_from_file_location('opening',V/'opening.py')
opening=importlib.util.module_from_spec(spec);spec.loader.exec_module(opening)
N=1024
LABELS=('usual_long','usual_short','high_short','high_mixed')
def direct(rows,nd,nb,occ):
    # Assign each next intake to the earliest free desk. Order the bay queue by intake finish.
    if not 0<=occ<=nb or nd<1 or nb<1:raise ValueError('capacity')
    desks=[0]*nd
    bays=[0]*(nb-occ)+[60]*occ
    result=[None]*len(rows)
    due=[]
    for j,(arrival,work,stay) in sorted(enumerate(rows),key=lambda z:(z[1][0],z[0])):
        k=desks.index(min(desks));begin=max(arrival,desks[k]);finish=begin+work;desks[k]=finish
        due.append((finish,j,arrival,begin,stay))
    for finish,j,arrival,begin,stay in sorted(due):
        k=bays.index(min(bays));enter=max(finish,bays[k]);leave=enter+stay;bays[k]=leave+10
        result[j]=(arrival,begin,finish,enter,leave,bays[k])
    return result
def arm(rows,choice,occ):
    capacity=opening.ARMS[choice]
    expected=opening.calendar(rows,*capacity,occ)
    actual=direct(rows,*capacity,occ)
    assert expected==actual
    waits=[b-a+d-c for a,b,c,d,e,f in actual]
    assert len(waits)>0
    return (math.fsum(waits)/len(waits),100*sum(x>60 for x in waits)/len(waits),max(0,max(z[-1] for z in actual)-600))
def paths():
    for lab,args in zip(LABELS,opening.CELLS):
        for i in range(1,N+1):
            initial=opening.holdout(1000000+i,*args)
            for rush,occupied in STATES:
                rows=opening.compress(initial,rush)
                a,b=(arm(rows,g,occupied) for g in ('desk','bay'))
                yield dict(regime=lab,draw=i,rush=rush,occupied=occupied,visits=len(rows),
                           desk=a[0],bay=b[0],desk_tail=a[1],bay_tail=b[1],desk_over=a[2],bay_over=b[2])
def summary(raw):
    rule={(x['rush'],x['occupied']):x for x in train()}
    mean=statistics.fmean
    def arr(x,choice):
        f=rule[x['rush'],x['occupied']]['fixed']
        return (x[choice],x[choice]-x[f],x[choice+'_tail']-x[f+'_tail'],x[choice+'_over']-x[f+'_over'],int(f!=choice),int(x[choice]>x[f]))
    def action(x,k):
        if k in ('desk','bay'):return k
        if k=='hindsight':return min(['bay','desk'],key=lambda t:x[t])
        if k=='stale':return rule[x['rush'],0]['both']
        return rule[x['rush'],x['occupied']][k]
    board=[];threshold=[];paired=[]
    for lab in LABELS:
        subset=[r for r in raw if r['regime']==lab]
        assert len(subset)==6*N
        totals={}
        for k in ('fixed','bay','desk','rush_only','count_only','both','stale','hindsight'):
            z=[arr(x,action(x,k)) for x in subset]
            totals[k]=[tuple(map(mean,zip(*z[i:i+6]))) for i in range(0,len(z),6)]
        for i,(good,bad) in enumerate(zip(totals['both'],totals['stale']),1):
            paired.append(dict(regime=lab,draw=i,accurate_change=good[1],stale_change=bad[1]))
        for p in (.25,.5,.75):
            totals['stale_'+str(round(p*100))]=[tuple(x*(1-p)+y*p for x,y in zip(g,b)) for g,b in zip(totals['both'],totals['stale'])]
        for k,values in totals.items():
            times,delta,tail,over,switch,harm=zip(*values)
            avg=mean(delta);se=statistics.stdev(delta)/math.sqrt(N)
            main=lab=='usual_short' and k=='both'
            board.append(dict(regime=lab,rule=k,draws=N,mean_min=mean(times),change_min=avg,mcse=se,
                lower=avg-1.96*se if main else '',upper=avg+1.96*se if main else '',
                change_over_60_pp=mean(tail),change_reset_min=mean(over),switch_pct=100*mean(switch),worse_pct=100*mean(harm)))
        a,b=[mean(row[1] for row in totals[t]) for t in ('both','stale')]
        threshold.append(dict(regime=lab,observed=a,always_stale=b,break_even_pct=-100*a/(b-a) if a*b<0 else ''))
    return {'scores.csv':board,'sensitivity.csv':threshold,'paired.csv':paired}
def run():
    raw=list(paths())
    return {k:write_bytes(v) for k,v in dict({'paths.csv':raw},**summary(raw)).items()}
if __name__=='__main__':
    for p,v in run().items():
        if '--first' in sys.argv:
            with (D/p).open('xb') as f:f.write(v)
        else:assert (D/p).read_bytes()==v,p
