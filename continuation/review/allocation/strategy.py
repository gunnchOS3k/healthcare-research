"""Annual gate accounting. The exercise unit is one thousand hypothetical USD."""
from itertools import product
from common import source, confirm, put

MULTIPLE = {'Legacy':0,'Run':0,'Buffer':1,'Bridge':2}


def ledger(base,dip,timing,rule):
    phases = source('HS-01','phases')
    if timing not in ('early','late','level') or dip<0 or dip>base or dip%2:
        raise ValueError('Receipt assumptions')
    loss = {'early':[0,dip,dip,0,0],'late':[0,0,0,dip,dip],'level':[0]+[dip//2]*4}
    balance,prior = 0,0
    dates = [0,0,0]
    for year,receipt in enumerate([base-c for c in loss[timing]]+[0,0],1):
        opening = balance
        available = balance+receipt-prior
        purchase = gate = capital = gap = pending = 0
        obligation = prior
        state = 'stress' if year>5 else 'complete'
        if year<=5 and 0 in dates:
            idx = dates.index(0)
            pending = idx+1
            price = int(phases[idx]['capital_kusd'])
            annual = int(phases[idx]['annual_kusd']) if rule!='Legacy' else 0
            gate = price+20+MULTIPLE[rule]*(prior+annual)
            gap = max(0,gate-available)
            state = 'defer'
            if gap==0:
                purchase = pending
                dates[idx] = year
                capital = price
                obligation += annual
                state = 'fund'
        balance = available-capital
        yield (year,opening,receipt,prior,gate,purchase,capital,balance,obligation,
               pending,available,gap,state,max(0,20-balance))
        prior = obligation


def summary(rows):
    years = [0,0,0]
    for row in rows[:5]:
        if row[5]:
            years[row[5]-1] = row[0]
    return (sum(y>0 for y in years),*years,rows[4][7],sum(r[7]<20 for r in rows[:5]),rows[4][8])


def control():
    old,years = [],[]
    for base,dip,rule in product((60,40,85),(30,0,40),('Legacy','Run','Buffer')):
        label = f'Free {base} dip {dip} rule {rule}'
        rows = list(ledger(base,dip,'early',rule))
        years.extend((label,*r[:9]) for r in rows[:5])
        old.append((label,*summary(rows)))
    return [confirm('annual',years),confirm('HS-01',old)]


def boundary(close,annual):
    if close<20:
        return 0,5,close
    if annual<=0:
        return None,None,None
    years = (close-20)//annual
    return years,6+years,close-(years+1)*annual


def run(out):
    plans,records = [],[]
    for key in product((40,60,85),(30,40),('early','level','late'),('Run','Buffer','Bridge')):
        years = list(ledger(*key))
        records.extend((*key,*r) for r in years)
        plans.append((*key,*summary(years),sum(r[2] for r in years),years[5][7],years[6][7],
                      max(r[-1] for r in years[5:]),sum(r[-1]>0 for r in years[5:]),*boundary(years[4][7],years[4][8])))
    prefix = 'base_kusd dip_kusd timing policy '
    put(out,'HS-01',prefix+'funded desk_year training_year evening_year close5_kusd breaches5 annual_kusd '
        'receipts_kusd close6_kusd close7_kusd bridge_gap_kusd stress_breaches full_years first_breach breach_close_kusd',plans)
    put(out,'ledger',prefix+'year opening receipt recurring trigger funded capital close next_annual pending '
        'before_capital restart_gap action reserve_gap',records)
