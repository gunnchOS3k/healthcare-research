"""Reconcile published aggregate margins and bound matched documentation changes. Offline."""
import csv
from datetime import date
from pathlib import Path
from hashlib import sha256
from itertools import accumulate,combinations
import sys
HERE=Path(__file__).resolve().parent
COMM=HERE.parents[1]/'community'
FIELDS=('intake','language','group')
COUNTS=('calls','network','offer','in_person')

def read(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))

def require(ok,label):
    if not ok:
        raise ValueError(label)

def check_inputs():
    for line in (HERE/'inputs.sha256').read_text().splitlines():
        expected,name=line.split('  ',1)
        require(sha256((HERE/name).read_bytes()).hexdigest()==expected,name)

def present(row,field,style):
    return row[field]=='1' or (style=='generous' and row[field]=='?')

def prior(raw,codes):
    # Prior records contained no service outcomes.
    n=0
    for path in [COMM/'results/PH-03.csv',HERE.parents[1]/'labs/PH-03/comparison.csv']:
        rows=read(path)
        expected={(style.title()+' '+('without '+p if p else 'all pages')):(style,p)
                  for style in ('strict','generous') for p in [None,*codes]}
        for r in rows:
            style,exclude=expected.pop(r['setting'])
            data=[v for k,v in codes.items() if k!=exclude]
            gaps=[sum(not present(v,f,style) for v in data) for f in FIELDS]
            complete=sum(all(present(v,f,style) for f in FIELDS) for v in data)
            require([len(data),*gaps,complete]==[int(r[k]) for k in ('pages','missing_hours',
                'missing_language','missing_group','complete')],r['setting'])
        require(not expected,path)
        n=len(rows)
    prior_rows=read(HERE.parent/'directory_referral/results/directory.csv')
    seen=set()
    for r in prior_rows:
        b=int(r['checks'])
        style=r['coding']
        key=(r['as_of'],r['masked'],style,b)
        require(key not in seen and 0<=b<=15,key)
        seen.add(key)
        ages={(date.fromisoformat(r['as_of'])-date.fromisoformat(v['audited_utc'])).days for v in raw.values()}
        age=ages.pop()
        require(not ages and r['audit_age']==('' if r['masked']=='1' else str(age)),key)
        valid=age<=30 and r['masked']=='0'
        needs={p:[f for f in FIELDS if not (valid and present(row,f,style))] for p,row in codes.items()}
        prices={p:len(x) for p,x in needs.items()}
        require(min(prices.values())>0,key)
        ordered=sorted(prices,key=lambda p:(prices[p],p))
        num=sum(t<=b for t in accumulate(prices[p] for p in ordered))
        terms=[[prices[p] for p in ordered if raw[p]['region']==region] for region in ['Indiana','Chicago']]
        expected=[len(raw),15-sum(prices.values()),*(sum(f in s for s in needs.values()) for f in FIELDS),
                  num,max(0,num-1),*(sum(sum(t[:k]) for t in terms) for k in (1,2))]
        require(expected==[int(r[k]) for k in ('pages','carried_fields','needed_hours','needed_language',
                'needed_group','best_complete','guaranteed_one_failure','min_both_regions',
                'min_both_regions_one_failure')],key)
        best=sorted(ordered[:num])
        require(r['best_pages'].split()==best and r['hedge_pages'].split()==(best if num>1 else []),key)
    return [dict(scope='PH-03 plus lab copy',rows=n,differences=0),
            dict(scope='Earlier checking budget',rows=len(prior_rows),differences=0)]

def docs(raw,codes):
    out=[]
    for region in ['all','Chicago','Indiana']:
        pages=[codes[p] for p,r in raw.items() if region in ('all',r['region'])]
        n=len(pages)
        for size in (3,2,1):
            for fields in combinations(FIELDS,size):
                for style in ('strict','generous'):
                    def covered(changed):
                        return sum(all((changed and f=='language') or present(p,f,style)
                                       for f in fields) for p in pages)
                    before,after=covered(False),covered(True)
                    for k in range(n+1):
                        row=dict(region=region,required='+'.join(fields),coding=style,assumed_usable=k,
                                 pages=n,documented_before=before,documented_after=after)
                        for name,m in [('before',before),('after',after),('added',after-before)]:
                            row[name+'_low']=max(0,k+m-n)
                            row[name+'_high']=min(k,m)
                        out.append(row)
    return out

