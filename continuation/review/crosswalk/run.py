"""Exhaust supplied definitions, document removals and settlement orders."""
from pathlib import Path
from itertools import product,permutations
from fractions import Fraction as F
import csv,hashlib,sys
D=Path(__file__).resolve().parent
C=D.parents[1]
FIELDS=['year','action','frame','boundary']
SCOPE=['route','fallback','organizer','review','funding']
def read(path):
    with path.open() as f:return list(csv.DictReader(f))
def save(path,rows):
    with path.open('x',newline='') as f:
        wr=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
        wr.writeheader();wr.writerows(rows)
def frozen():
    for line in (D/'frozen.sha256').read_text().splitlines():
        digest,name=line.split('  ',1)
        if hashlib.sha256((D/name).read_bytes()).hexdigest()!=digest:raise ValueError(name)
def source(n):
    file,=(C/'comparison'/f'GH-0{n}'/'inputs').glob('*.csv')
    return read(file)
def matches(data,gate,drop):
    permitted={'strict':{'direct'},'process':{'direct','process'},'broad':{'direct','process','context'}}[gate]
    keep=[x for x in data if drop not in (x['document'],x['site'])]
    settings=dict(gate=gate,omit=drop)
    rows=[]
    for label in SCOPE:
        flags={};direct=True
        for site in ['VA','Helsinki']:
            supporting=[v for v in keep if v['site']==site and v['field']==label and v['level'] in permitted]
            flags[site]=' '.join(sorted(v['document'] for v in supporting))
            direct=direct and any(v['level']=='direct' for v in supporting)
        n=sum(bool(v) for v in flags.values())
        rows.append(dict(**settings,field=label,**flags,paired=int(n==2),one_side=int(n==1),weaker=int(n==2 and not direct)))
    return dict(**settings,**{col:sum(q[col] for q in rows) for col in ['paired','one_side','weaker']}),rows
def payment(net,sequence,size,share,cap):
    if not (1<=size<=len(net) and 0<=share<=100 and cap>=0 and sorted(net)==sorted(sequence)):raise ValueError('inputs')
    balance=F(0)
    for i in range(0,len(net),size):
        claims=sequence[i:i+size]
        delta=sum(net[k] for k in claims)
        balance+=min(F(cap),max(0,delta)*F(share,100))
    return balance
def payments(data):
    net={x['id']:int(x['cost'])-int(x['allowance']) for x in data}
    assert len(data)==len(net)==5
    orders=[''.join(v) for v in permutations(sorted(net))]
    rows=[];trace=[]
    for share,cap,size in product([0,50,100],[0,30,150],range(1,6)):
        keys=dict(share=share,cap=cap,size=size)
        vals={s:payment(net,s,size,share,cap) for s in orders}
        for order,v in vals.items():
            trace.append(dict(**keys,order=order,extra=float(v),net_cost=float(sum(net.values())-v)))
        low,high=min(vals.values()),max(vals.values())
        rows.append(dict(**keys,min_extra=float(low),max_extra=float(high),spread=float(high-low),
                         min_net=float(sum(net.values())-high),max_net=float(sum(net.values())-low),
                         distinct=len(set(vals.values())),orders=len(vals),low_example=min(vals,key=vals.get),high_example=max(vals,key=vals.get)))
    return rows,trace
def screens(indicators):
    ref,*others=indicators
    summaries=[];trace=[]
    for bits,unknown in product(product([0,1],repeat=4),['none',*FIELDS]):
        selected=[f for f,b in zip(FIELDS,bits) if b]
        keys=dict(checks='+'.join(selected) or 'empty',unknown=unknown)
        row=[]
        for x in others:
            gap=[f for f in FIELDS if ref[f]!=x[f]]
            present=bool(x['reported_pct'])
            ready=present and unknown not in selected and not set(gap).intersection(selected)
            # "documented" requires all evidence available, whether or not the screen used it.
            full=ready and not gap and unknown=='none'
            row.append(dict(**keys,id=x['id'],gaps=' '.join(gap),missing=int(not present),
                       admitted=int(ready),mismatch=int(ready and bool(gap)),documented=int(full),
                       unverified=int(ready and unknown!='none')))
        trace+=row
        summaries.append(dict(**keys,fields=len(selected),**{k:sum(x[k] for x in row)
                             for k in ['admitted','mismatch','documented','unverified','missing']}))
    return summaries,trace
def prior(cases,settlements,inds):
    def confirm(k,rows):
        name=f'GH-0{k}'
        for f in [C/'comparison/results'/(name+'.csv'),C/'labs'/name/'comparison.csv']:
            observed=read(f)
            assert len(observed)==len(rows)
            for record,(setting,*nums) in zip(observed,rows):
                label,*v=record.values()
                assert setting==label and [F(z) for z in v]==nums,(setting,v,nums)
        return dict(id=name,matched=len(rows),lab=len(rows))
    outputs=[];rows=[]
    for x,scope in product(cases,['base','include capital']):
        rules={'US-B':['Medicare','practice','clinic'],'FI-county':['state','county','clinic']}
        if scope!='base':rules['FI-capital']=['state','city','clinic']
        target=rules.get(x['system'])
        fail=[int(target is not None and x[f]!=target[i]) for i,f in enumerate(['financing','organizer','schedule'])]
        rows.append([x['case']+' '+scope,sum(fail),int(target is None),*fail])
    outputs.append(confirm(1,rows));rows=[]
    for mode in ('case','portfolio'):
        for v in settlements:
            if v['size']!=(1 if mode=='case' else 5):continue
            assert v['spread']==0
            rows.append([f"{mode} share {v['share']} cap {v['cap']}",v['min_net'],v['min_extra'],-v['min_net']])
    outputs.append(confirm(2,rows));rows=[]
    for x in inds[1:]:
        gaps=[int(x[k]!=inds[0][k]) for k in FIELDS]
        missing=int(not x['reported_pct'])
        for gate in ('year-only','all-fields'):
            yes=int(not missing and not any(gaps[:1] if gate=='year-only' else gaps))
            rows.append([x['id']+' '+gate,sum(gaps),missing,yes,int(bool(yes and sum(gaps))),*gaps])
    outputs.append(confirm(3,rows))
    return outputs
def build(out):
    frozen()
    data=read(D/'scope.csv')
    assert len({(x['site'],x['field'],x['document']) for x in data})==len(data)==11
    ids=sorted({x['document'] for x in data});assert len(ids)==8
    summaries=[];maprows=[]
    for gate,drop in product(['strict','process','broad'],['none',*ids,'VA','Helsinki']):
        r,detail=matches(data,gate,drop)
        summaries.append(r);maprows+=detail
    pay,orders=payments(source(2));ind=source(3)
    screensums,detail=screens(ind)
    controls=prior(source(1),pay,ind)
    out.mkdir()
    for stem,rows in [('GH-01',summaries),('support',maprows),('GH-02',pay),('settlements',orders),
                      ('GH-03',screensums),('indicators',detail),('controls',controls)]:save(out/(stem+'.csv'),rows)
if __name__=='__main__':build(Path(sys.argv[1]))
