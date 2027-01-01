"""Trace each cited web address back to a local follow-up. Offline only."""
from pathlib import Path
from urllib.parse import urlsplit
from collections import defaultdict
import csv,io,re
D=Path(__file__).resolve().parent
REF=re.compile(r'\[([^\[\]]+)\]\((https?://(?:[^\s()]|\([^()\])]+\))+)\)')
def files(key):
    folder=D.parent/('reading_'+key.lower())
    source=next((folder/f for f in ('sources.md','search.md') if (folder/f).is_file()),None)
    policy=folder/'routes.md'
    if not policy.is_file():policy=source
    if not source or not policy or not (folder/'design.md').is_file():raise ValueError(key)
    return {'sourceFile':source.name,'policyFile':policy.name}
def gather():
    references=defaultdict(list)
    with (D/'updates.tsv').open() as f:ids=[r['id'] for r in csv.DictReader(f,delimiter='\t')]
    for key in ids:
        folder=D.parent/('reading_'+key.lower())
        for file in sorted(folder.glob('*.md')):
            for line,txt in enumerate(file.read_text().splitlines(),1):
                links=REF.findall(txt)
                if txt.count('](http')!=len(links):raise ValueError((key,file.name,line))
                for label,url in links:
                    if not urlsplit(url).hostname:raise ValueError((key,url))
                    references[key].append(dict(note=file.name,line=line,label=label,url=url))
    assert set(ids)==set(references)
    return references
def export(index):
    stream=io.StringIO()
    w=csv.writer(stream,lineterminator='\n')
    w.writerow('candidate file line label address'.split())
    for key,rows in index.items():
        for r in rows:
            if r['label'].lstrip()[:1] in ('+','-','=','@'):raise ValueError(key)
            w.writerow([key,'review/reading_'+key.lower()+'/'+r['note'],r['line'],r['label'],r['url']])
    return stream.getvalue()
if __name__=='__main__':
    import sys
    index=gather()
    data=export(index)
    if '--write' in sys.argv:(D/'locations.csv').write_text(data)
    else:assert data==(D/'locations.csv').read_text()
    links=[r['url'] for group in index.values() for r in group]
    print(len(index),'reviews',len(links),'citations',len(set(links)),'distinct addresses')
