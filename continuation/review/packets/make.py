"""Local working copies of the administrative review form. Never store reviewer responses here."""
import csv,hashlib,io,sys,os
from collections import Counter,defaultdict
from pathlib import Path
D=Path(__file__).resolve().parent;V=D.parent;C=V.parent
REV='b843906f831e50e3fb58b70f97f27d5a610b8dfc'
HAND='inputs/handoff/control/papers_50.csv'
USES='review/provenance_update/export/index.csv'
ITEMS=[
    HAND,'inputs/handoff/templates/Paper_review.md','review/venue_status.csv','review/decisions/edges.csv',
    'review/decisions/questions.csv','review/primary/current.csv','review/primary/updates.tsv',USES,
    'review/claims.csv','records/prior_versions.csv','review/provenance_update/export/tasks.csv',
    'review/AI_use.csv','review/numeric_review/lines.csv','review/identifier_audit/lines.csv','inputs/handoff/control/projects_120.csv']
def rows(file):
    return list(csv.DictReader((C/file).read_text(encoding='utf-8-sig').splitlines(),delimiter='\t' if str(file).endswith('.tsv') else ','))
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def require(flag,label):
    if not flag:raise ValueError(label)
def index(file,key='candidate'):
    a=rows(file);q={r[key]:r for r in a}
    require(len(q)==len(a)==50,file)
    return q
def fmt(records):
    s=io.StringIO();w=csv.DictWriter(s,fieldnames=list(records[0]),lineterminator='\n')
    w.writeheader();w.writerows(records)
    return s.getvalue()
def guard(route):
    require(route['package_prepared']=='no' and route['human_review']=='required' and
            all(route[k]=='no record' for k in ('G14','G15','submitted','accepted','published','indexed')),'status changed')
def target(path):
    x=(C/path.split('#')[0]).resolve()
    require(x.is_relative_to(C.parent) and x.is_file(),path)
    return x
def reference(label,path):
    return '['+label+']('+os.path.relpath(target(path),D/'forms')+')'
def validate_edge(e):
    require(digest(target(e['file']))==e['sha256'],'source file differs')
    data=rows(e['file'])
    require(int(e['settings'])==len(data),'number of rows')
    require(e['row_a']!=e['row_b'],'same position')
    for j in 'ab':
        line=int(e['row_'+j])
        require(2<=line<=len(data)+1 and data[line-2][e['field']]==e['value_'+j],e['candidate']+' field/line disagreement')
def attach(cases,edges):
    grouped=defaultdict(list)
    for e in edges:
        validate_edge(e)
        grouped[e['candidate']].append(e)
    require(set(grouped)==set(cases),'candidate scope')
    for k,items in grouped.items():
        require(Counter(x['project'] for x in items)==Counter(cases[k]['project_links'].split('|')),'project scopes')
    return grouped
