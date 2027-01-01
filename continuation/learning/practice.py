"""Deterministic local learner export and nested allowlist check. No solution or app files."""
import csv,hashlib,io,json,re,sys,zipfile
from pathlib import Path
D=Path(__file__).resolve().parent;C=D.parent
def records(p):
    with p.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def collect():
    catalog=records(C/'labs/catalog.csv')
    master=records(C/'inputs/handoff/control/projects_120.csv')
    assert len(master)==len(catalog)==120
    table=[['folder','title','area','start_here']]
    out={}
    for r,z in zip(master,catalog):
        k=r['id'];assert k==z['id']
        folder=r['order'].zfill(3)+'-'+k
        table.append([folder,r['title'],r['environment'],'challenge.md'])
        kit=C/'labs'/k/'practice.zip'
        assert hashlib.sha256(kit.read_bytes()).hexdigest()==z['kit_sha256']
        with zipfile.ZipFile(kit) as archive:
            allow=z['allowlist'].split('; ')
            assert archive.namelist()==allow and not archive.testzip() and not archive.comment
            assert set(allow)>={'START.txt','challenge.md'}
            for part in archive.infolist():
                f=part.filename
                assert f==Path(f).name and not f.startswith('.') and not part.comment and not part.extra
                assert not re.search(r'answer|reference[._]|solution|result|output|learn|memo|\.py|\.zip',f,re.I),(k,f)
                assert f.endswith(('.json','.csv','.md','.txt'))
                data=archive.read(part)
                assert data and b'\x00' not in data
                text=data.decode('utf-8-sig')
                if f.endswith('.md'):
                    for link in re.findall(r'\]\(([^)]+)\)',text):
                        assert link in allow or (k=='PH-01' and link=='https://www2.census.gov/programs-surveys/acs/tech_docs/statistical_testing/2024_Instructions_for_Stat_Testing_ACS.pdf'),(k,link)
                if f.endswith('.json'):json.loads(text)
                if f.endswith('.csv'):
                    first=next(csv.reader(io.StringIO(text)))
                    assert not any(re.search(r'^(?:answer|correct_answer|expected_result|answer_key|solution)$',x,re.I) for x in first),(k,first)
                out[folder+'/'+f]=data
    buf=io.StringIO();csv.writer(buf,lineterminator='\n').writerows(table)
    out['INDEX.csv']=buf.getvalue().encode()
    out['BEGIN.txt']=b"""Independent practice | Private | 120 cases
Pick a case in INDEX.csv. If unsure, open 019-HA-03. Each folder stands on its own.
Open challenge.md as plain text. Treat every setting as a teaching exercise.
Use a new blank worksheet or a local script. Never enter workplace or personal records.
Record the question, unit, assumptions, first hand check, full attempt and uncertainties.
Test one boundary. Give a recommendation and explain who might be left out.
Save the first attempt outside this collection before consulting an instructor copy.
A reference activity may use a different scenario from the supplementary comparison.
No key, student scores, enrollment or distribution rights are included.
"""
    return out
def run(write=False):
    entries=collect()
    scratch=io.BytesIO()
    with zipfile.ZipFile(scratch,'w') as archive:
        for name,payload in sorted(entries.items()):
            archive.writestr(zipfile.ZipInfo(name),payload,compress_type=zipfile.ZIP_DEFLATED)
    path=D/'Independent-practice.zip'
    if write:path.write_bytes(scratch.getvalue())
    with zipfile.ZipFile(path) as archive:
        assert not archive.testzip() and not archive.comment
        assert archive.namelist()==sorted(entries)
        for part in archive.infolist():
            assert not part.comment and not part.extra and part.date_time==(1980,1,1,0,0,0)
            assert archive.read(part)==entries[part.filename]
    print(len(entries),'files',len(path.read_bytes()),'bytes',hashlib.sha256(path.read_bytes()).hexdigest())
if __name__=='__main__':run('--write' in sys.argv)
