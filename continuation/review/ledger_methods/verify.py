"""Independent rechecks for seven historical exercises. No study code imports."""
from pathlib import Path
import csv,math,statistics,io,sys,hashlib,re
from fractions import Fraction as F
from collections import Counter,defaultdict
from itertools import product
D=Path(__file__).resolve().parent
R=D.parents[2]
projects=dict(A04='HW-01',B02='HI-05',B03='HI-03',B05='AI-01',C01='WR-01',F01='DH-01',QI01='HQ-05')
def read(p):return list(csv.DictReader(p.read_text().splitlines()))
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def same(r,**desired):
    recomputed.setdefault(id(r),{}).update(desired)
    for k,x in desired.items():
        v=r[k]
        ok=(v==str(x)) if isinstance(x,(bool,str)) else (F(v)==x if isinstance(x,int) else (abs(float(v)-x)<=0.5*10**(-len(v.partition('.')[2]))+1e-10))
        if not ok:raise ValueError((k,v,x,r))
        counts[k]+=1
def src(name):
    sources.add(base/name)
    return read(base/name)
def out(name):
    if name not in exports:exports[name]=src('results/'+name+'.csv')
    return exports[name]
def check(line,file,method,unit,values):
    phrase=doc[line-1]
    pos=0
    for printed,value in values:
        pattern=r'[+−-]?(?:[0-9]{1,3}(?:,[0-9]{3})+|[0-9]+)(?:[.][0-9]+)?%?'
        m=next((x for x in re.finditer(pattern,phrase) if x.start()>=pos and x.group()==str(printed) and (line,x.start()) not in used),None)
        assert m,(code,line,printed,pos)
        used.add((line,m.start()))
        char=m.start()+1;pos=m.end()
        num=str(printed).replace(',','').replace('−','-').rstrip('%')
        tol=0.5*10**(-len(num.partition('.')[2])) if '.' in num or unit in ('percent','percentage points','absolute percent change') else 0
        delta=float(num)-value
        sources.add(base/file)
        claims.append([code,projects[code],line,char,printed,format(float(value),'.12g'),format(float(delta),'.9g'),tol,unit,file,method,
                       'agrees' if abs(delta)<=tol+1e-10 else 'review'])
