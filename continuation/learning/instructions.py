"""Append clarification only to private copies of independent assignments."""
from pathlib import Path
import csv,re,hashlib
D=Path(__file__).resolve().parent
def note(k):
    if not re.fullmatch(r'[A-Z]{2}-\d\d',k):raise ValueError(k)
    checks={t[:5]:t[6:] for t in (D/'baseline/checks.txt').read_text().splitlines()}
    a=[checks[k]] if k in checks else []
    for q in ('baseline','opsnotes','fieldnotes','technotes'):
        if q=='technotes' and k=='HF-01':continue
        p=D/q/(k+'.txt')
        if p.is_file():
            t=p.read_text().strip()
            assert not re.search(r'\]\(|\.py\b|/results/|\.zip\b|/Users/|\bsolution\b',t,re.I),k
            a.append(t)
    assert len(a)==1+(k=='PH-02'),(k,len(a))
    return '\n\n## Reconstruction notes\n\n'+'\n\n'.join(a)+'\n'
def check():
    with (D.parent/'labs/catalog.csv').open() as f:ids=[r['id'] for r in csv.DictReader(f)]
    with (D.parent/'inputs/handoff/control/projects_120.csv').open(encoding='utf-8-sig') as f:assert ids==[r['id'] for r in csv.DictReader(f)]
    reviewed=set()
    for q in ('opsnotes','fieldnotes','technotes'):
        with (D/q/'review.tsv').open() as f:
            for r in csv.DictReader(f,delimiter='\t'):
                i=r['id']
                path=D/q/(i+'.txt')
                assert path.is_file() and i not in reviewed and r['limit'] and i in ids
                if r.get('note_sha256'):assert r['note_sha256']==hashlib.sha256(path.read_bytes()).hexdigest()
                reviewed.add(i)
    assert set(ids[18:])<=reviewed
    import zipfile
    for k in ids:
        with zipfile.ZipFile(D.parent/'labs'/k/'practice.zip') as z:
            assert z.read('challenge.md').decode().endswith(note(k)),k
    print('120 distinct assignments with reconstruction notes')
if __name__=='__main__':check()
