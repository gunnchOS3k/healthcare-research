"""Private compatibility record cross-check. No remote access or text generation."""
import csv
import hashlib
import io
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
C = HERE.parents[1]


def rows(path):
    with (C/path).open(encoding='utf-8-sig',newline='') as src:
        return list(csv.DictReader(src))


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def build():
    notes = {k:parts for k,*parts in [line.split('|') for line in (HERE/'assessments.txt').read_text().splitlines()]}
    urls = {'Health Systems':'thss20','Journal of Simulation':'tjsm20'}
    records = [r for r in rows('review/papers.csv') if r['outlet'] in urls]
    assert len(records)==len(notes)==15 and sum(r['draft']!='none' for r in records)==6
    prior = [r for r in rows('records/prior_versions.csv') if r['revision'].startswith('9597141')]
    titles = next(r for r in prior if r['object']=='paper titles')
    assert digest(C.parent/titles['prior_path'])==titles['digest']
    public = {r['id'] for r in rows(C.parent/titles['prior_path'])}
    audit = {r['project']:r for r in rows('audit/applied_rebuild.csv')}
    claims = {r['paper_id']:r for r in rows('review/claims.csv')}
    output = []
    for r in records:
        key = r['id']
        line,field,action,alt = notes[key]
        assert key in public
        hist = bool(int(line))
        assert hist==(r['draft']==key)
        ai = {x['prior_or_new_use'] for x in rows('review/AI_use.csv') if x['paper_id']==key}
        assert ai==({'new','inherited'} if hist else {'new'})
        ref = next(x for x in prior if x['object']==key) if hist else titles
        path = C.parent/ref['prior_path']
        if hist:
            assert digest(path)==ref['digest'] and 'ai' in path.read_text().splitlines()[int(line)-1].lower()
        a = audit[r['pilot']]
        assert a['status']=='identical'
        loc = a['module']+'/'+('' if a['module']=='operations' else 'results/')+a['primary']
        assert field in rows(loc)[0]
        assert digest(C/loc)==a['rerun_sha256']
        claim = claims[key]
        assert digest(C/claim['source_location'])==claim['source_version']
        output.append(dict(checked='2026-12-27',paper=key,outlet=r['outlet'],
            instructions='https://www.tandfonline.com/action/authorSubmission?journalCode='+urls[r['outlet']]+'&page=instructions',
            pilot=r['pilot'],private_artifact=loc,artifact_sha256=a['rerun_sha256'],check_field=field,
            compatibility_test=action,other_route_diagnostic=alt,registered_alternate=r['alternate'],
            overlap_review=r['overlap'],historical_version=ref['url'],version_sha256=ref['digest'],
            draft_AI_line=line if hist else 'no standalone draft identified',
            prior_use_hold='reconstruct first drafting and code history' if hist else 'review title exposure and technical AI history',
            human_review='pending code validation, scientific review, literature and individual authorship evidence',
            rules='README.md',journal_gap='HTTP 403. Check article limits, AI, data, anonymity, eligibility and charges',
            status='hold, no drafting or release'))
    stream=io.StringIO()
    w=csv.DictWriter(stream,fieldnames=list(output[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(output)
    return stream.getvalue().encode('utf-8')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    body=build()
    p=HERE/'compatibility.csv'
    if sys.argv[1:]==['--initial']:
        with p.open('xb') as f:
            f.write(body)
    assert body==p.read_bytes()
    print('Verified 15 private compatibility records, 6 historical AI disclosure locations and 15 technical evidence links.')
