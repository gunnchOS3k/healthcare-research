"""Offline replay of applied studies in separate disposable work trees.

Default compares with saved audit tables. --write refreshes tables only after a
full successful replay. --core compares direct exchange fields without a parser.
No existing project results are used as analysis inputs.
"""
import argparse
import collections
import csv
import hashlib
import io
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

AUDIT = Path(__file__).resolve().parent
C = AUDIT.parent
R = C.parent
SPECIAL = {
    'operations': 'HA-01 HA-03 HA-04 FS-02',
    'finance': 'HF-01 HF-02',
    'community': 'PH-02 PH-03 CP-01 CP-04',
    'informatics': 'HI-01 HI-02 HI-04 HI-05',
    'extensions/ops': 'HW-02 SC-01 EX-01 OR-01 RA-02',
    'extensions/people': 'HW-01 HQ-05 PH-01 CP-02 VC-01',
    'extensions/tech': 'DH-01 AI-01 HI-03 WR-01',
    'benchmark': 'HQ-01',
    'center': '',
    'center/feedback': '',
}
POSITIONAL = set(('choices comparison contracts coordination energy escalation '
                  'finance oversight permissions preparedness rollout transfers '
                  'extensions/tech center/feedback').split())
EXTRA = {
    'finance': 'HF-01/inputs.json HF-02/terms.json',
    'operations': 'HA-03/requests.csv HA-04/discharges.csv FS-02/releases.csv',
    'accessflow': 'plot.py',
    'community': 'draw.py codes.csv directory.csv referrals.csv replicates.csv routing.csv tracts.csv vehicles.csv',
    'benchmark': 'input.csv',
    'informatics': 'receiver.cjs fhir.schema.json.zip requirements.txt',
    'extensions/people': 'itinerary.csv',
    'training': 'features.csv rubric.md',
    'queues': 'generate.py',
    'forecast': 'generate.py',
}
OPS_INPUTS = set(EXTRA['operations'].split()) | {'HA-01/visits.csv'}
OPS_FRESH = {'center': 'HA-03/episodes.csv HA-03/census.csv HA-03/accounts.csv',
             'benchmark': 'HA-01/results.csv HA-01/daily.csv'}


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def table(rows):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    return buf.getvalue().encode('utf-8')


def catalog():
    handoff = read(C/'inputs/handoff/control/projects_120.csv')
    cases = {r['project']:r['inputs'].split('|') for r in read(R/'registry/cases.csv')}
    modules = {k:v.split() for k,v in SPECIAL.items()}
    for r in read(C/'modules.csv'):
        key = r['module']
        if key in modules or not re.fullmatch('[a-z]+',key) or not r['projects'].strip():
            raise ValueError('Duplicate or invalid module '+key)
        modules[key] = r['projects'].split()
    ids = [r['id'] for r in handoff]
    original = {r['id'] for r in handoff if r['baseline']=='reference'}
    all_ids = [k for group in modules.values() for k in group]
    if (len(ids)!=120 or len(set(ids))!=120 or sorted(ids)!=sorted(all_ids)
            or original!=set(cases) or len(cases)!=18):
        raise ValueError('Project and module inventories disagree')
    return modules,cases,ids


def parser_python():
    local = Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3.12'
    if (C/'informatics/.deps').is_dir():
        if sys.version_info[:2]==(3,12):
            return sys.executable
        return shutil.which('python3.12') or (str(local) if local.is_file() else None)


def run(script_dir, args, exe=sys.executable):
    env = {k:v for k,v in os.environ.items() if k in ('PATH','LANG','LC_ALL','SYSTEMROOT')}
    env['HOME'] = str(script_dir)
    proc = subprocess.run([exe,'-E','-s','-B','run.py',*args], cwd=script_dir, env=env,
                          stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=300)
    if proc.returncode:
        raise RuntimeError(proc.stderr[-1200:] or proc.stdout[-1200:] or str(proc.returncode))


