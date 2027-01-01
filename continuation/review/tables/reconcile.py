"""Reconstruct the numeric content of specified tables, leaving original documents untouched."""
import csv, re, hashlib, io, sys
from decimal import Decimal as N
from pathlib import Path
from functools import lru_cache
D=Path(__file__).resolve().parent
R=D.parents[2]
def lines(p):
    with p.open() as f:return list(csv.DictReader(f))
cases={r['project']:r['draft'] for r in lines(R/'registry/cases.csv')}
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
@lru_cache(None)
def src(k,f):
    p=R/'projects'/k/'results'/(f+'.csv')
    return lines(p),str(p.relative_to(R)),digest(p)
def subset(f,**kw):
    data,fn,h=src(k,f)
    a=[(i,r) for i,r in enumerate(data,2) if all(r[x]==str(y) for x,y in kw.items())]
    assert a,(k,f,kw)
    return a
def lookup(f,fields,**kw):
    (i,r),=subset(f,**kw)
    return [(f,str(i),field,r[field]) for field in fields.split()]
def aggregate(f,field,op,**kw):
    a=subset(f,**kw)
    return [(f,' '.join(str(i) for i,r in a),field,str(op([r for i,r in a])))]
def total(items,field):return sum(r[field]=='True' for r in items)
@lru_cache(None)
def original(k):
    p=R/'projects'/k/(cases[k]+'.md')
    return p.read_text().splitlines(),digest(p)
def row(j):return [x.strip() for x in original(k)[0][j-1].strip('|').split('|')]
log=[['project','document','md_sha256','md_line','md_column','printed','source','source_sha256','csv_lines','field_or_operation','reference','difference_printed_minus_reference','tolerance','verdict']]
def verify(j,columns,checks):
    cells=row(j);tokens=[]
    for c in columns:
        s=cells[c-1].replace('−','-').replace('$','').replace(',','')
        tokens.extend((c,t) for t in re.findall(r'[+-]?\d+(?:\.\d+)?',s))
    assert len(tokens)==len(checks),(k,j,tokens,checks)
    for (c,t),(f,i,key,v) in zip(tokens,checks):
        _,path,h=src(k,f)
        ref=N(v);printed=N(t);delta=printed-ref
        tol=N(0) if '.' not in t else (N(1).scaleb(printed.as_tuple().exponent)+(N(1).scaleb(ref.as_tuple().exponent) if '.' in v and ref.as_tuple().exponent<printed.as_tuple().exponent else 0))/2
        log.append([k,cases[k],original(k)[1],j,c,t,path,h,i,key,v,str(delta),str(tol),'agreement' if abs(delta)<=tol else 'review'])
k='HA-01'
for j in range(37,41):
    verify(j,[3,4,5,6],lookup('case_mix','intake_total_min bay_total_min difference_min lower_min upper_min better_days days',stay_scale='1' if row(j)[0]=='30–90 min' else '0.500000',demand=row(j)[1].lower()))
for j in range(52,55):
    get=lambda f,x:lookup(f,x,demand='usual',stay_pct=row(j)[0][:-1])
    verify(j,[2,3,4,5],get('frontier','difference_min')+get('recheck','difference_min')+get('frontier','bay_long_pct intake_long_pct'))
k='HF-01'
for j,sc in enumerate('base slow_adoption low_conversion high_conversion no_cash_savings capital_relief operating_freeze'.split(),64):
    assert subset('decisions',scenario=sc,preferred='True')[0][1]['option']==row(j)[1].lower()
    verify(j,[3,4],sum((lookup('decisions','npv_usd',scenario=sc,option=o) for o in ('subscribe','purchase')),[]))
for j,cap,op in [(79,70000,35000),(80,88000,30000),(80,88000,35000),(80,90000,30000),(80,90000,35000)]:
    verify(j,[2,3],sum((lookup('switches','break_even_pct first_positive_grid_pct',uptake=u,capital_limit=cap,annual_operating_limit=op) for u in ['expected','slow']),[]))
for j,(year,field) in enumerate([(0,'capital_usd'),(2,'operating_usd'),(None,None),(1,'operating_usd')],35):
    if field: verify(j,[2,3],sum((lookup('budget',field,scenario='base',option=o,year=year) for o in ('subscribe','purchase')),[]))
    else:verify(j,[2,3],sum((aggregate('budget','year 1 operating - year 2 operating',lambda a:N(a[1]['operating_usd'])-N(a[2]['operating_usd']),scenario='base',option=o) for o in ('subscribe','purchase')),[]))
