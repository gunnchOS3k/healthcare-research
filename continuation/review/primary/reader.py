"""Generate an offline evidence reader. No remote assets or network queries."""
from pathlib import Path
import csv,json,re,sys
import locations
D=Path(__file__).resolve().parent
def rows(path,key):
    with path.open(encoding='utf-8-sig') as f:return {r[key]:r for r in csv.DictReader(f)}
def build():
    master=rows(D.parents[1]/'inputs/handoff/control/papers_50.csv','id')
    refs=rows(D/'current.csv','candidate')
    venue=rows(D.parent/'venue_status.csv','candidate')
    maps={k:v for n in ('map','retry') for k,v in json.loads((D/(n+'.json')).read_text()).items()}
    with (D/'updates.tsv').open() as f:updates={r['id']:r for r in csv.DictReader(f,delimiter='\t')}
    assert set(updates)<=set(master)
    refs_by_candidate=locations.gather()
    assert locations.export(refs_by_candidate)==(D/'locations.csv').read_text()
    for k,update in updates.items():
        update.update(locations.files(k),notes=refs_by_candidate[k])
    items=[];notes={}
    for src in ['comparisons','contrasts']:
        content=(D/(src+'.md')).read_text()
        for block in content.split('\n## ')[1:]:
            heading,obs,test=block.strip().split('\n\n')
            k=heading[:3]
            note=re.sub(r'\s*\[.*?\]\(https://[^)]+\)\.?','',obs).replace('**','')
            review=re.sub(r'\[([^\]]+)\]\([^)]+\)',r'\1',test)
            notes[k]=dict(observation=note,action=review,source=src+'.md',depth='Article sections' if 'Article sections reviewed' in obs else 'Record only' if k=='E03' else 'Title or abstract')
    assert set(master)==set(refs)==set(notes)==set(maps)==set(venue)
    for k,m in master.items():
        v=venue[k];r=refs[k]
        assert v['primary']==r['outlet'] and v['G15']=='no record'
        sections=[s[2] for s in maps[k].get('sections',[]) if s[2] and s[3]]
        items.append(dict(id=k,title=m['title'],question=m['plain_language'],pilot=r['pilot'],record=r['title'],
            authors=r['indexed_authors'],year=r['indexed_year'],doi=r['doi'],pmid=r['pmid'],fit=r['screening_position'],
            status=r['disposition'],site=v['primary'],other=v['alternate'],policy=v['screen'],gap=v['issue'],draft=v['role'],
            methods=sections,update=updates.get(k),**notes[k]))
    import base64
    bib=base64.b64encode((D/'current.bib').read_bytes()).decode()
    return (D/'layout.html').read_text().replace('/*BIB*/',bib).replace('/*CATALOG*/',json.dumps(items,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c'))
if __name__=='__main__':
    html=build()
    if '--write' in sys.argv:(D/'index.html').write_text(html)
    else:assert html==(D/'index.html').read_text()