def build(module, projects, cases, temp, generated, parser):
    # Each group receives its own replica with only its explicit prerequisites.
    dest = temp/'continuation'/module
    src = C/module
    manifest = {}

    def stage(p, target=None):
        if p.is_symlink() or not p.is_file() or (target is None and 'results' in p.relative_to(R).parts):
            raise ValueError(f'Invalid prerequisite {p}')
        rel = target or p.relative_to(R)
        if '..' in rel.parts or rel.is_absolute():
            raise ValueError('Invalid path')
        path = temp/rel
        path.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(p,path)
        manifest[rel.as_posix()] = sha(path)

    for name in ['run.py',*EXTRA.get(module,'').split()]:
        stage(src/name)
    for name in ('design.md','protocol.md','freeze.txt','design.sha256','protocol.sha256','freeze.sha256'):
        if (src/name).exists():
            stage(src/name)
    for key in projects:
        for path in sorted((src/key/'inputs').glob('*')):
            if not path.name.startswith('.'):
                stage(path)

    if module=='center/feedback':
        for name in ('HA-03/requests.csv','HA-04/discharges.csv'):
            stage(C/'operations'/name)
    for name in OPS_FRESH.get(module,'').split():
        stage(generated['operations']/name, Path('continuation/operations')/name)

    # Never seed tables derived by another run. Regenerate upstream originals.
    references = projects if module.startswith('extensions/') else ['HI-05'] if module=='informatics' else []
    for key in references:
        base = R/'projects'/key
        for name in cases[key]:
            stage(base/name)
        if module!='extensions/people':
            stage(base/'run.py')
        if key in ('OR-01','EX-01'):
            stage(base/'generate.py')
        if key in ('HI-05','DH-01','AI-01'):
            run(temp/'projects'/key,['--output','results'])

    out = dest/'fresh'
    args = [] if module in POSITIONAL else ['--output']
    exe = sys.executable
    if module=='informatics':
        args = ['--out']
        if parser:
            shutil.copytree(src/'.deps',dest/'.deps',ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
            exe = parser
            args.insert(0,'--external')
    if out.exists():
        raise ValueError('Output already exists')
    run(dest,[*args,'fresh'],exe)
    digest = hashlib.sha256(''.join(f'{p}\t{v}\n' for p,v in sorted(manifest.items())).encode()).hexdigest()
    return out,len(manifest),digest


def files(folder):
    return {p.relative_to(folder).as_posix():p for p in folder.rglob('*')
            if p.is_file() and not p.name.startswith('.')}


def primary(module,key):
    if module=='operations':
        return key+'/results.csv'
    if module=='informatics':
        return 'trials.csv' if key in ['HI-02','HI-05'] else 'audit.csv'
    return key+'.csv'


def compare(module,projects,fresh,partial):
    if module=='operations':
        expected = {k+'/'+p.name:p for k in projects for p in (C/module/k).iterdir()
                    if p.suffix in ('.csv','.svg') and k+'/'+p.name not in OPS_INPUTS}
    else:
        expected = files(C/module/'results')
    actual = files(fresh)
    paths = sorted(expected.keys() | actual.keys())
    if not paths or actual.keys()!=expected.keys():
        raise ValueError(f'Artifact inventory differs {sorted(expected.keys() ^ actual.keys())}')
    records = {}
    for f in paths:
        a,b = expected[f],actual[f]
        status = 'identical'
        if partial and module=='informatics' and f=='trials.csv':
            fields = 'project stream trial outcome field expected'.split()
            def direct(path):
                return [[r[k] for k in fields] for r in read(path)]
            if direct(a)!=direct(b):
                raise ValueError('Direct exchange mismatch')
            status = 'direct fields only'
        elif a.read_bytes()!=b.read_bytes():
            raise ValueError(f'Byte mismatch {f} {sha(a)} vs {sha(b)}')
        records[f] = dict(module=module,artifact=f,stored_sha256=sha(a),rerun_sha256=sha(b),
                          stored_bytes=a.stat().st_size,rerun_bytes=b.stat().st_size,status=status)
    return records


def verify(write,parser):
    modules,cases,ids = catalog()
    artifacts,studies,failures = [],{},[]
    with tempfile.TemporaryDirectory(prefix='replay-') as tmp:
        generated = {}
        for i,(module,projects) in enumerate(modules.items()):
            try:
                root = Path(tmp)/str(i)
                out,count,signature = build(module,projects,cases,root,generated,parser)
                report = compare(module,projects,out,not parser)
                generated[module] = out
                artifacts.extend(report.values())
                for k in projects:
                    name = primary(module,k)
                    rows = read(out/name)
                    if module=='informatics':
                        rows = [r for r in rows if r['project']==k]
                    if not rows:
                        raise ValueError('Missing primary records '+k)
                    item = report[name]
                    studies[k] = dict(project=k,kind='reference extension' if k in cases else 'applied',
                                      module=module,primary=name,records=len(rows),staged_files=count,
                                      staged_sha256=signature,stored_sha256=item['stored_sha256'],
                                      rerun_sha256=item['rerun_sha256'],status=item['status'])
            except Exception as err:
                print('FAILED',module,str(err),file=sys.stderr)
                failures.append(module)
    if failures or len(studies)!=120:
        raise SystemExit('Incomplete replay. Review '+', '.join(failures))
    # A portable rerun can verify the saved full-file digest, but the new
    # exchange table lacks parser columns. Never overwrite a full receipt with it.
    for filename,rows in [('applied_files.csv',artifacts),('applied_rebuild.csv',[studies[k] for k in ids])]:
        path = AUDIT/filename
        if write:
            path.write_bytes(table(rows))
        else:
            saved = read(path)
            if not parser:
                for r,s in zip(rows,saved):
                    if r['status']=='direct fields only':
                        if (s['status']!='identical' or s['rerun_sha256']!=s['stored_sha256']
                                or s.get('stored_bytes')!=s.get('rerun_bytes')):
                            raise ValueError('Invalid full-parser receipt')
                        for col in ('rerun_sha256','rerun_bytes','status'):
                            if col in s:
                                s[col] = str(r[col])
            if table(rows)!=table(saved):
                raise SystemExit('Audit changed. Review '+filename)
    print('120 projects | 102 applied | 18 reference extensions |',len(modules),'groups |',
          dict(collections.Counter(r['status'] for r in artifacts)))
    if not parser:
        print('GAP: HI-02 and HI-05 schema, parser and post-parser fields not rerun. '
              'Use the local informatics dependencies with Python 3.12 for full comparison.')


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write',action='store_true')
    p.add_argument('--core',action='store_true')
    p.add_argument('--parser-python',help='Path to Python 3.12 for existing local informatics/.deps')
    options = p.parse_args()
    parser = None if options.core else options.parser_python or parser_python()
    if options.write and not parser:
        p.error('--write requires a full local parser replay')
    verify(options.write,parser)
