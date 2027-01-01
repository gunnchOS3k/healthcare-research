"""VC-02. Dollar inputs, integer cent accounting, separate from other pilots."""
import itertools
from common import months,read,check,save

KEY = 'gate structure withhold_pct fee revision_usd '
REVISIONS = (-10000,0,1,10000,10001,40000,40001,120000)


def inputs():
    return months('VC-02/inputs/network.csv')


def entitlement(saving,gate,structure,up=50,down=25):
    # A dollar amount times a whole percentage equals cents.
    if gate<0 or structure not in ('whole','excess') or not 0<up<=100 or not 0<=down<=100:
        raise ValueError('Invalid threshold')
    if saving<0:
        return saving*down
    return up*(saving-(gate if structure=='excess' else 0)) if saving>=gate else 0


def threshold(cost,fees,gate,structure,up=50):
    if fees>=cost:
        return 0
    need = ((cost-fees)*100+up-1)//up
    return max(need,gate) if structure=='whole' else gate+need


def cash(data,fee,annual,month12,month15):
    rows = []
    balance = low = 2000000
    for m in range(1,16):
        expense = (annual//12 + (annual%12 if m==12 else 0))*100 if m<=12 else 0
        received = data[m-2][1]*fee*100 if 2<=m<=13 else 0
        settlement = month12 if m==12 else month15 if m==15 else 0
        balance -= expense
        low = min(low,balance)
        balance += received+settlement
        low = min(low,balance)
        rows.append((m,expense,received,settlement,balance))
    return rows,low


def controls(data):
    prior = read('results/VC-02.csv')
    logs = {(x['setting'],int(x['month'])):x for x in read('results/cash.csv')}
    result = []
    for x in prior:
        tag = x['setting']
        delta,gate,up,down,fee,cost,delay = map(float,tag.split('-'))
        gate,fee,cost,up,down = int(gate),int(fee),int(cost),int(100*up),int(100*down)
        saving = sum(b-s-n*int(delta) for m,n,b,s in data)
        award = entitlement(saving,gate,'whole',up,down)
        fees = sum(n*fee for m,n,b,s in data)
        rows,low = cash(data,fee,cost,award if delay==0 else 0,award if delay==3 else 0)
        for m,*rest in rows:
            check(list(logs.pop((tag,m)).values())[2:],[v/100 for v in rest])
        net = fees+award/100-cost
        need = threshold(cost,fees,gate,'whole',up)
        values = (saving,award/100,fees,net+cost,net,need,rows[11][4]/100,
                  (rows[-1][4]-rows[11][4])/100,low/100,rows[-1][4]/100)
        check(list(x.values())[1:],values)
        result.append((tag,*values))
    if logs or len(result)!=128:
        raise ArithmeticError('Network controls')
    return result


def run(out,data):
    initial = sum(b-s for _,_,b,s in data)
    cases,history = [],[]
    for key in itertools.product((50000,90000,100000),('whole','excess'),(0,25,100),
                                 (0,1),REVISIONS):
        gate,mode,held,fee,delta = key
        fees = sum(n*fee for m,n,b,s in data)
        original = entitlement(initial,gate,mode)
        provisional = original*(100-held)//100
        final = entitlement(initial-delta,gate,mode)
        true_up = final-provisional
        rows,low = cash(data,fee,40000,provisional,true_up)
        need = threshold(40000,fees,gate,mode)
        feasible = final+fees*100
        net = feasible-4000000
        if rows[-1][4]!=2000000+net:
            raise ArithmeticError('Cash mismatch')
        cases.append((*key,initial-delta,original/100,provisional/100,final/100,true_up/100,
                      max(0,-true_up)/100,fees,feasible/100,net/100,need,initial-need,rows[11][-1]/100,
                      low/100,max(0,-low)/100,rows[-1][-1]/100))
        history.extend((*key,m,*(x/100 for x in values)) for m,*values in rows)
    save(out,'VC-02.csv',KEY+'savings_usd preliminary_award_usd provisional_paid_usd '
         'entitlement_usd true_up_usd return_usd fees_usd ceiling_usd margin_usd savings_needed '
         'revision_headroom_usd december_cash lowest_cash extra_opening_usd final_cash',cases)
    save(out,'settlement.csv',KEY+'month expense_usd fee_usd settlement_usd closing_usd',history)
