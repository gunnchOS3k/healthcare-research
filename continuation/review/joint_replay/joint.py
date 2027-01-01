"""Integer cross-tabulation bounds and keyed screens, with all qualifications retained."""
import csv
from itertools import combinations, product
from pathlib import Path
from evidence import (HERE, LAB, FACTORS, DURATIONS, RULES, FAULT, CLEAN, need, read, freeze,
                      alarm_observations, alarm_checks, payroll_inputs, payroll_checks)


def overlaps(n,a,b):
    need(all(type(v) is int for v in (n,a,b)) and n>0 and 0<=a<=n and 0<=b<=n,'inadmissible counts')
    return range(max(0,a+b-n),min(a,b)+1)


def verdict(outcomes):
    flags=set(outcomes)
    need(flags and flags<={True,False},'empty evidence')
    return 'unresolved' if len(flags)==2 else ('forced pass' if True in flags else 'forced fail')


def budget_rule(a,b,x,limit):
    need(a>0,'missing breach denominator')
    return 4*(a-x)>=a and b-x<=limit


def budget_study(daily,saved):
    data,controls=payroll_checks(daily,saved)
    lines=[]
    witnesses=[]
    for f,d in product(FACTORS,DURATIONS):
        groups={p:{i for i in range(100) if data[f,d,p,i]['over']} for p in ('bay','reset')}
        a,b=map(len,groups.values())
        both=len(set.intersection(*groups.values()))
        options=overlaps(100,a,b)
        need(both in options,'paired budget outside margins')
        for limit in (5,0,10):
            controls_first=dict(factor=f,reset_min=d,new_limit=limit)
            passing=[]
            for x in options:
                result=budget_rule(a,b,x,limit)
                witnesses.append(dict(**controls_first,both=x,bay_only=a-x,reset_only=b-x,
                                      neither=100-a-b+x,pass_screen=int(result),matches_keyed=int(x==both)))
                if result:
                    passing.append(x)
            lines.append(dict(**controls_first,days=100,bay_over=a,reset_over=b,both_min=min(options),
                              both_max=max(options),pass_min=min(passing,default=''),pass_max=max(passing,default=''),
                              margins=verdict(x in passing for x in options),both_actual=both,restored=a-both,
                              restored_den=a,new=b-both,new_den=100,matched='pass' if both in passing else 'fail'))
    return controls,lines,witnesses


def intervals(margin,rule_a,rule_b,group,mode):
    """A separate contingency table per class. Sum interval endpoints across transforms."""
    broken=group=='faulty'
    variants=FAULT if broken else CLEAN
    column='missed' if broken else 'false_alarms'
    lo=hi=0
    for v in (('all',) if mode=='pooled' else variants):
        a=margin[rule_a+' '+v]
        b=margin[rule_b+' '+v]
        need(a[group]==b[group]==(48*len(variants) if v=='all' else 48),'wrong class denominator')
        opts=overlaps(a[group],a[column],b[column])
        lo+=min(opts)
        hi+=max(opts)
    return range(lo,hi+1)


def conditions(disagreements,both_missed,both_false,review_den,false_den):
    # Common denominator of the two review fractions is the full 336 windows.
    return (disagreements*review_den<=336,both_missed==0,both_false*false_den<=144)


def alarm_study(events,saved):
    keys,controls=alarm_checks(events,saved)
    margin={r['setting']:r for r in controls}
    trials=list(keys.values())
    lines=[]
    witnesses=[]
    for a,b in combinations(RULES,2):
        missed=sum(r['faulty'] and not(r[a] or r[b]) for r in trials)
        false=sum(not r['faulty'] and r[a] and r[b] for r in trials)
        review=sum(r[a]!=r[b] for r in trials)
        total=sum(margin[k+' all'][field] for k in (a,b) for field in ('missed','false_alarms'))
        need(total-2*(missed+false)==review,'joint alarm accounting')
        for mode in ('pooled','by variant'):
            m=intervals(margin,a,b,'faulty',mode)
            f=intervals(margin,a,b,'clean',mode)
            need(missed in m and false in f,'paired outcomes outside disclosure bounds')
            for rev_den,fp_den in ((8,3),(8,4),(3,3)):
                params=dict(rule_a=a,rule_b=b,review_fraction=f'1/{rev_den}',
                            false_fraction=f'1/{fp_den}',evidence=mode)
                flags=[]
                for x,y in product(m,f):
                    disagree=total-2*(x+y)
                    tests=conditions(disagree,x,y,rev_den,fp_den)
                    flags.append(tests)
                    witnesses.append(dict(**params,shared_misses=x,shared_false=y,review=disagree,
                                          pass_screen=int(all(tests)),matches_keyed=int((x,y)==(missed,false))))
                aggregate=verdict(all(row) for row in flags)
                separate=all(any(col) for col in zip(*flags))
                actual=all(conditions(review,missed,false,rev_den,fp_den))
                lines.append(dict(**params,faulty=192,clean=144,total=336,review_max_allowed=336//rev_den,
                                  shared_false_max_allowed=144//fp_den,shared_misses_max_allowed=0,
                                  min_review=total-2*(max(m)+max(f)),max_review=total-2*(min(m)+min(f)),
                                  min_shared_miss=min(m),max_shared_miss=max(m),
                                  min_shared_false=min(f),max_shared_false=max(f),
                                  separately_possible=int(separate),joint=aggregate,review_actual=review,
                                  shared_miss_actual=missed,shared_false_actual=false,
                                  matched='pass' if actual else 'fail'))
    return controls,lines,witnesses


def calculate():
    freeze()
    # No files are emitted before both sets pass source and denominator checks.
    daily=payroll_inputs()
    alerts=alarm_observations()
    dc,d,dcells=budget_study(daily,read(LAB/'EX-01/comparison.csv'))
    ac,a,acells=alarm_study(alerts,read(LAB/'HI-03/comparison.csv'))
    # Store daily continuous values only after checking unrounded exposure.
    daily=[dict(r,mean_wait_min=f"{r['mean_wait_min']:.9f}",overtime_usd=f"{r['overtime_usd']:.9f}")
           for r in daily]
    return {'EX-01':d,'HI-03':a,'budget_tables':dcells,'error_tables':acells,
            'days':daily,'alerts':alerts,'payroll_controls':dc,'receiver_controls':ac}


def export(folder):
    data=calculate()
    folder.mkdir(exist_ok=True)
    for name,records in data.items():
        with (folder/(name+'.csv')).open('w',encoding='utf8',newline='') as f:
            out=csv.DictWriter(f,fieldnames=list(records[0]),lineterminator='\n')
            out.writeheader()
            out.writerows(records)
    return {k:len(rows) for k,rows in data.items()}


if __name__=='__main__':
    print(export(HERE/'results'))
