"""Check Calc values against preserved decision ledgers. No app or network needed."""
import csv,json,math,sys
from pathlib import Path
from verify_calc import D,RA,VC,digest,read,check_sources,plans

def verify(d):
    if not __debug__:raise RuntimeError('Checks require normal Python assertion mode')
    check_sources()
    assert set(d['digests'])=={'CalcCheck.java','verify_calc.py','inputs.sha256'}
    for key,value in d['digests'].items():assert digest(D/key)==value,key
    assert d['engine'].startswith('LibreOffice ')
    grants,pay=plans()
    first,second=d['RA-02'],d['VC-01']
    assert len(grants)==len(first)==2257 and len(pay)==len(second)==38
    assert first[0]==first[-1]
    assert first[0][:13]==['Fits limits',127000,770000,5,4,0,3000,130000,84,'Complete',78,56,50]
    assert second[0]==second[-1]
    assert first[0][13:]==[0,0,0,1,0,2,0,0,0,3,0,0,0,1,0,0] and second[0][103:]==[3,50,100,30000,110]
    def changes(arr,indices):
        return [[(i,r[i]) for i in indices if r[i]!=arr[0][i]] for r in arr[-10:-1]]
    assert changes(first,[7,8,*range(13,29)])==[[(i,v)] for i,v in [(7,''),(8,-1),(14,''),(14,1.5),(15,1),(7,126999),(8,77),(8,78),(7,127000)]]
    assert changes(second,range(103,108))==[[(i,v)] for i,v in [(103,''),(103,2),(103,0),(104,0),(104,130),(105,''),(106,0),(106,-1),(107,'')]]
    assert second[0]==second[1+next(i for i,r in enumerate(read(VC/'results/summary.csv')[1:]) if (r['lag'],r['share_pct'],r['outside_pct'])==('3','50','100'))]
    schedules=read(RA/'results/feasible.csv')
    assert len(schedules)==2246
    counts={}
    for j,(r,actual) in enumerate(zip(schedules,first[1:]),2):
        c,a,k,n,b,h=[int(r[x]) for x in 'internal_usd award_usd priorities grants budget_usd monthly_hours'.split()]
        expected=['Fits limits' if n else 'No selection',c,a,k,n,0,b-c,b,h,'Complete',int(r['m1']),int(r['m2']),int(r['m3'])]
        starts={x[0]:int(x[1:]) for x in r['schedule'].split() if x!='none'}
        for project in read(RA/'proposals.csv'):
            expected.extend([int(project['late_by']) if r['files']=='delayed' else 0,starts.get(project['id'],0)])
        assert actual==expected,(j,r,actual,expected)
        counts[actual[0]]=counts.get(actual[0],0)+1
    assert [r[0] for r in first[-10:-1]]==['Input needed']*4+['Revise']*3+['Fits limits']*2
    assert [r[0] for r in second[-10:-1]]==['Review terms','Review terms','Complete','Complete','Review terms','Review terms','Complete','Review terms','Check source']
    assert first[-5][6]==-1 and first[-4][10]==78 and first[-4][8]==77
    def case(r):return tuple(r[k] for k in ('plan','lag','share_pct','outside_pct'))
    src=read(VC/'results/summary.csv')
    cash=read(VC/'results/cash.csv')
    assert len(src)==len(set(map(case,src)))==28 and len(cash)==448
    worst=0;tested=0
    for ix,r in enumerate(src[1:],1):
        line=second[ix]
        assert line[0]=='Complete' and len(line)==108
        assert line[103:]==[int(r['lag']),int(r['share_pct']),int(r['outside_pct']),30000,110]
        for j,ref in enumerate([src[0],r]):
            expected=list(map(float,list(ref.values())[4:]))
            actual=[line[1+2*i+j]*(100 if i==5 else 1) for i in range(11)]
            subset=[x for x in cash if case(x)==case(ref)]
            assert [int(x['month']) for x in subset]==list(range(1,17))
            for i,x in enumerate(subset):
                a=23+5*i
                if not j:assert math.isclose(line[a+2],line[a+1]-line[a],rel_tol=0,abs_tol=1e-6)
                expected.extend([float(x['closing']),float(x['pending'])])
                actual.extend([line[a+j],line[a+3+j]])
            assert len(actual)==len(expected)==43
            for k,(u,v) in enumerate(zip(actual,expected)):
                diff=abs(u-v)
                assert math.isfinite(diff) and diff<=1e-6,(case(ref),k,u,v)
                worst=max(worst,diff);tested+=1
    return dict(utc=d['utc'],engine=d['engine'],java=d['java'],grant_rows=len(schedules),**counts,
                payment_pairs=27,summary_and_balance_cells=tested,month_differences=432,largest_absolute_error=worst,
                warnings_and_boundaries=18,restored=True)
if __name__=='__main__':print(json.dumps(verify(json.loads(Path(sys.argv[1]).read_text())),indent=2))
