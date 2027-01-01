"""Build a local project-to-evidence reader without treating file presence as signoff."""
from pathlib import Path
from functools import lru_cache
import io,hashlib,csv,json,sys,zipfile
D=Path(__file__).resolve().parent
C=D.parents[1]
ROOT=C.parent
def table(p):
    with p.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f,delimiter='\t' if p.suffix=='.tsv' else ','))
def keyed(rows,key='id'):
    d={r[key]:r for r in rows}
    assert len(d)==len(rows)
    return d
@lru_cache(maxsize=None)
def stamp(link):
    path,_,frag=link.partition('#')
    p=(C/path).resolve(strict=True)
    assert p.is_relative_to(ROOT) and p.is_file() and not p.is_symlink() and p.stat().st_size and not path.startswith('/')
    assert not any(s.startswith('.') for s in p.relative_to(ROOT).parts)
    if frag and p.suffix=='.html':
        t=p.read_text()
        assert 'id="'+frag+'"' in t or (p==C/'labs/index.html' and frag in t),link
    if p.suffix in ['.zip','.xlsx']:
        with zipfile.ZipFile(p) as z:assert z.namelist() and z.testzip() is None
    return hashlib.sha256(p.read_bytes()).hexdigest()
def csvdata(stuff):
    f=io.StringIO()
    w=csv.DictWriter(f,fieldnames=stuff[0],lineterminator='\n')
    w.writeheader();w.writerows(stuff)
    return f.getvalue().encode()
def products():
    stamp.cache_clear()
    registry=table(C/'inputs/handoff/control/projects_120.csv')
    reviews=keyed([r for d in ['references','early','middle','late'] for r in table(D/(d+'.tsv'))])
    fixes=keyed(table(D/'additions.tsv'))
    labs=keyed(table(C/'labs/catalog.csv'))
    workshops=table(C/'learning/workshops/packets.csv')
    venues=keyed(table(C/'review/venue_status.csv'),'candidate')
    assert len(reviews)==len(labs)==len(registry)==120 and len(venues)==50
    assert len(workshops)==139 and len({a['packet'] for a in workshops})==71
    assert set(fixes)<=set(k for k,r in reviews.items() if r['assessment']=='partial')
    cards=[];flat=[];files=[]
    for n,base in enumerate(registry,1):
        k=base['id'];r=reviews[k]
        assert base['order']==r['order']==str(n) and r['assessment'] in ['partial','present','missing']
        assert len(r['verified'])>=60 and len(r['next'])>=38
        labsrc='labs/'+k+'/'
        assert stamp(labsrc+'practice.zip')==labs[k]['kit_sha256']
        support=r['evidence'].split('|')
        added=fixes[k]['evidence'].split('|') if k in fixes else []
        assert 1<=len(support)<=4
        aux=[dict(exercise=z['exercise'],packet=z['packet'],start=z['first']) for z in workshops if z['project']==k]
        assert aux
        for z in workshops:
            if z['project']==k:assert stamp(z['packet'])==z['packet_sha256']
        papers=[v for v in base['related_paper_ids'].split('|') if v!='Standalone portfolio']
        for i in papers:assert venues[i]['package_prepared']=='no'
        for group,paths in [('observed',support),('supplement',added),('practice',[labsrc+p for p in ['lesson.md','practice.zip','key.md','board.md','memo.md','comparison.csv']]),
                 ('workshop',[y['packet'] for y in aux]),('dossier',['review/dossiers/'+i+'.md' for i in papers])]:
            for path in paths:files.append(dict(id=k,role=group,file=path,sha256=stamp(path)))
        item=dict(order=n,id=k,title=base['title'],area=base['environment'],program=base['program'],question=base['question'],
          deliverable=base['planned_output'],basis=labs[k]['evidence'],original_screen=r['assessment'],
          status='supplemented' if added else r['assessment'],observed=r['verified'],files=r['evidence'],
          original_gap=r['next'],supplement=fixes.get(k,{}).get('verified',''),added='|'.join(added),next=fixes.get(k,r)['next'],
          original_cases=base['related_paper_ids'],human_rebuild='unassessed')
        flat.append(item)
        cards.append(dict(**item,workshops=aux,papers=papers))
    assert {x for a in cards for x in a['papers']}==set(venues)
    data=json.dumps(cards,separators=(',',':'),ensure_ascii=False).replace('<','\\u003c')
    return {'index.html':(D/'shell.html').read_text().replace('/*CASES*/',data).encode(),'evidence.csv':csvdata(flat),'files.csv':csvdata(files)}
if __name__=='__main__':
    for p,b in products().items():
        if '--write' in sys.argv:(D/p).write_bytes(b)
        else:assert (D/p).read_bytes()==b,p
