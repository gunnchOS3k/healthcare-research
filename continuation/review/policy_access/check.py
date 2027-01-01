"""Read-only screen of original files and coverage of the two registered venues per ID."""
from pathlib import Path
import csv
import hashlib
import re
import sys

root=Path(__file__).resolve().parent
control=root.parents[1]/'inputs/handoff/control'


def read(path):
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def check(value):
    if not value:
        raise ValueError('Registry, source version or hold changed. Review before proceeding.')


ids={'D01','D02','G09','G15'}
items=[r for r in read(control/'papers_50.csv') if r['id'] in ids]
expected={(r['id'],r[k]) for r in items for k in ('primary','alternative')}
routes=read(root/'routes.csv')
check(len(routes)==len(expected)==8 and expected=={(r['id'],r['venue']) for r in routes})
check(all(r['decision']=='HOLD' for r in routes))
w=csv.writer(sys.stdout,lineterminator='\n')
w.writerow('id path title_characters abstract_tokens pre_reference_tokens markdown_tables conclusion_heading sha256'.split())
drafts=[r for r in read(control/'draft_inventory_18.csv') if r['manuscript'] in ids]
check(len(drafts)==3 and {r['manuscript'] for r in drafts}==ids-{'G15'})
for r in sorted(drafts,key=lambda v:v['manuscript']):
    path=root.parents[2]/r['path']
    digest=hashlib.sha256(path.read_bytes()).hexdigest()
    check(digest==r['sha256'])
    text=path.read_text()
    main=re.split(r'^## (?:References|Transparency and references)',text,flags=re.M)[0]
    abstract=main.split('## Abstract')[1].split('## Introduction')[0]
    tables=sum(bool(re.match(r'^\|[\- :|]+\|$',s)) for s in main.splitlines())
    w.writerow([r['manuscript'],r['path'],len(main.splitlines()[0][2:]),len(abstract.split()),
                len(main.split()),tables,int('## Conclusion' in main),digest])