def generate():
    cases=index(HAND,'id');routes=index(ITEMS[2]);qs=index(ITEMS[4]);lead=index(ITEMS[5])
    rec=index(ITEMS[6],'id');ai=index(USES,'paper_id');claims=index('review/claims.csv','paper_id')
    require(all(set(x)==set(cases) for x in (routes,qs,lead,rec,ai,claims)),'ID mismatch')
    prior=rows('records/prior_versions.csv')
    edges=rows('review/decisions/edges.csv')
    group=attach(cases,edges)
    covered=Counter(r['project'] for r in edges)
    require(len(edges)==174 and len(covered)==114,'project range')
    standalone={r['id'] for r in rows(ITEMS[-1]) if r['related_paper_ids']=='Standalone portfolio'}
    require(standalone=={'HQ-01','HQ-02','PE-04','VC-05','AI-02','HP-02'} and not (standalone&covered.keys()),'standalone')
    files={}; inventory=[];info=[]
    for k,r in cases.items():
        v=routes[k];q=qs[k];u=ai[k];a=lead[k];b=rec[k];hist=v['document'];claim=claims[k];neighbor=q['contrast']
        guard(v)
        require(q['status']=='hold' and u['status']=='no release',k+' status')
        require(v['primary']==r['primary']==q['venue'] and v['alternate']==r['alternative']==q['alternate'],k+' venues')
        require(q['title']==r['title'] and a['pmid']==q['source_lead'] and a['pilot']==u['pilot'],k+' identity')
        require(u['pilot'] in r['project_links'].split('|') and neighbor in cases and neighbor!=k,k+' mapping')
        require({'standalone':'teaching draft','component_only':'component','no_text':'no text'}[u['history']]==v['role'] and (u['document_id'] or 'none')==hist,k+' history')
        require(digest(target('review/'+v['screen']))==v['screen_sha256'],k+' policy snapshot')
        require(digest(target(claim['source_location']))==claim['source_version'],k+' claim')
        pins=set(ITEMS)
        def link(title,path):
            pins.add(path.split('#')[0]);return reference(title,path)
        def notes(field):
            return ' · '.join((link(f'Note {i+1}',p)+' '+p.partition('#')[2]).rstrip() for i,p in enumerate(u[field].split('|')) if p)
        note=notes('venue_note');sources=notes('source_notes')
        if u['shared_venue_note']:note+=' · Shared evidence '+notes('shared_venue_note')
        exposure=[p for p in prior if p['object']==hist]
        prior_status='No standalone historical text is registered. Review titles, code, figures and overlapping material independently.'
        if hist!='none':
            require(exposure,k+' exposure')
            prior_status=('QI01 component only. No full G20 manuscript is registered.' if k=='G20' else 'Earlier teaching draft '+hist+'.')
            prior_status+=' Inspect '+str(len(exposure))+' historical inventory rows for '+hist+'. A commit date alone cannot establish when an item was visible.'
        uses={'local_codex':'Local note names Codex.','local_ai':'Local note describes AI assistance without a tool name.','session_only':'Only the broader session record identifies assistance here.'}[u['use_scope']]
        tasks=[]
        for e in group[k]:
            p=e['project']; reuse=[i for i in e['papers'].split('|') if i!=k]
            require(k in e['papers'].split('|') and len(reuse)+1==covered[p],p+' reuse')
            others=('Other candidates using this project include '+', '.join(reuse)+'.') if reuse else 'This is the only candidate currently linked to this project.'
            focus=e['question']
            tasks.append(f"""### {p} · {focus}

{e['context']}. Change {e['control']} from **{e['setting_a']}** to **{e['setting_b']}**. Compare the field `{e['field']}` in records {e['row_a']} and {e['row_b']} of the {link('source table',e['file'])}, counting the header as record 1. Verify both settings before computing a difference. Explain any category or missing code first.

{e['measurement']} {others}

Independent values, denominator, result and disagreement record ____________________""")
        tasks='\n\n'.join(tasks)
        pins.update(['review/dossiers/'+k+'.md','review/'+v['screen'],'review/reading_'+k.lower()+'/README.md',claim['source_location']])
        opened=link('follow-up record','review/reading_'+k.lower()+'/README.md')
        history=link('prior versions','records/prior_versions.csv')
        files['forms/'+k+'.md']=f"""# {k} · Private review worksheet

**{r['title']}**

Hold • 1 January 2027 UTC • Evidence revision `{REV[:12]}`. No personal review is recorded. Copy the blank record outside the working tree before writing. The links resolve in the original. Use the [evidence list](../sources.csv) filtered to {k} to identify the files and content hashes. A changed file requires a new version review.

## 1 · Decide whether this question stands alone

{q['distinct_question']}

Compare [{neighbor}]({neighbor}.md). {qs[neighbor]['distinct_question']}

**Challenge.** {q['stop_or_merge']}

Intended reader, actual decision, competing explanation and evidence for separation or consolidation ____________________

## 2 · Reconstruct the linked examples

The tables are exploratory exercises. They cannot establish the candidate's full claim. Preserve a first attempt before inspecting earlier calculations.

{tasks}

## 3 · Test the evidence boundary

Start with the {opened}. Check the comparison against the {link('earlier dossier','review/dossiers/'+k+'.md')}. The initial screen classified PMID {a['pmid']} as **{a['screening_position']}** ({a['disposition']}). Trace the {link('corrected register','review/primary/current.csv')} and read the current evidence locations. {sources}

**Potential threat.** {r['main_threat']}

**Next check.** {b['next']}

Search terms, full texts, version and notice checks, closest eligible work and exact claim locations ____________________

Original protocol date, unit, comparison, exclusions, missing data, precision, sensitivity and deviations ____________________

Independent code and input versions, seeds, environment, commands, expected and observed values, explanation for differences ____________________

Design-specific reporting items, table and figure sources, unsupported claims and negative findings ____________________

## 4 · Check venues and work history before writing

The initial proposed format is “{r['possible_format']}”. Verify it against the current instructions. Consider **{v['primary']}** and **{v['alternate']}** separately. {link('Earlier policy screen','review/'+v['screen'])} · {note}

Open policy issue — {v['issue'].rstrip('.')}.

{prior_status} See {history}. {uses} Trace the {link('task list','review/provenance_update/export/tasks.csv')} and {link('historical register','review/AI_use.csv')} separately. The January map covers the reading folders only.

Current official links, article type, comparable publications, length, structure, citation style, graphics, files, blinding, fees and permissions ____________________

Exposure chronology, editor clarification needed, AI tasks, permitted use, prior records, tool versions, human corrections and disclosure locations ____________________

Data rights, privacy, required determinations, ethics, consent, funding, conflicts and availability of code and data ____________________

## 5 · Human review only

Proposed order only — Jordan A. McGee followed by Edmund Gunn, Jr. Require separate evidence for each person's contribution, revision, accountability and agreement. Keep identities off blinded versions.

Independent reviewer and date, issue, response, changed file, changed lines, recheck and unresolved questions ____________________

File inventory and omissions for source, PDF, separate title information, abstract and keywords, blind copy, captions and accessibility, supplements, declarations, submission fields and cover letter eligibility ____________________

**G14 remains unverified.** The evidence snapshot is not a submission version. Each author must independently review any final package and its exact version.

**G15 remains unauthorized.** No preprint, conference, repository or journal action is approved. Keep each decision separate.

Next activity, owner if agreed, dependency, evidence needed and review date ____________________
"""
        for path in sorted(pins):
            f=target(path)
            inventory.append(dict(candidate=k,revision=REV,file=path,bytes=f.stat().st_size,sha256=digest(f)))
        info.append(dict(candidate=k,question=r['title'],neighbor=neighbor,projects=r['project_links'],history=u['history'],primary=v['primary'],alternate=v['alternate'],source_count=len(pins),worksheet='forms/'+k+'.md',status='unreviewed',release='unauthorized'))
    files['sources.csv']=fmt(inventory);files['index.csv']=fmt(info)
    intro=['# Review a candidate privately','',
        'These blank worksheets cover 50 proposed studies. None is ready for submission. Filter [the index](index.csv) by project, proposed journal or historical text status. The [source map](sources.csv) ties every input to the private revision in the [review plan](plan.md).',
        '', '1. Open one worksheet and make a separate private copy. Leave the original untouched. Keep all personal decisions, reviewer identities and signatures outside this tree.',
        '2. Identify the neighboring question before comparing the two source rows. Write down your decision, denominator and first independent result before consulting earlier checks.',
        '3. Return to the [common human checklist](../../records/human.md). Log a response to each independent critique, any unresolved discrepancy and the exact version tested. The questions here never stand in for human judgment.',
        '', '## Scope of the files', '',
        'Seventeen entries have an earlier teaching draft. G20 has only the QI01 component. The other 32 have no registered manuscript text. The register includes 174 project links across 114 distinct projects. Another six remain independent portfolio exercises — '+', '.join(sorted(standalone))+'. A shared project or reference does not supply independent evidence.',
        '', 'Choose [A02](forms/A02.md) to investigate the staffing comparison or [G20](forms/G20.md) to check whether a reproducible number settles the decision. See the [scope and limitations](plan.md).',
        '', '| Worksheet | Initial target | Related question | Pilot |','|---|---|---|---|']
    for x in info:
        k=x['candidate'];other=x['neighbor']
        intro.append(f"| [{k} · {x['question']}]({x['worksheet']}) | {x['primary']} | [{other}](forms/{other}.md) | {lead[k]['pilot']} |")
    files['README.md']='\n'.join(intro)+'\n'
    return files
if __name__=='__main__':
    output=generate()
    for path,data in output.items():
        if '--write' in sys.argv:
            (D/path).parent.mkdir(exist_ok=True)
            with (D/path).open('x') as f:f.write(data)
        require((D/path).read_text()==data,path)
    print('Verified',len(output)-3,'records and both indexes')