k='HW-01'
for j,b in [(35,'0-4'),(36,'5+')]:
    get=lambda u,s:lookup('cohorts_summary',s,unit=u,weekly_overtime=b)
    verify(j,range(2,8),get('North','exits staff')+get('South','exits staff')+get('Pooled','exits staff respondents staff yes respondents low_pct high_pct'))
for j in range(42,45):
    agg=lambda label,op:aggregate('exit_grid',label,op,within_pp=j-43)
    verify(j,[2,3,4],agg('min gap',lambda a:min(N(r['difference_pp']) for r in a))+agg('max gap',lambda a:max(N(r['difference_pp']) for r in a))+agg('sum reversal',lambda a:total(a,'reversal'))+agg('rows',len)+agg('ties',lambda a:sum(N(r['difference_pp'])==0 for r in a)))
k='HQ-05'
phases=['baseline','prompt','revised','followup']
for j,s in enumerate(phases,37):
    get=lambda x:lookup('phases',x,phase=s)
    verify(j,[2,3,4,5],get('complete eligible complete_pct')+aggregate('phases','mean_min × eligible',lambda a:N(a[0]['mean_min'])*N(a[0]['eligible']),phase=s)+get('mean_min'))
for j,f in enumerate(('thresholds','omissions','audit_sensitivity'),46):
    verify(j,[2,3,4],sum((aggregate(f,'sum meets_both',lambda a:total(a,'meets_both'),phase=s)+aggregate(f,'rows',len,phase=s) for s in phases[1:]),[]))
k='DH-01'
for j in range(67,73):
    verify(j,range(3,8),lookup('summary','reviews work_sec mean_lag_sec worst_hold_sec breach_pct',pattern=row(j)[0].lower(),width_min=row(j)[1],threshold_pct=95,setup_sec=45))
k='PH-01'
for j in range(45,49):
    site=next(r['geography'] for r in src(k,'areas')[0] if r['geography'].lower().startswith(row(j)[0].lower()))
    verify(j,range(2,6),lookup('areas','households no_vehicle no_vehicle_moe no_vehicle_pct moe_pp standardized_pct',geography=site))
for j in range(56,59):
    verify(j,range(2,7),lookup('scenarios','eligible_tracts households household_coverage_pct no_vehicle no_vehicle_coverage_pct',mode=row(j)[0].split(',')[0].lower(),wait_min=10*(j-56),cutoff_min=30))
k='AI-01'
modes='lag7 mean7 weekday4 neighbors3'.split()
for j,m in enumerate(modes,41):
    get=lambda g,x:lookup('summary',x,group=g,model=m)
    verify(j,range(2,7),get('all','mae under_days days shortfall')+get('low','shortfall_pct')+get('high','shortfall_pct'))
for j in range(50,54):
    verify(j,range(2,6),sum((lookup('windows','mae',group='all',model=m,window=row(j)[0]) for m in modes),[]))
k='HW-02'
for j in range(52,58):
    name=row(j)[0]
    verify(j,range(2,6),sum((lookup('summary','mean_wait_min overtime_usd',department=dept,scenario='base',roster=name if 'focus' in name else name.lower(),role='both') for dept in ['West','East']),[]))
k='SC-01'
for j in range(45,53):
    s,n=row(j)[1].lower().split()
    verify(j,[3,4,5],lookup('policies','fill_pct mean_shortage_days mean_holding_usd',shock=row(j)[0].lower(),source=s,point=n,budget_usd=12000))
k='HI-05'
for j,path in enumerate(('AA','AB','BA','BB'),67):
    agg=lambda name,op:aggregate('roundtrip',name,op,path=path)
    verify(j,range(2,7),agg('rows',len)+sum((agg('state '+s,lambda a:sum(r['state']==s for r in a)) for s in ['positive','zero','missing']),[])+agg('sum matched',lambda a:total(a,'matched')))
trials=[r['trial'] for i,r in subset('mutations',path='AA')]
offset=0
for j,n in enumerate([2,2,3,2,2,4,2,2],78):
    group=trials[offset:offset+n];offset+=n
    picked=[(i,r) for i,r in subset('mutations') if r['trial'] in group]
    assert len({r['path'] for i,r in picked})==4 and len(picked)==4*n
    assert all(r['outcome']==r['expected']==('match' if j==78 else 'mismatch' if j==85 else 'reject') for i,r in picked)
    verify(j,[2,3],[('mutations',' '.join(str(i) for i,r in picked),a,str(b)) for a,b in [('distinct trials',len({r['trial'] for i,r in picked})),('cases',len(picked))]])
assert offset==len(trials)
k='CP-02'
for j in range(43,47):
    verify(j,[2,3,4,5],lookup('plans','cost_usd added_no_vehicle per_10k floor_pct',window='day',cutoff_min=30,plan=row(j)[0]))
