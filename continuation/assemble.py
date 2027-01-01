"""Build an offline collection from local declarations and output CSVs. Generated tree only."""
import os,re,csv,hashlib,io,json,sys,zipfile,math
from pathlib import Path
from model_check import load
from studio.seminars import cases as seminars
from learning.guide import supplement,questions
from learning.codes import legend
from learning.instructions import note
C=Path(__file__).resolve().parent
R=C.parent
H=C/'inputs/handoff/control'
A=list(csv.DictReader((H/'projects_120.csv').open(encoding='utf-8-sig')))
raw={r['project']:r for r in csv.DictReader((R/'registry/cases.csv').open())}
ops={'HA-01':(3,'visits.csv'),'HA-03':(3,'requests.csv ../HA-04/discharges.csv'),'HA-04':(2,'discharges.csv'),'FS-02':(3,'releases.csv')}
community={'PH-02':'tracts.csv replicates.csv','CP-01':'tracts.csv vehicles.csv','CP-04':'routing.csv referrals.csv','PH-03':'directory.csv'}
fin={'HF-01':(7,'inputs.json'),'HF-02':(5,'terms.json')}
def modules():
    lines=(C/'modules.csv').read_text().splitlines()
    out={}
    for row in csv.DictReader(lines):
        for k in row['projects'].split():
            assert k not in out and k in {r['id'] for r in A},k
            out[k]=row['module']
    return out
more=modules()
it=['HI-01','HI-02','HI-04','HI-05']
def dump(s):return json.dumps(s,ensure_ascii=False,indent=2)
def printcell(x):return f'{x:.7f}'.rstrip('0').rstrip('.') if isinstance(x,float) else str(x)
def readcsv(p):return list(csv.reader(p.open(encoding='utf-8-sig')))
def render(rows):
    b=io.StringIO();w=csv.writer(b,lineterminator='\n');w.writerows(rows);return b.getvalue()
def grid(p,n,ident=None):
    labels,*body=readcsv(p)
    if ident:
        labels=labels[1:];body=[r[1:] for r in body if r[0]==ident]
    return labels[:n],labels[n:],body
