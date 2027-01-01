"""Token-level source locators. All evidence values are computed in recalc."""
from pathlib import Path
from decimal import Decimal as D
from collections import Counter
import csv,json,sys
from recalc import HERE,PROJECTS,BASE,IDS,verify,digest,rows

def unit(p,field):
    if p=='HF-01':
        return 'one option, years 0–5' if field in ('npv_usd','net_5y_usd','break_even_pct') else 'one option or grid setting'
    if p=='VC-01':
        if field=='margin_pct':return 'annual earned revenue including adjustment'
        return 'one payment calendar, USD or month index'
    if p=='SC-01':
        if field=='fill_pct':return '120549 requested units over 100 shared demand paths'
        if field.startswith('mean_'):return '100 simulated paths per policy'
        if field in ('split_minus_single','low','high','ties','single_wins','split_wins'):return '100 matched split–single pairs'
        return 'one policy or path control'
    if field=='eligible':return '256 project sets including empty'
    if field in ('m1','m2','m3'):return 'hours per calendar month'
    if field=='priorities':return '5 priority categories'
    return 'one grant portfolio or limit'

METHOD={
'npv_usd':'sum of year net/(1.05^year), years 0 to 5',
'net_5y_usd':'sum undiscounted incremental net including capital',
'break_even_pct':'100 times zero NPV conversion by linear segments capped at overtime limit',
'first_positive_grid_pct':'minimum conversion grid point winning against manual subject to both budgets',
'operating_usd':'annual fee plus first-year training if due',
'capital_usd':'one upfront capital payment at year zero',
'savings_usd':'min(converted released hours, overtime limit) times USD per hour',
'net_usd':'savings less operating and capital costs',
'margin':'ordinary plus adjustment minus expenses',
'margin_pct':'100 times margin divided by earned revenue',
'close12':'opening plus cash collected minus expenses through month 12',
'pending12':'earned less received through month 12 including signed adjustment',
'low_cash':'minimum of 16 month-end balances',
'low_month':'earliest minimum of 16 month-end balances',
'close16':'opening plus cash collected minus expenses through month 16',
'adjustment':'share times benchmark less scaled spending, signed',
'fill_pct':'100 times total served divided by total requested across paths',
'mean_shortage_days':'total days with any lost demand divided by runs',
'mean_holding_usd':'sum closing unit-days times 0.04 USD divided by runs',
'mean_committed_usd':'sum ordered lot costs divided by runs',
'mean_lost':'sum of lost units divided by runs',
'mean_blocked_days':'sum unaffordable triggered order days divided by runs',
'split_minus_single':'mean of within-run split minus single shortage days',
'low':'paired mean minus 1.96 times paired sample SD / sqrt(100)',
'high':'paired mean plus 1.96 times paired sample SD / sqrt(100)',
'eligible':'count portfolio sets satisfying policy limits including empty',
'award_usd':'sum of nominal proposal awards in highest ranked eligible set',
'internal_usd':'sum internal costs of chosen proposals',
'missed':'selected count minus largest feasible retained count',
'retained_usd':'sum nominal awards in best maximum-cardinality feasible retained set',
'priorities':'count distinct priorities of selected set',
**{f'm{i}':f'sum proposal hours assigned in month {i} in first feasible start tuple' for i in range(1,4)}
}

def numeric(s):
    return D(s.replace('−','-').replace('$','').replace(',','').replace('%',''))