def workforce():
    rows=src('cohorts.csv')
    def sums(band,area=None):
        sub=[r for r in rows if r['weekly_overtime']==band and (area is None or r['unit']==area)]
        return [sum(int(r[k]) for r in sub) for k in ['staff','voluntary_exits_90d','respondents','reported_exhaustion']]
    low,high='0-4','5+'
    (n,e,v,y),(m,f,w,z)=sums(low),sums(high)
    rate=lambda b,u:F(100*sums(b,u)[1],sums(b,u)[0])
    a,b,c,d=[rate(g,u) for g in [low,high] for u in ['North','South']]
    for r in out('cohorts_summary'):
        den,ex,resp,yes=sums(r['weekly_overtime'],r['unit'] if r['unit'] in ('North','South') else None)
        same(r,staff=den,exits=ex,exit_pct=100*ex/den,respondents=resp,yes=yes,missing=den-resp,
             response_pct=100*resp/den,respondent_yes_pct=100*yes/resp,low_pct=100*yes/den,high_pct=100*(yes+den-resp)/den)
    for r in out('common_mix'):
        p=F(r['north_pct'])/100
        lo=b+(a-b)*p;hi=d+(c-d)*p
        same(r,low_exit_pct=lo,high_exit_pct=hi,difference_pp=hi-lo)
    grid=out('exit_grid');rev=off=0
    for r in grid:
        x,lo,hi=map(int,[r['within_pp'],r['north_low_pct'],r['north_high_pct']])
        lhs=b+(a-b)*lo/100;rhs=b+(a-b)*hi/100+x
        same(r,low_exit_pct=lhs,high_exit_pct=rhs,difference_pp=rhs-lhs,reversal=(rhs-lhs)*x<0)
        rev+=x==-1 and rhs>lhs;off+=x==0 and rhs!=lhs
    by=Counter()
    for r in out('response_grid'):
        i=int(r['low_missing_yes']);g=[(z+j)*n-(y+i)*m for j in range(m-w+1)]
        neg=sum(x<0 for x in g);eq=g.count(0)
        same(r,low_yes_pct=100*(y+i)/n,high_tie_yes=str(g.index(0)) if eq else '',negative=neg,zero=eq,positive=len(g)-neg-eq)
        by.update((x>0)-(x<0) for x in g)
    assert n==m and c-a==d-b
    pairs=sum(by.values());lo=100*z/m-100*(y+n-v)/n;hi=100*(z+m-w)/m-100*y/n
    def wcheck(l,method,unit,*vals):check(l,'cohorts.csv',method,unit,vals)
    wcheck(11,'sum staff across all four cells','staff',('1,000',n+m))
    check(11,'results/exit_grid.csv','3 shifts by 11 by 11 compositions','settings',[(363,len(grid))])
    wcheck(13,'high minus low exit rates, pooled and magnitude within each unit','percentage points',('2.6',100*f/m-100*e/n),(1,a-c))
    check(13,'results/exit_grid.csv','strict reversals when shift is −1 over all such settings','pairs',[(45,rev),(121,sum(r['within_pp']=='-1' for r in grid))])
    wcheck(13,'high minus low among respondents, then among all staff using opposing imputations','percentage points',('+20.12',100*z/w-100*y/v),('−4.8',lo),('+40.2',hi))
    wcheck(38,'North share by band, pooled exit rates, North then South exit rates and equal mix','percent',('20%',100*sums(low,'North')[0]/n),('80%',100*sums(high,'North')[0]/m),('5.2%',100*e/n),('7.8%',100*f/m),('10%',a),('9%',c),('4%',b),('3%',d),('7%',(a+b)/2),('6%',(c+d)/2))
    check(46,'results/exit_grid.csv','nonzero pooled differences at zero shift','settings',[(110,off)])
    wcheck(48,'participation by band then affirmative among respondents','percent',('85%',100*v/n),('70%',100*w/m),('25.88%',100*y/v),('46.00%',100*z/w))
    wcheck(48,'cross product of missing yes counts, partition at equal all-staff proportions','pairs',('11,476',pairs),(300,by[-1]),(25,by[0]),('11,151',by[1]))
    wcheck(48,'tie shift followed by lower and higher missing counts','staff',(51,z-y),(75,n-v),(150,m-w))
    wcheck(48,'opposite imputations among all staff','percentage points',('−4.8',lo),('+40.2',hi))
    wcheck(52,'counterfactual higher North headcount only. 44 is stipulated','staff',(400,sums(high,'North')[0]))
    assert F(44,400)>F(sums(low,'North')[1],sums(low,'North')[0]) and d<b
def messages():
    w=src('windows.csv');z=[F(r['mean_abs_gyro_dps']) for r in w if r['mean_abs_gyro_dps']]
    t=sum(z);sizes=[len(z),len(w),sum(x!=0 for x in z)]
    x=out('roundtrip');trials=out('mutations')
    assert len({(r['minute'],r['path']) for r in x})==len(x)==48
    for r in x:
        row=w[int(r['minute'])-1];speed=row['mean_abs_gyro_dps']
        same(r,received=row['received_packets'],expected=row['expected_packets'],speed_dps=F(speed) if speed else '',
             state='missing' if not speed else 'zero' if F(speed)==0 else 'positive',matched=True)
    for path in ['AA','AB','BA','BB']:
        q=[r for r in trials if r['path']==path]
        assert len({r['trial'] for r in q})==len(q)==19 and Counter(r['outcome'] for r in q)=={'match':2,'mismatch':2,'reject':15}
        assert all(r['outcome']==r['expected'] for r in q)
    check(15,'results/roundtrip.csv','unique path and minute','comparisons',[(48,len(x))])
    check(15,'results/mutations.csv','all interventions, then rejected interventions','tests',[(76,len(trials)),(60,sum(r['outcome']=='reject' for r in trials))])
    check(72,'windows.csv','sum received, sum expected over twelve source windows','packets',[(625,sum(int(r['received_packets']) for r in w)),(720,sum(int(r['expected_packets']) for r in w))])
    check(72,'windows.csv','measured zeros in order, then unknown','minute index',list(zip([1,10,7],[int(r['end_min']) for s in ['0',''] for r in w if r['mean_abs_gyro_dps']==s])))
    for l in [15,87]:
        vals=list(zip(['9.67','8.87','11.82'],[t/n for n in sizes]))
        check(l,'windows.csv','sum of measured summaries, divide by available, all or positive windows in order','deg/s',vals[:2] if l==15 else [('106.4',t)]+vals)
    assert all(int(r['expected_packets'])==60 for r in w)
    check(13,'results/mutations.csv','distinct edits per route','trials',[(19,len(set(r['trial'] for r in trials)))])
    check(31,'windows.csv','common expectation','packets',[(60,int(w[0]['expected_packets']))])
    check(59,'results/mutations.csv','total across four paths','comparisons',[(76,len(trials))])
