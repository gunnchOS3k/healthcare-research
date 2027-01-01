import csv,sys,hashlib
from pathlib import Path
from math import sqrt,fsum
from statistics import NormalDist
D=Path(__file__).resolve().parent
C=D.parents[1]/'community'
def rows(p):
    with p.open() as f:
        reader=csv.DictReader(f)
        if not reader.fieldnames or len(reader.fieldnames)!=len(set(reader.fieldnames)):raise ValueError('duplicate header')
        data=list(reader)
        if any(None in row or None in row.values() for row in data):raise ValueError('malformed row')
        return data
def store(p,records):
    with p.open('x',newline='') as f:
        w=csv.DictWriter(f,list(records[0]),lineterminator='\n')
        w.writeheader();w.writerows(records)
def verify():
    for line in (D/'inputs.sha256').read_text().splitlines():
        h,path=line.split('  ',1)
        if hashlib.sha256((D/path).read_bytes()).hexdigest()!=h:raise ValueError(path)
def load(points,replicates):
    base={}
    for r in points:
        k=r['GEO_ID']
        if k in base or not k.startswith(('1400000US18089','1400000US18091','1400000US18127')):raise ValueError('tract')
        base[k]=r
    data={k:{} for k in base}
    keys=['Var_Rep'+str(j) for j in range(1,81)]
    for r in replicates:
        k=r['GEO_ID'];t=r['table'];i=r['line']
        if list(r)!=['GEO_ID','table','line']+keys:raise ValueError('replicate labels')
        if (t,i) in data[k]:raise ValueError('duplicate')
        data[k][t,i]=[int(base[k][t+'_E'+i.zfill(3)])]+[int(r[c]) for c in keys]
    final={}
    for k,r in data.items():
        if set(r)!={('B28001','1'),('B28002','1'),('B28001','11'),('B28002','4')}:raise ValueError('series')
        n=r['B28001','1']
        if n!=r['B28002','1']:raise ValueError('denominators')
        d=r['B28001','11']
        gap=[a-b for a,b in zip(n,r['B28002','4'])]
        if not 0<=d[0]<=n[0] or not 0<=gap[0]<=n[0]:raise ValueError('point category')
        final[k]=n,d,gap
    if len(final)!=206:raise ValueError('frame')
    return base,final

def rate(x,n):return 100*x/n if n else 0.
def se(x):
    if len(x)!=81:raise ValueError('replicate count')
    return sqrt(fsum((t-x[0])**2 for t in x[1:])/20)
def estimate(k,measure,n,x,N,X,benchmark):
    if benchmark=='rest':
        N=[a-b for a,b in zip(N,n)];X=[a-b for a,b in zip(X,x)]
    p=list(map(rate,x,n));ref=list(map(rate,X,N))
    c=[a-b for a,b in zip(p,ref)]
    err=se(c)
    state='boundary' if x[0] in (0,n[0]) else 'flat' if err==0 or se(p)==0 else 'assessed'
    values=dict(local_se=se(p),contrast_se=err,independent_se=sqrt(se(p)**2+se(ref)**2))
    if state!='assessed':values=dict.fromkeys(values,'')
    return dict(tract=k,indicator=measure,benchmark=benchmark,n=n[0],gap=x[0],local=p[0],reference=ref[0],diff=c[0],
                status=state,**values,reference_se=se(ref),
                zero_local=n[1:].count(0),zero_reference=N[1:].count(0),
                negative_counts=sum(min(a,b,u,v)<0 for a,b,u,v in zip(n[1:],x[1:],N[1:],X[1:])),
                outside=sum(min(a,b)<0 or max(a,b)>100 for a,b in zip(p[1:],ref[1:])))
def run(out):
    verify()
    names,data=load(rows(C/'tracts.csv'),rows(C/'replicates.csv'))
    totals=[list(map(sum,zip(*(d[i] for d in data.values())))) for i in range(3)]
    positive={k for k,v in data.items() if v[0][0]>0}
    assert len(positive)==201
    def rank(k):
        n,d,h=(v[0] for v in data[k])
        return -min(d/totals[1][0],h/totals[2][0])/n,k
    order=sorted(positive,key=rank)
    ten=rows(C/'results/PH-02.csv')[0]['detail'].split()
    assert order[:10]==ten
    family=NormalDist().inv_cdf(1-.05/(2*len(order)))
    obs=[];byid={};decisions=[];summaries=[];frame=[]
    for k in sorted(data):
        n,d,h=(v[0] for v in data[k])
        frame.append(dict(tract=k,name=names[k]['NAME'],n=n,d=d,h=h,small=int(0<n<500),
                          rank=order.index(k)+1 if n else '',top10=int(k in ten)))
        if not n:continue
        for benchmark in ('inclusive','rest'):
            for i,measure in enumerate(('device','broadband'),1):
                row=estimate(k,measure,data[k][0],data[k][i],totals[0],totals[i],benchmark)
                obs.append(row);byid[k,benchmark,measure]=row
    for b in ('inclusive','rest'):
        for name,cut,secol,minimum in [('point',0,None,1),('local',1.645,'contrast_se',1),
              ('strict',family,'contrast_se',1),('large',1.645,'contrast_se',500),
              ('fixed',1.645,'local_se',1),('zero_covariance',1.645,'independent_se',1)]:
            passed=[];counts=dict(omit=0,unresolved=0,other=0,pass_both=0)
            for rank0,k in enumerate(order,1):
                pairs=[byid[k,b,indicator] for indicator in ('device','broadband')]
                if pairs[0]['n']<minimum:state='omit';v=['','']
                elif secol and any(not r[secol] for r in pairs):state='unresolved';v=['','']
                else:
                    v=[r['diff']-(r[secol]*cut if secol else 0) for r in pairs]
                    state='pass_both' if min(v)>0 else 'other'
                counts[state]+=1
                if state=='pass_both':passed.append(k)
                decisions.append(dict(benchmark=b,screen=name,tract=k,rank=rank0,device_pp=v[0],broadband_pp=v[1],result=state))
            summaries.append(dict(benchmark=b,screen=name,z=cut,**counts,in_ten=len(set(passed)&set(ten)),capacity_short=max(0,10-len(passed)),ids=' '.join(passed)))
    out.mkdir()
    for name,records in [('frame',frame),('contrasts',obs),('decisions',decisions),('summary',summaries)]:
        store(out/(name+'.csv'),records)
if __name__=='__main__':run(Path(sys.argv[1]))
