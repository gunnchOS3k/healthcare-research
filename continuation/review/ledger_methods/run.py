import verify as v
import sys,io,csv
def run():
    v.claims=[];v.sources=set()
    prior=[['prior_line','document','md_line','md_column','printed','file','csv_lines','operation','recheck','difference','prior_tolerance','status']]
    earlier=v.read(v.D/'../tables/numeric.csv')
    s=[['draft','project','number_of_prose_checks','export_fields_recomputed','field_tallies']]
    for v.code,v.proj in v.projects.items():
        name=dict(A04='workforce',B02='messages',B03='signal',B05='forecast',C01='vectors',F01='batch',QI01='forms')[v.code]
        v.recomputed={};v.exports={};v.used=set()
        v.base=v.R/'projects'/v.proj
        src=v.base/(v.code+'.md');v.sources.add(src)
        v.doc=src.read_text().splitlines()
        v.counts=v.Counter();before=len(v.claims)
        getattr(v,name)()
        for lineno,r in enumerate(earlier,2):
            if r['document']==v.code:prior.append(compare_prior(lineno,r))
        s.append([v.code,v.proj,len(v.claims)-before,sum(v.counts.values()),' '.join(k+'='+str(n) for k,n in sorted(v.counts.items()))])
    return {'prior.csv':prior,'checks.csv':[['draft','project','line','character','printed','recalculation','difference','tolerance','unit','source','calculation','status']]+v.claims,
            'summary.csv':s,'inputs.csv':[['source','sha256']]+[[str(p.relative_to(v.R)),v.digest(p)] for p in sorted(v.sources)]}
def compare_prior(lineno,r):
    name=v.Path(r['source']).stem
    rows=[v.exports[name][int(i)-2] for i in r['csv_lines'].split()]
    results=[v.recomputed.get(id(row),{}) for row in rows]
    op=r['field_or_operation']
    if op in ('rows','cases'):value=len(rows)
    elif op=='distinct trials':value=len({x['trial'] for x in rows})
    elif op=='ties':value=sum(x['difference_pp']==0 for x in results)
    elif op in ('min gap','max gap'):value=(min if op=='min gap' else max)(x['difference_pp'] for x in results)
    elif op=='mean_min × eligible':value=results[0]['mean_min']*results[0]['eligible']
    elif op.startswith('sum '):value=sum(r[op[4:]] for r in results)
    elif op.startswith('state '):value=sum(r['state']==op[6:] for r in results)
    else:
        assert len(results)==1
        value=results[0][op]
    delta=float(r['printed'])-value
    return [lineno,r['document'],r['md_line'],r['md_column'],r['printed'],r['source'],r['csv_lines'],op,
        format(float(value),'.12g'),format(float(delta),'.10g'),r['tolerance'],'match' if abs(delta)<=float(r['tolerance'])+1e-10 else 'review']
def serialize(rows):
    stream=io.StringIO()
    csv.writer(stream,lineterminator='\n').writerows(rows)
    return stream.getvalue().encode()
if __name__=='__main__':
    for filename,rows in run().items():
        data=serialize(rows)
        if '--write' in sys.argv:(v.D/filename).write_bytes(data)
        else:assert (v.D/filename).read_bytes()==data
        print(filename,len(rows)-1)
    print(v.Counter(x[-1] for x in v.claims))
