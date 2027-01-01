"""Verify the original export without writing to it. Use a disposable extraction."""
import csv,sys,json,hashlib,subprocess,platform,re,tempfile,shutil,zipfile,datetime
from pathlib import Path
A=Path(__file__).resolve().parent
ROOT=A.parents[1]; H=A.parent/'inputs/handoff'
D=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def ix(p,k):return {r[k]:r for r in read(p)}
if __name__=='__main__':
    out=Path(sys.argv[1]).resolve()
    out.mkdir(parents=True,exist_ok=False)
    R=ROOT/'registry'
    ids=ix(R/'projects.csv','id')
    log={'time':datetime.datetime.now(datetime.timezone.utc).isoformat(),'python':sys.version,'os':platform.platform(),'verification':[],'deltas':[]}
    for a,b,k,keys in [('projects_120','projects','id','title program'),('papers_50','manuscripts','id','title project_links:project_ids'),('papers_50','study_designs','id','design data_needed main_threat overlap_review:overlap_ids'),('source_review_55','sources','key','title doi url')]:
        l=ix(H/'control'/(a+'.csv'),k);r=ix(R/(b+'.csv'),k)
        assert set(l)==set(r)
        for j in r:
            for pair in keys.split():
                x,y=pair.split(':')[0],pair.split(':')[-1]
                if l[j][x]!=r[j][y]:log['deltas'].append((j,x,l[j][x],r[j][y]))
    with tempfile.TemporaryDirectory() as t:
        base=Path(t)/'reference'
        subprocess.run(['git','archive','3e703ea','--format=zip','-o',t+'/b.zip'],cwd=ROOT,check=True)
        with zipfile.ZipFile(t+'/b.zip') as z:z.extractall(base)
        files={str(p.relative_to(base)):D(p) for p in base.rglob('*') if p.is_file()}
        assert all(D(ROOT/k)==v for k,v in files.items())
        (out/'snapshot.json').write_text(json.dumps(files,sort_keys=True,indent=1))
        def run(name,*args,cwd=base):
            p=subprocess.run([sys.executable,'-B',*map(str,args)],cwd=cwd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
            s=p.stdout.decode().replace(str(base),'REFERENCE').replace(str(H),'HANDOFF')
            (out/(name+'.log')).write_text(s)
            log['verification'].append([name,str(args).replace(str(base),'REFERENCE').replace(str(H),'HANDOFF'),p.returncode])
            if p.returncode: print(name,s[-500:]);sys.exit(p.returncode)
            return s
        run('kit',H/'checks/verify.py')
        run('compare',H/'checks/verify.py',base)
        x=run('numeric',H/'checks/recheck.py',base)
        assert x.strip()==(H/'checks/baseline.txt').read_text().strip()
        res=run('suite','scripts/check.py')
        log['test_count']=sum(map(int,re.findall(r'Ran (\d+) tests?',res)))
        checks={}
        for c in read(R/'cases.csv'):
            j=c['project']; w=base/'projects'/j
            run(j,'run.py','--output','clean-run',cwd=w)
            for p in (w/'results').glob('*'):
                if p.suffix in {'.json','.csv'}:
                    q=w/'clean-run'/p.name
                    assert D(q)==D(p),p
                    checks[str(p.relative_to(base))]=D(p)
        log['matched']=len(checks)
        (out/'rebuild.json').write_text(json.dumps(checks,indent=1))
        print(log['test_count'],log['matched'],len(log['deltas']))
        (out/'record.json').write_text(json.dumps(log,indent=1))
