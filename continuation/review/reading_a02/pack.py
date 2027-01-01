import io,zipfile,csv,sys
from training import V,D,write_bytes
def make():
    rows=[{k:r[k] for k in ['rush','occupied','mean_min']} for r in csv.DictReader((V/'results/levels.csv').read_text().splitlines()) if (r['rate'],r['shape'],r['scale'])==('1','uniform','0.8')]
    assert len(rows)==6
    out=io.BytesIO()
    with zipfile.ZipFile(out,'w') as z:
        for k,v in [('learn.md',(D/'learn.md').read_bytes()),('training.csv',write_bytes(rows)),('evaluation/paths.csv',(D/'paths.csv').read_bytes())]:
            z.writestr(zipfile.ZipInfo(k,(2027,1,1,0,0,0)),v)
    return out.getvalue()
if __name__=='__main__':
    target=D/'Practice.zip'
    if '--write' in sys.argv:target.write_bytes(make())
    else:assert target.read_bytes()==make()
