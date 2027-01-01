import csv,hashlib,io,re,sys
from pathlib import Path
D=Path(__file__).resolve().parent
R=D.parents[2]
def read(p):
    with p.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
notes=dict(x.split(' ',1) for x in (D/'decisions.txt').read_text().splitlines())
target='JAMIA Open'
out=[['id','route','historical_text','digest','approx_abstract_words','approx_body_words','abstract_labels','five_labels_in_order','table_blocks','markdown_images','background_significance_heading','data_heading','unresolved']]
def count(s):
    s=re.sub(r'\[([^\]]+)\]\([^)]+\)',r'\1',s)
    return len(re.findall(r"\b[\w-]+\b",s))
for r in read(D.parent/'papers.csv'):
    if target not in (r['outlet'],r['alternate']):continue
    i=r['id'];lead='primary' if r['outlet']==target else 'alternate'
    fields=['no standalone draft']+['']*9
    if r['draft']!='none':
        path=R/'projects'/r['pilot']/(r['draft']+'.md')
        t=path.read_text()
        parts=t.split('## Abstract\n')[1].split('\n## ',1)
        a=parts[0];body=parts[1].split('\n## References')[0]
        labels=re.findall(r'^\*\*(.*?)\*\*',a,re.M)
        labels=[x.rstrip('.: ').lower() for x in labels]
        headings=[x.lower() for x in re.findall(r'^## (.+)$',t,re.M)]
        expected=['objectives','materials and methods','results','discussion','conclusion']
        bodytext='\n'.join(x for x in body.splitlines() if not re.match(r'^(\||(?:Table|Figure) \d+\.)',x))
        fields=[str(path.relative_to(R)),hashlib.sha256(path.read_bytes()).hexdigest(),count(a),count(bodytext),' / '.join(labels),labels==expected,len(re.findall(r'^\|.*\n\|[ :|-]+$',body,re.M)),body.count('!['),'background and significance' in headings,'data availability' in headings]
    out.append([i,lead,*fields,notes[i]])
assert len(out)==12 and all(len(r)==len(out[0]) for r in out)
assert sum(bool(r[3]) for r in out[1:])==4
buf=io.StringIO();csv.writer(buf,lineterminator='\n').writerows(out)
p=D/'format.csv'
if '--write' in sys.argv:p.write_text(buf.getvalue())
assert p.read_bytes()==buf.getvalue().encode()
print('10 primary and 1 alternate. Four protected teaching documents inspected. No approvals.')
