"""Local arithmetic review. Never imports a study implementation."""
import csv, re, sys
from collections import Counter
from hashlib import sha256
from itertools import combinations
from math import sqrt,hypot,fsum
from pathlib import Path

HOME=Path(__file__).resolve().parent
REVIEW=HOME.parent
ROOT=HOME.parents[2]
IDs={'D01':'PH-02','D02':'PH-01','G09':'CP-02'}
areas={'18089':'Lake','18127':'Porter','18091':'LaPorte'}
def read(p):
    with p.open(newline='',encoding='utf-8-sig') as stream:
        return list(csv.DictReader(stream))
def digest(p):
    return sha256(p.read_bytes()).hexdigest()
def check_inputs():
    for line in (HOME/'inputs.sha256').read_text().splitlines():
        h,p=line.split(maxsplit=1)
        if digest(HOME/p)!=h: raise ValueError(p)
def dump(path,data):
    with path.open('x',newline='') as out:
        w=csv.DictWriter(out,list(data[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(data)
def raw(pid,name):
    return read(ROOT/'projects'/pid/(name+'.csv'))
def area(g):
    return g[9:14]
def pct(x,n):
    return 100*x/n
def margin(x,n,mx,mn):
    diff=mx**2-(x*mn/n)**2
    return pct(sqrt(diff if diff>=0 else mx**2+(x*mn/n)**2),n),int(diff<0)
def grid(a,b):
    return hypot(111*(float(a['lat'])-float(b['lat'])),83*(float(a['lon'])-float(b['lon'])))
def output(pid,name):
    return f'projects/{pid}/results/{name}.csv'
def key(r,fields):
    return tuple(str(r[f]) if f!='route_multiplier' else float(r[f]) for f in fields.split())
def check(saved,value):
    if isinstance(value,str): return saved==value
    p=len(saved.partition('.')[2])
    return abs(float(saved)-value)<=((0.5*10**-p+1e-10) if p else 0)
def reconcile(path,fields,rows):
    source=read(ROOT/path)
    lookup={key(r,fields):r for r in rows}
    assert len(lookup)==len(source)==len(rows)==len({key(r,fields) for r in source})
    cells=0
    bad=[]
    for i,r in enumerate(source,2):
        k=key(r,fields)
        expected=lookup[k]
        assert expected.keys()==r.keys(),(path,r.keys()^expected.keys())
        for f,v in expected.items():
            if not check(r[f],v): bad.append((i,f,r[f],v))
            cells+=1
        maps[path,i]=expected
        indices[path,k]=i
    checks.append(dict(source=path,keys=fields,rows=len(source),cells=cells,mismatches=len(bad),first_failure=str(bad[:1]),source_sha256=digest(ROOT/path)))
def table(pid,name,fields,rows):
    reconcile(output(pid,name),fields,rows)
def digital():
    pid='PH-02'
    source=raw(pid,'tracts')
    cover=[]
    atlas={}
    for r in source:
        g=r['GEO_ID']
        n,b,d=[int(r[f]) for f in ['B28001_E001','B28002_E004','B28001_E011']]
        assert n==int(r['B28002_E001']) and n-b==sum(int(r['B28002_E'+k]) for k in ('003','012','013'))
        assert 0<=d<=n and 0<=b<=n
        item=dict(GEO_ID=g,county=areas[area(g)],tract=r['NAME'].split(',')[0],households=n)
        cover.append(dict(item,status='included' if n else 'zero denominator'))
        if not n: continue
        bm,bf=margin(b,n,int(r['B28002_M004']),int(r['B28002_M001']))
        dm,df=margin(d,n,int(r['B28001_M011']),int(r['B28001_M001']))
        atlas[g]=dict(item,lat=float(r['lat']),lon=float(r['lon']),no_broadband=n-b,no_device=d,
                       broadband_moe_pp=bm,device_moe_pp=dm,broadband_fallback=bf,device_fallback=df,
                       both_min=max(d-b,0),both_max=min(n-b,d))
    table(pid,'coverage','GEO_ID',cover)
    names=['broadband','device']
    benchmarks={t:pct(sum(r['no_'+t] for r in atlas.values()),sum(r['households'] for r in atlas.values())) for t in names}
    ranks={}
    for view,shift in [('point',0),('lower',-1),('upper',1)]:
        for r in atlas.values():
            for t in names:
                r[view+'_'+t]=max(0,min(100,pct(r['no_'+t],r['households'])+shift*r[t+'_moe_pp']))
            r[view+'_joint']=min(r[view+'_'+t]/benchmarks[t] for t in names)
        for t in names+['joint']:
            field=view+'_'+t
            ranks[field]=sorted(atlas,key=lambda g:(-atlas[g][field],g))
            for rank,g in enumerate(ranks[field],1):atlas[g][field+'_rank']=rank
    table(pid,'atlas','GEO_ID',list(atlas.values()))
    reg=[]
    for a in list(areas.values())+['Region']:
        rows=[r for r in atlas.values() if r['county']==a or a=='Region']
        n=sum(r['households'] for r in rows)
        all_n=sum(a=='Region' or r['county']==a for r in cover)
        v=dict(area=a,all_tracts=all_n,included=len(rows),empty=all_n-len(rows),households=n)
        for f in 'no_broadband no_device broadband_fallback device_fallback both_min both_max'.split():v[f]=sum(r[f] for r in rows)
        for t in names:v[t+'_pct']=pct(v['no_'+t],n)
        for s in ['point','lower','upper']:
            selected=[r for r in rows if r[s+'_joint']>1]
            v[s+'_above']=len(selected)
            v[s+'_households']=sum(r['households'] for r in selected)
        reg.append(v)
    table(pid,'regions','area',reg)
    sensitivity=[]
    for k in (5,10,20):
        for field,ranked in ranks.items():
            view,t=field.split('_')
            ids=set(ranked[:k])
            def common(other):
                return len(ids.intersection(ranks[other][:k]))
            sensitivity.append(dict(view=view,rule=t,size=k,first=ranked[0],households=sum(atlas[g]['households'] for g in ids),
                same_rule_point=common('point_'+t),joint_point=common('point_joint'),same_view_joint=common(view+'_joint'),
                **{a:sum(atlas[g]['county']==a for g in ids) for a in areas.values()}))
    table(pid,'sensitivity','view rule size',sensitivity)
    return atlas,ranks

def transport():
    pid='PH-01'
    source=raw(pid,'tracts')
    sizes=raw(pid,'sizes')
    all_areas=raw(pid,'households')
    origins={r['GEO_ID']:r for r in source if int(r['B08201_E001'])}
    report=[]
    strata=[]
    hubs=[]
    total=sum(int(r['B08201_E001']) for r in origins.values())
    vtotal=sum(int(r['B08201_E002']) for r in origins.values())
    for a in all_areas:
        code=a['GEO_ID']
        n,v,mn,mv=[int(a[f]) for f in 'B08201_E001 B08201_E002 B08201_M001 B08201_M002'.split()]
        if area(code) in areas:
            members=[r for g,r in origins.items() if area(g)==area(code)]
            assert n==sum(int(r['B08201_E001']) for r in members) and v==sum(int(r['B08201_E002']) for r in members)
            hubs.append(dict(hub=area(code),**{c:round(fsum(float(r[c])*int(r['B08201_E001']) for r in members)/n,2) for c in ('lat','lon')}))
        def summary(nn,vv,mnn,mvv):
            pp=margin(vv,nn,mvv,mnn)[0]
            p=pct(vv,nn)
            return dict(geography=a['NAME'],households=nn,no_vehicle=vv,households_moe=mnn,no_vehicle_moe=mvv,
                        no_vehicle_pct=p,moe_pp=pp,lower_pct=max(0,p-pp),upper_pct=min(100,p+pp))
        own=[r for r in sizes if r['GEO_ID']==code]
        assert sum(int(t['households']) for t in own)==n and sum(int(t['no_vehicle']) for t in own)==v
        standard=0
        for r in own:
            b=summary(*(int(r[k]) for k in ('households','no_vehicle','households_moe','no_vehicle_moe')))
            w=sum(int(t['households']) for t in sizes if t['size']==r['size'] and area(t['GEO_ID']) in areas)/total
            standard+=w*b['no_vehicle_pct']
            strata.append(dict(b,size=r['size'],reference_weight=w,contribution_pp=w*b['no_vehicle_pct']))
        report.append(dict(summary(n,v,mn,mv),standardized_pct=standard))
    table(pid,'areas','geography',report)
    table(pid,'strata','geography size',strata)
    table(pid,'hubs','hub',hubs)
    reconcile('projects/PH-01/results.csv','geography',[{k:(round(v,4) if k=='no_vehicle_pct' else v) for k,v in r.items() if k in
        'geography households households_moe no_vehicle no_vehicle_moe no_vehicle_pct'.split()} for r in report])
    routes=[]
    for g,r in origins.items():
        dist,hub=min((grid(r,h),h['hub']) for h in hubs)
        routes.append(dict(tract=g,county='0500000US'+area(g),lat=float(r['lat']),lon=float(r['lon']),
            households=int(r['B08201_E001']),no_vehicle=int(r['B08201_E002']),households_moe=int(r['B08201_M001']),
            no_vehicle_moe=int(r['B08201_M002']),nearest_hub=hub,grid_km=dist,route_km=1.25*dist))
    table(pid,'routes','tract',routes)
    for name,variants in [('scenarios',[(1.25,c) for c in (15,30,45,60)]),('sensitivity',[(m,30) for m in (1,1.25,1.5)])]:
        rows=[]
        for m,c in variants:
            for w in [0,10,20]:
                ok=[r for r in routes if r['grid_km']*m*60<=(c-w)*(24 if w else 45)]
                n=sum(r['households'] for r in ok)
                x=sum(r['no_vehicle'] for r in ok)
                row=dict(mode='shuttle' if w else 'car',wait_min=w,cutoff_min=c,eligible_tracts=len(ok),households=n,
                         no_vehicle=x,household_coverage_pct=pct(n,total),no_vehicle_coverage_pct=pct(x,vtotal))
                if name=='sensitivity':row['route_multiplier']=m
                rows.append(row)
        table(pid,name,('route_multiplier ' if name=='sensitivity' else '')+'wait_min cutoff_min',rows)
    return origins,report,strata

def investment(transport_input):
    pid='CP-02'
    pts={r['id']:r for r in raw(pid,'partners')}
    origins={r['GEO_ID']:r for r in raw(pid,'tracts') if int(r['B08201_E001'])}
    assert origins==transport_input
    times={g:{k:10+grid(r,p)*1.25*60/24 for k,p in pts.items()} for g,r in origins.items()}
    table(pid,'minutes','tract',[dict(tract=g,**t) for g,t in times.items()])
    def count(ids,i='2'):
        return sum(int(origins[g]['B08201_E00'+i]) for g in ids)
    county={a:{g for g in origins if area(g)==c} for c,a in areas.items()}
    plans=[]
    decisions=[]
    for window in ('day','evening'):
        for c in (20,30,45):
            included={k:{g for g,t in times.items() if t[k]<=c} for k,p in pts.items() if p[window]=='1'}
            baseline=set().union(*(s for k,s in included.items() if pts[k]['role']=='existing'))
            adds={k:s-baseline for k,s in included.items() if pts[k]['role']=='option'}
            options=[]
            for size in range(len(adds)+1):
                for group in combinations(sorted(adds),size):
                    extra=set().union(*(adds[t] for t in group))
                    cost=sum(int(pts[t]['cost_usd']) for t in group)
                    increment=count(extra)
                    rates={a.lower()+'_pct':pct(count((baseline|extra)&s),count(s)) for a,s in county.items()}
                    options.append(dict(window=window,cutoff_min=c,plan='+'.join(group) or 'none',cost_usd=cost,
                        base_no_vehicle=count(baseline),added_households=count(extra,'1'),added_no_vehicle=increment,
                        duplicate_no_vehicle=sum(count(adds[t]) for t in group)-increment,final_no_vehicle=count(baseline|extra),
                        per_10k=increment*10000/cost if cost else '',floor_pct=min(rates.values()),**rates))
            plans.extend(options)
            for limit in (60000,90000,120000):
                for obj in ('added_no_vehicle','added_households','per_10k','floor_pct'):
                    winner=min((r for r in options if r['cost_usd']<=limit),
                          key=lambda r:(-(r[obj] or 0),-r['added_no_vehicle'],r['cost_usd'],r['plan']))
                    decisions.append(dict(winner,budget_usd=limit,objective=obj))
    table(pid,'plans','window cutoff_min plan',plans)
    table(pid,'decisions','window cutoff_min budget_usd objective',decisions)
    return plans

def calculate():
    global maps,indices,checks
    maps,indices,checks={},{},[]
    check_inputs()
    atlas,ranks=digital()
    origins,report,strata=transport()
    assert set(atlas)==set(origins)
    plans=investment(origins)
    return atlas,ranks,origins,report,strata,plans

def bind(atlas,ranks,origins,report,strata,plans):
    # Each tuple records the numeric value, source, line, field, denominator, rule and type.
    values={}
    def place(row,*vals):
        for j,val in enumerate(vals,1):
            if val is not None: values[row,j]=val
    def cell(tab,keys,field,denom,formula,kind='estimate'):
        p=output(pid,tab)
        i=indices[p,tuple(keys.split()) if isinstance(keys,str) else keys]
        return (maps[p,i][field],p,i,field,denom,formula,kind)
    def calc(tab,span,field,v,denom,formula,kind='estimate'):
        return (v,output(pid,tab),span,field,denom,formula,kind)
    def parameter(v,label,tab,span):
        selected=[i for (path,i),r in maps.items() if path==output(pid,tab) and r[label]==v]
        if not selected: raise ValueError((tab,label,v))
        return calc(tab,' '.join(map(str,selected)),label,maps[output(pid,tab),selected[0]][label],
                    'scenario','setting present in reconstructed grid','setting')
    pid='PH-02'
    def region(f):
        return cell('regions','Region',f,'206 source rows or 201 populated tracts','regional count from tract sums or joint ratio > 1')
    place(220,None,None,region('included'),region('point_above'))
    def mean(t):
        f='point_'+t
        return calc('atlas','2-202',f,fsum(r[f] for r in atlas.values())/len(atlas),len(atlas),'unweighted mean across positive denominators')
    place(227,*[region(f) for f in ('all_tracts','included','households','no_broadband','no_device')],mean('broadband'),mean('device'))
    for row,name in enumerate(list(areas.values())+['Region'],229):
        r=maps[output(pid,'regions'),indices[output(pid,'regions'),(name,)]]
        place(row,*[cell('regions',name,f,r[den],rule) for f,den,rule in [
            ('included','all_tracts','count positive household tracts'),('households','included','sum tract households'),
            ('broadband_pct','households','100 times summed broadband complement / households'),
            ('device_pct','households','100 times summed no computer / households'),
            ('point_above','included','count both local rates strictly above fixed regional rates')]])
    def only(t,other):
        n=sum(r[t]>maps[output(pid,'regions'),5][t[6:]+'_pct']
              and r[other]<=maps[output(pid,'regions'),5][other[6:]+'_pct'] for r in atlas.values())
        return calc('atlas','2-202',t,n,len(atlas),'count above fixed regional rate on this measure alone')
    place(233,region('point_above'),region('point_households'),only('point_broadband','point_device'),
          only('point_device','point_broadband'),cell('regions','Region','both_max',len(atlas),'sum tractwise minimum of two marginal counts'))
    def nameg(num):
        return '1400000US'+('18091' if num=='426.02' else '18089')+str(round(float(num)*100)).zfill(6)
    def tract(num):
        g=nameg(num)
        v=cell('atlas',g,'tract','tract label','match full GEO_ID within named county','tract ID')
        return (float(v[0].split()[-1]),)+v[1:]
    def a(num,f,formula):
        g=nameg(num)
        return cell('atlas',g,f,atlas[g]['households'],formula)
    place(234,tract(304),tract(123),tract(128),a(128,'point_broadband','100 times broadband complement / N'),a(128,'point_device','100 times no computer / N'))
    def top(k,view,rule,f='joint_point'):
        return cell('sensitivity',f'{view} {rule} {k}',f,k,
                    'intersect ranked IDs with point joint IDs' if f=='joint_point' else 'sum households in list')
    for row,k in enumerate([5,10,20],236):
        place(row,cell('sensitivity',f'point broadband {k}','size','positive tracts','list length','setting'),
              top(k,'point','broadband'),top(k,'point','device'),top(k,'lower','joint'),top(k,'upper','joint'))
    place(239,cell('regions','Region','broadband_fallback',len(atlas),'count negative subset radicands'),region('point_above'),
          region('upper_above'),*[tract(n) for n in [113,117,119,304]])
    t='426.02'
    assert atlas[nameg(t)]['point_device']==atlas[nameg(t)]['point_broadband']
    place(240,tract(t),a(t,'households','total count'),a(t,'point_broadband','both gap shares equal 100 times marginal count / N'),
          a(t,'broadband_moe_pp','subset or ratio margin on subscribers'),a(t,'device_moe_pp','subset or ratio margin on no computer'),
          calc('atlas','2-202','lower_joint',sum(r['lower_joint']==0 for r in atlas.values()),len(atlas),'count zero clipped lower joint scores'))
    place(241,tract(304),tract(128))
    place(242,top(10,'point','joint','households'),top(10,'lower','joint','households'))
    primary=set(ranks['point_joint'][:10])
    missed=primary-set(ranks['point_broadband'][:10])-set(ranks['point_device'][:10])
    common=primary.intersection(ranks['lower_joint'][:10],ranks['upper_joint'][:10])
    assert missed=={nameg(304),nameg(123)}
    assert common=={nameg(i) for i in (113,117,119,304)}
    pid='PH-01'
    def total(f):
        return calc('areas','3-5',f,sum(r[f] for r in report[1:]),'3 Indiana counties','sum Indiana only')
    n=total('households')
    x=total('no_vehicle')
    pooled=calc('areas','3-5','no_vehicle_pct',pct(x[0],n[0]),n[0],'100 times pooled no vehicle / households')
    def sc(w,c,f='no_vehicle_coverage_pct'):
        return cell('scenarios',f'{w} {c}',f,x[0] if f=='no_vehicle_coverage_pct' else n[0] if f=='household_coverage_pct' else len(origins),
                    'sum eligible tract weights with inclusive cutoff, divide coverage by corresponding area total and scale by 100','model')
    def setting(v,f='cutoff_min'):
        return parameter(v,f,'scenarios','2-13')
    def origin_count(allrows):
        p=f'projects/{pid}/tracts.csv'
        rows=raw(pid,'tracts')
        return (len(rows) if allrows else sum(int(r['B08201_E001'])>0 for r in rows),p,'2-207','B08201_E001',len(rows),
                'count all rows' if allrows else 'count positive rows','estimate')
    place(251,None,None,origin_count(True))
    place(252,x,n,pooled,setting(30),sc(10,30),sc(20,30),setting(10,'wait_min'),setting(20,'wait_min'))
    place(254,*([None]*5),origin_count(True),origin_count(False))
    place(256,n)
    for row,r in enumerate(report[1:]+report[:1],260):
        place(row,*[cell('areas',(r['geography'],),f,r['households'],formula) for f,formula in zip(
            'households no_vehicle no_vehicle_moe no_vehicle_pct moe_pp standardized_pct'.split(),
            ['B08201 E001','B08201 E002','B08201 M002','100 times E002 / E001','subset margin in percentage points',
             'sum size-specific shares times common Indiana weights from 307402 households'])])
    one=[r for r in strata if r['size']=='1' and not r['geography'].startswith('Chicago')]
    def one_total(f):
        return calc('strata','6 10 14',f,sum(r[f] for r in one),'3 Indiana counties','sum one-person counts')
    change=lambda r:r['no_vehicle_pct']-r['standardized_pct']
    place(264,pooled,calc('areas','3-5','no_vehicle_pct',sum(r['no_vehicle_pct'] for r in report[1:])/3,3,'unweighted mean of county percentages'),
          one_total('households'),n,one_total('no_vehicle'),x,
          calc('areas',2,'standardized_pct',change(report[0]),'Chicago','raw minus standardized percentage'),
          calc('areas','3-5','standardized_pct',max(abs(change(r)) for r in report[1:]),'3 counties','maximum absolute change strictly below printed bound','upper bound'))
    place(265,None,setting(30),n,x)
    for row,w in enumerate([0,10,20],266):
        place(row,*([setting(w,'wait_min')] if w else []),*[sc(w,30,f) for f in
              'eligible_tracts households household_coverage_pct no_vehicle no_vehicle_coverage_pct'.split()])
    def sensitivity(m):
        return cell('sensitivity',(m,'10','30'),'no_vehicle_coverage_pct',x[0],'100 times covered no vehicle / regional no vehicle','model')
    place(269,calc('scenarios','7 11','no_vehicle_coverage_pct',sc(10,30)[0]-sc(20,30)[0],x[0],'10-minute minus 20-minute coverage in pp','model'),
          setting(30),setting(45),sc(10,45),sc(20,45),setting(30),setting(10,'wait_min'),
          parameter(1,'route_multiplier','sensitivity','2-4'),parameter(1.5,'route_multiplier','sensitivity','8-10'),sensitivity(1),sensitivity(1.5))
    place(270,calc('areas','4 5','no_vehicle',report[2]['no_vehicle']-report[3]['no_vehicle'],'two county estimates','Porter minus LaPorte'))
    def km(w):
        return calc('scenarios',sc(w,30)[2],'cutoff_min wait_min',(30-w)*24/60,'60 min/h','(cutoff minus wait) times 24 km/h divided by 60','model')
    place(271,setting(30),setting(10,'wait_min'),km(10),setting(20,'wait_min'),km(20))
    pid='CP-02'
    def plan(label,f='added_no_vehicle',window='day',c=30):
        name=f'{window} {c} {label}'
        r=maps[output(pid,'plans'),indices[output(pid,'plans'),tuple(name.split())]]
        d={'per_10k':r['cost_usd'],'lake_pct':report[1]['no_vehicle'],'porter_pct':report[2]['no_vehicle'],'laporte_pct':report[3]['no_vehicle']}
        d['floor_pct']=d[min(('lake_pct','porter_pct','laporte_pct'),key=lambda a:r[a])]
        formulas={'cost_usd':'sum partner costs','base_no_vehicle':'baseline union no vehicle','added_households':'union minus baseline all households',
            'added_no_vehicle':'union minus baseline no vehicle','final_no_vehicle':'baseline plus deduplicated increment',
            'duplicate_no_vehicle':'sum of increments minus union','per_10k':'10000 times increment / committed cost',
            'floor_pct':'minimum final county percentage'}
        return cell('plans',name,f,d.get(f,'201 positive tracts' if f!='cost_usd' else 'one period'),
                    formulas.get(f,'100 times final county no vehicle / county no vehicle'),'model')
    def cut(v):return parameter(v,'cutoff_min','plans','2-145')
    def cap(v):return parameter(v,'budget_usd','decisions','2-73')
    def floor(label):return plan(label,'floor_pct')
    place(422,None,None,calc('plans','2-145','plan',len(plans),'2 windows and 3 cutoffs','enumerate all open subsets per window and cutoff','model'),
          cut(30),plan('B'),plan('B','cost_usd'),cap(90000),plan('A+C'),floor('A+C'),floor('A+E'))
    def subgroup(code=None,field='B08201_E002'):
        rows=[r for r in raw(pid,'tracts') if not code or area(r['GEO_ID'])==code]
        return (sum(int(r[field]) for r in rows),'projects/CP-02/tracts.csv','2-207',field,code or '3 counties','sum matching source tracts','estimate')
    place(424,*([None]*4),origin_count(True),origin_count(False),subgroup(field='B08201_E001'),subgroup(),*[subgroup(c) for c in areas])
    place(425,*[plan(label,'cost_usd') for label in 'ABCE'])
    assert plan('C','cost_usd')[0]==plan('D','cost_usd')[0]
    place(428,*[cap(v) for v in (60000,90000,120000)])
    place(429,cut(30),plan('none','base_no_vehicle'),cap(90000))
    for row,label in enumerate(['B','B+C','A+C','A+E'],431):
        place(row,*[plan(label,f) for f in ('cost_usd','added_no_vehicle','per_10k','floor_pct')])
    cost=plan('B+C','cost_usd')[0]
    place(435,plan('B'),plan('C'),plan('B+C','duplicate_no_vehicle'),calc('plans',f"{plan('B')[2]} {plan('C')[2]} {plan('B+C')[2]}",
        'added_no_vehicle cost_usd',10000*(plan('B')[0]+plan('C')[0])/cost,cost,'10000 times undeduplicated additions / combined cost','model'))
    place(436,plan('A+C','added_households'),*[plan(label,f) for label in ['A+C','A+E'] for f in
          ['final_no_vehicle','lake_pct','porter_pct','laporte_pct']])
    def eve(label,f,c=30):return plan(label,f,'evening',c)
    place(437,cut(30),cap(60000),cap(120000),plan('A+C+E'),floor('A+C+E'),cap(90000),
          eve('none','base_no_vehicle'),eve('A+C','added_no_vehicle'),eve('A+C','porter_pct'),eve('C+D','floor_pct'),
          cut(45),cap(60000),eve('A','added_no_vehicle',45),eve('C','added_households',45),eve('C','added_no_vehicle',45))
    place(438,cap(90000))
    return values

TOKEN=r'[-−+]?\$?\d[\d,]*(?:\.\d+)?%?'
def normalize(s):return s.translate(str.maketrans({'−':'-',',':'','$':'','%':''}))
def other(i,j):
    if 243<=i<=248 or 272<=i<=276 or 439<=i<=442:return 'reference','bibliographic field or URL fragment'
    if i in (219,249,250,421) or (i in (222,424) and j==1) or (i,j)==(425,5):return 'identifier','project, candidate or hub ID'
    if i in (221,253,423) or (i,j) in {(222,6),(225,2),(254,3),(254,5),(255,2),(424,3),(424,4)}:return 'reference','citation locator'
    if i in (227,228,235,259,265) and (i!=259 or j==1):return 'identifier','table number'
    if i in (220,222,223,251,254,259,422,424) and (i,j)!=(259,4):return 'metadata','survey vintage, geography year or field code'
    method={224:'illustrative joint ratio threshold',225:'survey margin confidence and percent conversion',226:'upper endpoint clip',
            255:'percentage conversion, margin confidence or clipping',257:'hub rounding, distance, multiplier, speed or waiting',
            258:'minute conversion, cutoffs and multipliers',259:'confidence convention',426:'distance, speed, multiplier, wait and cutoffs',
            427:'efficiency reporting scale',430:'efficiency reporting scale',435:'efficiency reporting scale'}
    return ('assumption',method[i]) if i in method else ('unresolved','unassigned token')
def build_ledger(values):
    tokens=[]
    inv=read(REVIEW/'number_inventory.csv')
    for i,r in enumerate(inv,2):
        doc=r['paper']
        if doc not in IDs:continue
        n=int(r['line'])
        path=ROOT/r['original_path']
        assert path==ROOT/f'projects/{IDs[doc]}/{doc}.md'
        line=path.read_text().splitlines()[n-1]
        seq=list(re.finditer(TOKEN,line))
        assert ' '.join(m[0] for m in seq)==r['tokens_requiring_review']
        for j,match in enumerate(seq,1):
            s=match[0]
            col=line[:match.start()].count('|') if line.startswith('|') else ''
            if (i,j) in values:
                v,p,loc,f,d,formula,kind=values[i,j]
                printed=normalize(s)
                dp=len(printed.partition('.')[2])
                diff=float(printed)-v
                if kind=='upper bound':
                    passed=diff>0
                    rounding='strict <'
                else:
                    passed=check(printed,v)
                    rounding=f'nearest {dp} decimals' if dp else 'exact'
                result='match' if passed else 'discrepancy'
                if passed and kind=='setting':result='setting reproduced'
                if passed and kind=='tract ID':result='identifier located'
            else:
                kind,formula=other(i,j)
                v=diff=''
                p=r['original_path']
                loc=n
                f=kind
                d=rounding='n/a'
                result={'reference':'reference open','identifier':'identifier only','metadata':'source review open',
                        'assumption':'assumption open','unresolved':'unresolved'}[kind]
            tokens.append(dict(inventory_line=i,project=IDs[doc],document=doc,original=r['original_path'],md_line=n,ordinal=j,start_column=match.start()+1,
                table_column=col,token=s,kind=kind,source=p,csv_or_md_lines=loc,field=f,denominator=d,calculation=formula,
                computed=v,rounding=rounding,printed_minus_computed=diff,result=result,human_review='pending'))
    assert set(values)<={(t['inventory_line'],t['ordinal']) for t in tokens}
    return tokens

def prior(tokens):
    checked=[]
    for i,r in enumerate(read(REVIEW/'tables/numeric.csv'),2):
        if r['document'] not in IDs:continue
        md=ROOT/f"projects/{r['project']}/{r['document']}.md"
        candidates=[t for t in tokens if t['document']==r['document'] and t['md_line']==int(r['md_line']) and
                    t['table_column']==int(r['md_column']) and t['field']==r['field_or_operation']]
        assert len(candidates)==1,(i,candidates)
        t=candidates[0]
        source=ROOT/r['source']
        observed=read(source)[int(r['csv_lines'])-2][r['field_or_operation']]
        good=(r['project']==t['project'] and digest(md)==r['md_sha256'] and digest(source)==r['source_sha256']
              and t['source']==r['source'] and str(t['csv_or_md_lines'])==r['csv_lines'] and
              float(normalize(t['token']))==float(r['printed']) and float(observed)==float(r['reference'])
              and check(observed,t['computed']) and t['result']=='match')
        checked.append(dict(prior_file='tables/numeric.csv',prior_line=i,document=r['document'],md_line=t['md_line'],
                    inventory_line=t['inventory_line'],ordinal=t['ordinal'],field=t['field'],prior_value=r['reference'],
                    computed=t['computed'],status='match' if good else 'discrepancy'))
    for i,r in enumerate(read(REVIEW/'abstract_checks.csv'),2):
        if r['document'] not in IDs:continue
        t,=[t for t in tokens if t['document']==r['document'] and t['md_line']==int(r['line']) and t['token']==r['reported_token']]
        path=ROOT/r['ledger']
        data=read(path)
        current=sum(int(data[int(j)-2][t['field']]) for j in r['csv_lines'].split())
        good=(digest(path)==r['digest'] and current==float(r['unrounded'])==t['computed'] and t['result']=='match')
        checked.append(dict(prior_file='abstract_checks.csv',prior_line=i,document=r['document'],md_line=t['md_line'],
                    inventory_line=t['inventory_line'],ordinal=t['ordinal'],field=t['field'],prior_value=r['unrounded'],
                    computed=t['computed'],status='match' if good else 'discrepancy'))
    return checked
def summaries(tokens,checked):
    queue=read(REVIEW/'tables/queue.csv')
    summary=[]
    for i in sorted({t['inventory_line'] for t in tokens}):
        tt=[t for t in tokens if t['inventory_line']==i]
        row=tt[0]
        qq=queue[i-2]
        assert (row['document'],str(row['md_line']))==(qq['candidate'],qq['line'])
        old=[x for x in checked if x['inventory_line']==i and x['prior_file']=='tables/numeric.csv']
        assert len(old)==int(qq['automated_comparisons'])
        outcome=Counter(t['result'] for t in tt)
        summary.append(dict(inventory_line=i,project=row['project'],document=row['document'],md_line=row['md_line'],
            tokens=len(tt),earlier_table_checks=len(old),numeric_matches=outcome['match'],settings=outcome['setting reproduced'],
            identifiers=outcome['identifier only']+outcome['identifier located'],open_sources=outcome['reference open']+outcome['source review open'],
            assumptions=outcome['assumption open'],unresolved=outcome['unresolved'],discrepancies=outcome['discrepancy'],human_review='pending'))
    return summary
def run(dest):
    if not __debug__: raise RuntimeError('Use Python without optimization')
    if dest.exists():raise FileExistsError(dest)
    data=calculate()
    tokens=build_ledger(bind(*data))
    matched=prior(tokens)
    lines=summaries(tokens,matched)
    dest.mkdir()
    coverage=[]
    for doc,pid in IDs.items():
        group=[r for r in lines if r['document']==doc]
        earlier=[r for r in matched if r['document']==doc and r['prior_file']=='tables/numeric.csv']
        coverage.append(dict(paper=doc,project=pid,inventory_lines=len(group),tokens=sum(r['tokens'] for r in group),
             matched=sum(r['numeric_matches'] for r in group),settings=sum(r['settings'] for r in group),
             identifiers=sum(r['identifiers'] for r in group),open_sources=sum(r['open_sources'] for r in group),
             assumed=sum(r['assumptions'] for r in group),unresolved=sum(r['unresolved'] for r in group),
             prior_checked=len(earlier),prior_matched=sum(r['status']=='match' for r in earlier)))
    for name,rows in [('tokens',tokens),('lines',lines),('prior',matched),('tables',checks),('coverage',coverage)]:
        dump(dest/(name+'.csv'),rows)
    print('tables',len(checks),'cells',sum(x['cells'] for x in checks),'mismatches',sum(x['mismatches'] for x in checks))
    print('inventory lines',len(lines),'tokens',len(tokens),'statuses',Counter(t['result'] for t in tokens))
    print('earlier comparisons',len(matched),'statuses',Counter(r['status'] for r in matched))
    print('earlier table lines',sum(r['earlier_table_checks']>0 for r in lines))
if __name__=='__main__':
    if len(sys.argv)!=2 or not sys.argv[1].isidentifier():sys.exit('Supply a fresh local folder name.')
    run(HOME/sys.argv[1])
