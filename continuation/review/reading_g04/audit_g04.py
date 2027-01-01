"""Read existing ledgers and published numbers only. No generated histories."""
import csv
from collections import Counter,defaultdict
from decimal import Decimal as D
import hashlib
from pathlib import Path
import re

BASE=Path(__file__).resolve().parent
PAY=BASE.parents[2]/'projects/VC-01'
NET=BASE.parents[1]/'revenue/VC-02/inputs/network.csv'
EXTRA=BASE.parents[1]/'extensions/people/results/VC-01.csv'
WINDOW=BASE.parent/'payment_windows/results'
PAIR=BASE.parent/'claims_delay/results'

def verify(ok,detail):
    if not ok:
        raise ValueError(detail)

def rows(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))

def group(path,keys):
    clusters=defaultdict(list)
    for r in rows(path):
        clusters[tuple(r[x] for x in keys)].append(r)
    return clusters

def ordinary():
    keys='plan lag share_pct outside_pct'.split()
    cash=group(PAY/'results/cash.csv',keys)
    summary=group(PAY/'results/summary.csv',keys)
    verify(len(cash)==len(summary)==28,'terms')
    hidden=[]
    for key,ledger in cash.items():
        verify(len(ledger)==16 and len(summary[key])==1,key)
        s=summary[key][0]
        ordinary_due=adjustment_due=income=0
        for month,v in enumerate(ledger,1):
            ordinary_due+=D(v['ordinary'])-D(v['ordinary_paid'])
            adjustment_due+=D(v['adj_earned'])-D(v['adj_paid'])
            income+=D(v['net_earned'])
            due=ordinary_due+adjustment_due
            verify(month==int(v['month']) and D(v['pending'])==due==30000+income-D(v['closing']),key)
            verify(ordinary_due>=0 and adjustment_due==(D(s['adjustment']) if 12<=month<13+int(key[1]) else 0),key)
            if due>0 and adjustment_due<0:
                hidden.append((key,month,ordinary_due,adjustment_due))
        verify(ordinary_due==adjustment_due==0 and income==D(s['margin']),key)
        verify(D(s['pending12'])==D(ledger[11]['pending']) and D(s['close16'])==30000+income,key)
    return hidden

def stress():
    source=rows(PAY/'months.csv')
    baseline=sum(D(r['members'])*14*(104 if int(r['process_pct'])>=90 else 96)/100 for r in source)
    visited=sum(int(r['visits']) for r in source)
    benchmark=sum(int(r['members'])*10 for r in source)
    outside=sum(int(r['outside_dollars']) for r in source)
    pairs=defaultdict(dict)
    for r in rows(EXTRA):
        dv,pay,lag,down,scale=map(int,re.findall(r'[+-]?\d+',r['setting']))
        k=dv,pay,down,scale
        verify(lag in (4,12) and lag not in pairs[k],k)
        pairs[k][lag]=r
        charge=72000+75*(visited+12*dv)
        difference=benchmark-D(outside)*scale/100
        transfer=difference*(50 if difference>0 else down)/100
        verify(transfer==D(r['settlement_usd']),k)
        verify(D(r['linked_net_usd'])+charge-transfer==baseline*pay/100,k)
        verify(D(r['visit_net_usd'])+charge==140*(visited+12*dv)*D(pay)/100,k)
        verify(30000+D(r['visit_net_usd'])==D(r['visit_m16_usd']),k)
    summary=Counter()
    for k,bylag in pairs.items():
        now,later=bylag[4],bylag[12]
        for f in ['linked_net_usd','linked_low_usd','visit_net_usd','visit_low_usd','visit_m16_usd','settlement_usd']:
            verify(now[f]==later[f],(k,f))
        adjustment=D(now['settlement_usd'])
        verify(D(now['linked_m16_usd'])==D(later['linked_m16_usd'])+adjustment==30000+D(now['linked_net_usd']),k)
        summary['later_higher' if adjustment<0 else 'later_lower' if adjustment>0 else 'equal']+=1
        summary['opposite_close_sign']+=int((D(now['linked_m16_usd'])<0)!=(D(later['linked_m16_usd'])<0))
    verify(len(pairs)==81,'extension')
    return summary

def witness():
    saved=group(PAIR/'paths.csv',('order','disclosure','endpoint'))
    choice=next(r for r in rows(PAIR/'summary.csv') if (r['order'],r['disclosure'])==('any','quarters'))
    out=[]
    for side in ('lower','upper'):
        path=saved['any','quarters',side]
        money=D(30000)
        closes=[]
        for i,r in enumerate(path,1):
            verify(r['word']==choice[side+'_word'] and i==int(r['month']) and money==D(r['opening_usd']),i)
            money+=D(r['ordinary_paid_usd'])+D(r['settlement_paid_usd'])-D(r['expense_usd'])
            verify(money==D(r['close_usd']),i)
            closes.append(money)
        verify(len(path)==16 and money==D('40131.20') and min(closes)==D(choice[side+'_minimum_usd']),side)
        out.append(closes)
    verify(out[0][2:12:3]==out[1][2:12:3] and min(out[0])<0<=min(out[1]),'paired witnesses')
    return tuple(min(c) for c in out)

