from pathlib import Path
import io,zipfile,hashlib
D=Path(__file__).resolve().parent
S=D.parents[1]/'review/teaching_evidence'
def build():
    files={}
    with zipfile.ZipFile(S/'results/inputs.zip') as z:
        for f in z.namelist():
            if f.endswith('responses.csv'):continue
            files['inputs/'+f]=z.read(f)
    files['START.md']=b'''# Private teaching workshop

Read lesson.md for the seven stages of your chosen case. The settings below give a specific comparison to reproduce. Each project has separate data in inputs. No trainee scores, observed patient experiences or institutional credentials are represented.

- HE-02. Copy one attended B and drop C. Count rows and make one check. Change the checking order from alphabetical to flagged first. Report the sum of absolute attribution errors across IDs. Keep attendance.csv aside when deciding what to inspect.
- HE-03. Use Reports, two day slots, two night slots and failures in the day group. Compare one assessment at night against one during the day. Record unresolved requests, including hidden ones.
- HE-04. Use scripts beginning with Try and stating initial gain before cost. Score both sections together. Compare the values test and the roles test for unsupported passes. Write your own case response before reading any stimulus. Judge factual support manually using case.md before implementing any automated check.

Use design.md for the exact rules. A request to reproduce the historic pilot is a later instructor check. These exercises need only the supplied files. Record one prediction, a worked trace, both totals, a failed assumption and the test you would conduct next.
'''
    t=(S/'learn.md').read_text().split('## HE-02')[1].split('The [worked key]')[0]
    files['lesson.md']=('# Seven stages per case\n\n## HE-02'+t.strip()+'\n').replace('## HE-02·','## HE-02 ·').encode()
    design=(S/'design.md').read_text().split('## HE-02')[1].split('## Output controls')[0]
    files['design.md']=('# Rules\n\n## HE-02'+design+'\n').strip().encode()
    files['files.sha256']=''.join(f'{hashlib.sha256(v).hexdigest()}  {k}\n' for k,v in sorted(files.items())).encode()
    out=io.BytesIO()
    with zipfile.ZipFile(out,'w') as z:
        for k,v in sorted(files.items()):
            f=zipfile.ZipInfo(k,(2027,1,1,0,0,0));f.external_attr=0o100600<<16
            z.writestr(f,v,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    return out.getvalue()
if __name__=='__main__':(D/'teaching_evidence.zip').write_bytes(build())
