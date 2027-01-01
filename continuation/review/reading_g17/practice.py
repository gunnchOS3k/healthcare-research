import csv,io
from zipfile import ZipFile,ZipInfo
from forms import D,bank,observe,checks,flat,software,plausible,need,save
# (gain, funding, deposit), scripted mistake index, visible mask
EXAMPLES=[((2,0,1),0,7),((4,1,0),2,15),((1,1,0),1,15),((2,0,0),4,3),
          ((1,1,1),0,15),((4,0,0),0,5),((2,1,0),0,11),((1,0,1),8,9),
          ((4,1,1),1,6),((1,0,0),0,15),((2,1,1),2,12),((4,0,1),0,10)]
def tocsv(rows):
    f=io.StringIO()
    w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    return f.getvalue().encode()
def build(out):
    forms=[];blank=[];solutions=[]
    for i,(key,index,mask) in enumerate(EXAMPLES,1):
        row=observe(bank(*key)[index][0],mask)
        case=f'R{i:02}'
        forms.append(dict(case=case,**flat(key,row)))
        blank.append(dict(case=case,baseline='',day='',remaining='',second='',verdict='',evidence='',request=''))
        z=checks(key,row)
        exact={tag for u,tag in plausible(key,row)}
        solutions.append(dict(case=case,**{k:('unknown' if v is None else 'correct' if v else 'error') for k,v in zip(('baseline','day','remaining','second'),z)},strict=software(z)[0],
                         restricted='hold' if len(exact)>1 else 'pass' if True in exact else 'fail',
                         restricted_question=need(key,row,False)[1]))
    save(out/'answer.csv',solutions)
    with ZipFile(out/'Practice.zip','w') as z:
        for k,v in [('first.md',(D/'first.md').read_bytes()),('practice_key.csv',(D/'practice_key.csv').read_bytes()),('challenge.csv',tocsv(forms)),('blank.csv',tocsv(blank))]:
            z.writestr(ZipInfo(k,(2027,1,1,0,0,0)),v)
if __name__=='__main__':build(D)
