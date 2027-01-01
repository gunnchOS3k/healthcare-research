"""A change-control example. No text inference, predictions or device decisions."""
import csv,io,re,sys,hashlib
from pathlib import Path
D=Path(__file__).resolve().parent
COPY=D/'../../choices/HP-02/inputs/copy.csv'
BASE=D/'../choice_review/results/inventory.csv'
def inputs(path):
    with path.open(newline='') as f:return list(csv.DictReader(f))
def serialize(rows):
    f=io.StringIO()
    w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader();w.writerows(rows);return f.getvalue()
def questions(r,letters=False):
    if r['audience'] not in ['self','team']:raise ValueError('audience unknown')
    tokens=r['wording'].lower()
    words=set(re.findall('[a-z]+',tokens) if letters else tokens.split())
    q=['count']
    if 'exactly' in words or 'disorder' in words:q+=['accuracy']
    if 'disorder' in words:q+=['purpose']
    if r['audience']=='team':q+=['audience']
    return ' '.join(q),' '.join(t for t in q if t not in r['proof'].split()) or 'none'
def key(r):
    words=' '.join(r['wording'].lower().split()).rstrip('.,')
    if not words:raise ValueError('empty')
    return words,r['screen'],r['audience'],r['component'],r['edition']
def signatures(r):
    q,g=questions(r);t,h=questions(r,True)
    return dict(prompts=q,gaps=g,exact_text=r['wording'],context=key(r),letter_prompts=t,letter_gaps=h)
def original():
    rows=inputs(COPY)
    old=[x for x in inputs(BASE) if x['lost_accuracy']=='0' and x['match']=='row' and x['absent']=='none']
    assert len(rows)==len(old)==9
    base={}
    for r,x in zip(rows,old):
        assert all(x[k]==v for k,v in r.items())
        assert questions(r)==(x['checklist'],x['missing'])
        base[r['id']]=dict(r,edition='A',component='software display')
    return base
def changed(parent,edit):
    field=edit['field']
    if field not in {'wording','audience','component','edition'}:raise ValueError('field')
    update=edit['replacement']
    if not update.strip() or update==parent[field]:raise ValueError('no edit')
    return {**parent,field:update}
def study():
    for line in (D/'inputs.sha256').read_text().splitlines():
        sha,f=line.split('  ',1)
        if hashlib.sha256((D/f).read_bytes()).hexdigest()!=sha:raise ValueError('changed input '+f)
    sources=original();edits=inputs(D/'edits.csv')
    rows=[];history=[]
    for e in edits:
        a=sources[e['parent']]
        b=changed(a,e)
        left,right=signatures(a),signatures(b)
        changes={k:int(left[k]!=right[k]) for k in left}
        rows.append(dict(case=e['case'],group=e['group'],**changes))
        for phase,r,s in [('old',a,left),('edited',b,right)]:
            history.append(dict(case=e['case'],version=phase,**r,**{k:v for k,v in s.items() if k not in ('exact_text','context')}))
    summary=[]
    for k in changes:
        r={'comparison':k}
        for g in ('format','meaning','transfer'):
            block=[x[k] for x in rows if x['group']==g]
            r[g+'_changed']=sum(block);r[g+'_same']=len(block)-sum(block)
        r['content_same']=r['meaning_same']+r['transfer_same']
        summary.append(r)
    return {n+'.csv':serialize(v) for n,v in [('changes',rows),('pairs',history),('summary',summary)]}
if __name__=='__main__':
    for title,v in study().items():
        p=D/title
        if '--write' in sys.argv:p.write_bytes(v.encode())
        assert p.read_bytes()==v.encode()
