"""Reconcile stored search hits and lead IDs. No network, generated reading list only."""
from pathlib import Path
from collections import defaultdict
import csv,io,json,re,html,sys
D=Path(__file__).resolve().parent
R=D.parent
def csvread(p):
    with p.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def tex(s):
    escapes={'&':r'\&','#':r'\#','%':r'\%','_':r'\_','$':r'\$','{':r'\{','}':r'\}'}
    return ''.join(escapes.get(c,c) for c in html.unescape(s))
def parse(name):
    if name in ('Wearq Group','Ardiyanto'):return '{'+tex(name)+'}'
    surname,initials=name.rsplit(' ',1)
    assert re.fullmatch('[A-Z]+',initials)
    return tex(surname)+', '+' '.join(i+'.' for i in initials)
def build():
    meta=defaultdict(list); indexed={}; keys=set()
    for f in sorted((R/'metadata').glob('*.json')):
        for rec in json.loads(f.read_text()).get('records',[]):
            if isinstance(rec,dict):meta[str(rec.get('pmid'))].append((f.name,rec))
    for f in sorted((R/'triage').glob('*.json')):indexed.update(json.loads(f.read_text())['records'])
    triage={s.split()[0]:s.split(maxsplit=2)[1:] for s in (R/'triage/notes.txt').read_text().splitlines() if s.strip()}
    b=['% Private lead index. Includes exclusions. Never import this entire file into a manuscript.\n% Initials reflect indexed records. Verify author names, dates, license and updates at source.\n']
    out=io.StringIO();w=csv.writer(out,lineterminator='\n')
    w.writerow('candidate pilot outlet screening_position disposition indexed_authors indexed_year journal title doi pmid pmcid license_at_search notice_field original_query_records screen_note next_test evidence_access'.split())
    retrieved=json.loads((D/'map.json').read_text()) if (D/'map.json').exists() else {}
    retry=json.loads((D/'retry.json').read_text()); retrieved.update(retry)
    checks=json.loads((D/'refresh.json').read_text())
    additions={r[0]:r[1:] for r in [s.split('|') for s in (D/'questions.txt').read_text().splitlines()]}
    main=re.findall(r'^## (\w\d\d) · ',(D/'comparisons.md').read_text(),re.M)
    assert len(main)==11 and len(additions)==39 and not set(main).intersection(additions)
    rows=['# Additional questions for the literature review','',
          'Public records checked on 1 January 2027. These AI-assisted notes use indexed abstracts, titles and the original triage. E03 lacks an indexed abstract. G20 retains the excluded lead for traceability. No verdict on novelty or journal eligibility. Each proposed comparison needs a separate design check before execution. See also the [eleven closer comparisons](comparisons.md).','']

    for x in csvread(R/'papers.csv'):
        k=x['id'];pmid=x['selected_lead_pmid'];v=indexed[k];tag,note=triage[k]
        assert pmid==v['pmid'] and pmid.isdigit() and k not in keys
        keys.add(k)
        candidates=meta[pmid]
        assert len(candidates)>=1
        for _,m in candidates:
            assert m['doi'].lower()==v['doi'].lower() and m['title']==v['title'],k
        m=candidates[0][1];a=m['authorString']; year=m['pubYear']
        assert len(year)==4 and year.isdigit() and re.fullmatch(r'10\.[^\s]+',m['doi'])
        names=' and '.join(parse(n) for n in a.rstrip('.').split(', '))
        use={'unavailable':'no abstract in first screen','exclude':'excluded, wrong question'}.get(tag,'lead only, verify before use')
        notice='inspect linked records' if v.get('notices') or m.get('commentCorrectionList') else 'no entry in snapshot, recheck'
        state=retrieved[k]['status']
        assert checks[k]['pmid']==pmid==retrieved[k]['pmid']
        assert all(checks[k][a] for a in ('same_title','same_abstract','same_doi'))
        if k in additions:
            observation,comparison=additions[k]
            rows.extend(['## '+k+' · '+x['pilot'],'',observation+' [Indexed record '+pmid+'](https://pubmed.ncbi.nlm.nih.gov/'+pmid+'/).','',comparison,''])
        w.writerow([k,x['pilot'],x['outlet'],tag,use,a,year,m['journal'],m['title'],m['doi'],pmid,v.get('pmcid'),m.get('license') or 'unverified',notice,'|'.join(o[0] for o in candidates),note,x['next_test'],state])
        entry=['@article{lead'+k+'pm'+pmid+',']
        for key,val in [('author',names),('title','{'+tex(m['title'])+'}'),('journal',tex(m['journal'])),('year',year),('doi',m['doi']),('url','https://pubmed.ncbi.nlm.nih.gov/'+pmid+'/'),('note',use)]:
            entry.append('  '+key+' = {'+val+'},')
        b.append('\n'.join(entry+['}\n']))
    assert len(b)==51 and keys==set(triage)==set(indexed)
    assert keys==set(retrieved)==set(checks)==set(additions)|set(main)
    return {'contrasts.md':'\n'.join(rows),'leads.bib':'\n'.join(b),'register.csv':out.getvalue()}
if __name__=='__main__':
    for f,txt in build().items():
        if '--write' in sys.argv:(D/f).write_text(txt)
        else:assert (D/f).read_bytes()==txt.encode(),f
    print('50 lead records joined. Includes exclusions and unverified citations.')