def external():
    detail=read(HERE/'ny_detail.csv')
    published=read(HERE/'ny_summary.csv')
    def total(rows):
        return {k:sum(int(r[k]) for r in rows) for k in COUNTS}
    def check(x):
        return 0<=x['in_person']<=x['offer']<=x['network']<=x['calls']
    require(all(check(total([r])) for r in detail+published),'source ordering')
    compare=[]
    bounds=[]
    repairs=[]
    for unit in [r['unit'] for r in published]+['flag_required']:
        flag=unit=='flag_required'
        subset=[r for r in detail if (r['table'] not in ('6','9') if flag
                  else unit in ('all',r['city'],r['profile']))]
        d=total(subset)
        if flag:
            # Table 14 Rochester covers table 6 alone. For Buffalo only the
            # entirety of table 9 is removed. That city has identical aggregate counts.
            t=total([r for r in published if r['unit'] in ('NYC','Albany','Buffalo')])
            omit=total([r for r in detail if r['table']=='9'])
            t={k:t[k]-omit[k] for k in COUNTS}
        else:
            t=total([r for r in published if r['unit']==unit])
        require(check(d) and check(t),unit)
        for key in COUNTS:
            compare.append(dict(unit=unit,field=key,summary_basis=t[key],detail_basis=d[key],
                                detail_minus_summary=d[key]-t[key]))
        for version,counts in [('summary',t),('detail',d)]:
            n,c=counts['calls'],counts['network']
            for endpoint in ('offer','in_person'):
                y=counts[endpoint]
                bounds.append(dict(unit=unit,source=version,endpoint=endpoint,calls=n,network=c,
                    with_offer=y,without_offer=n-y,confirmed_without_low=max(0,c-y),
                    confirmed_without_high=min(n-y,c),confirmed_without_if_nested=c-y))
                if unit=='all':
                    target=(n+1)//2
                    additional=min(93,n-y)
                    repairs.append(dict(source=version,endpoint=endpoint,calls=n,original=y,
                       contact_category=93,ceiling=y+additional,half=target,
                       still_needed=max(0,target-y-additional)))
    return compare,bounds,repairs

def check_lead():
    digest=(HERE/'lead_freeze.txt').read_text().splitlines()[1].split()[0]
    require(sha256((HERE/'lead_check.md').read_bytes()).hexdigest()==digest,'lead input')
    out=[]
    for field,a,b,pct in [('wait_or_new',43,101,44),('link_issue',13,77,17)]:
        nearest=lambda k:(200*k+b)//(2*b)
        out.append(dict(check=field,measure='percent',printed=pct,reconstructed=nearest(a),
                        numerator=a,denominator=b,
                        compatible_numerators=' '.join(str(k) for k in range(b+1) if nearest(k)==pct)))
    for name,parts,target in [('feature_categories',[22,16,2],43),
                              ('update_bands',[4,3,8,16,42],72),
                              ('update_partition',[72,30],102)]:
        out.append(dict(check=name,measure='count',printed=target,reconstructed=sum(parts),
                        numerator='',denominator='',compatible_numerators=''))
    return out

def save(dest):
    check_inputs()
    raw={r['page']:r for r in read(COMM/'directory.csv')}
    codes={r['page']:r for r in read(COMM/'codes.csv')}
    require(raw.keys()==codes.keys() and len(raw)==5,'page mismatch')
    datasets={'controls':prior(raw,codes),'paired':docs(raw,codes)}
    datasets['reconciliation'],datasets['offers'],datasets['repair']=external()
    datasets['lead']=check_lead()
    dest.mkdir(parents=True,exist_ok=True)
    for title,rows in datasets.items():
        with (dest/(title+'.csv')).open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
            w.writeheader()
            w.writerows(rows)
    return {title:len(rows) for title,rows in datasets.items()}

if __name__=='__main__':
    print(save(Path(sys.argv[1]) if len(sys.argv)>1 else HERE/'results'))