def package(p,files):
    with zipfile.ZipFile(p,'w') as z:
        for f,b in sorted(files.items()):
            assert '/' not in f and not f.startswith('.') and not any(x in f.lower() for x in ['results','solution','answer','memo','output','test_','learn.']),f
            z.writestr(zipfile.ZipInfo(f),b,compress_type=zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(p) as z:
        assert not z.testzip() and set(z.namelist())==set(files)
        assert not z.comment and all(not e.comment and not e.extra and z.read(e)==files[e.filename] for e in z.infolist())
def variants(k):
    if k in more:
        f=C/more[k]/k;inputs=[p for p in (f/'inputs').iterdir() if p.is_file()];data=grid(f.parent/'results'/(k+'.csv'),1)
    elif k=='HQ-01':
        f=C/'benchmark';inputs=[f/'input.csv'];data=grid(f/'results/HQ-01.csv',1)
    elif k in ops:
        f=C/'operations'/k;n,sel=ops[k];data=grid(f/'results.csv',n);inputs=[f/s for s in sel.split()]
    elif k in community:
        f=C/'community'/k;inputs=[f.parent/s for s in community[k].split()];data=grid(f.parent/'results'/(k+'.csv'),1)
    elif k in fin:
        f=C/'finance'/k;n,sel=fin[k];inputs=[f/sel];data=grid(f.parent/'results'/(k+'.csv'),n)
    elif k in it:
        f=C/'informatics'/k;inputs=[p for p in (f/'inputs').iterdir() if p.is_file()]
        data=grid(f.parent/'results'/('trials.csv' if k in ['HI-02','HI-05'] else 'audit.csv'),2,k)
    else:
        f=R/'projects'/k;inputs=[f/s for s in raw[k]['inputs'].split('|')]
        ext=list((C/'extensions').glob('*/results/'+k+'.csv'))
        assert len(ext)==1,k
        data=grid(ext[0],1)
    pref=str(f.relative_to(C)) if C in f.parents else '../projects/'+k
    files={p.name:p.read_bytes() for p in inputs}
    assert len(files)==len(inputs)>0,(k,inputs)
    files['challenge.md']=(f/'challenge.md').read_bytes()
    texts=[(f/(s+'.md')).read_text() for s in ['learn','answers','memo']]
    def resolve(m):
        link=m[1]
        if link.startswith(('https://','#')):return m[0]
        return ']('+os.path.relpath(f/link,C/'labs'/k)+')'
    texts=[re.sub(r'\]\(([^)]+)\)',resolve,t) for t in texts]
    if k in raw and f==R/'projects'/k:pref=str(ext[0].parent.parent.relative_to(C))
    return (*data,files,texts,pref)
def simple(k,row,m,module):
    names=list(m['axes']);labels=m['measures'];n=len(names);body=m['table']
    controls=' / '.join(x.replace('_',' ') for x in names)
    rule=m['rule']; worked=m['worked'];advice=m['advice']
    choices=render([names]+[r[:n] for r in body])
    challenge=f"""# {k} • Independent decision exercise

{row['question']}

Each row of settings.csv is a separate fictional case. Preserve row order and treat percentage fields as points unless the rule specifies a fraction. Use the stated units. An unknown setting is invalid.

{rule}

Return columns for {' / '.join(labels)}. Preserve negative amounts and explain any failure codes. Show one row by hand, change a single input, and try an inadmissible value. State a recommendation, a distributional concern and a measurement that could overturn it. Do not open reference materials until your first attempt is saved.
"""
    files={'settings.csv':choices.encode(),'challenge.md':challenge.encode()}
    vals=body[0]
    diff=next(r for r in body[1:] if r[n]!=vals[n] and sum(a!=b for a,b in zip(r[:n],vals[:n]))==1) if any(r[n]!=vals[n] and sum(a!=b for a,b in zip(r[:n],vals[:n]))==1 for r in body) else next(r for r in body if r[n]!=vals[n])
    fmt=lambda r:', '.join(f'{a.replace("_"," ")} = {printcell(b)}' for a,b in zip(names,r))
    check=' / '.join(map(printcell,diff[n:]))
    learn=f"""# {k} • {row['title']}

1. Explore. {row['question']} Record a prediction at {fmt(vals)}. Switch to {fmt(diff)}. Identify each changed input.
2. Explain. Read the controls in order ({controls}). {rule}
3. Reproduce. Unpack the practice download. Open settings.csv in a spreadsheet as UTF-8 with comma separators. Keep headers. Add the following columns to its right in order, one per measure. {' / '.join(labels)}. Work the first row on paper. {worked}
4. Rebuild with guidance. Apply the rule to row 2, writing each intermediate calculation in a spare column. Keep parameters fixed when filling down. Test row {body.index(diff)+2} before the rest. If the sign or ranking differs, check the units, sequence of operations and tie or boundary convention. Re-run `python3 -B continuation/model_check.py {module}` from the private root to check the supplied model.
5. Work from inputs alone. On another day start a blank file. Reopen only the exercise ZIP. Derive every measure. Save your first attempt and assumptions before opening the key.
6. Extend. Add a plausible new value for {names[0].replace('_',' ')} in a separate model. If categorical, add a new category and define a rule. Name a group for whom the same choice could work differently. Document what data would test it.
7. Defend. Present the decision to a skeptical director. What would overturn your recommendation? How does {labels[-1].lower()} affect the interpretation? Originate a competing rule and state how to falsify it.

## Self-check
1. What is {labels[0].lower()} at the first setting?
2. Which values do you get at {fmt(diff)}?
3. What action would you take and what evidence is still missing?
"""
    answers=f"""# {k} • Instructor feedback

1. {labels[0]} = {printcell(vals[n])}. {worked}
2. {fmt(diff)} gives {check}, in the listed output order. Check that results remain in the units printed above each column. If the first result repeats, look for a reference locked to the first input row.
3. {advice}

The supplied recommendation is one defensible answer. Reward alternatives if their evidence and constraints are explicit."""
    memo=f"""# {row['program']} • Decision note
{row['question']}

The fictional starting case ({fmt(vals)}) gives {labels[0].lower()} of {printcell(vals[n])}. At {fmt(diff)} that becomes {printcell(diff[n])}. These settings test sensitivity. No probability is attached to either.

{advice}

The comparison covers only the resources specified in the rule. Price omitted implementation time, review access and distributional effects, and replace the assumptions with authorized measurements before action."""
    return names,labels,body,files,[learn,answers,memo],'models/'+module+'.py'
def build(dest):
    dest.mkdir(parents=True,exist_ok=True)
    tests={}
    for module in ['admin','flow','digital','equity']:
        for k,m in load(module).items():
            assert k not in tests and k not in raw
            tests[k]=(m,module)
    assert len(tests)==92,len(tests)
    for i in ['HQ-01',*more]:del tests[i]  # preserve model in flow.py, promote public audit in the studio
    pages=[];logs=[]
    for row in A:
        k=row['id'];n=int(row['order']);folder=dest/k;folder.mkdir(exist_ok=True)
        names,labs,body,files,txt,source=simple(k,row,*tests[k]) if k in tests else variants(k)
        assert len(body)>1 and len({tuple(z[:len(names)]) for z in body})==len(body),k
        assert all(len(z)==len(names)+len(labs) for z in body),k
        files['challenge.md']=files['challenge.md'].rstrip()+note(k).encode()
        files['START.txt']=('Private teaching exercise '+k+'. Read challenge.md. Keep all notes in a separate personal folder. No workplace information. Save your original output before consulting the reference.').encode()
        package(folder/'practice.zip',files)
        (folder/'comparison.csv').write_text(render([names+labs]+body))
        learn,answers,memo=txt
        study='Decision exercise' if k in tests else ('Reference + stress test' if k in raw else 'Applied pilot')
        evidence=('Public aggregates with exploratory scenarios' if k in ['PH-01','PH-02','CP-01','CP-02','HQ-01'] else 'Public directory pages' if k=='PH-03' else 'Synthetic exercise')
        if k in ('GH-01','GH-03','GH-04','HP-01'):evidence='Public definitions with illustrative cases'
        if k in it and k in ['HI-02','HI-05']:
            learn='## Interpretation alert\nThe frozen experiments show version 1. It can misread a qualified bound as an exact value. The v1.1 guard also disagrees with a second decoder on new edge cases. Review the separate receiver audit. Human validation remains open.\n\n'+learn
        if k in raw and k not in ['PH-02','HA-01','HF-01','HI-05']:
            learn='## Reading the new experiment\nThe interactive settings extend the earlier lesson. Check '+source+'/README.md for assumptions and units. The original rebuild assignment below remains separate.\n\n'+learn
        extra,check,brief,drill=supplement(k,names,labs,body,files)
        learn=learn.rstrip()+'\n'+extra+'\n'
        key=answers.rstrip()+'\n'+check+"""\n\n## Oral review
Score 0 for missing, 1 for explained with help or 2 for independently demonstrated on each of five tasks. Name the unit and denominator, reconstruct a reference case, change one assumption, detect a failure and defend a decision including who could be missed. Ask for the source row and a counterexample. Record help separately. No score or completion is assigned here."""
        card=f"""# {k} • Board discussion · {evidence}
## 1. Decision
{row['question']}
## 2. Evidence
{memo}
{brief}
## 3. Challenge
Which assumption about {names[0].replace('_',' ')} is most fragile? Show the relevant case in comparison.csv. Give an alternative, a cost not captured and the first measurement that could reverse your choice.

## Portfolio record
{row['program']} • {row['environment']}. Intended deliverable — {row['planned_output']}. The current exercise is {study.lower()}. Bring your independently rebuilt file and a dated decision to an interview. State which parts you authored, where you needed help and what is unverified. No individual achievement is recorded."""
        for name,content in [('lesson',learn),('key',key),('board',card),('memo',memo)]: (folder/(name+'.md')).write_text(content)
        info=C/source/'README.md'
        if not info.is_file():info=info.parent.parent/'README.md'
        assert info.is_file(),info
        pages.append(dict(info=str(info.relative_to(C)),id=k,num=n,title=row['title'],env=row['environment'],program=row['program'],question=row['question'],kind=study,evidence=evidence,source=source,names=names,labs=labs,rows=body,papers=row['related_paper_ids'],lesson=learn,key=key,board=card,drill=drill,codes=legend(k),objection=questions()[k][1]))
        logs.append([k,source,study,evidence,len(body),len(files),hashlib.sha256((folder/'practice.zip').read_bytes()).hexdigest(),'; '.join(sorted(files))])
    (dest/'catalog.csv').write_text(render([['id','source','level','evidence','rows','files','kit_sha256','allowlist']]+logs))
    assert len(pages)==120
    columns,*data=readcsv(C/'center/results/decisions.csv')
    shared={'id':'AMC','num':'Linked','title':'Teaching time or faster closeout?', 'env':'Academic center','evidence':'Synthetic ward and office','kind':'Linked simulation',
         'question':'Can one office post the ward records, protect two classes and complete its audits without a cash advance?',
         'source':'center','names':['early requests','roster','route metres','reserved beds','academic 1=yes','extra hours','outage min','payment lag days'],'labs':columns[2:],
         'rows':[r[0].split('-')+r[1:] for r in data], 'papers':'A01|G02|G13',
         'lesson':(C/'center/protocol.md').read_text(),'board':(C/'center/README.md').read_text(),
         'key':'## Defend the funding choice\nExplain the difference between a cash trough and eventual settlement. With nine early requests and regular academic coverage, $1,800 starting cash less $1,145 and $828 leaves a $173 funding gap before the receipt. Compare the 30-day lag to day zero. Check 21 visits and two classes. Then set 16 early arrivals and justify each unposted record. One-way replay cannot show that office delays change bed readiness.'}
    assert len(shared['rows'])==len({tuple(v[:8]) for v in shared['rows']})==256
    fields,*detail=readcsv(C/'center/feedback/results/scenarios.csv')
    feedback=dict(shared,id='Feedback',title='When can a clean room be reused?',question='Change release from immediate to posted. What happens to the next person waiting when the office is closed?',source='center/feedback',names=['early requests','release','academic 1=yes','extra hours','outage min'],labs=fields[1:],rows=[r[0].split('-')+r[1:] for r in detail],lesson=(C/'center/feedback/design.md').read_text(),board=(C/'center/feedback/README.md').read_text(),key='## Inspect the queue\nAt nine early requests, academic work on, no extra hours and no outage, posting raises queue time by 6,405 minutes. Subtract 1,365 from 7,770. Check the duration of the paid horizon and audits within 48 hours before interpreting costs.')
    content=(C/'studio/shell.html').read_text().replace('/*READING*/',(C/'studio/reading.js').read_text()).replace('/*TALK*/',(C/'career/rehearse.js').read_text()).replace('/*TUTOR*/',(C/'learning/tutor.js').read_text()).replace('/*SEMINARS*/',dump(seminars()).replace('<',r'\u003c')).replace('/*FEEDBACK*/',dump(feedback).replace('<',r'\u003c')).replace('/*CENTER*/',dump(shared).replace('<',r'\u003c')).replace('/*PAGES*/',json.dumps(pages,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c'))
    (dest/'index.html').write_text(content)
    print(len(pages),'IDs',sum(len(p['rows']) for p in pages),'settings',len(content),'HTML characters')
if __name__=='__main__':build(Path(sys.argv[1]) if len(sys.argv)>1 else C/'labs')
