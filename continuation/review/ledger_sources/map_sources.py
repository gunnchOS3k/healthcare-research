"""Read-only linkage of the preserved bibliographies, in-text markers and registry."""
import csv,io,hashlib,re,sys
from pathlib import Path
D=Path(__file__).resolve().parent;V=D.parent;R=V.parents[1]
def read(p):return list(csv.DictReader(p.read_text().splitlines()))
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def encode(rows):
    s=io.StringIO()
    w=csv.DictWriter(s,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader();w.writerows(rows);return s.getvalue().encode()
def make(index=None):
    if index is None:index=read(V/'numeric_review/lines.csv')
    reg=read(R/'registry/sources.csv')
    notes={r['key']:r for r in read(V/'source_screen.csv')}
    assert len(reg)==len(notes)==55
    out=[];sources=[]
    docs={r['document']:r for r in index}
    for doc,d in sorted(docs.items()):
        project=d['project'];p=R/'projects'/project/(doc+'.md')
        assert d['sha256']==digest(p)
        body=p.read_text().splitlines()
        refs={int(m.group(1)):i for i,line in enumerate(body,1) if (m:=re.match(r'^([0-9]+)[.] ',line))}
        assert sorted(refs)==list(range(1,len(refs)+1))
        screened={int(x['line']):x for x in index if x['document']==doc and x['category']=='references'}
        assert sorted(refs.values())==sorted(screened)
        for num,line in sorted(refs.items()):
            mark=body[line-1]
            hits=[x for x in reg if x['url'].rstrip('/') in mark or x['doi'] and x['doi'].lower() in mark.lower()]
            same=[x for x in hits if x['project_id']==project]
            matches=same or hits
            if doc=='D02' and num==4:
                assert 'geo/gazetteer-files.2024.html' in mark
                matches=[x for x in reg if x['key']=='PH01Gaz2024']
            assert len(matches)==1 or doc=='D02' and num==3 and len(matches)==2,(doc,num)
            if doc=='A02':
                positions=[i for i,t in enumerate(body[:min(refs.values())-1],1) if any(x['url'].rstrip('/') in t for x in matches)]
            else:
                positions=[i for i,t in enumerate(body[:min(refs.values())-1],1) if any(str(num) in g.replace(' ','').split(',') for g in re.findall(r'\[([0-9, ]+)\]',t))]
            assert positions,(doc,num)
            for x in matches:
                key=x['key']
                company=d['review']
                mode='exact registered URL' if x['url'].rstrip('/') in mark else 'registered DOI' if x['doi'] and x['doi'].lower() in mark.lower() else 'agency landing page to registered file, human confirmation needed'
                if x['project_id']!=project:assert key=='PH01Gaz2024' and doc in ('D01','G09')
                out.append(dict(candidate=d['candidate'],draft=doc,project=project,reference=num,bibliography_line=line,inventory=screened[line]['inventory'],
                    cited_lines=' '.join(map(str,positions)),citation_type='linked author and year' if doc=='A02' else 'numbered reference',registry_key=key,
                    registry_project=x['project_id'],match=mode,source_link=x['url'],review=company+'/README.md',original=str(p.relative_to(R)),draft_sha256=digest(p),
                    original_category=screened[line]['original_category'],human='open'))
    for x in reg:
        key=x['key'];record=notes[key];a=[r for r in out if r['registry_key']==key]
        assert len(a)>0,key
        sources.append(dict(key=key,title=x['title'],registered_year=x['year'],doi=x['doi'],pmid=x['pmid'],link=x['url'],
            bibliography_locations=' '.join(r['draft']+'#'+str(r['bibliography_line']) for r in a),
            narrative_locations=' '.join(r['draft']+'#'+l for r in a for l in r['cited_lines'].split()),
            same_url_keys=' '.join(z['key'] for z in reg if z['key']!=key and z['url'].rstrip('/')==x['url'].rstrip('/')),
            previous_screen=record['result'],previous_notice=record['notice_or_version'],condition=record['still_needed'],review=a[0]['review'],decision='open'))
    assert len(out)==57 and len({(r['draft'],r['reference']) for r in out})==56
    return {'citations.csv':encode(out),'sources.csv':encode(sources)}
if __name__=='__main__':
    for name,b in make().items():
        if '--write' in sys.argv:(D/name).write_bytes(b)
        else:assert (D/name).read_bytes()==b
        print(name,len(b))
