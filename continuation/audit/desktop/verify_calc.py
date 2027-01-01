"""Local optional recalculation. Uses LibreOffice's Java application interface. No workbook save or export."""
import hashlib,csv,sys,tempfile,shutil,subprocess,time,uuid,json,math,datetime
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile
D=Path(__file__).resolve().parent
PR=D.parents[2]/'projects'
RA=PR/'RA-02'
VC=PR/'VC-01'
SOFFICE=Path('/Applications/LibreOffice.app/Contents/MacOS/soffice')
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def read(path):
    with path.open() as f:return list(csv.DictReader(f))
def check_sources():
    for line in (D/'inputs.sha256').read_text().splitlines():
        h,key=line.split('  ',1)
        if digest(D/key)!=h:raise ValueError(key)
def plans():
    matrix='Grant review!H13:I20='
    default='0,0/0,1/0,2/0,0/0,3/0,0/0,1/0,0'
    limits='Grant review!I8:J8='
    gr=[['Grant review!B8:K8','Grant review!C25:C27','Grant review!H13:I20']]
    draw=gr[0]
    base=[matrix+default,limits+'130000,84']
    programs=read(RA/'proposals.csv')
    for r in read(RA/'results/feasible.csv'):
        m={a[0]:a[1] for a in r['schedule'].split() if a!='none'}
        x='/'.join((p['late_by'] if r['files']=='delayed' else '0')+','+m.get(p['id'],'0') for p in programs)
        gr.append([matrix+x,limits+r['budget_usd']+','+r['monthly_hours'],*draw])
    for v in ['I8=blank','J8=-1','I13=blank','I13=1.5','H14=1','I8=126999','J8=77','J8=78','I8=127000']:
        gr.append([*base,'Grant review!'+v,*draw])
    gr.append(base+draw)
    cash=[['Summary!D20','Summary!C8:D18','Summary!F27:J42','Terms!C8:C11','Terms!D33']]
    vars='Terms!C8:C11='
    for r in read(VC/'results/summary.csv')[1:]:
        cash.append([vars+'/'.join([r['lag'],r['share_pct'],r['outside_pct'],'30000']),*cash[0]])
    reset=[vars+'3/50/100/30000','Terms!D33=110']
    for v in ['C8=blank','C8=2','C8=0','C9=0','C9=130','C10=blank','C11=0','C11=-1','D33=blank']:
        cash.append([*reset,'Terms!'+v,*cash[0]])
    cash.append(reset+cash[0])
    return gr,cash

def numeric(x):
    try:return float(x)
    except ValueError:return x

def run(dest):
    check_sources()
    if dest.exists():raise FileExistsError(dest)
    jdk=Path(subprocess.check_output(['/usr/libexec/java_home','-v','17'],text=True).strip())
    home=SOFFICE.parents[1]
    library=home/'Resources/java/libreoffice.jar'
    paths=[D/line.split('  ',1)[1] for line in (D/'inputs.sha256').read_text().splitlines()]
    files=[p.resolve() for p in paths if p.suffix=='.xlsx']
    assert [f.name for f in files]==['Grant-budget.xlsx','VC-01.xlsx']
    with tempfile.TemporaryDirectory() as root:
        tmp=Path(root).resolve()
        command=[str(jdk/'bin/javac'),'-cp',str(library),'-d',str(tmp),str(D/'CalcCheck.java')]
        subprocess.run(command,check=True,timeout=45)
        pipe='pipe,name=study'+uuid.uuid4().hex
        args=[str(SOFFICE),'-env:UserInstallation='+(tmp/'profile').as_uri(),'--headless','--norestore','--nofirststartwizard','--nodefault']
        call=[str(jdk/'bin/java'),'-Djava.library.path='+str(home/'Frameworks'),'-cp',str(tmp)+':'+str(library),'CalcCheck',pipe]
        output=[]
        for source,steps in zip(files,plans()):
            with ZipFile(source) as z:
                for item in z.namelist():
                    if 'vbaproject' in item.lower() or 'externallinks' in item.lower():raise ValueError(item)
                    if item.endswith('.rels') and any(r.get('TargetMode')=='External' for r in ET.fromstring(z.read(item))):raise ValueError(item)
            work=tmp/source.name
            shutil.copyfile(source,work)
            control=work.with_suffix('.in')
            out=work.with_suffix('.out')
            control.write_text(''.join('\t'.join(row)+'\n' for row in steps))
            call+=[str(work),str(control),str(out)]
            output.append(out)
        version=subprocess.check_output([*args,'--version'],text=True,timeout=30).strip()
        app=subprocess.Popen([*args,'--accept='+pipe+';urp;StarOffice.ComponentContext'],cwd=root)
        try:subprocess.run(call,cwd=root,timeout=240,check=True)
        finally:
            try:app.wait(timeout=4)
            except subprocess.TimeoutExpired:app.terminate();app.wait(timeout=12)
        data=dict(engine=version,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
             java=subprocess.check_output([str(jdk/'bin/java'),'--version'],text=True).splitlines()[0],
             digests={k:digest(D/k) for k in ('CalcCheck.java','verify_calc.py','inputs.sha256')})
        for part,source,log in zip(('RA-02','VC-01'),files,output):
            assert digest(source)==digest(tmp/source.name)
            data[part]=[[numeric(v) for v in line.split('\t')] for line in log.read_text().splitlines()]
            print(part,len(data[part]),data[part][0][:13],data[part][-1]==data[part][0])
        check_sources()
        with dest.open('x') as f:json.dump(data,f,separators=(',',':'));f.write('\n')
if __name__=='__main__':run(Path(sys.argv[1]))
