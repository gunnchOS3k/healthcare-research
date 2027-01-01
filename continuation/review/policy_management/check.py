"""Read-only check of proposed routes and existing reference evidence."""
import csv
import hashlib
import re
from pathlib import Path

root=Path(__file__).resolve().parent
def rows(path):
    with (root/'../../inputs/handoff/control'/path).open(encoding='utf-8-sig') as stream:
        return list(csv.DictReader(stream))

expected={'A04':('Health Services Research','Journal of Healthcare Management'),
          'G14':('Health Services Research','Journal of Healthcare Management'),
          'A06':('Journal of Healthcare Management','Health Systems'),
          'G12':('Journal of Healthcare Management','MDM Policy & Practice')}
actual={r['id']:(r['primary'],r['alternative']) for r in rows('papers_50.csv') if r['id'] in expected}
if expected!=actual:
    raise ValueError('Review changed route')
print('Eight registered routes matched. All held.')
drafts=[r for r in rows('draft_inventory_18.csv') if r['manuscript'] in expected]
if [r['manuscript'] for r in drafts]!=['A04']:
    raise ValueError('Review changed inventory')
r=drafts[0]
file=root.parents[2]/r['path']
if hashlib.sha256(file.read_bytes()).hexdigest()!=r['sha256']:
    raise ValueError('Reference drift')
body=file.read_text()
abstract=body.split('## Abstract')[1].split('## Background')[0]
print('A04 draft matched',r['sha256'])
print('Abstract whitespace tokens',len(abstract.split()))
print('Markdown tables',len(re.findall(r'^\|[\- :|]+\|$',body,flags=re.M)))
print('Abstract labels',re.findall(r'\*\*([^*]+)\*\*',abstract))
