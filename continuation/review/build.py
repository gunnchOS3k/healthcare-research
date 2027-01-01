"""Rebuild private research records from pinned metadata. No network requests or manuscript writes."""
from routes import locate,blocker
import math,csv,json,re,hashlib,itertools,sys
from pathlib import Path
D=Path(__file__).resolve().parent
C=D.parent;H=C/'inputs/handoff';O=D/'dossiers';O.mkdir(exist_ok=True)
def rows(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def save(p,table):
    with (D/p).open('w',newline='') as f:csv.writer(f,lineterminator='\n').writerows(table)
def doc(p):return json.loads(p.read_text())
def head(n):return (H/'templates'/(n+'.csv')).read_text().strip().split(',')
def tidy(t):return re.sub('[^a-z0-9]','',t.lower())
def data(n,k='id'):return {r[k]:r for r in rows(H/'control'/(n+'.csv'))}
papers=data('papers_50');outlets=data('outlets','venue');drafts=data('draft_inventory_18','manuscript')
labs={r['id']:r for r in rows(C/'labs/catalog.csv')}
checked={k:(v,f.name) for f in (D/'checks').glob('*.json') for k,v in doc(f)['records'].items()}
pub={r['pmid']:(r,f.name) for f in (D/'metadata').glob('pmid*.json') for r in doc(f)['records']}
sources=[['key','intended_claim','check_location','result','notice_or_version','still_needed']]
for r in rows(C.parent/'registry/sources.csv'):
    i=r['pmid'];name=r['key'];check='Inspect version and permitted reuse at publisher'
    if i:
        v,file=pub[i];ref,other=checked[i]
        s='Title '+('match' if tidy(v['title'])==tidy(r['title'])==tidy(ref['title']) else 'difference to resolve')
        if r['doi']:s+=', DOI '+('match' if r['doi'].lower()==str(v['doi']).lower() else 'difference')
        s+=', year '+('match' if v['pubYear']==r['year'] else 'difference')
        check='PubMed linked records '+str(ref['links'])+' • '+', '.join(ref['types'])
        file='metadata/'+file+' and checks/'+other
    else:
        file='metadata/'+name+'.json';v=doc(D/file)
        if 'record' in v:
            s='Crossref title '+('match' if tidy(v['record']['title'][0])==tidy(r['title']) else 'difference to resolve')
            check='Crossref update fields '+str([v['record'].get('update-to'),v['record'].get('updated-by')])
        else:
            s=v.get('landing_title') or 'Bytes retrieved. Inspect file type and version.'
            if 'reCAPTCHA' in s:s='Blocked by browser challenge. No article verified.'
    sources.append([name,r['scope'],file,s,check,'Verify section, authors, version, rights and publisher corrections. '+r['limitations']])
save('source_screen.csv',sources)
choices={x.split()[0]:x.split(' ',2)[1:] for x in (D/'choices.txt').read_text().splitlines()}
screens={x.split()[0]:x.split(' ',1)[1] for x in (D/'triage/notes.txt').read_text().splitlines()}
descriptions={k:v for f in (D/'triage').glob('*.json') for k,v in doc(f)['records'].items()}
assert set(screens)==set(descriptions)==set(papers)
metrics=dict(x.split(' ',1) for x in (D/'metrics.txt').read_text().splitlines())
ai=[head('AI_use')];claims=[head('claims')];index=[['id','draft','selected_lead_pmid','scope','pilot','outlet','alternate','overlap','issue','next_test','G14','G15','submitted','accepted','published']]
review=[['id','query_record','selection','pmid','title','date','doi','open_access_index','license_field','linked_notice_record','disposition']]
rawfiles={};numbers=[['paper','draft','line','tokens_requiring_review','original_path','status']]
for i,p in papers.items():
    fpaths=sorted((D/'metadata').glob(i+'*.json'));pos,why=choices[i]
    lead=doc(fpaths[-1])['records'][int(pos)]
    assert descriptions[i]['pmid']==lead['pmid'] and bool(descriptions[i]['characters'])==(i!='E03')
    links=p['project_links'].split('|')
    k=drafts[i]['project'] if i in drafts else links[0]
    z=labs[k];unit=metrics[i]
    file='labs/'+k+'/comparison.csv'
    cells=rows(C/file)
    col=next(x for x in cells[0] if x.startswith(unit))
    if i=='B02':
        subset=[t for t in cells if t['schema']=='pass' and t['parser']=='pass' and t[col]=='mismatch']
        rtext=f'{len(subset)} source mismatches passed both structural checks in {len(cells)} fixture rows.'
        pick='Filter schema=pass, parser=pass, outcome=mismatch'
    else:
        eligible=[(j,float(t[col])) for j,t in enumerate(cells,2) if t[col] not in ('','undefined','NA') and (i!='A03' or t['feasible']=='1') and (i!='G11' or int(t['feasible_mixes'])>0)]
        assert eligible and all(math.isfinite(x) for j,x in eligible)
        lo,hi=min(x for _,x in eligible),max(x for _,x in eligible)
        rtext=f'The recorded {col} range is {lo:.12g} to {hi:.12g} across {len(eligible)} of {len(cells)} settings.'
        if len(eligible)<len(cells):rtext+=f' Excluded {len(cells)-len(eligible)} '+('infeasible cases.' if i in ('A03','G11') else 'undefined measurements.')
        pick=f'Column {col}, first minimum line {next(j for j,x in eligible if x==lo)}, first maximum line {next(j for j,x in eligible if x==hi)}'
    claims.append([i,i+'-scan',rtext,'internal audit only','descriptive file check',hashlib.sha256((C/file).read_bytes()).hexdigest(),file,z['source'],'python3 -B continuation/review/build.py',pick,col,len(cells),'Extrema over existing settings only','No sampling claim. '+p['main_threat'],'pending human','', 'automated check'])
    rec=[]
    for f in fpaths:
        a=doc(f);rec.append(f"- [{f.stem}](../metadata/{f.name}) • {a['total']} indexed hits, {len(a['records'])} kept for screening.")
        for j,r in enumerate(a['records']):
            selected=f==fpaths[-1] and j==int(pos)
            review.append([i,f.name,j+1,r['pmid'],r['title'],r['pubYear'],r['doi'],r['isOpenAccess'],r['license'],checked[r['pmid']][1] if r['pmid'] in checked else '',('excluded as direct comparator' if i=='G20' else 'title lead only') if selected else 'unadjudicated'])
    v=p['primary'];w=p['alternative']
    info=lambda a:f"[{a}]({outlets[a]['source']}) · {outlets[a]['possible_format']}. {outlets[a]['screen_before_drafting']}"
    draft='No standalone text.'
    if i in drafts:
        b=drafts[i];path=C.parent/b['path']
        draft=f"[{b['document_id']}](../../../{b['path']}) • {b['role']}. SHA-256 {b['sha256']}. Potentially public. Check distribution before reusing any passage."
        for n,line in enumerate(path.read_text().splitlines(),1):
            if re.search(r'\d',line) and line.strip():
                numbers.append([i,b['document_id'],n,' '.join(re.findall(r'[-−+]?\$?\d[\d,]*(?:\.\d+)?%?',line)),b['path'],'locate evidence or classify as reference/identifier'])
    otherids=set(filter(None,p['overlap_review'].split('|')))
    overlaps=[]
    for j,y in papers.items():
        if j==i:continue
        common=set(links)&set(y['project_links'].split('|'))
        if j in otherids or common:overlaps.append(j+' ('+(', '.join(sorted(common)) if common else 'concept')+')')
    risk='; '.join(overlaps) or 'No shared ID identified. Check topic overlap manually.'
    pos='open'
    if i in ('G14','A04'):pos='assess consolidation A04/G14 before independent claims'
    if i in ('C04','G19'):pos='replace historical conference route with a journal'
    if i=='G20':pos='QI01 component only, needs independent rebuild cohort and comparator'
    if i=='G15':pos='no observed portal use. PH-02 measures areas only'
    if i=='B02':pos='Nine substitutions still require source comparison. Verify the 1.2 guard using a separate implementation.'
    if i in ('D02','G09'):pos='Shared geographic data and hubs. Use one methods package until distinct validation and decision endpoints are demonstrated.'
    if i=='D01':pos='narrow contribution against competing selection research'
    if pos=='open':pos='validate comparator and data. '+p['main_threat']
    index.append([i,drafts.get(i,{}).get('document_id','none'),lead['pmid'],'preliminary',k,v,w,risk,pos,p['specific_next_test']]+['no record']*5)
    for task,material,when,history in [('Literature and venue screening','Indexed excerpt triage and primary route eligibility','new','queries.txt, metadata, checks, choices.txt, triage, '+locate(i)),('Exploratory design and programming','Implementation, simulated examples where applicable and local technical checks','new',z['source']+' and audit/applied_rebuild.csv'),('Analysis and interpretation','Descriptive comparison and challenge design for '+k,'new','claims.csv and dossiers/'+i+'.md'),('Teaching and visualization','Instructional materials and case comparisons','new','labs/'+k+' and learning/questions.txt')]+([('AI-assisted methods and draft text',b['document_id'],'inherited','original disclosure, full tool chronology unresolved')] if i in drafts else []):
        ai.append([i,'2026-12-27' if when=='new' else 'verify historical use','OpenAI Codex' if when=='new' else 'verify history','GPT-6' if when=='new' else 'unresolved',task,material,when,history,'not cleared',outlets[v]['policy_reference'],'human validation pending','see policies.md','unassigned','no release'])
    proof='\n'.join(rec)
    details=' '.join(f'[{a}](../../labs/{a}/comparison.csv)' for a in links)
    extra={'A04':'[Workforce bounds](../workforce/README.md)','G14':'[Joint cash timing](../workforce/README.md)','G15':'[Denominator audit](../adoption/README.md)','F03':'[Comparability audit](../adoption/README.md)','D04':'[Selection audit](../adoption/README.md)','G20':'[Replication comparators](../replication.md) · [Error injection and pair audit](../reconstruction/README.md)','D01':'[Access audit](../access/README.md)','A02':'[STRESS audit](../../benchmark/STRESS.md) and [weighting sensitivity](../flow/README.md)','A05':'[Financial review](../finance/README.md) · [Switching regions](../finance/thresholds/README.md)','D02':'[Route and partner uncertainty](../community/README.md)','G09':'[Route and partner uncertainty](../community/README.md)','B02':'[Mutation audit](../exchange/README.md) · [Separate decoder](../independent/README.md) · [Guard 1.2](../guard12/README.md)','G02':'[Ward ledger](../../operations/README.md)','A01':'[Academic center](../../center/README.md)'}.get(i,'')
    cross='[Draft table recheck](../tables/README.md) · [Line review queue](../tables/queue.csv)' if i in drafts else ''
    note=f"""# {i} • {p['title']}

Private assessment · 27 December 2026 · investigative record only

{draft}

## Decision and distinctness
{p['plain_language']}

{why}

Prioritize this issue — {pos.rstrip(".")}.

Potentially related work — {risk} Compare hypotheses, source rows, populations, denominators, display reuse and author overlap. If no separate decision survives, hold both IDs for a human merger decision.

## Literature screen
{proof}

Record selected for triage — [{lead['title']}](https://pubmed.ncbi.nlm.nih.gov/{lead['pmid']}/) · {lead['pubYear']}. See [notice fields](../checks/{checked[lead['pmid']][1]}) and [screening rules](../scope.md). Selection indicates possible relevance or a documented exclusion. It does not establish closest prior work. Other records remain open. Confirm full text, license and publisher version. See [targeted checks](../pilots.md). {extra}

[Second screen](../triage/README.md) · {screens[i]}

## Technical evidence
{cross}

Linked exercises {details}

{rtext} {pick}. [Input and rebuild map](../../labs/catalog.csv) • {z['evidence']}. This is an exploratory file check for {k}. The denominator counts scenarios, with no probability weights. It cannot establish publication evidence or the whole design.

Proposed comparison — {p['design']}

Data required — {p['data_needed']}

Principal limitation — {p['main_threat']}

Next test — {p['specific_next_test']} Before a new confirmatory run, lock the estimand, sampling unit, budget constraints, precision, exclusions, missingness, subgroup support, uncertainty method and stopping rule. Existing observations are exploratory.

## Two routes
[Detailed route assessment](../{locate(i)}) · {blocker(i)}

1. {info(v)}
2. {info(w)}

[Publisher matrix and unresolved requirements](../policies.md) · {p['policy_before_writing']}. Both are leads. No venue chosen for release. No drafting clearance inferred.

## Human decisions
Use the [individual review form](../../inputs/handoff/templates/Paper_review.md) and [approval checklist](../../records/human.md). Verify prior distribution of the registry and related files at 9597141, author contributions, source history, ethics and permission status and independent reconstruction. Human reviewers must resolve findings before an exact-version decision. No G14, G15, submission, acceptance or publication recorded.
"""
    (O/(i+'.md')).write_text(note)
save('claims.csv',claims);save('AI_use.csv',ai);save('papers.csv',index);save('screen.csv',review);save('number_inventory.csv',numbers)
assert len(choices)==len(metrics)==len(papers)==50
print(len(review)-1,'retrieved records including duplicates,',len(checked),'PubMed records checked,',len(numbers)-1,'original lines to adjudicate')
