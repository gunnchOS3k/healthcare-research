"""In-memory controlled transcription changes to exported fixtures, no subject data."""
from pathlib import Path
import csv,json,hashlib,sys,io,collections
from decimal import Decimal as N,InvalidOperation
D=Path(__file__).resolve().parent
C=D.parents[1]
def grid(a):
    buf=io.StringIO()
    csv.writer(buf,lineterminator='\n').writerows(a)
    return buf.getvalue().encode()
def fingerprint(rows):return hashlib.sha256(grid(rows)).hexdigest()
def mapping(rows,n):
    pairs={tuple(r[:n]):tuple(r[n:]) for r in rows}
    return pairs if len(pairs)==len(rows) else None
def codes(a,b):
    try:
        x,y=N(a),N(b)
        return 'rise' if x<y else 'fall' if x>y else 'tie'
    except InvalidOperation:return a+' to '+b
def trials(a,b,rows,n):
    yield 'unchanged',rows
    yield 'reorder',rows[::-1]
    swapped=rows.copy()
    swapped[a],swapped[b]=rows[a][:n]+rows[b][n:],rows[b][:n]+rows[a][n:]
    yield 'swap',swapped
    twice=rows.copy();twice[b]=rows[a];yield 'duplicate',twice
    drop=next((idx for idx in range(len(rows)) if idx not in (a,b)),None)
    if drop is not None:yield 'drop other',rows[:drop]+rows[drop+1:]
def test(k,n,m,a,b,rows):
    p,q=tuple(rows[a][:n]),tuple(rows[b][:n])
    base=mapping(rows,n)
    if base is None or p==q:raise ValueError('invalid key')
    pair=lambda d:(d[p][m],d[q][m]) if d is not None and p in d and q in d else None
    original=pair(base)
    if codes(*original)=='tie' or original[0]==original[1]:raise ValueError('tied values')
    dist=lambda r:collections.Counter(tuple(y[n:]) for y in r)
    for which,t in trials(a,b,rows,n):
        after=mapping(t,n);v=pair(after)
        yield [k,which,a+2,b+2,*original,codes(*original),codes(*v) if v else 'undefined',
               int(grid(t)==grid(rows)),int(dist(t)==dist(rows)),int(v==original),int(base==after),fingerprint(t)]
def build():
    shell=(C/'labs/index.html').read_text()
    pages=json.JSONDecoder().raw_decode(shell.split('const P=',1)[1])[0]
    assert len({p['id'] for p in pages})==120
    logs=[['id','control','first_line','second_line','first','second','before','after','ordered_bytes','outcome_bag','pair_values','full_map','mutated_csv_body_sha256','field','input_sha256']]
    for p in pages:
        k=p['id'];z=p['drill'];n=len(p['names']);a=z['start'];b=z['finish']
        path=C/'labs'/k/'comparison.csv'
        with path.open() as f:head,*r=csv.reader(f)
        assert len(head)==len(set(head)) and head==p['names']+p['labs'] and r==p['rows'],k
        assert grid([head,*r])==path.read_bytes()
        m=head.index(z['field'])-n
        assert m>=0
        x,y=r[a][n+m],r[b][n+m]
        if z['kind']=='number':assert N(y)-N(x)==N(z['answer'])
        else:assert y==z['answer']
        for row in test(k,n,m,a,b,r):logs.append(row+[z['field'],fingerprint([head,*r])])
    summary=[['control','cases','unchanged_reading','sign_reversals','category_reversals','undefined',*logs[0][8:12]]]
    for control in dict.fromkeys(r[1] for r in logs[1:]):
        part=[r for r in logs[1:] if r[1]==control]
        same=sum(r[6]==r[7] for r in part)
        sign=sum({r[6],r[7]}=={'rise','fall'} for r in part)
        cat=sum(r[7]!=r[6] and ' to ' in r[7] for r in part)
        missing=sum(r[7]=='undefined' for r in part)
        assert same+sign+cat+missing==len(part)
        summary.append([control,len(part),same,sign,cat,missing,*[sum(r[i] for r in part) for i in range(8,12)]])
    return {'controls.csv':grid(logs),'comparison.csv':grid(summary)}
if __name__=='__main__':
    for name,data in build().items():
        if '--write' in sys.argv:(D/name).write_bytes(data)
        assert (D/name).read_bytes()==data
    print((D/'comparison.csv').read_text())
