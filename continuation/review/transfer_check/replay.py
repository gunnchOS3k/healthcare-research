"""Check printed directions across matched settings, no model fitting."""
from pathlib import Path
from collections import Counter
from decimal import Decimal,localcontext
import csv,hashlib,io,sys,re
D=Path(__file__).resolve().parent
C=D.parents[1]
sys.path.insert(0,str(C))
from learning.reading_pairs import PAIRS
from learning.codes import sentinel,legend
LABEL={'HI-01','HI-02','HI-04','HI-05','GH-05'}
def check(ok,err):
    if not ok:raise ValueError(err)
def read(path):
    with path.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def encode(rows):
    buf=io.StringIO()
    w=csv.DictWriter(buf,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader();w.writerows(rows);return buf.getvalue().encode()
def verify():
    for line in (D/'inputs.sha256').read_text().splitlines():
        h,p=line.split('  ',1)
        check(hashlib.sha256((D/p).read_bytes()).hexdigest()==h,p)
def rules():
    result={}
    for line in (D/'switches.txt').read_text().splitlines():
        k,a,b=line.replace('_',' ').split('|')
        check(k not in result and len(PAIRS[k].first)==1,k)
        result[k]=a,b
    check(set(result)=={k for k,p in PAIRS.items() if len(p.first)==1},'rules')
    return result
def replacement(key,src,dst):
    left=src.startswith('^');right=src.endswith('$')
    check((left,right)==(dst.startswith('^'),dst.endswith('$')),src)
    old,new=[u.strip('^$') for u in (src,dst)]
    check(old and new and old!=new,'empty or duplicate')
    matches=[i for i in range(len(key)) if key.startswith(old,i) and (not left or i==0) and (not right or i+len(old)==len(key))]
    if not matches:return None
    check(len(matches)==1,(key,src,dst))
    i=matches[0]
    return key[:i]+new+key[i+len(old):]
def transform(k,key,spec,inverse=False):
    if len(key)==1:
        a,b=spec[k]
        new=replacement(key[0],b,a) if inverse else replacement(key[0],a,b)
        return None if new is None else (new,)
    pair=PAIRS[k]
    col,=[i for i,(x,y) in enumerate(zip(pair.first,pair.second)) if x!=y]
    a,b=pair.first[col],pair.second[col]
    if inverse:a,b=b,a
    return key[:col]+(b,)+key[col+1:] if key[col]==a else None
def effect(k,m,a,b):
    if k in LABEL:return '',a+' → '+b
    if sentinel(k,m,a) or sentinel(k,m,b):
        return '','status'
    check(a and b,(k,m))
    with localcontext() as ctx:
        ctx.prec=100
        delta=Decimal(b)-Decimal(a)
        check(delta.is_finite(),(k,m,a,b))
        return format(delta,'f'),'down' if delta<0 else 'up' if delta>0 else 'tie'
def index(rows,n,m):
    out={}
    for i,r in enumerate(rows,2):
        key=tuple(list(r.values())[:n])
        check(key not in out and len(key)==n and m in r and r[m].strip(),('key or value',key,m))
        out[key]=i,r[m]
    return out
def audit():
    verify()
    fields={x.split()[0]:x.split()[1] for x in (C/'learning/questions.txt').read_text().splitlines()}
    receipts={r['project']:r for r in read(C/'audit/applied_rebuild.csv')}
    catalog={r['id']:r for r in read(C/'labs/catalog.csv')}
    ids=[r['id'] for r in read(C/'inputs/handoff/control/projects_120.csv')]
    check(len(ids)==120 and set(ids)==set(fields)==set(PAIRS)==set(receipts)==set(catalog),'coverage')
    records=[];summary=[];excluded=[]
    spec=rules()
    for k in ids:
        m=fields[k];p=PAIRS[k];source='labs/'+k+'/comparison.csv'
        tab=C/source
        rr=receipts[k];sha=hashlib.sha256(tab.read_bytes()).hexdigest()
        parent=tab
        if rr['module']=='informatics':
            parent=C/'informatics/results'/rr['primary']
            sub=[{f:v for f,v in row.items() if f!='project'} for row in read(parent) if row['project']==k]
            check(encode(sub)==tab.read_bytes(),('project slice',k))
        check(hashlib.sha256(parent.read_bytes()).hexdigest()==rr['stored_sha256']==rr['rerun_sha256'],('receipt',k))
        values=index(read(tab),len(p.first),m)
        check(len(values)==int(rr['records'])==int(catalog[k]['rows']),k)
        check(transform(k,p.first,spec)==p.second,k)
        base,direction=effect(k,m,values[p.first][1],values[p.second][1])
        check(direction not in ('tie','status') and (k in LABEL or base),k)
        matches=[];orphan=0;other=0
        for key,(a,x) in values.items():
            ykey=transform(k,key,spec)
            xkey=transform(k,key,spec,True)
            check(not (ykey and xkey),('ambiguous side',k,key))
            if ykey is None and xkey is None:
                other+=1;continue
            mate=ykey or xkey
            check(transform(k,mate,spec,bool(ykey))==key,('asymmetry',k,key))
            if mate not in values:
                orphan+=1
                excluded.append(dict(id=k,row=a,side='first' if ykey else 'second',actual=' | '.join(key),absent=' | '.join(mate)))
                continue
            if not ykey:continue
            b,y=values[ykey]
            delta,trend=effect(k,m,x,y)
            result=('status' if trend=='status' else 'tie' if trend=='tie' else 'same' if trend==direction
                    else 'different label' if k in LABEL else 'opposite')
            matches.append(dict(id=k,field=m,first_row=a,second_row=b,lesson=int(key==p.first),first=' | '.join(key),
                second=' | '.join(ykey),first_value=x,second_value=y,delta=delta,direction=trend,comparison=result,
                first_status=legend(k)[m] if sentinel(k,m,x) else '',second_status=legend(k)[m] if sentinel(k,m,y) else ''))
        check(sum(r['lesson'] for r in matches)==1 and len(values)==2*len(matches)+orphan+other,k)
        counts=Counter(r['comparison'] for r in matches)
        nums=[Decimal(r['delta']) for r in matches if r['delta']]
        summary.append(dict(id=k,field=m,factor=p.factor,before=p.before,after=p.after,unit='tracts retained from the central list of that size' if k=='PH-02' else p.unit,
            lesson_delta=base,lesson_direction=direction,matched=len(matches),same=counts['same'],opposite=counts['opposite'],
            ties=counts['tie'],statuses=counts['status'],different_label=counts['different label'],
            smallest=format(min(nums),'f') if nums else '',largest=format(max(nums),'f') if nums else '',
            unpaired=orphan,other_levels=other,total=len(values),evidence=catalog[k]['evidence'],table=source,sha256=sha))
        records.extend(matches)
    return summary,records,excluded
def outputs():
    return {name+'.csv':encode(rows) for name,rows in zip(['summary','pairs','unpaired'],audit())}
if __name__=='__main__':
    for name,payload in outputs().items():
        if '--write' in sys.argv:(D/name).write_bytes(payload)
        check((D/name).read_bytes()==payload,name)
        print(name,len(read(D/name)))
