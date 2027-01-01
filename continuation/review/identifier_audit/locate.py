"""Reconcile exact digit-bearing spans to their roles. No network, no draft edits."""
import csv, hashlib, re, sys
from pathlib import Path
from collections import defaultdict, Counter
from extract import table,D
V=D.parent
def read(path):
    return list(csv.DictReader(path.read_text().splitlines()))
def expand(value):
    """Expand the elided prefix in NLM ranges. Flag reversed or exceptional strings."""
    m=re.fullmatch(r'(\d+)-(\d+)',value)
    if not m:return value
    a,b=m.groups()
    if len(b)<len(a):b=a[:-len(b)]+b
    if int(b)<int(a):raise ValueError('reversed page range')
    return a+'–'+b
def source(rec,reg):
    code=reg['pmid'] or ('24953788' if reg['key']=='HA01Best2014' else '')
    doi=reg['doi'].casefold()
    hits=[x for x in rec if (code and code==x['pmid']) or (doi and doi==x['doi'].casefold())]
    if not code and not doi:return {}
    if len(hits)!=1:raise ValueError('missing or duplicate record')
    row=hits[0]
    if code and code!=row['pmid'] or doi and doi!=row['doi'].casefold():raise ValueError(reg['key']+' registry identifiers disagree')
    return row
def compare(role,text,rec):
    if role in ('pmid','pmcid','doi','volume','issue'):
        exp=rec[role]
    elif role=='year': exp=rec['issue_year']
    elif role=='online': exp=rec['electronic'][:4]
    elif role=='proceedings':exp=rec['volume']
    elif role=='published':
        # The draft's imprecise event label does not identify a publication record.
        return rec['electronic']+' electronic','event needs review'
    elif role=='article':exp=rec['location']
    elif role=='pages':exp=expand(rec['location'])
    else:return '', 'context only'
    return exp,'agrees' if exp and exp.casefold()==text.casefold() else 'disagrees'
URL=r'https?://[^ )]+'
DOI=r'10\.\d{4,}/[^ )]*[a-zA-Z0-9]'
OTHER=r'February 2026|obs-6|[A-Za-z]*\d+(?:[.–-]\d+)*'
def mark(line,roles,num):
    matches=list(re.finditer(URL+'|'+DOI+'|'+OTHER,line))
    if not matches or matches[0].start()!=0 or matches[0][0]!=num:raise ValueError('wrong reference')
    yield matches[0],'ordinal',matches[0][0]
    used=0
    for m in matches[1:]:
        val=m[0]
        if val.startswith('https://'):
            look=[('pmid',r'https://pubmed\.ncbi\.nlm\.nih\.gov/(\d+)/'),
                  ('pmcid',r'https://pmc\.ncbi\.nlm\.nih\.gov/articles/(PMC\d+)/'),
                  ('doi',r'https://doi\.org/(.+)')]
            for kind,pattern in look:
                hit=re.fullmatch(pattern,val)
                if hit:yield m,kind,hit[1];break
            else:yield m,'address',val
        elif val.startswith('10.') and '/' in val:yield m,'doi',val
        else:
            if used>=len(roles):raise ValueError('unclassified number '+val)
            yield m,roles[used],val
            used+=1
    if used!=len(roles):raise ValueError('missing field')
def product():
    rec=read(D/'snapshot.csv')
    refs=defaultdict(list)
    for a in read(V/'ledger_sources/citations.csv'):refs[a['inventory']].append(a)
    roles={k:r for k,*r in (line.split() for line in (D/'roles.txt').read_text().splitlines())}
    reg={z['key']:z for z in read(V.parents[1]/'registry/sources.csv')}
    assert refs.keys()==roles.keys() and len(roles)==56 and len(reg)==55
    ledger=read(V/'numeric_review/lines.csv')
    details=[];summary=[]
    for item in ledger:
        if item['category'] not in ('heading','references'):continue
        inv=item['inventory'];doc=item['document'];candidate=item['candidate']
        original=V/'numeric_review'/item['original']
        assert hashlib.sha256(original.read_bytes()).hexdigest()==item['sha256']
        line=original.read_text().splitlines()[int(item['line'])-1]
        common=dict(inventory=inv,candidate=candidate,document=doc,line=item['line'],category=item['category'])
        rows=refs.get(inv,[])
        record={};scope='document locator'
        if rows:
            assert all(row['bibliography_line']==item['line'] and row['draft']==doc for row in rows)
            for row in rows:
                current=source(rec,reg[row['registry_key']])
                if record and record!=current:raise ValueError('ambiguous indexed record')
                record=current
            matches=list(mark(line,roles[inv],rows[0]['reference']))
            scope='publication fields' if record else 'agency, standard or product locator'
        else:
            assert item['category']=='heading'
            m=re.search(r'[A-Z]+\d+',line)
            assert m and m[0]==(candidate if inv=='486' else doc)
            matches=[(m,'component handoff' if inv=='486' else 'document',m[0])]
        covered=set();out=[]
        for m,role,val in matches:
            if not any(char.isdigit() for char in m[0]):continue
            positions=set(range(*m.span()))
            assert covered.isdisjoint(positions)
            covered.update(positions)
            ref,result=compare(role,val,record)
            out.append(dict(**common,first=m.start()+1,last=m.end(),expression=m[0],role=role,value=val,
                            indexed=ref,comparison=result,source=record.get('source',''),human='open'))
        assert {j for j,x in enumerate(line) if x.isdigit()}<=covered and out
        details.extend(out)
        tally=Counter(x['comparison'] for x in out)
        summary.append(dict(**common,scope=scope,prior_detail=item['detail_entries'],expressions=len(out),
            agrees=tally['agrees'],disagrees=tally['disagrees'],event_unclear=tally['event needs review'],context=tally['context only'],
            keys=' '.join(o['registry_key'] for o in rows),source=record.get('source',''),human='open'))
    assert len(summary)==75 and len({r['source'] for r in summary if r['source']})==35
    return {'expressions.csv':table(details),'lines.csv':table(summary)}
if __name__=='__main__':
    for name,val in product().items():
        if '--write' in sys.argv:(D/name).write_text(val)
        else:assert val==(D/name).read_text(),name