k='EX-01'
for j,plan in enumerate(['base','intake','bay','reset'],43):
    get=lambda m,x:lookup('summary',x,demand='usual',reset_min=15,model=m,plan=plan)
    verify(j,[2,3,4,5],get('split','payroll_usd wait_min')+get('linked','wait_min overrun_min'))
for j in range(54,60):
    args=dict(demand=row(j)[0].lower(),reset_min=row(j)[1])
    verify(j,[5,6,7],lookup('decisions','saved_min paired_se lower_days',**args)+lookup('summary','days',model='linked',plan='base',**args))
k='WR-01'
for j,feat in enumerate(['x_rms','vector_rms','peak','step_rms'],61):
    verify(j,range(2,6),sum((lookup('stability','median_pct worst_pct',motion='pulse',channel='gyro',frame='quarter',loss=s,feature=feat) for s in ['scattered','burst']),[]))
k='HI-03'
for j,rule in enumerate(['rows','strict','reconcile'],58):
    verify(j,range(2,6),lookup('quality','released correct_release false_release false_hold',scenario='clock+gap+copy+unit',rule=rule,minimum=8))
k='PH-02'
for j in range(55,59):
    verify(j,range(2,7),lookup('regions','included households broadband_pct device_pct point_above',area=row(j)[0]))
for j in range(70,73):
    verify(j,range(2,6),sum((lookup('sensitivity','joint_point',size=row(j)[0],view=v,rule=r) for v,r in [('point','broadband'),('point','device'),('lower','joint'),('upper','joint')]),[]))
k='OR-01'
for j in range(57,66):
    verify(j,[3,4,5],lookup('frontier','cancelled overtime score60',pairing='linked',beds=row(j)[0],buffer=row(j)[1]))
k='VC-01'
for j,lag in enumerate([1,0,1,3],61):
    verify(j,range(2,6),lookup('summary','margin close12 pending12 low_cash',plan='visit' if j==61 else 'linked',lag=lag,share_pct=0 if j==61 else 50,outside_pct=100))
for j in range(74,77):
    verify(j,[2,3,4],lookup('summary','adjustment margin close16',plan='linked',lag=3,share_pct=50,outside_pct=row(j)[0][:-1]))
k='RA-02'
for j in range(45,51):
    filters=dict(budget_usd=130000,monthly_hours=84,files=row(j)[0].lower(),policy=row(j)[1].lower())
    assert row(j)[2]==subset('decisions',**filters)[0][1]['plan']
    verify(j,range(4,8),lookup('decisions','eligible award_usd missed retained_usd',**filters))
    if filters['policy']=='calendar':verify(58+(j==50),range(2,7),lookup('decisions','m1 m2 m3 internal_usd priorities',**filters))
def serialize(rows):
    out=io.StringIO();csv.writer(out,lineterminator='\n').writerows(rows);return out.getvalue()
found={(r[1],int(r[3])) for r in log[1:]}
errors=[a for a in log[1:] if a[-1]=='review']
assert {r[0] for r in log[1:]}==set(cases)
print(len(log)-1,'checks',len(found),'lines',len(errors),'differences')
for r in errors[:20]:print(r[0],r[3:6],r[9:12])
inv=[['candidate','draft','line','review_class','automated_comparisons','remaining_review']]
for r in lines(D.parent/'number_inventory.csv'):
    doc=r['draft'];j=int(r['line']);s=(R/r['original_path']).read_text().splitlines();t=s[j-1]
    count=sum(1 for a in log[1:] if a[1]==doc and a[3]==j)
    if count:
        kind='table, selected numeric fields'
        task='Resolve reported differences. Verify labels, scope, denominators, units and any unchecked cells.'
    elif any(q.lower().startswith('## references') for q in s[:j]):
        kind='references';task='Check citation metadata, licenses, corrections and support.'
    elif t.startswith('|'):kind='other table material';task='Verify assumptions, inputs, units and definitions.'
    elif t.startswith('#'):kind='heading';task='Verify identifier and any numeric qualifier.'
    elif t.startswith('Table '):kind='caption';task='Verify population, path and cross-reference.'
    else:kind='narrative or cross-reference';task='Separate results, inputs, years and links. Verify each claim from the cited records.'
    inv.append([r['paper'],doc,j,kind,count,task])
assert len(inv)==491 and sum(x[4] for x in inv[1:])==len(log)-1
for name,rows in [('numeric.csv',log),('queue.csv',inv)]:
    file=D/name
    if '--write' in sys.argv:file.write_text(serialize(rows))
    else:assert file.read_bytes()==serialize(rows).encode(),name
if errors:raise SystemExit('Resolve or log differences before using these numbers')