def signal():
    audit=out('audit');groups=defaultdict(list)
    for r in audit:groups[r['scenario'],r['rule']].append(r)
    assert len(groups)==48 and all(len({(r['device'],r['minute']) for r in g})==len(g)==48 for g in groups.values())
    for r in out('quality'):
        g=groups[r['scenario'],r['rule']];limit=int(r['minimum'])
        c=Counter((int(a['valid'])>=limit,int(a['credited'])>=limit) for a in g)
        usable=c[1,1]+c[1,0]
        same(r,windows=len(g),usable=usable,usable_pct=100*usable/len(g),released=c[1,1]+c[0,1],correct_release=c[1,1],false_release=c[0,1],false_hold=c[1,0],correct_hold=c[0,0])
    for r in out('detection'):
        def hit(s):return bool(s) if r['fault']=='any' else r['fault'] in s.split()
        c=Counter((hit(a['truth']),hit(a['alarms'])) for a in groups[r['scenario'],r['rule']])
        pct=lambda a,b:100*a/(a+b) if a+b else ''
        same(r,tp=c[1,1],fp=c[0,1],fn=c[1,0],tn=c[0,0],sensitivity_pct=pct(c[1,1],c[1,0]),false_alarm_pct=pct(c[0,1],c[0,0]))
    full='clock+gap+copy+unit'
    def count(sc=full,rule='reconcile',key='valid',limit=8):return sum(int(a[key])>=limit for a in groups[sc,rule])
    def ck(l,reason,*vals):check(l,'results/audit.csv',reason,'device-minutes',vals)
    def bad(rule,affirmative):
        return [a for a in groups[full,rule] if (int(a['credited'])>=8)==affirmative and (int(a['valid'])>=8)!=affirmative]
    row=count(full,'rows','credited');rel=count(full,'reconcile','credited')
    g=groups[full,'reconcile']
    tp=sum(bool(a['truth'] and a['alarms']) for a in g)
    u=[a for a in g if 'unit' in a['truth']]
    found=sum('unit' in a['alarms'] for a in u)
    ck(13,'four edits, threshold eight. Truth, row releases and false releases, strict false holds, reconciliation releases and detection counts',
       (18,count()),(48,len(g)),(36,row),(18,len(bad('rows',True))),(11,len(bad('strict',False))),(21,rel),(44,tp),(15,len(u)))
    n=count('clean');clk=count('clock');gap=count('gap');both=count('clock+gap')
    ck(54,'unique valid minutes at threshold eight. Individual losses add, joint loss uses the same minute only once',
       (48,n),(33,clk),(32,gap),(22,both),(31,n*2-clk-gap),(26,n-both),(48,count('unit')),(32,gap),(30,count('gap+copy')),(28,count('gap+unit')),(18,count()))
    check(54,'results/audit.csv','joint eligible divided by clean eligible','percent',[('37.50%',100*count()/n)])
    errors=bad('reconcile',True)
    assert {(r['device'],r['minute'],r['valid'],r['credited']) for r in errors}=={('B','7','7','8'),('B','12','7','8'),('D','5','7','8')}
    ck(66,'all edits, any alarm and any planted fault, then reconciliation and unit-only scenario',
       (36,sum(bool(a['alarms'] and a['truth']) for a in groups[full,'rows'])),(44,sum(bool(a['truth']) for a in g)),(44,sum(bool(a['truth'] and a['alarms']) for a in groups[full,'strict'])),(44,tp),(19,sum(bool(a['truth']) for a in groups['unit','reconcile'])),(48,len(groups['clean','strict'])))
    ck(68,'reconciliation with all edits and nine-slot minimum, eligible then released',(13,count(limit=9)),(14,count(key='credited',limit=9)))
    assert count('copy')==count('unit')==48
    ids=lambda k,t:{(r['device'],int(r['minute'])) for r in g if int(r[k])>=t}
    assert ids('valid',10)==ids('credited',10)
    assert ids('credited',9)-ids('valid',9)=={('D',10)}
    assert found==5 and count(limit=10)==count(key='credited',limit=10)==7
    clean=src('clean.csv')
    assert {(r['device'],int(r['seq'])) for r in clean}==set(product('ABCD',range(120)))
    ck(11,'minutes per device',(12,len(clean)//40))
    check(11,'clean.csv','four devices by 120 slots','planned observations',[(480,len(clean))])
    check(11,'results/audit.csv','distinct fault combinations','scenarios',[(16,len({a['scenario'] for a in audit}))])
    assert int(clean[0]['time_ms'])-3000==10
    first=[a for a in g if a['device']=='A' and a['minute']=='1'][0]
    assert int(first['valid'])==int(first['credited'])==8 and set(first['alarms'].split())=={'gap','copy','unit'}
    check(74,'results/audit.csv','same 48 device-minutes repeated in each scenario','scenarios',[(16,len(groups)//3)])
def forecast():
    rows=src('demand.csv');scores={};sel={}
    models=['lag7','mean7','weekday4','neighbors3']
    areas=['Meadow','Harbor','Central','Market'];index={r['date']:i for i,r in enumerate(rows)}
    for area in areas:
        y=[int(r[area]) for r in rows]
        def recent(i):return sum(y[i-7:i])
        for i in range(63,len(y)):
            pairs=sorted((abs(recent(i)-recent(i-l)),l) for l in range(7,57,7))
            sel[area,i]=pairs
            pred={'lag7':y[i-7],'mean7':F(recent(i),7),'weekday4':F(sum(y[i-7*k] for k in range(1,5)),4)}
            for k in [1,3,5]:pred['neighbors'+str(k)]=F(sum(y[i-l] for _,l in pairs[:k]),k)
            for model,x in pred.items():scores[area,i,model]=(y[i],x)
    raw=out('predictions')
    assert len(raw)==4*4*112
    assert {(r['target'],r['area'],r['model']) for r in raw}==set(product([r['date'] for r in rows[63:]],areas,models))
    for r in raw:
        a=r['area'];i=index[r['target']];model=r['model']
        y,x=scores[a,i,model]
        same(r,group='low' if a in areas[:2] else 'high',actual=y,forecast=x,abs_error=abs(y-x),shortfall=max(F(0),y-x),origin=rows[i-1]['date'],window=(i-63)//28+1,
             selected_lags=' '.join(str(v) for _,v in sel[a,i][:3]) if model=='neighbors3' else '')
    def metrics(model,group='all',block=None):
        vals=[(y,x) for (a,i,m),(y,x) in scores.items() if m==model and group in ('all',a,'low' if a in areas[:2] else 'high') and (not block or (i-63)//28+1==block)]
        n=len(vals);total=sum(y for y,x in vals);err=sum((abs(y-x) for y,x in vals),F(0))
        miss=sum((max(y-x,0) for y,x in vals),F(0));under=sum(y>x for y,x in vals)
        return dict(days=n,actual=total,mae=err/n,wape_pct=100*err/total,under_days=under,under_pct=F(100*under,n),shortfall=miss,shortfall_pct=100*miss/total,bias=F(sum(x-y for y,x in vals),n))
    for name in ['neighbors','summary','windows']:
        for r in out(name):
            same(r,**metrics('neighbors'+r['k'] if name=='neighbors' else r['model'],r['group'],int(r.get('window',0))))
    def fc(l,reason,unit,*vals):check(l,'demand.csv',reason,unit,vals)
    a,b,c,d=models
    fc(13,'three-match then four-weekday mean absolute errors','arrivals per area-day',('3.575',metrics(d)['mae']),('3.654',metrics(c)['mae']))
    fc(13,'four-weekday then three-match sum of positive deficits','arrivals',('898.25',metrics(c)['shortfall']),(940,metrics(d)['shortfall']))
    fc(13,'low volume deficit divided by actual demand, recent mean then three matches','percent',('17.46%',metrics(b,'low')['shortfall_pct']),('19.19%',metrics(d,'low')['shortfall_pct']))
    fc(37,'four areas by 112 targets','area-days',(448,metrics(d)['days']))
    fc(37,'sum target counts across all, low and high volume','arrivals',('14,207',metrics(d)['actual']),('1,433',metrics(d,'low')['actual']),('12,774',metrics(d,'high')['actual']))
    lo=metrics(d,'low');hi=metrics(d,'high')
    fc(46,'three matches. Fraction of area-days with deficits by volume group','percent',('50.00%',lo['under_pct']),('51.79%',hi['under_pct']))
    fc(46,'low minus high positive deficit shares of actual demand','percentage points',('13.98',lo['shortfall_pct']-hi['shortfall_pct']))
    fc(55,'match counts 3, 5 and 1 on the same 448 targets','arrivals per area-day',('3.575',metrics(d)['mae']),('3.562',metrics('neighbors5')['mae']),('4.158',metrics('neighbors1')['mae']))
    fc(55,'low-volume deficit share, 3 then 5 matches','percent',('19.19%',lo['shortfall_pct']),('19.80%',metrics('neighbors5','low')['shortfall_pct']))
    assert 0<metrics(c,'all',1)['mae']-metrics(d,'all',1)['mae']<F(1,1000)
    assert sel['Meadow',63][:4]==[(0,56),(1,7),(1,21),(1,42)] and scores['Meadow',63,d][1]==F(19,3)
    fc(11,'calendar, lookback, target count then block size','days',(175,len(rows)),(63,index[raw[0]['target']]),(112,len({r['target'] for r in raw})),(28,len({r['target'] for r in raw if r['window']=='1'})))
    import datetime
    assert [r['date'] for r in rows]==[(datetime.date(2025,1,6)+datetime.timedelta(days=i)).isoformat() for i in range(175)]
    fc(25,'consecutive complete weeks','weeks',(25,len(rows)//7))
    fc(57,'distance-one lags, followed by perfect match','days',(7,sel['Meadow',63][1][1]),(21,sel['Meadow',63][2][1]),(42,sel['Meadow',63][3][1]),(56,sel['Meadow',63][0][1]))
    fc(57,'Meadow forecast, numerator and denominator','arrivals and matched dates',(19,scores['Meadow',63,d][1].numerator),(3,scores['Meadow',63,d][1].denominator))
def vectors():
    t=src('traces.csv');frames=src('rotations.csv');masks=src('masks.csv')
    feats={};ref={};names=('x_rms','vector_rms','peak','step_rms')
    for motion,ch in product(['cycle','pulse','mixed'],['accel','gyro']):
        xyz=['ax','ay','az'] if ch=='accel' else ['wx','wy','wz']
        u={int(r['sample']):[float(r[x]) for x in xyz] for r in t if r['motion']==motion}
        assert set(u)==set(range(200))
        for f in frames:
            mat=[[float(f[x]) for x in keys] for keys in ['abc','def','ghi']]
            rot={i:a if i<int(f['start']) else [sum(x*y for x,y in zip(a,row)) for row in mat] for i,a in u.items()}
            for mask in masks:
                ids=sorted(set(u)-set(map(int,mask['missing'].split())))
                sq=[sum(a*a for a in rot[i]) for i in ids]
                step=[math.dist(rot[i],rot[j])**2 for i,j in zip(ids,ids[1:]) if j==i+1]
                k=(motion,ch,f['frame'],mask['loss'],mask['seed'])
                feats[k]=dict(samples=len(ids),pairs=len(step),x_rms=math.sqrt(sum(rot[i][0]**2 for i in ids)/len(ids)),
                    vector_rms=math.sqrt(sum(sq)/len(ids)),peak=math.sqrt(max(sq)),step_rms=math.sqrt(sum(step)/len(step)))
    def get(r):return tuple(r[a] for a in ['motion','channel','frame','loss','seed'])
    assert len(out('features'))==len(feats)==984 and {get(r) for r in out('features')}==set(feats)
    assert len(out('comparisons'))==3936 and {(get(r),r['feature']) for r in out('comparisons')}==set(product(feats,names))
    for r in out('features'):same(r,**feats[get(r)])
    errors=defaultdict(list)
    for r in out('comparisons'):
        k=get(r);f=r['feature']
        x=feats[k][f];y=feats[k[:2]+('native','intact','0')][f]
        e=100*abs(x-y)/abs(y)
        same(r,reference=y,observed=x,error_pct=e)
        errors[k[:4]+(f,)].append(e)
    for r in out('stability'):
        a=sorted(errors[get(r|{'seed':''})[:4]+(r['feature'],)])
        same(r,trials=len(a),defined=len(a),median_pct=statistics.median(a),p90_pct=a[math.ceil(0.9*len(a))-1],worst_pct=a[-1])
    def e(loss,f='peak',frame='quarter',motion='pulse',ch='gyro'):
        return sorted(errors[motion,ch,frame,loss,f])
    def v(l,d,*vals):check(l,'traces.csv',d,'absolute percent change',vals)
    x=e('burst');a=e('burst','vector_rms');y=e('scattered');change=e('intact','step_rms','remount')[0]
    rot=e('intact','x_rms','quarter','cycle')[0]
    v(13,'cycle x RMS rotation, peak maxima for pulse masks, worst burst vector RMS, intact remount step RMS',
      ('25%',rot),('1.48%',max(y)),('94.90%',max(x)),('79.52%',max(a)),('286.28%',change))
    check(53,'traces.csv','3 motions × 2 channels × 4 frames × 41 masks. Four features per record','records or comparisons',[(984,len(feats)),('3,936',sum(map(len,errors.values())))])
    v(53,'cycle angular velocity x RMS quarter turn and tilt, then quarter turn acceleration x RMS',('25%',rot),('40%',e('intact','x_rms','tilt','cycle')[0]),('31.35%',e('intact','x_rms','quarter','cycle','accel')[0]))
    v(66,'18th smallest of 20 burst peak changes',('92.41%',x[17]))
    assert sum(j<1e-9 for j in x)==15
    assert next(r['missing'] for r in masks if r['seed']=='6113' and r['loss']=='burst').split()==list(map(str,range(82,122)))
    intact=feats['pulse','gyro','native','intact','0'];lost=feats['pulse','gyro','quarter','burst','6113']
    check(66,'traces.csv','intact versus loss of samples 82–121, peak then vector RMS','degrees/second',
        [('421.12',intact['peak']),('21.48',lost['peak']),('98.01',intact['vector_rms']),('20.08',lost['vector_rms'])])
    v(68,'native pulse acceleration maxima for scattered then contiguous loss, followed by cycle gyro burst vector RMS',
      ('0.90%',max(e('scattered','peak','native','pulse','accel'))),('94.44%',max(e('burst','peak','native','pulse','accel'))),
      ('10.82%',max(e('scattered','vector_rms','native','pulse','accel'))),('85.03%',max(e('burst','vector_rms','native','pulse','accel'))),
      ('2.38%',max(e('burst','vector_rms','native','cycle'))))
    check(72,'traces.csv','intact pulse step RMS before and after remount at sample 100','degrees/second',
      [('11.23',intact['step_rms']),('43.38',feats['pulse','gyro','remount','intact','0']['step_rms'])])
    v(72,'intact pulse step RMS after remount',('286.28%',change))
    missing=[set(map(int,r['missing'].split())) for r in masks if r['loss']!='intact']
    assert all(len(q)==40 and min(q)>=0 and max(q)<200 for q in missing)
    check(11,'masks.csv','scattered then contiguous','masks',[(20,sum(r['loss']==g for r in masks)) for g in ['scattered','burst']])
    check(11,'masks.csv','deleted and total per trace','samples',[(40,len(missing[0])),(200,len(u))])
    check(41,'masks.csv','retained fraction of the original vector positions','percent',[('80%',100*(len(u)-len(missing[0]))/len(u))])
def batch():
    raw=src('windows.csv')
    for r in out('example'):
        m=int(r['minute']);wid=int(r['width_min']);pk=int(raw[m-1]['received_packets'])
        ready=60*wid*((m+wid-1)//wid)
        same(r,packets=pk,held=int(pk*100<60*int(r['threshold_pct'])),ready_sec=ready,start_sec=ready,finish_sec=ready,lag_sec=ready-m*60)
    def clock(pt,limit,w,setup,shift,detail=None):
        items=[];packets=[]
        for i in range(60):
            t=(i-shift)%60
            pk=0 if ((pt in ['burst','mixed'] and t<6) or (pt=='scattered' and t%10==0)) else 55 if ((pt=='partial' and t%10==0) or (pt=='mixed' and 30<=t<36)) else 60
            packets.append(pk)
            items.append(pk*100<60*limit)
        finish=work=0;wait=[];delayed=[]
        for last in range(w,61,w):
            cost=setup+5*w+25*sum(items[last-w:last])
            start=max(finish,last*60)
            finish=start+cost;work+=cost
            for j in range(last-w,last):
                wait.append(finish-(j+1)*60)
                if items[j]:delayed.append(wait[-1])
                if detail is not None:
                    detail[j+1]=dict(packets=packets[j],held=int(items[j]),ready_sec=last*60,start_sec=start,finish_sec=finish,lag_sec=wait[-1])
        return dict(reviews=60//w,held=sum(items),work_sec=work,mean_lag_sec=sum(wait)/60,worst_hold_sec=max(delayed,default=''),breaches=sum(x>180 for x in delayed),overrun_sec=finish-3600)
    by=defaultdict(list)
    def key(r):return (r['pattern'],int(r['threshold_pct']),int(r['width_min']),int(r['setup_sec']))
    burst_rows=out('burst')
    assert len(burst_rows)==180
    assert {(int(r['width_min']),int(r['minute'])) for r in burst_rows}==set(product([1,2,4],range(1,61)))
    for w in [1,2,4]:
        info={}
        clock('burst',95,w,45,0,info)
        for r in burst_rows:
            if int(r['width_min'])==w:
                same(r,pattern='burst',threshold_pct=95,setup_sec=45,shift=0,**info[int(r['minute'])])
    sessions=out('sessions')
    assert len(sessions)==5400 and {key(r)+(int(r['shift']),) for r in sessions}==set(product(
        ['clean','scattered','burst','partial','mixed'],[90,95],[1,2,4],[0,15,45],range(60)))
    for r in sessions:
        res=clock(*key(r),int(r['shift']));same(r,**res)
        by[key(r)].append(res)
    assert len(by)==90 and all(len(g)==60 for g in by.values())
    for r in out('summary'):
        g=by[key(r)];n=sum(a['held'] for a in g)
        same(r,reviews=g[0]['reviews'],held=g[0]['held'],work_sec=g[0]['work_sec'],mean_lag_sec=statistics.mean(a['mean_lag_sec'] for a in g),
             worst_hold_sec=max(a['worst_hold_sec'] for a in g),breach_pct=100*sum(a['breaches'] for a in g)/n if n else '',max_overrun_sec=max(a['overrun_sec'] for a in g))
    def l(line,d,unit,*vals):check(line,'results/sessions.csv',d,unit,vals)
    widths=[1,2,4];burst=[by['burst',95,w,45] for w in widths]
    l(15,'six consecutive losses at 95%, setup 45 seconds, widths 1, 2, 4','active seconds',*zip(['3,150','1,800','1,125'],[g[0]['work_sec'] for g in burst]))
    l(15,'same settings, maximum over held slots and 60 offsets','seconds',*zip([150,165,345],[max(a['worst_hold_sec'] for a in g) for g in burst]))
    l(15,'four-minute width, held slots above 180 seconds then all held slots','slots',(255,sum(a['breaches'] for a in burst[-1])),(360,sum(a['held'] for a in burst[-1])))
    hold=[int(a['end_min']) for a in raw if int(a['received_packets'])<57]
    lag=[60*((-i)%4) for i in range(1,13)]
    check(59,'windows.csv','received below 57 packets','minute index',list(zip([4,7,8,12],hold)))
    check(59,'windows.csv','no service cost, four-minute close minus each slot end, mean then maxima among held and all','seconds',[(90,statistics.mean(lag)),(60,max(lag[i-1] for i in hold)),(180,max(lag))])
    l(61,'two-minute partial, setup 45, 95% then 90%','active seconds',('1,800',by['partial',95,2,45][0]['work_sec']),('1,650',by['partial',90,2,45][0]['work_sec']))
    g=by['burst',95,4,15]
    l(78,'four-minute burst, setup 15, held slots above 180 seconds / all held','percent',('62.5%',100*sum(a['breaches'] for a in g)/sum(a['held'] for a in g)))
    assert {by['burst',95,w,0][0]['work_sec'] for w in widths}=={450}
    mx=[by['mixed',95,w,45][0]['work_sec'] for w in [2,1]]
    l(78,'mixed, 95%, setup 45, two slots, one slot and the difference','active seconds',('1,950',mx[0]),('3,300',mx[1]),('1,350',mx[1]-mx[0]))
    l(13,'distinct configurations, then offsets per configuration','counts',(90,len(by)),(60,len(g)))
    l(53,'all configurations crossed with all minute shifts','sessions',('5,400',len(sessions)))
    assert all(a['breaches']==0 for k,gp in by.items() if k[2]<=2 for a in gp)
    l(82,'reduction in review events, one-minute to two-minute width','events per hour',(30,burst[0][0]['reviews']-burst[1][0]['reviews']))
    def cost(n,held):return 45+5*n+25*held
    l(74,'setup 45. One held, extra backlog, two held, extra wait, two-slot total, four held, extra wait','seconds',(75,cost(1,1)),(15,cost(1,1)-60),(105,cost(2,2)),(60,60*(2-1)),(165,cost(2,2)+60),(165,cost(4,4)),(180,60*(4-1)))
    check(31,'windows.csv','expected positions in the short trace','windows',[(12,len(raw))])
    check(31,'windows.csv','inclusive 95% of scheduled packets and common expectation','packets',[(57,math.ceil(95*int(raw[0]['expected_packets'])/100)),(60,int(raw[0]['expected_packets']))])
def forms():
    weeks=src('weeks.csv')+src('audit.csv')
    def total(phase,omit=0,only=0):
        q=[r for r in weeks if r['phase']==phase and int(r['week'])!=omit and (not only or int(r['week'])==only)]
        return [sum(int(r.get(k,0)) for r in q) for k in ['eligible','complete','total_minutes','invalid_complete']]
    def score(n,k,t,v):return 100*k>=95*n and t<=14*n  # k already reflects any applicable corrections
    for table in ['phases','weekly','omissions','thresholds','audit_sensitivity']:
        for r in out(table):
            phase=r['phase'];omit=int(r.get('omitted_week',0))
            n,k,t,v=total(phase,omit,int(r.get('week',0)))
            b,j,m,_=total('baseline',omit)
            k-=int(r.get('reclassified',0));avg=F(t,n)+F(r.get('added_min',0));diff=avg-F(m,b)
            same(r,meets_both=100*k>=int(r.get('target_pct',95))*n and diff<=F(r.get('allowance_min',1)))
            if table!='thresholds':
                same(r,eligible=n,complete=k,complete_pct=100*k/n,mean_min=avg,change_min=diff)
            if table=='omissions':same(r,baseline_min=F(m,b))
            if table in ['weekly','phases']:
                if phase=='followup':same(r,invalid_complete=v,audited_pct=100*(k-v)/n,audited_meets_both=score(n,k-v,t,v))
                else:same(r,invalid_complete='',audited_pct='',audited_meets_both='')
    b,j,m,_=total('baseline');n,k,t,_=total('prompt');a,c,d,_=total('revised');h,y,z,v=total('followup')
    def w(l,unit,reason,*vals):check(l,'weeks.csv',reason,unit,vals)
    w(13,'percent','baseline, prompt then revised',('80%',100*j/b),('95%',100*k/n),('95%',100*c/a))
    w(13,'minutes per eligible form','prompt minus baseline',('3.5',t/n-m/b))
    check(13,'audit.csv','raw then valid completions, each over all eligible','forms',[(116,y),(120,h),(113,y-v),(120,h)])
    w(42,'forms','prompt minus baseline',(18,k-j))
    w(42,'minutes','prompt minus baseline then prompt minus revised',(420,t-m),(300,t-d))
    good=[i for i in range(9,13) if score(*total('revised',only=i))]
    assert good==[10,11]
    w(42,'week','revised weeks meeting both limits',*zip([10,11],good))
    den,_,s,_=total('baseline',3)
    w(50,'minutes then forms then minutes per form','exclude week 3',('1,210',s),(95,den),('12.74',s/den))
    check(50,'audit.csv','valid follow-up completions per eligible','percent',[('94.17%',100*(y-v)/h)])
    approved=[int(r['week']) for r in weeks if r['phase']=='followup' and score(int(r['eligible']),int(r['complete'])-int(r['invalid_complete']),int(r['total_minutes']),0)]
    assert approved==[14]
    check(50,'audit.csv','weekly completion after audit and weekly time limits','week',[(14,approved[0])])
    passing=[(lost,F(extra,4)) for lost,extra in product(range(6),range(5)) if score(h,y-lost,z+F(extra,4)*h,v)]
    assert len(passing)==9
    check(52,'audit.csv','largest passing additional time over grid on raw weeks 13–16','minutes per form',[('0.5',max(q[1] for q in passing))])
    assert n==a==b==h
    w(11,'weeks then forms','weeks.csv plus audit.csv, total weeks then common phase denominator',(16,len(weeks)),(120,h))
