"""Private financial scenarios. Synthetic USD with separate fictional populations."""
import argparse
import csv
import hashlib
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parent
GROUPS = ('coding','documents','eligibility')


def read(name):
    with (ROOT/name).open() as file:
        return list(csv.reader(file))[1:]


def months(name):
    data = [list(map(int,row)) for row in read(name)]
    if [row[0] for row in data]!=list(range(1,13)) or any(min(row)<0 for row in data):
        raise ValueError('Incomplete year')
    return data


def put(out, key, header, body):
    with (out/(key+'.csv')).open('w',newline='') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(header.split())
        for row in body:
            writer.writerow([round(x,6) if isinstance(x,float) else x for x in row])


def trace(data, slots, policy, lag):
    if slots<=0 or lag<0 or policy not in ('old','value'):
        raise ValueError('Invalid appeal settings')
    pending = {}
    for ident,t,k,v,d,y in data:
        t,v,d,y = map(int,(t,v,d,y))
        if ident in pending or not ident or min(t,v,d)<=0 or k not in GROUPS or y not in (0,1):
            raise ValueError('Invalid claim')
        pending[ident] = (t,k,v,d,y)
    day = 1
    while pending:
        ready = sorted((t if policy=='old' else -v, i) for i,(t,_,v,_,_) in pending.items() if t<=day)
        for _,i in ready[:slots]:
            t,k,v,d,y = pending.pop(i)
            decision = day+d
            cash = decision+lag if y else 0
            status = ('unfiled' if day>t+60 else 'pending' if decision>t+60 else
                      'failure' if not y else 'due' if cash>t+60 else 'paid')
            yield i,k,v,t,day,decision,cash,status
        day += 1


def claims(out):
    data = read('HF-03/inputs/denied.csv')
    if len(data)!=360:
        raise ValueError('Incomplete claim panel')
    totals, events, buckets = [], [], []
    for n, policy, lag in product([3,5], ['old','value'], [7,30]):
        key = f'{n}-{policy}-{lag}'
        rows = list(trace(data,n,policy,lag))
        events.extend([[key,*r] for r in rows])
        unpaid = []
        for group in GROUPS:
            members = [r for r in rows if r[1]==group]
            gross = sum(r[2] for r in members)
            split = [sum(r[2] for r in members if r[-1]==category)
                     for category in ('unfiled','pending','due','failure','paid')]
            assert sum(split)==gross
            buckets.append([key,group,gross,*split])
            unpaid.append(gross-split[-1])
        by_age = [sum(r[2] for r in rows if r[6] and r[6]-r[3]<=age) for age in (30,60,90)]
        totals.append([key,sum(r[2] for r in rows),*by_age,*unpaid,
                       sum(r[2] for r in rows if 0<r[6]<=90),sum(r[2] for r in rows if r[6])])
    put(out,'HF-03','setting denied paid_age30 paid_age60 paid_age90 coding_unpaid60 documents_unpaid60 eligibility_unpaid60 cash_day90 final_cash',totals)
    put(out,'trace','setting claim category usd denied_day filed_day decision_day paid_day status60',events)
    put(out,'aging','setting group denied unfiled pending due failure paid',buckets)


def value(cost, extra):
    return -1 if extra<=0 else cost/extra


def reminders(out):
    raw = months('HF-04/inputs/bookings.csv')
    result, ledger = [], []
    for scale, case in product((1,2),('high','low','null')):
        text = 20 if case!='null' else 0
        call = {'high':50,'low':10,'null':0}[case]
        annual = []
        for m,b,bm,p,pm,z,zm in raw:
            if bm>b or pm>p or zm>z:
                raise ValueError('Misses exceed bookings')
            row = [scale*(b+p+z-bm-pm-zm),scale*zm,scale*b/2+120*(m==1),
                   scale*bm*text,scale*(b+p)*2+240*(m==1),scale*(bm+pm)*call]
            annual.append(row)
            ledger.append([scale,case,m,*row])
        baseline,lost,tc,t,cc,c = map(sum,zip(*annual))
        for budget in (2000,6000):
            result.append([f'{scale}-{case}-{budget}',baseline,lost,tc,t/100,cc,c/100,value(tc,t/100),
                           value(cc,c/100),value(cc-tc,(c-t)/100),int(tc<=budget),int(cc<=budget)])
    put(out,'HF-04','setting baseline_kept unreachable_missed text_usd text_gain call_usd call_gain text_ratio call_ratio marginal_ratio text_fits call_fits',result)
    put(out,'outreach','scale response month baseline_kept unreachable_missed text_usd text_gain_hundredths call_usd call_gain_hundredths',ledger)


def account(rows, delta, gate, share, loss, fee, cost, delay):
    if min(delta,gate,fee,cost,loss)<0 or share<=0 or max(share,loss)>1 or delay not in (0,3):
        raise ValueError('Outside contract')
    saving = sum(b-s-n*delta for m,n,b,s in rows)
    award = share*saving if saving>=gate else loss*min(0,saving)
    fees = sum(n*fee for m,n,b,s in rows)
    threshold = max(gate,(cost-fees)/share) if cost>fees else 0
    room = award+fees
    balance = trough = 20000
    path = []
    for m in range(1,16):
        spend = cost//12 if m<12 else cost-11*(cost//12) if m==12 else 0
        received = rows[m-2][1]*fee if 2<=m<=13 else 0
        paid = award if m==12+delay else 0
        trough = min(trough,balance-spend)
        balance += received+paid-spend
        trough = min(trough,balance)
        path.append([m,spend,received,paid,balance])
    assert balance==20000+room-cost
    return [saving,award,fees,room,room-cost,threshold,path[11][-1],balance-path[11][-1],trough,balance],path


def network(out):
    raw = months('VC-02/inputs/network.csv')
    totals, log = [], []
    for args in product([0,10],[50000,100000],[.5,.25],[0,.25],[0,1],[40000,60000],[3,0]):
        code = '-'.join(str(v) for v in args)
        result, history = account(raw,*args)
        totals.append([code,*result])
        log.extend([[code,*row] for row in history])
    put(out,'VC-02','setting savings_usd shared_usd fee_usd ceiling_usd net_usd savings_needed dec_cash unpaid_net lowest_cash final_cash',totals)
    put(out,'cash','setting month outlay fee shared closing',log)


def run(out):
    assert hashlib.sha256((ROOT/'protocol.md').read_bytes()).hexdigest()==(ROOT/'freeze.sha256').read_text().split()[0]
    out.mkdir(exist_ok=True,parents=True)
    claims(out)
    reminders(out)
    network(out)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--output',type=Path,default=ROOT/'results')
    run(p.parse_args().output)
