from shifts import D,inputs,demand
import io,csv,zipfile,sys,hashlib,re
from pathlib import Path

def table(header,rows):
    f=io.StringIO()
    w=csv.writer(f,lineterminator='\n')
    w.writerow(header.split());w.writerows(rows)
    return f.getvalue().encode()

def make(path):
    weeks,old=inputs()
    out={'START.md':(D/'learn.md').read_bytes(),
         'quarter.csv':(D/'../../researchoffice/RA-03/inputs/quarter.csv').read_bytes()}
    def visit(k,v):
        a,p,r,c,d,s,h,t,u=v
        if p is None:return k,a,p,r,None,None,None,h,t,u,c,d,s
        return k,*v,None,None,None
    out['opening.csv']=table('visit arrival placed room clear depart start clean post audit stay forms transport',
                            (visit(k,v) for k,v in old.items()))
    spec=(D/'design.md').read_text()
    spec='# Operating rules for independent practice\n\n'+spec[spec.index('## What to choose'):]
    spec=spec.replace('[earlier generation scheme](../intake/design.md)','supplied arrival tables')
    spec+='\nThe arrival tables provide all 14 rows per day. The last two digits of visit identify within-day order. Use 01 through 12 at normal volume. All time fields are minutes. Requests start in an empty academic queue. The extra exploratory rule moves A duties across the three evenings within each week, preserving the weekly A count of the academic clearing rule and minimizing training wait, with A first alphabetically for ties.\n'
    out['protocol.md']=spec.encode()
    plan=(D/'frontier.md').read_text()
    out['budgets.md']=('# Further exercise\n\n'+plan[plan.index('Before simulating'):]).encode()
    for name,lo,hi in [('training',0,64),('evaluation',64,192),('further',192,320)]:
        out[name+'.csv']=table('q week visit arrival stay forms transport',
            ((q,w,k,v[0],*v[3:6]) for q in range(lo,hi) for w in range(1,14) for k,v in demand(q,w,14).items()))
    out['checksums.sha256']=''.join(hashlib.sha256(v).hexdigest()+'  '+k+'\n' for k,v in out.items()).encode()
    with zipfile.ZipFile(path,'x') as z:
        for name,b in out.items():
            f=zipfile.ZipInfo(name)
            f.compress_type=zipfile.ZIP_DEFLATED
            f.external_attr=0o100644<<16
            z.writestr(f,b)
if __name__=='__main__':make(Path(sys.argv[1]))
