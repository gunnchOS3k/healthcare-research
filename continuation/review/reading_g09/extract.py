"""Optional offline extraction from a separately supplied public ZIP."""
import csv,hashlib,io,sys,zipfile
from pathlib import Path
D=Path(__file__).resolve().parent
reps=['Var_Rep'+str(i) for i in range(1,81)]
fields=['GEOID','ORDER','ESTIMATE',*reps]
def extract(src):
    if hashlib.sha256(src.read_bytes()).hexdigest()!=(D/'source.txt').read_text().splitlines()[1]:raise ValueError('release')
    rows=[]
    with zipfile.ZipFile(src) as z:
        file,=z.namelist()
        with z.open(file) as data:
            table=csv.DictReader(io.TextIOWrapper(data,encoding='latin1'))
            if table.fieldnames[-80:]!=reps:raise ValueError('order')
            for r in table:
                if r['GEOID'].startswith(('1400000US18089','1400000US18127','1400000US18091')) and r['ORDER'] in ['1','3','10']:
                    if r['TBLID']!='B25044' or (r['ORDER']!='1' and 'No vehicle available' not in r['TITLE']):raise ValueError('item')
                    rows.append([r[x] for x in fields])
    if len(rows)!=618:raise ValueError('count')
    buf=io.StringIO()
    csv.writer(buf,lineterminator='\n').writerows([fields]+rows)
    return buf.getvalue().encode()
if __name__=='__main__':
    block=extract(Path(sys.argv[1]))
    path=D/'b25044.csv'
    if path.exists():
        if path.read_bytes()!=block:raise ValueError('subset mismatch')
    else:
        with path.open('xb') as f:f.write(block)
    print(hashlib.sha256(block).hexdigest(),path.name)