def build():
    original,evidence,report=verify()
    inv={i:r for i,r in enumerate(rows(HERE.parent/'number_inventory.csv'),2) if r['paper'] in IDS.values()}
    queue=rows(HERE.parent/'tables/queue.csv')
    byline={(r['paper'],int(r['line'])):i for i,r in inv.items()}
    records={}
    def add(i,*items):
        if len(items)!=len(inv[i]['tokens_requiring_review'].split()):raise ValueError((i,len(items)))
        records[i]=items
    def formula(file,lines,field,denominator,operation,value,status='derived'):
        return file,str(lines),field,denominator,operation,value,status
    def at(f,n,k,scale=1):
        raw=evidence[p,f,n][k]
        return formula('results/'+f+'.csv',n,k,unit(p,k),METHOD.get(k,'rebuild '+k+' from declared controls')+
                      (' times '+str(scale) if scale!=1 else ''),raw*scale,'keyed')
    def spec(field,value,ref='run.py'):
        lines={'minutes per hour':45,'original bisection iterations':74,'monthly fixed USD':46,
               'USD per visit cost':46,'visit receipt USD':44,'base member USD':45,'upper multiplier':45,
               'process cutoff %':45,'lower multiplier':45,'member benchmark USD':32,'opening USD':7,
               'percentage scale':90,'normal multiplier':103,'month header':4}
        return formula(ref,lines[field],field,'one design constant','protocol setting only, no empirical verification',value,'protocol')
    def join(f,ln,k,den,how,val):return formula('results/'+f+'.csv',ln,k,den,how,val)
    def inp(k,m=1):
        cfg=json.loads((PROJECTS/p/'inputs.json').read_text(),parse_float=D)
        x=cfg[k]
        return formula('inputs.json','',k,'one fictional input','read named parameter'+(' x 100' if m==100 else ''),x*m,'input')
    def val(f,n,k):return evidence[p,f,n][k]
    def values(f):return [r for (proj,table,i),r in evidence.items() if proj==p and table==f]
    def dec(n,k,m=1):return at('decisions',n,k,m)
    def size(f,den):
        a=values(f)
        return join(f,'2-'+str(len(a)+1),'row_count',den,'count all unique keyed data rows',len(a))
    def y(t):return at('budget',8+t,'year')
    def budget(n,key):return at('budget',n,key)
    p='HF-01'
    grid=values('grid')
    def gc(name,subset,operation):return join('grid','2-253',name,'252 unweighted settings',operation,len(subset))
    count=size('grid','2 uptake x 3 capital x 2 operating x 21 conversion')
    off=gc('manual_positive',[r for r in grid if r['preferred']=='manual' and max(r['purchase_npv_usd'],r['subscribe_npv_usd'])>0],
           'manual chosen despite a positive NPV investment')
    add(83,count)
    add(84,dec(3,'conversion',100),dec(3,'capital_limit'),dec(3,'annual_operating_limit'),dec(3,'npv_usd'),dec(4,'npv_usd'),
        dec(4,'capital_room_usd',-1),dec(3,'break_even_pct'),dec(6,'break_even_pct'),off)
    add(88,y(0),budget(8,'capital_usd'),budget(14,'capital_usd'))
    add(89,y(1),y(5),budget(10,'operating_usd'),budget(16,'operating_usd'))
    add(90,y(1),*(join('budget',f'{n} {n+1}','operating_usd','one contract','year 1 less year 2',
            val('budget',n,'operating_usd')-val('budget',n+1,'operating_usd')) for n in (9,15)))
    add(91,budget(9,'operating_usd'),budget(15,'operating_usd'))
    add(92,y(5))
    full=formula('inputs.json','','potential_hours','one year','annual tasks times released minutes / 60',
                  inp('annual_coordination_tasks')[5]*inp('minutes_released_per_task')[5]//60)
    add(93,inp('annual_coordination_tasks'),inp('minutes_released_per_task'),spec('minutes per hour',60),full,full,
        inp('annual_overtime_hours'),full,inp('overtime_cost_per_hour'))
    add(94,y(1),y(5),formula('inputs.json','','discount_rate','one year','1 plus rate',1+inp('discount_rate')[5]),inp('discount_rate',100))
    axes=[gc(k,{r[k] for r in grid},'count distinct '+k) for k in ('uptake','conversion_pct','capital_limit','annual_operating_limit')]
    add(95,dec(3,'adoption_y1',100),y(1),dec(3,'adoption_y2_to_y5',100),dec(6,'adoption_y1',100),
        dec(6,'adoption_y2_to_y5',100),at('grid',2,'conversion_pct'),at('grid',22,'conversion_pct'),
        *(at('switches',n,'capital_limit') for n in (2,4,6)),at('switches',2,'annual_operating_limit'),
        at('switches',3,'annual_operating_limit'),*axes,count)
    add(97,y(2),y(5))
    add(98,*(budget(9,k) for k in ('hours_released','overtime_hours_avoided','savings_usd','operating_usd','net_usd')),
        y(1),budget(10,'net_usd'),budget(8,'capital_usd'),dec(3,'net_5y_usd'),dec(4,'net_5y_usd'))
    for i,n in enumerate(range(3,22,3),99):
        extra={99:[dec(3,'conversion',100)],101:[dec(9,'conversion',100)],102:[dec(12,'conversion',100)],
               104:[dec(18,'capital_limit')],105:[dec(21,'annual_operating_limit')]}.get(i,[])
        add(i,*extra,dec(n,'npv_usd'),dec(n+1,'npv_usd'))
    add(106,dec(12,'conversion',100),budget(64,'savings_usd'),
        join('budget',64,'hours_released','one year','released hours x 75% without cap',val('budget',64,'hours_released')*val('decisions',12,'conversion')),
        budget(64,'overtime_hours_avoided'))
    def sw(n,k):return at('switches',n,k)
    add(107,sw(2,'capital_limit'),sw(2,'annual_operating_limit'))
    for i,n in [(108,3),(109,4)]:
        add(i,sw(n,'capital_limit'),sw(n,'annual_operating_limit') if i==108 else sw(6,'capital_limit'),
            *(sw(t,k) for t in (n,n+6) for k in ('break_even_pct','first_positive_grid_pct')))
    manual=[r for r in grid if r['preferred']=='manual']
    add(110,*(gc('preferred',[r for r in grid if r['preferred']==v],'count '+v) for v in ('manual','purchase','subscribe','manual')),off,
        *(join('grid','2-253','preferred','126 per uptake','count manual under '+v,sum(r['uptake']==v for r in manual)) for v in ('expected','slow')),
        gc('uptake',[r for r in grid if r['uptake']=='slow'],'count per uptake'))
    add(111,join('decisions','3 4','npv_usd','two base options','purchase less subscription before display rounding',val('decisions',4,'npv_usd')-val('decisions',3,'npv_usd')),
        join('budget','8 14','capital_usd','two options','purchase less subscription',val('budget',14,'capital_usd')-val('budget',8,'capital_usd')),
        join('budget','10 16','operating_usd','two options','subscription less purchase',val('budget',10,'operating_usd')-val('budget',16,'operating_usd')))
    add(112,join('decisions',3,'break_even_pct','percentage points','base conversion percent minus subscription threshold',100*val('decisions',3,'conversion')-val('decisions',3,'break_even_pct')))
    add(113,count)
    p='SC-01'
    def pol(n,k):return at('policies',n,k)
    def pair(n,k,m=1):return at('paired',n,k,m)
    def pick(n,k='lowest_holding'):
        return join('decisions',n,k,'eligible policies by cap and shock','parse chosen policy trigger',int(val('decisions',n,k).split('-')[1]))
    cap=dec(9,'budget_usd')
    target=dec(9,'minimum_fill_pct')
    runs=inp('runs')
    add(310,runs,inp('days'),target,cap,pick(9),pol(29,'fill_pct'),pol(29,'mean_holding_usd'),pick(9,'fewest_shortages'),
        pair(21,'split_minus_single'),pair(21,'point'),dec(3,'minimum_fill_pct'),dec(3,'budget_usd'))
    lot=inp('lot')[5]
    def price(lotsplit):
        a,b=inp('supplier_a_usd')[5],inp('supplier_b_usd')[5]
        return formula('inputs.json','','lot price','one whole order','equal split' if lotsplit else 'all A',lot*(a+b)//2 if lotsplit else lot*a)
    half=formula('inputs.json','','lot','one split leg','lot / 2',lot//2)
    add(312,inp('initial_units'),inp('demand_low'),inp('demand_high'),inp('days'),
        *(pol(i,'point') for i in range(2,11,2)),inp('lot'),price(False),price(True),half,inp('supplier_a_usd'),half,inp('supplier_b_usd'))
    add(313,*(dec(i,'budget_usd') for i in (2,8,14)))
    add(314,inp('delay_probability',100))
    add(315,at('trials',2,'run'),runs,inp('seed'))
    add(316,spec('percentage scale',100),runs,cap,target,dec(8,'minimum_fill_pct'),dec(10,'minimum_fill_pct'))
    add(317,runs,spec('normal multiplier',D('1.96')))
    add(318,size('policies','3 caps x 2 shocks x 5 points x 2 sources'),size('trials','60 policies x 100 paired runs'),
        join('trials','2-101','demand','100 reused demand paths','sum demand once per run',sum(val('trials',i,'demand') for i in range(2,102))),runs,cap,target)
    for i,n in enumerate((28,29,30,31,38,39,40,41),319):
        add(i,*(pol(n,k) for k in ('point','fill_pct','mean_shortage_days','mean_holding_usd')))
    add(327,pick(9),pair(15,'split_minus_single',-1),pair(15,'low'),pair(15,'high'),pick(9,'fewest_shortages'),pair(16,'point'),
        pair(16,'split_minus_single'),pair(16,'low'),pair(16,'high'),runs,pair(16,'split_wins'),pair(16,'ties'),pair(16,'single_wins'),
        pol(31,'mean_lost'),pol(30,'mean_lost'))
    add(328,pick(12),pick(12,'fewest_shortages'),*(pair(21,k) for k in ('split_minus_single','low','high','ties','single_wins')),
        pol(41,'mean_lost'),pol(41,'mean_blocked_days'),pol(40,'mean_blocked_days'))
    add(329,dec(3,'budget_usd'),dec(3,'minimum_fill_pct'),dec(4,'minimum_fill_pct'),cap,dec(8,'minimum_fill_pct'),
        pick(8),pick(11),dec(10,'minimum_fill_pct'),pick(10),pick(13))
    add(330,pol(61,'budget_usd'),pol(61,'point'),pol(61,'fill_pct'),pol(61,'mean_shortage_days'),
        *(pol(n,k) for k in ('mean_holding_usd','mean_committed_usd') for n in (61,60)))
    add(331,cap,*(formula('inputs.json','','maximum lots','one USD 12000 cap','floor cap / '+('split' if s else 'single')+' lot price',cap[5]//price(s)[5]) for s in (True,False)))
    add(332,target,pair(16,'point'))
    add(333,target,cap,pick(9),pick(12),pick(12,'fewest_shortages'))
    p='VC-01'
    def sm(n,k):return at('summary',n,k)
    def cash(n,k):return at('cash',n,k)
    data=rows(PROJECTS/p/'months.csv')
    def tot(k):return formula('months.csv','2-13',k,'12 months','sum '+k,sum(int(r[k]) for r in data))
    v,money=tot('visits'),tot('members')
    add(364,v,money)
    end=cash(381,'month')
    final=cash(385,'month')
    add(365,sm(2,'margin'),sm(25,'share_pct'),sm(25,'margin'),end,sm(25,'close12'),sm(2,'close12'),
        join('summary',26,'outside_pct','percent above base','scaled percent less 100',val('summary',26,'outside_pct')-100),sm(26,'margin'),end)
    add(367,money,v)
    add(368,spec('monthly fixed USD',6000),spec('USD per visit cost',75))
    add(369,spec('visit receipt USD',140),spec('base member USD',14),spec('upper multiplier',D('1.04')),spec('process cutoff %',90),spec('lower multiplier',D('.96')))
    add(370,end,spec('member benchmark USD',10),*(sm(n,'share_pct') for n in (23,25,29)),
        *(sm(n,'outside_pct') for n in (24,25,26)),cash(382,'month'))
    add(371,spec('opening USD',30000),cash(382,'month'),final,end)
    add(372,end,final)
    add(373,end,final,join('summary','3-29','plan','linked settings','count linked rows',sum(r['plan']=='linked' for r in values('summary'))))
    advantage=join('summary','2 25','ordinary','12 months USD','linked less visit ordinary',val('summary',25,'ordinary')-val('summary',2,'ordinary'))
    add(374,*(sm(2,k) for k in ('cost','ordinary','margin','margin_pct')),
        formula('months.csv','2-13','members','12 months','members times 14',money[5]*14),sm(25,'ordinary'),advantage)
    add(375,tot('outside_dollars'),formula('months.csv','2-13','members outside_dollars','12 months','10 times members less external spending',money[5]*10-tot('outside_dollars')[5]),
        *(sm(25,k) for k in ('adjustment','margin','margin_pct','revenue')),
        join('summary','2 25','margin','USD per year','linked less visit margin',val('summary',25,'margin')-val('summary',2,'margin')))
    add(376,sm(25,'share_pct'))
    add(377,end,end)
    for i,n in enumerate([2,7,16,25],378):add(i,*(sm(n,k) for k in ('lag','margin','close12','pending12','low_cash')))
    add(382,join('cash','370-385','closing','16 month ends','first negative month',min(i-369 for i in range(370,386) if val('cash',i,'closing')<0)),
        sm(25,'low_month'),cash(373,'ordinary_paid'),join('cash',373,'cost ordinary_paid','month 4 USD','expense less ordinary paid',val('cash',373,'cost')-val('cash',373,'ordinary_paid')),
        cash(373,'month'),end,join('summary',25,'pending12 adjustment','USD month 12','pending less settlement',val('summary',25,'pending12')-val('summary',25,'adjustment')),
        sm(25,'adjustment'),sm(25,'close16'),sm(2,'close16'))
    add(383,end,sm(25,'close12'))
    add(384,final)
    for i,n in enumerate((24,25,26),385):add(i,*(sm(n,k) for k in ('outside_pct','adjustment','margin','close16')))
    downside=at('summary',29,'adjustment',-1)
    add(388,sm(29,'outside_pct'),sm(23,'margin'),sm(29,'margin'),advantage,downside,
        join('summary','2 25 29','ordinary adjustment','adverse USD settlement magnitude','100 times ordinary advantage / full downside',100*advantage[5]/downside[5]))
    add(389,end)
    add(390,sm(20,'outside_pct'),cash(301,'ordinary'),cash(301,'month'),at('summary',20,'adjustment',-1),sm(20,'pending12'))
    p='RA-02'
    proposals=rows(PROJECTS/p/'proposals.csv')
    decisions=values('decisions')
    def choices(policy):
        return [r for r in decisions if r['policy']==policy]
    cases=join('decisions','2-73','budget_usd monthly_hours files','4 x 3 x 2 scenarios','distinct coordinates',len({(r['budget_usd'],r['monthly_hours'],r['files']) for r in decisions}))
    cost=dec(38,'budget_usd')
    limit=dec(38,'monthly_hours')
    add(444,size('subsets','all subsets of eight files'),cases)
    add(445,join('decisions','2-73','missed','24 settings for each of budget and pooled','settings with misses under both policies',
        sum(a['missed']>0 and b['missed']>0 for a,b in zip(choices('budget'),choices('pooled')))),cases,cost,limit,*(dec(n,'award_usd') for n in (38,40,43)))
    add(447,*(formula('proposals.csv','2-9',k,'eight requests',fn.__name__,fn(int(r[k]) for r in proposals)) for k in ('internal_usd','award_usd','hours') for fn in (min,max)))
    add(448,*(dec(n,'budget_usd') for n in (2,8,14,20)),*(dec(n,'monthly_hours') for n in (2,26,50)))
    add(449,None,cost,limit)
    for i,n in enumerate(range(38,44),450):add(i,*(dec(n,k) for k in ('eligible','award_usd','missed','retained_usd')))
    add(456,dec(38,'hours'),*(join('decisions',38,'monthly_hours','staff hours',f'{n} months x monthly capacity',n*limit[5]) for n in (3,2)))
    add(458,*(spec('month header',n,'limits.json') for n in (1,2,3)))
    for i,n in enumerate((40,43),459):add(i,*(dec(n,k) for k in ('m1','m2','m3','internal_usd','priorities')))
    bc=sum(int(r['hours']) for r in proposals if r['id'] in ('B','C'))
    add(461,formula('proposals.csv','3 4','hours','two projects','B plus C',bc),
        formula('proposals.csv','3 4','hours','84 hours available','B plus C less monthly capacity',bc-limit[5]),at('stress',166,'retained_usd'),
        formula('results/decisions.csv + results/stress.csv','43 166','award_usd retained_usd','USD nominal','ACDF less retained CEG',val('decisions',43,'award_usd')-val('stress',166,'retained_usd')))
    add(462,*(join('decisions','2-73','missed','24 unweighted scenarios','sum missed for '+s,sum(r['missed'] for r in choices(s))) for s in ('budget','pooled')),
        dec(2,'budget_usd'),dec(46,'budget_usd'),dec(46,'monthly_hours'),dec(46,'award_usd'))
    add(463,join('decisions',38,'eligible','256 subsets','total sets minus funded sets',len(values('subsets'))-val('decisions',38,'eligible')))
    add(464,join('decisions','38 40','award_usd','nominal USD','budget less calendar nominal',val('decisions',38,'award_usd')-val('decisions',40,'award_usd')))
    records[96]=[spec('original bisection iterations',50)]
    records[114]=[None]
    output=[]
    for i,r in inv.items():
        project=r['original_path'].split('/')[1]
        queue_row=queue[i-2]
        tokens=r['tokens_requiring_review'].split()
        if (queue_row['candidate'],queue_row['line'])!=(r['paper'],r['line']):raise ValueError('Routing')
        for j,t in enumerate(tokens,1):
            x=records.get(i,[None]*len(tokens))[j-1]
            if x is None:
                loc=ln=field=den=value=rounded=precision=''
                calc=queue_row['review_class']
                status='reference_review' if calc=='references' else 'identifier_or_context_review'
            else:
                f,ln,field,den,calc,value,status=x
                loc=f'projects/{project}/'+f
                expected=numeric(t)
                precision=-expected.as_tuple().exponent
                rounded=round(D(value),precision)
                if expected!=rounded:status='difference'
            output.append(dict(project=project,paper=r['paper'],inventory_line=i,md_line=r['line'],token_position=j,
                printed=t,source=loc,source_lines=ln,field=field,denominator_or_unit=den,calculation=calc,
                reconstructed=value,decimal_places=precision,rounded=rounded,status=status,human_review='open'))
    selected=[]
    for name,path in [('selected',HERE.parent/'tables/numeric.csv'),('abstract',HERE.parent/'abstract_checks.csv')]:
        for n,r in enumerate(rows(path),2):
            p=r['project']
            if p not in IDS:continue
            doc=r['document']
            index=byline[doc,int(r.get('md_line',r.get('line')))]
            f=r.get('source',r.get('ledger'))
            if digest(BASE/f)!=r.get('source_sha256',r.get('digest')):raise ValueError(f)
            if name=='selected' and digest(BASE/inv[index]['original_path'])!=r['md_sha256']:raise ValueError('draft digest')
            table=Path(f).stem
            ids=list(map(int,r['csv_lines'].split()))
            field=r.get('field_or_operation') or {'HF-01':'npv_usd','SC-01':'fill_pct','VC-01':'margin','RA-02':'award_usd'}[p]
            if field=='year 1 operating - year 2 operating':
                calc=val(table,ids[1],'operating_usd')-val(table,ids[2],'operating_usd')
                raw=D(original[p,table,ids[1]]['operating_usd'])-D(original[p,table,ids[2]]['operating_usd'])
            else:
                calc=val(table,ids[0],field)
                raw=D(original[p,table,ids[0]][field])
            token=numeric(r.get('printed',r.get('reported_token')))
            matches=[x for x in output if x['inventory_line']==index and numeric(x['printed'])==token]
            if len(matches)>1:
                matches=[v for v in matches if set(map(int,v['source_lines'].split())).intersection(ids)]
            if len(matches)>1:
                matches=[v for v in matches if v['field']==field]
            if len(matches)!=1 or raw!=D(r.get('reference',r.get('unrounded'))):raise ValueError((index,token,raw))
            places=-token.as_tuple().exponent
            selected.append(dict(project=p,inventory_line=index,md_line=inv[index]['line'],md_column=r.get('md_column',''),
                prior=name,prior_csv_line=n,token_position=matches[0]['token_position'],printed=token,
                source=f,csv_lines=r['csv_lines'],field=field,denominator_or_unit=unit(p,field),
                calculation=METHOD.get(field,field),reconstructed=calc,places=places,rounded=round(D(calc),places),
                status='matched' if token==round(D(calc),places) else 'difference'))
    lines=[]
    for i,r in inv.items():
        items=[x for x in output if x['inventory_line']==i]
        c=Counter(q['status'] for q in items)
        base=sum(x['inventory_line']==i and x['prior']=='selected' for x in selected)
        if base!=int(queue[i-2]['automated_comparisons']):raise ValueError('Original comparison count')
        lines.append(dict(inventory_line=i,project=items[0]['project'],paper=r['paper'],md_line=r['line'],
            tokens=len(items),prior_comparisons=base,matched=c['keyed']+c['derived']+c['input'],
            protocol=c['protocol'],unresolved=c['reference_review']+c['identifier_or_context_review'],
            rounding_review=c['difference'],human_review='open'))
    projected=D(original['HF-01','decisions',4]['npv_usd'])-D(original['HF-01','decisions',3]['npv_usd'])
    p='HF-01'
    precise=val('decisions',4,'npv_usd')-val('decisions',3,'npv_usd')
    precision=[dict(project='HF-01',inventory_line=111,md_line=86,source='projects/HF-01/results/decisions.csv',
                    field='npv_usd',csv_lines='4 minus 3',reported=numeric(inv[111]['tokens_requiring_review'].split()[0]),
                    calculation=name,unrounded=x,cents=round(x,2),status='human rounding decision')
               for name,x in [('subtract stored table cells',projected),('subtract before rounding',precise)]]
    return {'tables':report,'inventory':output,'prior':selected,'lines':lines,'precision':precision}

def save(where):
    data=build()
    where.mkdir()
    for name,records in data.items():
        with (where/(name+'.csv')).open('x',newline='',encoding='utf-8') as f:
            out=csv.DictWriter(f,fieldnames=list(records[0]),lineterminator='\n')
            out.writeheader()
            out.writerows(records)
if __name__=='__main__':save(Path(sys.argv[1]))
