"""Illustrative boundary tests, no legal, clinical, payment or eligibility decisions."""
import csv,itertools,sys,math
from pathlib import Path
D=Path(__file__).resolve().parent
def read(k):
    file,=(D/k/'inputs').glob('*.csv')
    with file.open() as f:a=list(csv.DictReader(f))
    if not a or len({list(x.values())[0] for x in a})!=len(a):raise ValueError('empty or duplicate key')
    for row in a:
        if any(v in ('',None) and name!='reported_pct' for name,v in row.items()):raise ValueError('missing input')
    return a
def table(out,k,columns,rows):
    with (out/(k+'.csv')).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(('setting '+columns).split());w.writerows(rows)
def balance(a,share,cap,mode):
    net=[int(x['cost'])-int(x['allowance']) for x in a]
    charge=lambda x:min(cap,max(0,x)*share/100)
    transfer=sum(map(charge,net)) if mode=='case' else charge(sum(net))
    return sum(net)-transfer,transfer,transfer-sum(net)
def journey(a,bias):
    km=int(a['km_one_way'])+bias
    n=int(a['same_week_returns'])
    if km<=0 or n<=0:raise ValueError('route')
    return km,2*km*n,int(km>=100 or (n>1 and 2*km*n>=200)),int(km>100)
def churn(x):
    n,e,u=(int(x[c]) for c in ['start','confirmed_exit','unknown'])
    if n<=0 or min(e,u)<0 or e+u>n:raise ValueError('headcount')
    return 100*(n-e-u)/n,100*(n-e)/n
def finance(a,denial,fee,lag):
    m=0;paid=0;spend=0;balance=0;low=0;pending=0;trace=[]
    for x in a:
        m+=1;n=int(x['visits']);reimb=n*(100-denial)//100
        paid+=reimb;cost=2400+n*12;spend+=cost
        cash=pending if lag else reimb*fee
        pending=lag*reimb*fee
        balance+=cash-cost;low=min(low,balance)
        trace.append((m,n,reimb,cost,cash,balance,pending))
    if spend+balance+pending!=paid*fee:raise ValueError('lost revenue')
    return [paid,spend,math.ceil(100*spend/paid)/100 if paid else 'undefined',balance,pending,low,balance+pending],trace
def main(out):
    out.mkdir(exist_ok=True,parents=True)
    a=read('GH-01');target={'US-B':['Medicare','practice','clinic'],'FI-county':['state','county','clinic']}
    b=[]
    for x,scope in itertools.product(a,['base','include capital']):
        t=target.get(x['system'])
        if scope!='base' and x['system']=='FI-capital':t=['state','city','clinic']
        defects=[int(x[f]!=y) for f,y in zip(['financing','organizer','schedule'],t)] if t else [0]*3
        b.append([x['case']+' '+scope,sum(defects),int(t is None),*defects])
    table(out,'GH-01','mismatches unresolved financing_gap organizer_gap desk_gap',b)
    a=read('GH-02')
    table(out,'GH-02','provider_net_cost payer_extra margin',[(f'{mode} share {s} cap {c}',*balance(a,s,c,mode)) for mode,s,c in itertools.product(['case','portfolio'],[0,50,100],[0,30,150])])
    ref,*others=read('GH-03');b=[]
    for x in others:
        dif=[int(x[f]!=ref[f]) for f in ['year','action','frame','boundary']]
        missing=not x['reported_pct']
        for gate in ['year-only','all-fields']:
            screened=sum(dif if gate=='all-fields' else dif[:1])
            b.append([x['id']+' '+gate,sum(dif),int(missing),int(not screened and not missing),int(not screened and not missing and sum(dif)>0),*dif])
    table(out,'GH-03','differences missing would_compare false_alignment year_gap action_gap frame_gap boundary_gap',b)
    b=[]
    for x,d in itertools.product(read('GH-04'),[0,-1,1]):
        km,total,nsw,wa=journey(x,d)
        b.append((f"{x['id']} offset {d}",nsw-wa,km,total,nsw,wa))
    table(out,'GH-04','flag_difference one_way_km week_km NSW_screen WA_screen',b)
    b=[]
    for x,j,check in itertools.product(read('HP-01'),['US','UK'],['one','full']):
        primary='treatment_checked' if j=='US' else 'service_checked'
        absent=int(x[primary]=='0')
        full=absent+int(x['channel_checked']=='0')+int(x['notice']=='offer' and x['promotion_reviewed']=='0')
        b.append((f"{x['id']} {j} {check}",full if check=='full' else absent,int(full>0 and absent==0 and check=='one'),int(full>0)))
    table(out,'HP-01','gaps_reported missed_hold hold_in_full_review',b)
    a=read('HP-04');b=[];log=[]
    for d,f,l in itertools.product([0,20,35,100],[30,45,60],[0,1]):
        k=f'denial {d} fee {f} lag {l}'
        vals,trace=finance(a,d,f,l);b.append([k,*vals]);log.extend((k,*r) for r in trace)
    table(out,'HP-04','paid total_cost_usd fee_floor_usd closing_usd pending_usd lowest_usd final_usd',b)
    table(out,'payments','month visits paid cost_usd received_usd closing_usd pending_usd',log)
    x,*others=read('GH-05');lo,hi=churn(x);b=[]
    for y in others:
        bad=sum(y[c]!=x[c] for c in ['role','months','event']);l,h=churn(y)
        b.append([x['id']+' vs '+y['id'],bad,round(l,4),round(h,4),'hold' if bad else ('lower' if h<lo else 'higher' if l>hi else 'unresolved')])
    table(out,'GH-05','definition_gaps lower_pct upper_pct order_vs_x',b)
if __name__=='__main__':main(Path(sys.argv[1]) if len(sys.argv)>1 else D/'results')
