"""Reconcile units and internal totals only. Public article inputs."""
from pathlib import Path
from itertools import combinations
import io,csv,json,hashlib,sys
from decimal import Decimal as N
D=Path(__file__).resolve().parent
def verify():
    for manifest in ['inputs.sha256','secondary.sha256']:
        for line in (D/manifest).read_text().splitlines():
            h,path=line.split('  ',1)
            if hashlib.sha256((D/path).read_bytes()).hexdigest()!=h:raise ValueError(path)
    for path,pmid,doi in [('corrected/G03','43187198','10.1136/bmjopen-2026-122868'),('metadata/B05','42271326','10.1186/s12913-026-14889-1')]:
        rows=json.loads((D.parent/'citation_paths'/(path+'.json')).read_text())['records']
        z,=[x for x in rows if x['pmid']==pmid]
        if z['doi']!=doi or z['links']:raise ValueError('check version '+pmid)
def load(name):return list(csv.DictReader((D/name).read_text().splitlines()))
def encode(rows):
    f=io.StringIO();w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
    w.writeheader();w.writerows(rows);return f.getvalue().encode()
def flags(value):return int(abs(value)>7*60),int(abs(value)>560)
def work(rows,observed):
    summaries=[];changes=[];cycles=[]
    for r,obs in zip(rows,observed,strict=True):
        t=int(r['tolerance'])
        if t!=obs['tolerance'] or obs['anti']!=0:raise ValueError('matrix')
        offsets={'BL':0,**{k[12:]:int(v) for k,v in r.items() if k.startswith('baseline_to_')}}
        if list(offsets)!=['BL','CR','RN','CN','C','R','N']:raise ValueError(offsets)
        exception={(a,b):(x,y) for a,b,x,y in obs['exception']}
        low=high=predlow=predhigh=exact=near=sensitive=0
        for a,b in combinations(offsets,2):
            implied=offsets[b]-offsets[a]
            value,ref=exception.get((a,b),(implied,implied))
            if ref!=implied:raise ValueError('offset disagreement')
            if a!='BL':
                exact+=int(implied==value);near+=int(abs(implied-value)<=1)
            if implied!=value:
                cycles.append(dict(tolerance=t,row=a,column=b,reported=value,implied=implied,residual=value-implied))
            l,h=flags(value);pl,ph=flags(implied)
            low+=l;high+=h;predlow+=pl;predhigh+=ph
            sensitive+=int(flags(implied-1)!=flags(implied+1))
            if l!=h or pl!=ph:
                changes.append(dict(tolerance=t,row=a,column=b,absolute_implied=abs(implied),printed_7h=l,
                                    printed_560min=h,implied_7h=pl,implied_560min=ph))
        if [exact,near,low,high,low-high]!=[obs[k] for k in ('strict','within','low','high','flip')]:raise ValueError('printed counts')
        summaries.append(dict(tolerance=t,pairs=21,above_560=high,above_420=low,additional=low-high,
            exact_nonbaseline=exact,within_minute=near,offset_above_560=predhigh,offset_above_420=predlow,
            offset_sensitive_to_minute=sensitive))
    return summaries,changes,cycles
def sites(inputs):
    v={x['measure']:int(x['value']) for x in inputs}
    additions=v['stated_total']-v['existing']
    maximum=v['existing']+v['stated_new_limit']
    variants=[]
    for label in ['low','model1','extended','high']:
        target=v[label if label=='extended' else label+'_selected']
        opening=v.get(label+'_opened')
        closing=v.get(label+'_closed')
        implied=v['existing']+opening-target if opening is not None else ''
        if closing is not None and closing!=implied:raise ValueError('sites do not balance')
        variants.append(dict(case=label,selected=target,openings=opening,printed_closures=closing,closures_by_balance=implied,
            minimum_new=max(target-v['existing'],0),remaining_at_stated_limit=maximum-target,
            remaining_at_published_total=v['stated_total']-target,implied_new_pool=additions))
    return variants
def demand(total):
    return [dict(source=source,scenario=k,percent=p,daily_if_proportional=N(total)*(1+N(p)/100))
            for source,items in [('scenario description',[('low','-20'),('moderate','10'),('high','30')]),
                                 ('alternative results',[('low','-33.4'),('high','10.5')])] for k,p in items]
def travel():
    return [dict(source='table '+str(t),facilities=n,weight='0.50',distance_km=d,median_minutes=m,
        minutes_under_target=N(30)-N(m),within_desirable_time=int(N(m)<=30))
        for t,n,d,m in [(2,223,'2.71','13.8'),(3,223,'2.71','31.2'),(4,225,'2.57','13.1')]]
def build():
    verify()
    s,c,e=work(load('times.csv'),json.loads((D/'table_check.json').read_text()))
    inp=load('sites.csv')
    count=next(x['value'] for x in inp if x['measure']=='demand')
    return {k+'.csv':encode(v) for k,v in [('weekly',s),('sensitive',c),('cycles',e),
                                               ('facilities',sites(inp)),('scenarios',demand(count)),('travel',travel())]}
if __name__=='__main__':
    for name,payload in build().items():
        if '--write' in sys.argv:(D/name).write_bytes(payload)
        if (D/name).read_bytes()!=payload:raise ValueError(name)
