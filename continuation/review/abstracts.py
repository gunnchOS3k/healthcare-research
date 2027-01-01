"""Pin one result-bearing phrase per original abstract to specific fields. No draft writes."""
from pathlib import Path
import csv,json,hashlib
from decimal import Decimal as N
D=Path(__file__).resolve().parent
C=D.parent
cases={r['project']:r for r in csv.DictReader((C.parent/'registry/cases.csv').open())}
out=[['project','document','section','line','reported_token','calculation','unrounded','ledger','csv_lines','digest','limit']]
def check(k,f,token,what,select,op,limit):
    t=cases[k];p=C.parent/'projects'/k
    src=p/'results'/(f+'.csv')
    text=(p/(t['draft']+'.md')).read_text().splitlines()
    line=next((j+1 for j,s in enumerate(text[:17]) if token in s),None)
    assert line,(k,token)
    data=[(i,r) for i,r in enumerate(csv.DictReader(src.open()),2) if select(r)]
    v=N(str(op([r for i,r in data])))
    expected=N(token.replace(',','').replace('$','').replace('%',''))
    assert v.quantize(expected)==expected,(k,v,expected)
    out.append([k,t['draft'],'Abstract',line,token,what,str(v),f'projects/{k}/results/{f}.csv',' '.join(str(i) for i,r in data),hashlib.sha256(src.read_bytes()).hexdigest(),limit])
def where(**kv):return lambda r:all(r[k]==str(v) for k,v in kv.items())
def val(key):
    def get(rows):
        assert len(rows)==1,rows[:1]
        return N(rows[0][key])
    return get
check('HA-01','case_mix','11.81','Negative bay minus intake mean, minutes',where(stay_scale=1,demand='usual'),lambda r:-val('difference_min')(r),'Model contrast. Check day-level interval separately.')
check('HF-01','decisions','18,610.60','Five-year subscription NPV, USD',where(scenario='base',option='subscribe'),val('npv_usd'),'Synthetic contract and cash conversion.')
check('HW-01','cohorts_summary','2.6','Pooled voluntary exit percentage point difference',where(unit='Pooled'),lambda a:val('exit_pct')([r for r in a if r['weekly_overtime']=='5+'])-val('exit_pct')([r for r in a if r['weekly_overtime']=='0-4']),'No burnout or causal attribution.')
check('HQ-05','phases','95%','Prompt completion percentage',where(phase='prompt'),lambda a:100*val('complete')(a)/val('eligible')(a),'QI01 only. Completeness differs from accuracy.')
check('DH-01','summary','3,150','Active work seconds under burst, width 1, setup 45',where(pattern='burst',threshold_pct=95,width_min=1,setup_sec=45),val('work_sec'),'Synthetic setup burden.')
check('PH-01','areas','18,435','Sum three Indiana counties, no vehicle',lambda r:r['geography'].endswith(', Indiana'),lambda a:sum(int(r['no_vehicle']) for r in a),'Survey point estimates, exclude Chicago.')
check('AI-01','summary','3.575','Matching mean absolute arrivals error per area-day',where(group='all',model='neighbors3'),val('mae'),'Does not show subgroup performance.')
check('HW-02','summary','14.53','West middle roster combined minutes',where(department='West',scenario='base',roster='middle',role='both'),val('mean_wait_min'),'Check other units and payroll separately.')
check('SC-01','policies','98.94%','Split pooled fill percentage',where(budget_usd=12000,shock='independent',point=90,source='split'),val('fill_pct'),'Assumes independent supplier delays.')
check('HI-05','roundtrip','48','Matched reference windows',where(matched='True'),len,'Clean path only. New receiver defect in separate extension.')
check('CP-02','decisions','3,055','Additional modeled households without a vehicle',where(budget_usd=60000,objective='per_10k',window='day',cutoff_min=30,plan='B'),val('added_no_vehicle'),'Fictional destinations. No observed reach.')
check('EX-01','decisions','20.20','Usual demand with 15-minute reset, minutes saved',where(demand='usual',reset_min=15),val('saved_min'),'Assumes shared staffing.')
check('WR-01','stability','25%','Worst angular x RMS change, percent',where(motion='cycle',channel='gyro',frame='quarter',loss='intact',feature='x_rms'),val('worst_pct'),'One synthetic trace only.')
check('HI-03','quality','36','Releases by row count in combined fault case',where(scenario='clock+gap+copy+unit',rule='rows',minimum=8),val('released'),'Does not check all four mechanisms.')
check('PH-02','regions','65','Above both local gaps, tracts',where(area='Region'),val('point_above'),'Marginal rates and fixed benchmarks only.')
check('OR-01','frontier','252','Cancelled cases, one bed and buffer 15',where(pairing='linked',beds=1,buffer=15),val('cancelled'),'Check optimality and overtime separately.')
check('VC-01','summary','10,131.20','Annual linked margin, USD',where(plan='linked',lag=3,share_pct=50,outside_pct=100),val('margin'),'Earnings differ from cash at month 12.')
check('RA-02','decisions','785,000','Budget-only nominal award USD',where(budget_usd=130000,monthly_hours=84,files='timely',policy='budget'),val('award_usd'),'Not the realized value of a feasible schedule.')
assert len(out)==19
with (D/'abstract_checks.csv').open('w',newline='') as f:csv.writer(f,lineterminator='\n').writerows(out)
print('18 numerical anchors checked, complete claim review pending')