def contract():
    years=rows(NET)
    initial=sum(int(r['benchmark_usd'])-int(r['service_usd']) for r in years)
    members=[int(r['members']) for r in years]
    keys='gate structure withhold_pct fee revision_usd'.split()
    months=group(WINDOW/'settlement.csv',keys)
    top=group(WINDOW/'VC-02.csv',keys)
    verify(len(months)==len(top)==288,'network settings')
    groups=defaultdict(list)
    stats=Counter()
    for k,ledger in months.items():
        gate,style,retain,f,rev=k
        gate,retain,f,rev=map(int,(gate,retain,f,rev))
        def award(amount):
            if amount<0:
                return D(amount)/4
            if amount<gate:
                return D(0)
            return D(amount-(gate if style=='excess' else 0))/2
        gross=award(initial)
        paid=gross*(100-retain)/100
        entitlement=award(initial-rev)
        reversal=max(0,paid-max(entitlement,0))
        loss=max(0,-entitlement)
        true_up=entitlement-paid
        end=20000-40000+sum(members)*f+entitlement
        pre=20000-40000+sum(members[:10])*f
        floor=min(pre,end)
        verify(len(ledger)==15 and len(top[k])==1,k)
        r=top[k][0]
        for key,val in dict(savings_usd=initial-rev,preliminary_award_usd=gross,provisional_paid_usd=paid,
                    entitlement_usd=entitlement,true_up_usd=true_up,return_usd=reversal+loss,
                    fees_usd=f*sum(members),margin_usd=end-20000,final_cash=end,lowest_cash=floor,
                    extra_opening_usd=max(0,-floor),december_cash=pre+members[10]*f+paid).items():
            verify(D(r[key])==val,(key,k))
        close=20000
        low=close
        for i,b in enumerate(ledger,1):
            expense=D(b['expense_usd'])
            fee=D(b['fee_usd'])
            settlement=D(b['settlement_usd'])
            verify(i==int(b['month']) and expense==(3333 if i<12 else 3337 if i==12 else 0),k)
            verify(fee==(f*members[i-2] if 2<=i<=13 else 0),k)
            verify(settlement==(paid if i==12 else true_up if i==15 else 0),k)
            low=min(low,close-expense)
            close=close-expense+fee+settlement
            verify(close==D(b['closing_usd']),k)
            low=min(low,close)
        verify(end==close and floor==low and (end<pre)==(entitlement< -sum(members[10:])*f),k)
        groups[gate,style,f,rev].append((retain,paid,loss+reversal,D(r['december_cash']),low))
        stats['negative_margin']+=int(end<20000)
        stats['positive_margin']+=int(end>20000)
        stats['zero_margin']+=int(end==20000)
        stats['negative_trough']+=int(low<0)
        stats['worse_at_final']+=int(end<pre)
        stats['any_return']+=int(loss+reversal>0)
        stats['downside_only']+=int(loss>0 and reversal==0)
        stats['advance_only']+=int(reversal>0 and loss==0)
        stats['both']+=int(reversal>0 and loss>0)
    for key,triple in groups.items():
        verify(sorted(a[0] for a in triple)==[0,25,100],key)
        stats['trios']+=1
        stats['return_changed']+=int(len({a[2] for a in triple})>1)
        stats['dec_sign_changed']+=int(len({a[3]<0 for a in triple})>1)
        stats['lowest_changed']+=int(len({a[4] for a in triple})>1)
    return stats

def cms():
    # CMS BPCI Advanced 2026 final technical report, Exhibit 6. Tenths of a million.
    reductions=[5507,5141,8869,856]
    transfers=[-6165,-6278,289,2]
    printed=[-657,-1137,9158,858]
    differences=[c-a-b for a,b,c in zip(reductions,transfers,printed)]
    verify(all(2*abs(x)<=3 for x in differences),'rounding')
    return (*(D(sum(x))/10 for x in [reductions,transfers,printed]),differences)

def fingerprints():
    for line in (BASE/'inputs.sha256').read_text().splitlines():
        digest,path=line.split('  ',1)
        verify(digest==hashlib.sha256((BASE/path).read_bytes()).hexdigest(),path)

if __name__=='__main__':
    fingerprints()
    cases=ordinary()
    print('Positive pending while owing',len(cases),'term-months',len(set(t[0] for t in cases)),'terms')
    print('Stress pairs',dict(stress()))
    print('Preserved witnesses',witness())
    print('Network',dict(contract()))
    print('CMS, $M components & printed total. Residuals in $0.1M',cms())
