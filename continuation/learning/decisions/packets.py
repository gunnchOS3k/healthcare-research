"""Repack input-only teaching resources. Keep each case in its own directory."""
from pathlib import Path
import hashlib,io,zipfile,sys
D=Path(__file__).resolve().parent
C=D.parents[1]
packages={
 'OR-01':'review/room_frontier/practice.zip','VC-01':'review/claims_delay/practice.zip',
 'SC-01':'review/order_service/practice.zip','FS-04':'review/energy_rank/results/practice.zip',
 'PE-04':'review/resolution/results/practice.zip','Center':'center/payment_close/Practice.zip'}
raw={
 'PE-02':['queues/PE-02/inputs/requests.csv'],
 'HI-04':['informatics/HI-04/inputs/forms.csv'],
 'PH-02':['../projects/PH-02/tracts.csv'],
 'GH-03':['comparison/GH-03/inputs/indicators.csv','review/exchange_rates/historical.csv']}
def gather():
    answer={'START.md':(D/'START.md').read_bytes(),
      'attempt.csv':b'exercise,date,initial_assumption,tool_version,first_calculation,variation,first_mismatch,revision,help_received,unresolved_issue\n'}
    for k,p in packages.items():
        with zipfile.ZipFile(C/p) as z:
            assert z.testzip() is None
            for m in z.infolist():
                assert Path(m.filename).name==m.filename and not m.is_dir()
                assert k+'/'+m.filename not in answer
                answer[k+'/'+m.filename]=z.read(m)
    for k,items in raw.items():
        answer[k+'/learn.md']=(D/(k+'.md')).read_bytes()
        for path in items:answer[k+'/'+Path(path).name]=(C/path).read_bytes()
    return answer
def generate():
    bundle=gather()
    manifest=''.join(hashlib.sha256(b).hexdigest()+'  '+k+'\n' for k,b in sorted(bundle.items())).encode()
    f=io.BytesIO()
    with zipfile.ZipFile(f,'w') as z:
        for name,b in sorted(bundle.items()):
            m=zipfile.ZipInfo(name,(2027,1,1,0,0,0));m.external_attr=0o600<<16
            z.writestr(m,b)
    return {'Ten-decisions.zip':f.getvalue(),'members.sha256':manifest}
if __name__=='__main__':
    for p,x in generate().items():
        if '--write' in sys.argv:(D/p).write_bytes(x)
        else:assert (D/p).read_bytes()==x
