from pathlib import Path
from fractions import Fraction as F
from itertools import product
import csv
D=Path(__file__).resolve().parent
WEIGHTS=('1','5/4','3/2','5/3','2','5/2','3')
OFFERS=('protect','commit','reserve')
DOMAINS={'wide':range(5),'narrow':range(3,5)}

def decide(weight,deposit,linked,gain,funded):
    mult=F(weight)
    def opt(k):
        can=funded and (not linked or k!='protect')
        def loss(a,b):
            day=5*(a+b)+deposit*(k=='reserve')
            night=12-gain*a-4*b
            return (day+mult*night,a+b,a,b,day,night)
        return min(loss(x,y) for x,y in product((0,1),repeat=2)
                   if (k=='reserve' or x==int(k=='commit')) and y<=can)
    return {k:opt(k) for k in OFFERS}

def build():
    actions=[]
    choices=[]
    for weight,deposit,linked in product(WEIGHTS,range(3),(0,1)):
        key=dict(weight=weight,deposit=deposit,linked=linked)
        records=[]
        for gain,funded in product(range(5),range(2)):
            best=decide(weight,deposit,linked,gain,funded)
            oracle=min(r[0] for r in best.values())
            for k,(loss,_,a,b,day,night) in best.items():
                rec=dict(**key,gain=gain,funded=funded,offer=k,first=a,second=b,day=day,
                         evening=night,loss=loss,oracle=oracle,regret=loss-oracle,optimal=int(loss==oracle))
                records.append(rec)
                actions.append(rec)
        for domain,values in DOMAINS.items():
            worst={k:max(r['regret'] for r in records if r['gain'] in values and r['offer']==k) for k in OFFERS}
            chosen=[k for k in OFFERS if worst[k]==min(worst.values())]
            choices.append(dict(**key,range=domain,**worst,minimax=min(worst.values()),choose=' '.join(chosen)))
    return actions,choices

def save(out):
    for name,vals in zip(('outcomes','contracts'),build()):
        with (out/(name+'.csv')).open('w',newline='') as file:
            w=csv.DictWriter(file,list(vals[0]),lineterminator='\n')
            w.writeheader()
            w.writerows(vals)
if __name__=='__main__':save(D)
