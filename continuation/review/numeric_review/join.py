from pathlib import Path
import csv,hashlib,io,json,re,sys,os
from collections import defaultdict,Counter
from decimal import Decimal as N
D=Path(__file__).resolve().parent
V=D.parent;R=V.parents[1]
def read(path):return list(csv.DictReader((V/path).read_text().splitlines()))
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def rel(path):return os.path.relpath(path,D)
def fmt(rows):
    s=io.StringIO();w=csv.DictWriter(s,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
    return s.getvalue().encode()
def norm(text):return text.strip().replace(',','').replace('−','-').lstrip('$').rstrip('%')
def base(group):return 'ledger_'+group+('/' if group=='methods' else '/results/')
def supplements(lines):
    core={str(x['inventory']):x for x in lines}
    extra={}
    for base,source,parts in [('line_context/results/','lines.csv','anchors.csv'),('identifier_audit/','lines.csv','expressions.csv')]:
        groups=defaultdict(list)
        for a in read(base+parts):groups[a['inventory']].append(a)
        for r in read(base+source):
            i=r['inventory'];q=core[i]
            assert i not in extra and r['human']==q['human']=='open'
            assert all(str(q[k])==r[k] for k in ['candidate','document','category','line'])
            line=(D/q['original']).read_text().splitlines()[q['line']-1]
            anchors=[]
            for a in groups[i]:
                start=int(a.get('start') or a['first']);end=int(a.get('end') or a['last'])
                value=a.get('span') or a['expression']
                assert a['line']==r['line'] and a['document']==r['document']
                assert line[start-1:end]==value, (i,value)
                anchors.append(dict(start=start,end=end,role=a['role'],text=a.get('value') or value,
                    indexed=a.get('indexed',''),result=a.get('comparison',''),reference=a.get('registry_key','')))
            assert len(anchors)==int(r.get('anchors') or r['expressions'])
            extra[i]=dict(scope=r['scope'],file='../'+base+source,spans=anchors,question=r.get('question',''),
                         finding=r.get('finding',''),open=r.get('unresolved',''),locator=r.get('locator',''))
        assert all(i in extra for i in groups)
    gaps=[i for i,r in core.items() if not r['detail_entries'] and not r['earlier_checks']]
    assert len(gaps)==88 and set(gaps)<=set(extra) and len(extra)==133
    links=[dict(inventory=i,document=core[i]['document'],line=core[i]['line'],scope=extra[i]['scope'],
            spans=len(extra[i]['spans']),source=extra[i]['file'],human='open') for i in gaps]
    return extra,links

def table_checks():
    historical=read('tables/numeric.csv');matched={};bundle=defaultdict(list)
    for group in ('ops','finance','access','methods'):
        p=base(group)+'prior.csv'
        for j,r in enumerate(read(p),2):
            if group=='access' and r['prior_file']!='tables/numeric.csv':continue
            if group=='finance' and r['prior']!='selected':continue
            i=int(r.get('prior_file_line') or r.get('prior_csv_line') or r.get('prior_line'))
            old=historical[i-2]
            assert i not in matched and r.get('result',r.get('status')) in ('match','matched')
            assert old['md_line']==r['md_line']
            if 'project' in r:assert r['project']==old['project']
            if 'document' in r:assert r['document']==old['document']
            matched[i]=dict(prior_line=i,document=old['document'],line=old['md_line'],column=old['md_column'],reported=old['printed'],original=old['source'],source_rows=old['csv_lines'],field=old['field_or_operation'],review=rel(V/p),review_row=j,verdict='arithmetic only')
            bundle[old['document'],old['md_line']].append(matched[i])
    assert sorted(matched)==list(range(2,556)) and len(bundle)==131
    return [matched[i] for i in sorted(matched)],bundle
def anchors(details):
    a=[]
    for i,r in enumerate(read('abstract_checks.csv'),2):
        doc=r['document'];md=R/'projects'/r['project']/(doc+'.md')
        before=r['line'];after='13' if doc=='QI01' else before
        lines=md.read_text().splitlines()
        if doc=='QI01':
            assert 'required at least 95%' in lines[int(before)-1]
            assert 'to 95% with the initial prompt' in lines[int(after)-1]
        line=lines[int(after)-1]
        token=r['reported_token']
        matches=list(re.finditer(r'(?<![0-9])'+re.escape(token)+r'(?![0-9])',line))
        assert len(matches)==(2 if doc=='QI01' else 1),(doc,matches)
        x=matches[0]
        paths=[d for d in details[doc,after] if norm(d['token'])==norm(token) and d['value']]
        if doc=='QI01':paths=[p for p in paths if int(p['character'])==x.start()+1]
        assert len(paths)==1,(doc,paths)
        z=paths[0]
        val=N(norm(token));calculated=N(z['value'])
        assert abs(val-calculated)<=N('0.5')*N(10)**val.as_tuple().exponent
        assert digest(R/r['ledger'])==r['digest']
        a.append(dict(draft=doc,project=r['project'],prior_row=i,prior_line=before,result_line=after,character=x.start()+1,token=token,calculation=r['calculation'],earlier_value=r['unrounded'],new_value=z['value'],linked_review=z['review'],row=z['row'],scope='first prompt outcome, earlier anchor was a design target' if doc=='QI01' else 'result line retained',human='open'))
    assert len(a)==len({v['draft'] for v in a})==18
    return a
def make():
    docs={};details=defaultdict(list);lookup={}
    for group,file in [('access','tokens'),('finance','inventory'),('ops','tokens'),('methods','checks')]:
        path=base(group)+file+'.csv'
        for j,r in enumerate(read(path),2):
            doc=r.get('draft') or r.get('paper') or r['document'];line=r.get('md_line',r.get('line'))
            assert docs.setdefault(doc,group)==group
            token=r.get('token',r.get('printed'));value=r.get('computed',r.get('reconstructed',r.get('recalculation')))
            details[doc,line].append(dict(token=token,value=value,character=r.get('character',r.get('start_column','')),
              review=rel(V/path),row=j,state=r.get('status',r.get('result')),measurement=r.get('calculation',''),source=r.get('source',''),field=r.get('field','')))
    mapped,bundle=table_checks();abstracts=anchors(details)
    lines=[];inv=read('number_inventory.csv');queue=read('tables/queue.csv')
    assert len(inv)==len(queue)==490
    actions={(x['document'],t):x['question'] for x in read('numeric_review/routing.csv') for t in x['lines'].split()}
    for i,(r,q) in enumerate(zip(inv,queue),2):
        doc=r['draft'];k=doc,r['line'];t=int(r['line'])
        assert k==(q['draft'],q['line']) and r['paper']==q['candidate'] and k not in lookup
        assert len(bundle[k])==int(q['automated_comparisons'])
        source=R/r['original_path'];group=docs[doc]
        category=q['review_class']
        ref=re.match(r'^([0-9]+)[.] ',source.read_text().splitlines()[t-1])
        if ref:
            assert category=='references' or (doc=='D02' and 76<=t<=80)
            category='references'
        else:assert category!='references'
        warning={('A05',86):'Round after subtraction or use displayed operands',('QI01',11):'95% is a design target',('QI01',13):'First 95% is the prompt result, second is the revised process',('F01',15):'3,150 active seconds and 150 seconds of maximum delay use different clocks'}.get((doc,t),'')
        issue=q['remaining_review']
        if category=='references':
            issue='Check the cited edition, support for its specific use, updates and reuse rights. See the source register.'
        if group=='methods' and not details[k] and not bundle[k]:
            issue=actions.pop(k,issue)
            assert q['review_class'] in ('references','heading') or issue!=q['remaining_review']
            issue='No numerical claim verified on this line. '+issue
        route=dict(inventory=i,candidate=r['paper'],document=doc,project=source.parent.name,line=t,category=category,original_category=q['review_class'],tokens=r['tokens_requiring_review'],earlier_checks=len(bundle[k]),detail_entries=len(details[k]),flag=warning,remaining=issue,review=group,original=rel(source),sha256=digest(source),human='open')
        assert t<=len(source.read_text().splitlines())
        lookup[k]=i;lines.append(route)
    assert not actions
    assert set(details)<=set(lookup) and len(docs)==18
    sys.path.insert(0,str(V/'ledger_sources'))
    from map_sources import make as sources
    refs=defaultdict(list)
    for a in csv.DictReader(io.StringIO(sources(lines)['citations.csv'].decode())):
        for j in [a['bibliography_line']]+a['cited_lines'].split():
            refs[a['draft'],j].append(dict(id=a['registry_key'],line=a['bibliography_line'],number=a['reference'],report='../ledger_sources/'+a['review']))
    extras,bridge=supplements(lines)
    entries=[]
    for r in lines:
        k=r['document'],str(r['line'])
        entries.append({'r':r,'extra':extras.get(str(r['inventory'])),'refs':refs[k],'detail':details[k],'prior':[dict(x,source=rel(R/x['original'])) for x in bundle[k]]})
    payload=json.dumps(entries,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    page=(D/'shell.html').read_text().replace('/*INDEX*/',payload)
    return {'added.csv':fmt(bridge),'lines.csv':fmt(lines),'abstracts.csv':fmt(abstracts),'tables.csv':fmt(mapped),'index.html':page.encode()}
if __name__=='__main__':
    for name,data in make().items():
        if '--write' in sys.argv:(D/name).write_bytes(data)
        else:assert (D/name).read_bytes()==data
        print(name,len(data))
