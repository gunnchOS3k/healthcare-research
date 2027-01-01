from closeout import D,load
import csv,io,zipfile,sys
def table(rows):
    s=io.StringIO()
    w=csv.DictWriter(s,list(rows[0]),lineterminator='\n')
    w.writeheader();w.writerows(rows)
    return s.getvalue().encode()
def packet():
    src,visits,days,req=next(q for q in load() if q[0]['case']=='16-16-60-0-60-60')
    rows=[]
    for i,v in sorted(visits.items()):
        fields={k:v[k] for k in 'room arrival placed clear depart clean post audit'.split()}
        rows.append(dict(visit=i,**fields,**{f:req[i][f] if v['placed'] is None else '' for f in ('stay','forms','transport')}))
    opening=[dict(day=int(r['day'])+1,spent_usd=r['spend_usd'],posts=int(r['post_min'])//15) for r in days]
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,'w') as z:
        for k,b in [('Instructions.md',(D/'learn.md').read_bytes()),('visits.csv',table(rows)),('opening.csv',table(opening))]:
            z.writestr(zipfile.ZipInfo(k,(2027,1,1,0,0,0)),b)
    return buf.getvalue()
if __name__=='__main__':
    p=D/'Closeout-practice.zip'
    if '--write' in sys.argv:p.write_bytes(packet())
    else:assert packet()==p.read_bytes()
