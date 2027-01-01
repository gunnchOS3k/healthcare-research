"""Cross-check local submissions inventory without editing an inherited paper."""
import csv
import io
import hashlib
from pathlib import Path
import re
import sys

ROOT=Path(__file__).resolve().parent
C=ROOT.parents[1]
R=C.parent


def rows(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def serialize(data):
    buf=io.StringIO()
    w=csv.DictWriter(buf,fieldnames=list(data[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(data)
    return buf.getvalue().encode('utf-8')


def records():
    journals={'Wearable Technologies':'wearable-technologies','Health Economics, Policy and Law':'health-economics-policy-and-law'}
    cases={r['id']:r for r in rows(C/'review/papers.csv') if r['outlet'] in journals}
    assert set(cases)=={'C01','C02','C03','C05','F03'}
    history={r['object']:r for r in rows(C/'records/prior_versions.csv') if r['revision'].startswith('9597141')}
    public={r['id'] for r in rows(R/history['paper titles']['prior_path'])}
    audit={r['project']:r for r in rows(C/'audit/applied_rebuild.csv')}
    data=[]
    for note in (ROOT/'constraints.txt').read_text().splitlines():
        key,pilot,kw,field,test=note.split('|')
        r=cases[key]
        route=r['outlet']
        wt=route=='Wearable Technologies'
        assert pilot==r['pilot'] and key in public
        assert (r['draft']=='none')==(key!='C01')
        ai={x['prior_or_new_use'] for x in rows(C/'review/AI_use.csv') if x['paper_id']==key}
        assert ai==({'new','inherited'} if key=='C01' else {'new'})
        prior=history['C01' if key=='C01' else 'paper titles']
        assert digest(R/prior['prior_path'])==prior['digest']
        item=audit[pilot]
        source=item['module']+'/results/'+item['primary']
        assert digest(C/source)==item['rerun_sha256']==item['stored_sha256']
        assert field in rows(C/source)[0] and len(rows(C/source))==int(item['records'])
        data.append(dict(date='2026-12-27',candidate=key,journal=route,category='Research Article' if wt else 'Article',
            instructions='https://www.cambridge.org/core/journals/'+journals[route]+'/information/author-instructions/preparing-your-materials',
            anonymous_review='single' if wt else 'double',abstract_max_words=250 if wt else 200,
            body_words='cap not identified' if wt else '6000–8000 including displays',
            portal_keyword_candidate=kw,waiver_if_eligible='by submission' if wt else 'after editorial acceptance',
            prior_AI='writing, design, code and numerical work. History incomplete' if key=='C01' else 'technical pilot and evidence search. No standalone draft identified',
            exposure_url=prior['url'],exposure_sha256=prior['digest'],potential_overlap=r['overlap'],
            project=pilot,source=source,source_sha256=digest(C/source),settings=item['records'],audit_field=field,
            scientific_hold=test,human_review='pending all contributions, AI verification, permissions, author approvals, independent methods review and reconstruction',
            status='hold. No drafting, submission, fee, license or public sharing authorized here'))
    assert len(data)==len({row['candidate'] for row in data})==5
    return serialize(data)


def inspect():
    p=R/'projects/WR-01/C01.md'
    s=p.read_text()
    abstract=s.split('## Abstract\n',1)[1].split('\n## ',1)[0]
    tables=[i for i,line in enumerate(s.splitlines(),1) if line.startswith('|') and not s.splitlines()[i-2].startswith('|')]
    results=dict(source_sha256=digest(p),abstract_whitespace_tokens=len(abstract.split()),
       table_start_lines=' '.join(map(str,tables)),table_labels=len(re.findall(r'\bTable\s+\d+',s,re.I)),
       AI_lines=' '.join(str(i) for i,l in enumerate(s.splitlines(),1) if re.search(r'\bAI\b',l)),
       explicit_interest_heading=len(re.findall('^#+ .*competing interest',s,re.M|re.I)),
       explicit_contribution_heading=len(re.findall('^#+ .*author contribution',s,re.M|re.I)))
    return serialize([results])


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Run without optimization')
    for name,content in [('compatibility.csv',records()),('C01_inventory.csv',inspect())]:
        path=ROOT/name
        if sys.argv[1:]==['--initial']:
            with path.open('xb') as f:
                f.write(content)
        assert path.read_bytes()==content
    print('Five records, five primary sources and the C01 Markdown inventory checked locally.')
