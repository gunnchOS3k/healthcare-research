"""Package scoped extracts used as inputs for a separate board challenge."""
from pathlib import Path
import io,zipfile,csv,sys,hashlib
D=Path(__file__).resolve().parent
C=D.parents[1];P=C.parent/'projects'
def source(p):return list(csv.DictReader(p.read_text().splitlines()))
def csvdata(rows):
    f=io.StringIO();w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
    return f.getvalue().encode()
def extracts():
    tables={
    'forecast':(C/'review/forecast_choice/errors.csv',lambda r:r['group']=='all' and r['block']=='0' and r['model'] in ('neighbors3','weekday4')),
    'roster':(P/'HW-02/results/summary.csv',lambda r:r['department']=='East' and r['scenario']=='base' and r['roster'] in ['middle','PCT focus','late']),
    'reach':(P/'CP-02/results/plans.csv',lambda r:r['window']=='day' and r['cutoff_min']=='30' and r['plan'] in ('B+C','A+C','A+B+C')),
    'payments':(P/'VC-01/results/cash.csv',lambda r:r['plan']=='visit' or (r['lag'],r['share_pct'],r['outside_pct'])==('3','50','100'))}
    for name,(path,test) in tables.items():
        raw=[(n,r) for n,r in enumerate(source(path),2) if test(r)]
        yield name,path,raw
def build():
    files={'brief.md':(D/'brief.md').read_bytes()};links=[]
    for name,path,rows in extracts():
        links.append(dict(packet=name+'.csv',source=str(path.relative_to(C.parent)),lines=' '.join(str(i) for i,r in rows),sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
        files[name+'.csv']=csvdata([{k:v for k,v in r.items() if not(name=='payments' and k=='closing')} for i,r in rows])
    files['decision.csv']=csvdata([dict(assignment=k,original_claim_status='',first_value='',second_value='',unit='',replacement='',next_measurement='') for k in ['forecast','roster','reach','payments']])
    b=io.BytesIO()
    with zipfile.ZipFile(b,'w') as z:
        for k,v in sorted(files.items()):
            info=zipfile.ZipInfo(k,(2027,1,1,0,0,0));info.external_attr=0o100600<<16
            z.writestr(info,v,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    return {'Board-corrections.zip':b.getvalue(),'sources.csv':csvdata(links)}
if __name__=='__main__':
    for name,content in build().items():
        if '--write' in sys.argv:(D/name).write_bytes(content)
        else:assert (D/name).read_bytes()==content
