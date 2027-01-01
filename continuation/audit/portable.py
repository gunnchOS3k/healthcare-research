"""Run the offline suite in an isolated copy of a committed tracked tree."""
import shutil,json,sys,subprocess,tempfile,os,tarfile
from pathlib import Path
import argparse
args=argparse.ArgumentParser()
args.add_argument('output',nargs='?')
args.add_argument('--with-wheels',action='store_true')
opts=args.parse_args()
R=Path(__file__).resolve().parents[2]
def git(*args):return subprocess.check_output(['git',*args],cwd=R,text=True).strip()
assert not git('remote')
rev=git('rev-parse','HEAD')
assert git('branch','--show-current')=='local-research'
with tempfile.TemporaryDirectory() as name:
    root=Path(name)/'private-copy'
    root.mkdir(mode=0o700)
    archive=Path(name)/'source.tar'
    subprocess.run(['git','archive','--format=tar','-o',str(archive),rev],cwd=R,check=True)
    with tarfile.open(archive) as pack:
        for item in pack:
            if item.issym() or item.islnk() or '..' in Path(item.name).parts or Path(item.name).is_absolute():raise ValueError(item.name)
        pack.extractall(root,filter='data')
    paths=git('ls-files').splitlines()
    bad=[p for p in paths if not (root/p).is_file() or (root/p).read_bytes()!=(R/p).read_bytes()]
    if bad:raise ValueError(('archive differs',bad[:20]))
    assert not (root/'continuation/informatics/.deps').exists()
    if opts.with_wheels:
        dep=root/'continuation/informatics/.deps'
        base=Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3.12'
        py=shutil.which('python3.12') or str(base)
        lock=root/'continuation/audit/macos-arm64-py312.txt'
        requirements=(root/'continuation/informatics/requirements.txt').read_text().splitlines()
        assert [r.split()[0] for r in lock.read_text().splitlines()]==requirements
        subprocess.run([py,'-I','-m','pip','--disable-pip-version-check','install','--no-index','--no-cache-dir','--ignore-installed','--require-hashes','--only-binary=:all:','--find-links',str(R/'continuation/.wheelhouse'),'--target',str(dep),'-r',str(lock)],check=True,cwd=root)
    log=Path(name)/'isolated.json'
    subprocess.run([sys.executable,'-B','continuation/audit/verify.py',str(log)],cwd=root,check=True,env={**os.environ,'PYTHONNOUSERSITE':'1','PYTHONPATH':''})
    obj=json.loads(log.read_text());obj.update(checkpoint=rev,tracked_files=len(paths),runtime='tracked archive only, isolated from project files and user Python packages')
    if opts.with_wheels:
        assert "identical': 255" in obj['applied_clean_rerun']
        obj.update(runtime='tracked archive plus verified local wheels installed into a new folder, macOS arm64 CPython 3.12',wheel_manifest='continuation/audit/macos-arm64-py312.txt')
    if opts.output:
        with Path(opts.output).open('x') as f:json.dump(obj,f,indent=2)
    print(rev,len(paths),obj['applied_clean_rerun'])
