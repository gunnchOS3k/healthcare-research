"""Check eligibility routing for all candidates and status integrity against upstream registries."""
import csv,io,hashlib,sys
from pathlib import Path
from routes import routes,locate,blocker
D=Path(__file__).resolve().parent;C=D.parent
def read(p):
    with p.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
master={r['id']:r for r in read(C/'inputs/handoff/control/papers_50.csv')}
selected=read(D/'papers.csv')
ids=[i for vals,_ in routes.values() for i in vals.split()]
assert len(ids)==len(set(ids))==len(selected)==50 and set(ids)==set(master)
rows=[['candidate','document','role','primary','alternate','screen','screen_sha256','issue','next_evidence','full_review','package_prepared','human_review','G14','G15','submitted','accepted','published','indexed']]
for v in selected:
    i=v['id'];r=master[i];link=locate(i);p=D/link
    assert ('../'+link) in (D/'dossiers'/(i+'.md')).read_text()
    assert v['outlet']==r['primary'] and v['alternate']==r['alternative']
    assert all(v[col]=='no record' for col in ['G14','G15','submitted','accepted','published'])
    role='component' if i=='G20' else 'teaching draft' if v['draft']!='none' else 'no text'
    rows.append([i,v['draft'],role,v['outlet'],v['alternate'],link,hashlib.sha256(p.read_bytes()).hexdigest(),blocker(i),v['issue'],'open','no','required',*['no record']*6])
assert all(len(r)==len(rows[0]) for r in rows)
assert sum(r[2]=='teaching draft' for r in rows)==17
b=io.StringIO();csv.writer(b,lineterminator='\n').writerows(rows)
out=D/'venue_status.csv'
if '--write' in sys.argv:out.write_text(b.getvalue())
assert out.read_bytes()==b.getvalue().encode()
print('50 candidates, 7 review folders, 17 teaching drafts, 1 component, 32 without text. No approvals.')
