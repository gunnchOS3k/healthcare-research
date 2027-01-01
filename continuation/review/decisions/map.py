"""Bind one exact worked comparison per project to each registered paper without rewriting texts."""
from pathlib import Path
from itertools import combinations
from decimal import Decimal
from collections import Counter
import json,csv,hashlib,sys,io
D=Path(__file__).resolve().parent;C=D.parents[1]
sys.path[:0]=[str(C),str(C/'records')]
from studio.seminars import cases
from review.decisions import reuse
from resumption import refreshed
from decisions import items
def rows(p):
    with p.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f,delimiter='\t' if p.suffix=='.tsv' else ','))
def csvtext(a):
    s=io.StringIO();w=csv.DictWriter(s,list(a[0]),lineterminator='\n')
    w.writeheader();w.writerows(a)
    return s.getvalue()
def comparison(x):
    d=x['drill'];n=len(x['names']);field=d['field']
    raw=C/x['source']/x['table']
    with raw.open(encoding='utf-8-sig') as f:table=list(csv.reader(f))
    assert len(table)==len(x['rows'])+1 and table[0].count(field)==1
    u,v=[d[k] for k in ['start','finish']]
    a,b=x['rows'][u],x['rows'][v]
    i,=list(k for k in range(n) if a[k]!=b[k])
    left,right=[table[1+pos][table[0].index(field)] for pos in [u,v]]
    assert [left,right]==[r[n+x['labs'].index(field)] for r in (a,b)]
    assert Decimal(right)-Decimal(left)==Decimal(d['answer'])
    return dict(project=x['host'],lab=x['id'],question=x['title'],source=x['source'],file=raw.relative_to(C).as_posix(),
                sha256=hashlib.sha256(raw.read_bytes()).hexdigest(),row_a=2+u,row_b=2+v,control=x['names'][i],
                setting_a=a[i],setting_b=b[i],field=field,value_a=left,value_b=right,change=d['answer'],
                settings=len(table)-1,context=x['evidence'])
def render():
    registry=C/'inputs/handoff/control'
    raw=rows(registry/'projects_120.csv')
    papers={r['id']:r for r in rows(registry/'papers_50.csv')}
    targets={r['candidate']:r for r in rows(C/'review/venue_status.csv')}
    leads={r['candidate']:r for r in rows(C/'review/primary/register.csv')}
    manual=rows(D/'boundaries.tsv')
    assert list(papers)==[r['candidate'] for r in manual] and len(papers)==len(leads)==len(targets)==50
    links={k:v['project_links'].split('|') for k,v in papers.items()}
    reciprocal={(p['id'],k) for p in raw for k in p['related_paper_ids'].split('|') if k!='Standalone portfolio'}
    assert {(pid,k) for k,g in links.items() for pid in g}==reciprocal and len(reciprocal)==174
    freq=Counter(v for v,k in reciprocal);assert len(freq)==114
    labs={x['id']:x for x in cases()}
    assigned=refreshed()|items()
    assert len(assigned)==len(raw)==120
    project={}
    for p in raw:
        pid=p['id'];record=assigned[pid];c=comparison(labs[record['lab']])
        assert pid==c['project'] and (C/c['source']/'README.md').is_file()
        project[pid]=dict(c,measurement=record['next_measurement'],papers=p['related_paper_ids'],uses=freq[pid])
    related=[]
    for a,b in combinations(papers,2):
        shared=sorted(set(links[a])&set(links[b]))
        sources=sorted({project[q]['source'] for q in links[a]} & {project[q]['source'] for q in links[b]})
        related.append(dict(a=a,b=b,projects=len(shared),shared='|'.join(shared),folders=len(sources),
                           status='shared ID' if shared else 'same folder only' if sources else 'no ID or folder in common'))
    notes={'A02':'flow/holding/evidence.md','B02':'field_review/evidence.md','D01':'access/contact_limits/evidence.md',
           'A05':'finance/benchmarks/README.md','F03':'crosswalk/evidence.md'}
    summaries=[];evidence=[]
    for line in manual:
        k=line['candidate'];q=papers[k];t=targets[k];l=leads[k]
        assert k!=line['contrast'] and line['contrast'] in papers
        assert t['primary']==q['primary'] and t['alternate']==q['alternative']
        assert (C/'review'/t['screen']).is_file()
        if k in notes:assert (C/'review'/notes[k]).is_file()
        cluster=sorted(v for v in papers if v!=k and set(links[v])&set(links[k]))
        own=[j for j in links[k] if freq[j]==1]
        summaries.append(dict(**line,title=q['title'],focus=q['plain_language'],projects='|'.join(links[k]),exclusive='|'.join(own),
            overlaps='|'.join(cluster),linked_others=len(cluster),shared_count=len(links[k])-len(own),
            threat=q['main_threat'],test=q['specific_next_test'],venue=t['primary'],alternate=t['alternate'],policy=t['screen'],
            issue=t['issue'],source_lead=l['pmid'],lead_status=l['disposition'],comparison=notes.get(k,''),status='hold'))
        for pid in links[k]:evidence.append(dict(candidate=k,**project[pid]))
    inv,reused,matches=reuse.build(rows(C/'catalog/inputs.csv'),project,labs,links)
    extra=[]
    for entry in rows(D/'followups.tsv'):
        k=entry['candidate'];x=labs[entry['lab']]
        assert x['host'] in links[k] and k in x['papers'].split('|')
        for name in ('sources','policy'):
            assert (C/x['source']/entry[name]).is_file()
        extra.append(dict(**entry,**{f:y for f,y in comparison(x).items() if f!='lab'},packet=x['packet'],guide=x['guide'],answers=x['answers']))
    flags=[r for r in reused if r['input'] or r['result']]
    payload=json.dumps(dict(notes=summaries,projects=project,checks=extra,flags=flags),ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    html=(D/'shell.html').read_text().replace('INSERT_DATA',payload)
    return {'index.html':html,'questions.csv':csvtext(summaries),'edges.csv':csvtext(evidence),'pairs.csv':csvtext(related),
            'cases.csv':csvtext(list(project.values())), 'followups.csv':csvtext(extra),
            'assets.csv':csvtext(inv),'reuse.csv':csvtext(reused),'matches.csv':csvtext(matches)}
if __name__=='__main__':
    for name,txt in render().items():
        p=D/name
        if '--write' in sys.argv:p.write_text(txt)
        else:assert p.read_text()==txt
