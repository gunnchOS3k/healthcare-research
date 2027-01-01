"""Matched cost and delay simulation. All traffic is a fictional counting exercise."""
from itertools import product
from common import control,data,export

LINKS = {'satellite':(8,15,20),'relay':(4,0,5)}


def replay():
    demand = data('HC-04/demand')
    grid = []
    for p,h,rate,lag,fee,value in product(('flat','surge'),(1,3,6),(0,8,10),(0,1),(5,20,40),(3,6,9)):
        counts = [int(r[p]) for r in demand[:h]]
        old = [h-j for j,n in enumerate(counts) for _ in range(n)]
        new = [1 if j>=lag and i<rate else h-j for j,n in enumerate(counts) for i in range(n)]
        gain = new.count(1)-old.count(1)
        cost = 15+fee*h
        net = gain*value-cost
        label = f'{p} hours {h} rate {rate} lag {lag} fee {fee} value {value}'
        grid.append((label,net,gain,cost,int(net>0),round(sum(old)/len(old),4),
                     round(sum(new)/len(new),4),new.count(1)))
    return [control('HC-04',grid)]


def service(counts,link,rule,impairment):
    h = len(counts)
    rate,setup,fee = LINKS[link]
    lost = {'none':0,'first':1,'peak':counts.index(max(counts))+1,'last':h}[impairment]
    ledger,waiting,sent = [],[],[]
    for hour,n in enumerate(counts,1):
        opening = len(waiting)
        waiting.extend((hour,i,int(i%3==0)) for i in range(n))
        if rule=='priority':
            waiting.sort(key=lambda r:(r[0]!=hour,-r[2] if r[0]==hour else 0,r[0],r[1]))
        cap = 0 if hour==lost else rate
        taken,waiting = waiting[:cap],waiting[cap:]
        restored = []
        if hour==h:
            restored,waiting = waiting,[]
        finished = taken+restored
        sent.extend((t,i,flag,hour) for t,i,flag in finished)
        ledger.append((hour,n,opening,cap,len(taken),len(restored),len(waiting),
                       sum(t==hour for t,i,f in finished),sum(t==hour and f for t,i,f in finished)))
    if len({(t,i) for t,i,f,x in sent})!=sum(counts):
        raise ValueError('Missing message')
    on_time = sum(x==t for t,i,f,x in sent)
    prio = sum(f for t,i,f,x in sent if x==t)
    extra_p = prio-(counts[-1]+2)//3
    extra_r = on_time-counts[-1]-extra_p
    cost = setup+h*fee
    net = 9*extra_p+3*extra_r-cost
    n = len(sent)
    values = (n,lost,counts[-1],on_time,prio,extra_p,extra_r,cost,net,int(net>0),
              cost/extra_p if extra_p else None,(cost-3*extra_r)/extra_p if extra_p else None,
              sum(h-t+1 for t,i,f,x in sent)/n,sum(x-t+1 for t,i,f,x in sent)/n)
    return values,ledger


def run(out):
    demand = data('HC-04/demand')
    grid,trace = [],[]
    for key in product(('flat','surge'),(1,3,6),LINKS,('fifo','priority'),('none','first','peak','last')):
        p,h,link,rule,impairment = key
        counts = [int(r[p]) for r in demand[:h]]
        values,log = service(counts,link,rule,impairment)
        grid.append((*key,*values))
        trace.extend((*key,*row) for row in log)
    prefix = 'profile hours link dispatch impairment '
    export(out,'HC-04',prefix+'messages lost_hour primary_timely timely priority_timely extra_priority '
           'extra_ordinary cost_usd net_usd positive cost_per_priority break_even_priority '
           'primary_mean_h backup_mean_h',grid)
    export(out,'hourly',prefix+'hour added opening capacity delivered_link delivered_restore closing timely priority_timely',trace)
