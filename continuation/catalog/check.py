"""Offline case schema catalog and typed nonmeasure audit. No individual rows collected."""
import csv,sys,io,hashlib,json,zipfile
from pathlib import Path
from decimal import Decimal as N,InvalidOperation
D=Path(__file__).resolve().parent;C=D.parent
sys.path.insert(0,str(C))
from learning.codes import sentinel,legend,status
def read(p):
    with p.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def number(s):
    try:return N(s).is_finite()
    except InvalidOperation:return False
def run(write):
    reg=read(C/'labs/catalog.csv')
    pages=json.JSONDecoder().raw_decode((C/'labs/index.html').read_text().split('const P=',1)[1])[0]
    assert len(pages)==len(reg)==120
    fields=[['id','table','evidence','field','purpose','format','rows','blank','status_missing','numeric_negatives','distinct_literals','minus_one_rule','version_sha256']]
    inp=[['id','kit_input','size_bytes','format','records_if_csv','fields_if_tabular_or_object','digest','assignment','lesson','implementation']]
    for p,r in zip(pages,reg):
        k=p['id'];assert r['id']==k
        with zipfile.ZipFile(C/'labs'/k/'practice.zip') as z:
            for f in z.namelist():
                if f in ('START.txt','challenge.md'):continue
                payload=z.read(f);t=payload.decode('utf-8-sig')
                kind=f.split('.')[-1];n='';cols=''
                if kind=='csv':
                    a=csv.reader(io.StringIO(t));col=next(a);cols=' | '.join(col)
                    n=0
                    for line in a:
                        assert len(line)==len(col),(k,f,n+2)
                        n+=1
                elif kind=='json':
                    obj=json.loads(t)
                    if type(obj) is dict:cols=' | '.join(obj)
                inp.append([k,f,len(payload),kind,n,cols,hashlib.sha256(payload).hexdigest(),'labs/'+k+'/practice.zip','labs/'+k+'/lesson.md',r['source']])
        path=C/'labs'/k/'comparison.csv';v=hashlib.sha256(path.read_bytes()).hexdigest()
        data=read(path);d=p['drill']
        assert p['codes']==legend(k) and set(p['codes'])<=set(p['labs'])
        for pos in [d['start'],d['finish']]:
            assert not sentinel(k,d['field'],data[pos][d['field']])
        for field in data[0]:
            values=[row[field] for row in data]
            invalid=[x for x in values if sentinel(k,field,x) or x in ('undefined','NA')]
            valid=[x for x in values if x and x not in invalid]
            negative=sum(number(x) and N(x)<0 for x in valid)
            storage='no observations' if not valid else 'numeric' if all(number(x) for x in valid) else 'mixed' if any(number(x) for x in valid) else 'text'
            rule=legend(k).get(field,'')
            if '-1' in values and not rule:assert (k,field)==('HE-02','count_error'),(k,field)
            if k=='HE-02' and field=='count_error':rule='Signed error, valid measurement'
            if k=='HW-01' and field=='exit_gap_pp':rule='Signed percentage point gap, valid measurement'
            fields.append([k,str(path.relative_to(C)),r['evidence'],field,'input key' if field in p['names'] else 'reading drill' if field==d['field'] else 'reported field',storage,len(data),values.count(''),len(invalid),negative,len(set(values)),rule,v])
    for fn,table in [('fields.csv',fields),('inputs.csv',inp)]:
        b=io.StringIO();csv.writer(b,lineterminator='\n').writerows(table);out=D/fn
        if write:out.write_bytes(b.getvalue().encode())
        assert b.getvalue().encode()==out.read_bytes(),fn
    print(len(fields)-1,'fields',len(inp)-1,'raw input files',sum(r[8] for r in fields[1:]),'status values',sum(r[7] for r in fields[1:]),'blank')
if __name__=='__main__':run('--write' in sys.argv)
