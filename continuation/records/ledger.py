"""Reconstruct the technical evidence register. Never infer signoffs. Manual review records live separately."""
import csv,hashlib,json,sys
from pathlib import Path
D=Path(__file__).resolve().parent;C=D.parent;H=C/'inputs/handoff'
def rows(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def save(p,a):
    with (D/p).open('w',newline='') as f:csv.writer(f,lineterminator='\n').writerows(a)
def exists(p):
    assert (C/p).exists(),p
    return p
v=sys.argv[1]
def by(path,k='id'):
    return {r[k]:r for r in rows(C/path)}
pub=by('review/venue_status.csv','candidate')
pilots=by('audit/applied_rebuild.csv','project')
board={r.split()[0]:r.split(' | ',1)[1] for r in (C/'learning/questions.txt').read_text().splitlines()}
assert len(board)==120 and len(pub)==50 and len(pilots)==120
ver=json.loads((C/'audit/20270101-r36.json').read_text())
when=ver['utc']
assert len(v)>=7 and ver['checkpoint'].startswith(v)
from resumption import refreshed
from decisions import items
new=refreshed()
extensions=items()
assert len(new)==18 and len(extensions)==102 and not set(new).intersection(extensions)
new.update(extensions)
leads=by('review/primary/current.csv','candidate')
ledger=[(H/'templates/acceptance.csv').read_text().strip().split(',')]
def add(kind,k,g,s,p,method,what,gap,action):
    # Distinguish the isolated code revision from its later receipt and literature note.
    vv,stamp=v,when
    if p=='audit/20270101-r36.json':
        import subprocess
        version=subprocess.check_output(['git','log','-1','--format=%h %cI','--',str(C/p)],cwd=C,text=True).strip()
        vv,stamp=version.split()
    ledger.append([kind,k,g,s,'private exploratory',vv,exists(p),'Codex technical work',stamp,method,what,gap,action])
follow=rows(C/'review/decisions/followups.csv')
reuse=rows(C/'review/decisions/reuse.csv')
assert len(follow)==9 and len(reuse)==1225
cats={r['id']:r for r in rows(C/'labs/catalog.csv')}
observed=by('review/deliverables/evidence.csv')
assert len(observed)==120
practice=rows(C/'learning/workshops/packets.csv')
assert len(practice)==139 and {a['project'] for a in practice}==set(cats)
assert len({a['packet'] for a in practice})==71
for a in practice:
    assert hashlib.sha256((C/a['packet']).read_bytes()).hexdigest()==a['packet_sha256']
queue=[['order','id','type','program','level','status','basis','evidence','deliverable_to_check','remaining','human_rebuild','next_independent_step']]
learn=[['id','guide','independent','answer','defense','verified_personal_work','attempt_location']]
for r in rows(H/'control/projects_120.csv'):
    k=r['id'];a=cats[k];b='labs/'+k+'/';short=a['level']=='Decision exercise'
    add('learning',k,'G10 guided contrast','unassessed',b+'lesson.md','learning/test_reading_pairs.py checks keyed rows and output units','One labelled pair with an answer in '+b+'key.md','No personal performance assessed.','Save a first attempt offline and explain what changes and what stays fixed.')
    p=a['source'];case=r['related_paper_ids'];basis=a['evidence']
    gap='Expand the small exercise. Supply a dedicated source dataset, comparator validation and the registered artifact.' if short else 'Audit evidence rights, external validity, robustness and independent reproduction. Complete the registered artifact review.'
    todo='Build and test '+r['planned_output'] if short else 'Trace each claim and critique the comparator for '+r['planned_output']
    shape='A second independent method and human rerun remain open.'
    if not short:todo=board[k]
    if k in ['HI-02','HI-05']:gap='Version 1.2 resolves the 13 prior disagreements. Nine substitutions require source comparison. Obtain an independent external check.'
    if k=='PH-02':gap='No matched replicate series for B28003 obtained. Retain deterministic envelope and withhold probability statements.'
    if k=='RA-02':gap='Recalculate in native Excel on a licensed installation. Review site-specific grant assumptions.'
    if k=='PH-01':gap='Unverified path between transit stop and intake address. Do not infer a traversable connection.'
    if k=='HQ-01':gap='No paired uncertainty bounds for included rows. No ranking.'
    if k=='HA-01':gap='No externally calibrated service times or equal-cost roster. A sign change near the boundary cannot select a winner.'
    if k=='HF-01':gap='Payroll conversion thresholds depend on contract-specific behavior. Obtain actual cash records and spending authority.'
    if k=='PH-03':gap='Current web pages may differ. Check terms and document any new coding date. A new reviewer must judge ambiguous fields.'
    if k=='HE-04':gap='Blind human scoring agreement and transfer to an unseen case have not been measured.'
    if k=='CP-02':gap='Geographic and beneficiary overlap with PH-01. No empirical partner reach or household linkage. Review costs before portfolio adoption.'
    if k in ['HA-03','HA-04','FS-02']:gap='Reconcile ward clocks and paid hours with independently checked arrival and turnover evidence before operational use.'
    if k=='HF-02':gap='Contract price, ramp-up, actual avoided overtime and operating authority require local evidence.'
    if k=='CP-01':gap='Validate local priorities with approved community review. Survey weights and bounds alone cannot establish a mandate.'
    if k in new:
        research=new[k];gap=research['next_measurement'];todo='Use '+research['lab']+' in Decision practice. '+gap
        shape='Technical cross-checks recorded. Independent scientific review and external validity remain open.'
        add('project',k,'G4–8 follow-up','exploratory','review/'+research['path']+'/README.md','new design, replay and unit checks',research['finding'],gap,todo)
    if k in extensions:
        q=extensions[k]
        add('learning',k,'G10 extension','practical exercise',q['source']+'/'+q['guide'],'guided row contrast and reconstruction',q['title'],'No independent learner attempt.','Review saved attempt before opening '+q['answers'])
    if k in ['HA-01','HI-05','HA-03']:
        note,task,what,remain={
            'HA-01':('review/flow/holding','finite transfer capacity and independent event integration','36,000 new simulated arm-days','Collect independent costs, actual waiting spaces and service durations.'),
            'HI-05':('review/field_review','typed projection replay and exhaustive checklist ties','Two of three changed comparable challenges missed with the short location lists','Predefine and independently review new matches with an external receiver.'),
            'HA-03':('center/closeout','paid shifts through last completion','1,776 synthetic options conditional on 592 saved histories','Calibrate late work, staffing eligibility, overtime and settlement dates.')
        }[k]
        add('project',k,'additional sensitivity','exploratory',note+'/README.md',task,what,remain,remain)
        gap+=' '+remain
    if k=='PH-02':
        gap='Variable denominators can reverse the count and share comparison in Marion. Review survey covariance and geographic preferences before assigning any practical meaning.'
        todo='Compare contiguous catchments and plausible travel burdens, short of address contact. Recheck proposed venue and public overlap.'
        add('project',k,'G4–8 capacity','exploratory','review/access/contact_limits/README.md','complete cap sweep, exact fractions, minimax and geographic checks','6,894 caps across two frames. 66 county splits at 100.',gap,todo)
    for res in follow:
        if k!=res['project']:continue
        base=res['source']+'/'
        task='Compare '+res['field']+' on rows '+res['row_a']+' and '+res['row_b']
        add('project',k,'G4–8 additional contrast','exploratory',res['file'],task,res['observation'],res['verify'],res['verify'])
        add('learning',k,'G10 additional reconstruction','unassessed',base+res['packet'],'Raw packet plus '+base+res['guide'],res['question'],'No independent learner verification.','Retain a separate attempt before opening '+base+res['answers'])
        if res['verify'] not in gap:gap+=' '+res['verify']
        todo='Compare '+res['lab']+' and explain the sensitivity. '+res['verify']
    bound={
        'AI-01':('forecast_choice','All 1,792 forecast records and 315 retrospective policy decisions','Following the previous winner added 113.33 loss units over 336 service-days versus four prior weekdays at double deficit weight.','One synthetic series. Set loss weights independently and use new periods.'),
        'HW-02':('roster_heatmap','Reconstructed 1,896 historical rows and reviewed hourly queues by role','In East base, PCT focus improved the pooled rate but raised RN delay by 12.51 minutes per task versus middle.','No actual roster feasibility or individual shift measurements.'),
        'CP-02':('partner_scorecard','All original plans and overlap bounds under assumed participation','In the 30-minute daytime example B+C and A+C have 2,070 additional no-vehicle households outside the current network in common.','No evidence of uptake or a verified route to an operating program.'),
        'VC-01':('payment_workbook','Reopened workbook across 28 contract rows, 448 monthly entries and cash boundary cases','With lag three, 50% sharing and original spending, margin is $10,131.20 while month 12 cash is −$3,894.40.','No actual contract validation or desktop Excel recalculation.')
    }
    if k in bound:
        name,method,result,limit=bound[k]
        add('project',k,'G4–8 decision aid','exploratory','review/'+name+'/README.md',method,result,limit,gap)
        add('learning',k,'G10–11 board challenge','unassessed','career/board_corrections/Board-corrections.zip','Selective extracts and separate answer checks','36-minute four-decision rehearsal','No observed individual performance.','Reconstruct this result before opening the instructor key.')
    tested={
        'SC-01':('order_service','Check 6,000 historical trials then lock 162 screens before 1,024 new calendars','At the independent primary setting 99.03% pooled fill coexists with 849 of 1,024 passing seasons. The stricter choice passes 904.','Fixed simulated inputs and unverified dependence.','Reconcile seasons 284 and 661 day by day before changing the rule.'),
        'OR-01':('room_frontier','Replay 14,400 room days and distinguish fixed from updated appointment times','For 650 matched bookings the 15-minute schedule improved reported lateness by 5,244 minutes while starts moved 8,526 minutes later.','Fictional times, cancellations and weights.','Account for excluded bookings and justify a timing reference before comparing delays.'),
        'PH-02':('atlas_checks','Recompute cutoff and coverage effects in 3,880 intervals','A minimum of 500 removes 1.14% of estimated households and 4.07% of the device gap.','Geographic estimates only. Cutoffs do not quantify survey uncertainty.','Reproduce exclusions and reject infeasible county minimums.'),
        'VC-01':('claims_delay','Enumerate 531,441 one-year payment schedules and compare indistinguishable reports','Two matched summaries support minimum monthly balances of −$9,164.40 and +$4,710.60.','No actual remittance histories or within-month solvency evidence.','Recreate both ledgers and identify the additional timing record needed.')
    }
    if k in tested:
        name,method,result,limit,task=tested[k]
        prefix='review/'+name+'/'
        add('project',k,'G4–8 additional test','exploratory',prefix+'README.md',method,result,limit,task)
        add('learning',k,'G10–11 decision practice','unassessed',prefix+'learn.md','Seven stages with separate '+prefix+'answers.md',task,'No observed independent reconstruction.','Save dated work before opening the answer key.')
        todo=task+' '+todo
    observation=observed[k]
    assert observation['deliverable']==r['planned_output']
    add('project',k,'G4–11 deliverable review',observation['status'],'review/deliverables/evidence.csv',
        'Check '+k+' against '+observation['deliverable'],observation['observed'],observation['original_gap'],observation['next'])
    if observation['added']:
        add('project',k,'G4–8 added exhibit','exploratory',observation['added'].split('|')[0].split('#')[0],
            observation['deliverable'],observation['supplement'],'Technical materials only. '+observation['next'],observation['next'])
        todo=observation['next']+' '+todo
    if k in ('PH-02','SC-01','VC-01','OR-01','FS-04','PE-04','GH-03','PE-02','HI-04','EX-01'):
        add('learning',k,'G10–11 independent decision','unassessed','learning/decisions/Ten-decisions.zip','One of ten practice folders','See '+('Center' if k=='EX-01' else k)+' in the packet','No observed attempt.','Keep the first attempt before opening learning/decisions/README.md.')
    if k=='EX-01':
        add('project',k,'G4–8 integrated cash test','exploratory','center/payment_close/README.md','Evaluate reserve with posting versus arrival at a fixed cutoff','At a $2,400 reserve and $600 deposit the relief option exceeds the reserve on all 256 later streams under 16:00 posting.','Fictional prices and service clocks.','Reconcile actual terms, staffing costs and maximum reserve use before adopting a rule.')
    if k in ('RA-03','HA-03','EX-01'):
        add('project',k,'G4–8 missed shift','exploratory','center/backup_shift/README.md','Independent coverage search, paired 128-quarter test and 39 single absences','With an 11 request-week ceiling and a 1.5-minute training limit, 37 or 39 backup dates are needed.','No real availability, costs or simultaneous absence validation.','Test incomplete or overlapping absence coverage.')
        add('learning',k,'G10–11 missed shift','unassessed','center/backup_shift/Practice.zip','Blank coverage workbook, 104 weekly pattern inputs and board challenge','Separate key and tested interactive calendar','No independent human attempt.','Calculate the date 6 response before opening the key.')
        add('project',k,'G4–8 joint calendar','exploratory','center/shared_shift/README.md','Three paired samples and separate scheduling checks','20-11 and 39-10 have nearly identical average placement savings, but 20-11 increases wait in three weekly means.','No hourly roster or observed job permissions for the base academic team.','Check actual due days against block eligibility and record incompatible assignments.')
        add('learning',k,'G10–11 joint calendar','unassessed','center/shared_shift/Practice.zip','Independent calendar, paired analysis and committee defense','Compare the detailed weekly results after a first attempt.','No observed attempt.','Reconcile bookings and use the answer key to identify individual delays.')
        todo='Check the shared shift against within-week deadlines. '+todo
    if k in ('VC-01','RA-02'):
        add('project',k,'G7 alternative application','matched','audit/desktop/results.json','Read the locked disposable sources in LibreOffice Calc and verify the sequence of settings',('2246 prior schedules' if k=='RA-02' else '27 paired cases and 2754 values')+' plus boundary tests.','Native Excel recalculation, chart and visual behavior are unverified.','Compare in native Excel on an authorized computer. Require valid inputs before interpreting amounts.')
    for pick in practice:
        if pick['project']!=k:continue
        add('learning',k,'G10–11 additional practice','unassessed',pick['packet'],'Private workshop packet SHA-256 '+pick['packet_sha256'],pick['exercise']+' • start with '+pick['first'],'No verified individual attempt.','Save a private attempt and defense with the seven-stage rubric before opening a key.')
    queue.append([int(r['order']),k,r['environment'],r['program'],a['level'],'technical evidence only',basis,b+'comparison.csv',r['planned_output'],gap,'unassessed',todo])
    learn.append([k,*[exists(b+n) for n in ['lesson.md','practice.zip','key.md','board.md']],'unassessed','personal folder outside project'])
    add('project',k,'G0','defined',b+'board.md','registry match',r['question'],gap,todo)
    add('project',k,'G1–3','open',p,'provenance review needed',basis,'External scope, permission and literature review remain.','Resolve data rights and prespecify the next independent test.')
    replay=pilots[k];assert replay['status']=='identical' and replay['records']==a['rows']
    add('project',k,'G4–5','executed',b+'comparison.csv','continuation/audit/verify.py',a['rows']+' comparison settings',gap,todo)
    add('project',k,'G6–8','partial',p,'clean rebuild and model checks','See audit/20270101-r36.json for scope',shape,'Test an alternate specification and independent code path.')
    add('project',k,'G7 technical replay','matched','audit/applied_rebuild.csv','python3 -B continuation/audit/rebuild_applied.py',replay['module']+' / '+replay['primary']+' / '+replay['rerun_sha256'],shape,'Rebuild independently from the assignment and compare keyed results.')
    add('project',k,'G9','see paper ledger' if case!='Standalone portfolio' else 'no current paper mapping','inputs/handoff/control/projects_120.csv','registry join',case,'No new manuscript drafting cleared.','Check scientific purpose separately from the exercise.')
    add('learning',k,'G10','materials built',b+'practice.zip','allowlist, byte check, browser',a['kit_sha256'],'No learner test or blind grading recorded.','Use key only after saving an independent attempt.')
    add('project',k,'G11','private practice',b+'board.md','content mapped','Simulated briefing exercise.','Cost and operational assumptions require human challenge.','Present a counterargument and identify missing evidence.')
    add('project',k,'G12–15','no approvals','records/human.md','none presumed','Personal mastery unassessed.','Human work, scientific review and exact authorization absent.','Keep private.')
save('projects.csv',queue);save('learning.csv',learn)
source_map=rows(C/'review/ledger_sources/citations.csv')
assert len(source_map)==57 and len({x['registry_key'] for x in source_map})==55
number_lines=rows(C/'review/numeric_review/lines.csv')
assert len(number_lines)==490 and sum(int(r['earlier_checks']) for r in number_lines)==554
assert sum(int(r['earlier_checks'])>0 for r in number_lines)==131
assert len({r['candidate'] for r in number_lines})==18 and all(r['human']=='open' for r in number_lines)
with (C/'review/primary/updates.tsv').open() as f:
    latest={r['id']:r for r in csv.DictReader(f,delimiter='\t')}
assert len(latest)==50
for r in rows(C/'review/papers.csv'):
    i=r['id'];path='review/dossiers/'+i+'.md'
    route=pub[i]
    worksheet=by('review/packets/index.csv','candidate')[i]
    add('paper',i,'G12–15 private review form','unassessed','review/packets/'+worksheet['worksheet'],'review/packets/revision.py against b843906f',worksheet['source_count']+' source files for a blank form. Earlier scope preserved.','No assessment, authorship record or approval.','Keep an independent working copy outside the repository and inspect changes since b843906f.')
    further={'G15':('chicago_denominator','46% depends on an undocumented population.','Reconcile the two reported model sizes and required overlap with verified aggregate flow counts.'),'B03':('clock_counts','Rounding the forest metrics alone permits 193 to 202 missing predictions, excluding 182 under matched unweighted counts.','Verify participant sets, denominators, labels and processing chronology.'),'D03':('directory_counts','The direction of the profile contrast can change under alternative cell allocations.','Check profile counts, network definitions and documented exclusions with primary records.')}
    if i in further:
        folder,obs,hold=further[i]
        add('paper',i,'G1–8 source discrepancy','hold','review/'+folder+'/README.md','Recheck tables, reported scope and conditional constraints',obs,hold,hold)
        add('learning',leads[i]['pilot'],'G10 disputed denominator','unassessed','review/'+folder+'/learn.md','Separate attempt and worked example for '+i,obs,'Independent assessment open.','Check the retained assumptions and compare with review/'+folder+'/answers.md')
    scope=by('review/provenance_update/export/index.csv','paper_id')[i]
    add('paper',i,'January technical AI inventory','hold','review/provenance_update/export/index.csv','review/provenance_update/crosswalk.py',scope['activity']+' • '+scope['use_scope']+' • '+scope['files']+' files','No attribution or policy clearance. Reconcile sources, historical AI use and actual personal review.','Inspect affected tasks for '+i+' in review/provenance_update/export/tasks.csv and verify current rules.')
    rec=leads[i]
    section=[a for a in number_lines if a['candidate']==i]
    if section:
        d=section[0]['document']
        supplement=[z for z in rows(C/'review/identifier_audit/lines.csv') if z['candidate']==i]
        assert supplement
        action='Check source version and permissions, date labels, bibliographic style and claims.'
        if i=='B05':action='Obtain current proceedings front matter. Current index dates differ from the cached article page.'
        add('paper',i,'historical identifiers','hold','review/identifier_audit/lines.csv','review/identifier_audit/locate.py',str(len(supplement))+' reference and heading locations. Context and numeric comparisons are distinct.','Author and full-source verification missing.',action)
        newlines=[z for z in rows(C/'review/line_context/results/lines.csv') if z['candidate']==i]
        if newlines:
            add('paper',i,'historical line evidence','hold','review/line_context/results/lines.csv','Review added.csv and check the reported line positions',str(len(newlines))+' historical narrative and table locations revisited.','No human judgment or historical text changes.','Check B02 order wording and time zones.' if i=='B02' else 'Review source scope, reproduction limits and the remaining line questions.')
        refs=[a for a in source_map if a['candidate']==i]
        assert refs and {a['draft'] for a in refs}=={d}
        add('paper',i,'historical source appraisal','hold','review/ledger_sources/'+refs[0]['review'],'Original references and in-text markers, project register, publisher and agency evidence',d+' • '+str(len({a['reference'] for a in refs}))+' references and '+str(len(refs))+' source connections.','Partial text access, exact editions, corrections, applicability and permissions require confirmation.','Check review/ledger_sources/citations.csv against the cited primary edition and original question.')
        count=sum(int(a['earlier_checks']) for a in section)
        limits='Check every source, assumption, denominator, unit, sign and scope. No manuscript revised.'
        if i=='A05':limits+=' Resolve the cent difference on line 86 by selecting a rounding convention.'
        if i=='G20':limits+=' QI01 component only. Use the first 95% on line 13 for the prompt outcome. Line 11 sets a threshold.'
        if i=='F01':limits+=' Distinguish the 150-second maximum from 3,150 seconds of work.'
        add('paper',i,'historical numerical audit','hold','review/numeric_review/index.html','Source recomputation or field check, prior table audit and abstract alignment',d+' • '+str(len(section))+' inventory lines routed and '+str(count)+' earlier table comparisons matched.',limits,'Open the numerical review with the original file. Resolve context and publication eligibility separately.')
    add('paper',i,'evidence crosswalk','hold','review/decisions/index.html','paired result, exact source row and overlap reconciliation','See '+i+' for linked contrasts and research boundary.','No independent inference from shared project IDs.','Reconcile matched units and review the proposed distinction with the authors.')
    pair_rows=[v for v in reuse if i in (v['a'],v['b'])]
    assert len(pair_rows)==49
    priority=[v['a'] if i==v['b'] else v['b'] for v in pair_rows if int(v['assignment_only']) or int(v['result'])]
    add('paper',i,'shared files','hold','review/decisions/reuse.csv','49 cross-project checks excluding shared IDs','Original inputs or tables to inspect with '+(', '.join(priority) or 'no additional flagged candidate'),'File equality cannot adjudicate scientific independence.','Compare cohorts, timing, question and permissions before choosing scope.')
    for res in follow:
        if res['candidate']!=i:continue
        add('paper',i,'additional contrast','hold',res['source']+'/'+res['sources'],'Policy review in '+res['source']+'/'+res['policy'],res['observation'],res['verify'],res['verify'])
    for cluster,name,question in [('A02 G02 G05 G18','shared_ward','Audit linked waits and the joint schedule'),('E03 G18','shared_visits','Check record identity independently of timeliness'),('D01 D02 G09 G15','shared_tracts','Check geographic frames, intersections and common household bounds')]:
        if i in cluster.split():
            add('paper',i,'separation review','hold','review/'+name+'/README.md','Historical rows and separate controlled comparisons',question,'Shared fixture, no independent validation.','Assess consolidation and common reporting with human investigators.')
    if i=='F03':
        add('paper',i,'comparator challenge','hold','review/crosswalk/evidence.md','public descriptions and organizational scope checks','Direct descriptions support conditional cancellation and fallback routes.','Different levels of oversight and financing evidence.','Verify matched local services and obtain independent bilingual coding.')
    if i in ['A02','B02']:
        note='review/flow/holding/evidence.md' if i=='A02' else 'review/field_review/evidence.md'
        add('paper',i,'comparator challenge','hold',note,'targeted primary review and publisher policy recheck','Teaching result separate from empirical validation. Existing manuscripts unchanged.','Independent review, novelty, rights and tool history unresolved.','Recheck outlet requirements and eligibility before text work.')
    if i in ['D01','A05']:
        note='review/access/contact_limits/evidence.md' if i=='D01' else 'review/finance/benchmarks/README.md'
        add('paper',i,'comparator challenge','hold',note,'focused primary source and decision audit','Prior work narrows the potential contribution. Original teaching draft unchanged.','Novelty, source rights, human verification and AI provenance unresolved.','Recheck current venue policies and research eligibility before any prose change.')
    for candidate,lesson,doc,summary,need in [('A02','learn.md','stale_allocation','The mean contrast against direct can reverse with the same error count.','Check real error patterns, information timing and delays.'),('G20','practice.md','joint_replay','Totals alone leave three of six payroll comparisons unresolved.','Require a real independent reconstruction. Distinguish paired days and shared receiver errors.')]:
        if i==candidate:
            for kind,item in [('project',rec['pilot']),('paper',i),('learning',rec['pilot'])]:
                add(kind,item,'G10 decision evidence' if kind=='learning' else 'G4–8 decision evidence',{'learning':'unassessed','project':'exploratory','paper':'hold'}[kind],'review/'+doc+'/'+(lesson if kind=='learning' else 'README.md'),'Local synthetic comparisons on existing cases',summary,need,need)
    if i in latest:
        current=latest[i]
        recent={
            'C01':('precision_bounds','Rounding signed components to six significant digits first can reproduce both critical gyroscope values.','Verify original precision order and physical calibration separately. No inference about author method.'),
            'B02':('exchange_versions','Relative order resolved 126 of 504 coarse-clock histories. The cutoff plus order resolved all 504.','Require independent source timing, stable identifiers and external review.'),
            'D01':('tract_decision','Compare two definitions of need on both public frames.','Use the separate stress calculation and resolve what the review allocation is meant to cover.'),
            'A02':('queue_implementation','At 50% stale, the 15-minute check beats direct action by 5.94 seconds but increases long waits versus a fixed bay.','Confirm delay, display accuracy, paid shift costs and the acceptable long-wait change.'),
            'A05':('contract_threshold','Three purchase-specific misses can reverse a purchase lead. The shared threshold is 89.','Check payment timing, scope of exposure, contract dates and conversion to true payroll savings.')}
        if i in recent:
            folder,note,question=recent[i]
            for kind,item in [('project',rec['pilot']),('paper',i),('learning',rec['pilot'])]:
                add(kind,item,'G10 pilot lesson' if kind=='learning' else 'G4–8 pilot implementation',{'learning':'unassessed','project':'exploratory','paper':'hold'}[kind],'review/'+folder+(('/practice.md' if i=='B02' else '/learn.md') if kind=='learning' else '/README.md'),'Separate reconstruction, fixed inputs and sensitivity comparison',note,'No empirical or human clearance.',question)
        add('paper',i,'G1–8 additional evidence','hold','review/reading_'+i.lower()+'/README.md',current['evidence'],current['lesson'],'Bounded source and methods check. Human review and venue clearance remain open.',current['next'])
        if i in ('G06','G01','G15','G19'):
            add('learning',rec['pilot'],'G10–11 written defense','unassessed','learning/rounds/output/pdf/Four-decisions.pdf','Printed practice with separate key',i+' arithmetic and discussion','No learner performance observed.','Keep first attempt separate and test an oral variation.')
        if i in ('G01','G19'):
            task='START.md' if i=='G01' else 'learn.md'
            add('learning',rec['pilot'],'G10–11 seven-stage follow-up','unassessed','review/reading_'+i.lower()+'/'+task,current['evidence'],current['lesson'],'No human attempt observed.','Work through the challenge, retain the first answer and defend it before looking at the instructor key.')
        if i=='G15':
            add('learning','PH-02','G10–11 opportunity defense','unassessed','review/reading_g15/Practice.zip','Reconstruct a login gap and two coverage thresholds','Verify both opportunity floors against the separate instructor file.','No individual attempt observed.','Extract the inputs, write an independent solution and defend the difference between opportunity and invitation.')
        if i not in {'A02','D02','E03','E05','G05','G20'}:
            add('project',rec['pilot'],'G5–8 source and decision audit','exploratory','review/reading_'+i.lower()+'/README.md',current['evidence'],current['lesson'],'External validity and source eligibility unresolved.',current['next'])
        if i in ('A02','D02','G05','E05'):
            add('paper',i,'G1 bibliographic check','hold','review/reading_library/library.csv','Primary and comparator metadata',i+' key separate from incremental import','Check definitive versions, permissions and notices.','Verify retained identifiers and provisional fields before citing.')
            add('learning',i,'G10–11 evidence defense','unassessed','career/evidence_rounds/First-attempt.zip','Arithmetic, operational decision and oral check','See '+i+' in the four-round case file.','No individual attempt observed.','Keep the first attempt, then inspect career/evidence_rounds/index.html.')
        if i=='A02':
            add('project','HA-01','G5–8 frozen capacity choice','exploratory','review/reading_a02/scores.csv','1,024 new matched days per regime',current['lesson'],'No observed switching costs or external validation.',current['next'])
            add('learning','HA-01','G10 opening choice','unassessed','review/reading_a02/Practice.zip','Select a rule from earlier summaries and test on new state pairs.','See review/reading_a02/learn.md','Independent reconstruction unobserved.','Preserve a rule table before inspecting the evaluation file.')
    add('paper',i,'lead comparison','review open','review/primary/index.html','review/primary/library.py and refresh.json','PMID '+rec['pmid']+' / '+rec['disposition']+' / XML '+rec['evidence_access'],'Full appraisal, updates, rights and independent assessment remain open.',rec['next_test'])
    add('paper',i,'target assessment','hold','review/'+route['screen'],'python3 -B continuation/review/crosscheck.py',route['primary']+' and '+route['alternate'],route['issue'],r['next_test'])
    for g,s,source,summary in [('G0–3','review started',path,r['scope']+' design review and literature screen'),('G4–8','linked exploratory test','review/claims.csv','Check linked task '+r['pilot']+' against manuscript estimand'),('G9','QI01 component only' if i=='G20' else 'unrevised teaching text' if r['draft']!='none' else 'no draft','review/AI_use.csv',r['draft']+' • Reconcile the historical AI inventory with records/ai-20270101.md before any text work.'),('G10–11','see project record','records/learning.csv','Teaching exercise separate from article'),('G12–13','unassessed','records/human.md','No identity, contribution or review attestations recorded.'),('G14','not ready',path,'No complete verified package'),('G15','not authorized','records/privacy.md','No action authorized')]:
        add('paper',i,g,s,source,'review/build.py and individual record',summary,r['issue'],r['next_test'])
for entry in rows(C/'career/next_cycle/practice_map.csv'):
    add('learning',entry['exercise'],'G10–11 fellowship case','unassessed','career/next_cycle/README.md','Program '+entry['id']+' • career/next_cycle/practice_map.csv',entry['challenge'],entry['cannot_establish'],'Check program dates and actual fit. Prepare a private timed explanation.')
for project in ('AI-04','VC-01'):
    add('learning',project,'G10–11 January rehearsal','unassessed','career/january/output/pdf/January-fellowships.pdf','career/january/check_print.py plus visual review','Blank program worksheets','No eligibility or timing assurance.','Check requirements and prepare original personal work only.')
for k,folder,packet,note in [('RA-02','career/research_office','Practice.zip','Four dated quarter-close decisions, including a controller mismatch and a later change.'),('PE-04','review/dispatch','practice.zip','Two staffed cutoffs, four practice plans and four recall scopes.')]:
    add('learning',k,'G10–11 briefing','unassessed',folder+'/results/'+packet,'Private input-only exercise',note,'No demonstrated competence or actual action.','Keep a separate first attempt. Read '+folder+'/README.md after attempting the exercise.')
    add('project',k,'G4–8 administration','exploratory',folder+'/README.md','Numerical controls and internal trace',note,'Synthetic. No spending authority or external reuse.','Validate assumptions, definitions and ownership with an authorized reviewer.')
add('learning','RA-02','G10–11 four reports','unassessed','career/quarter_close/index.html','Account totals and keyboard rehearsal','Test a new amount on four dated statements.','No actual authority or personal evaluation.','Keep a private account reconciliation before opening the key.')
for item,folder,lesson,finding,hold in [
    ('HQ-01','quality_context','learn.md','All 114 national comparisons and paired interval fields are unavailable in this release.','Check actual release and fields before any comparison. No performance ranking.'),
    ('HQ-02','shared_response','practice.md','Protecting both exception receipts leaves at most eight of ten timely service follow-ups without setup.','Verify role authority, measured setup and escalation coverage.'),
    ('PE-04','shared_response','practice.md','Twenty overlapping minutes in the primary separate queues. Reordering may defer missed jobs.','Account for unresolved work, actual urgency and independent service capacity.'),
    ('VC-05','prevention_budget','learn.md','Additional budget, settlement timing and opening cash change the decision separately.','Measure effect after stopping, actual receipts, prices and budget authority.'),
    ('AI-02','label_uncertainty','learn.md','The score comparison depends on what is known about the unresolved labels.','Obtain authorized validation of missing labels and strata.'),
    ('HP-02','wording_change','practice.md','Six of ten constructed meaning or transfer edits left the same prompt set.','Specialist review of context, population, component and stated purposes is unobserved.')]:
    add('project',item,'G4–8 separate portfolio check','exploratory','review/'+folder+'/README.md','python3 -B -m unittest discover -s continuation/review/'+folder,finding,hold,hold)
    add('learning',item,'G10 separate exercise','unassessed','review/'+folder+'/'+lesson,'Separate answers in review/'+folder+'/answers.md','Private exercise only. No manuscript assignment.','Human attempt and oral explanation unobserved.','Rebuild the example and defend a changed condition before opening the key.')
for x in rows(C/'review/transfer_check/summary.csv'):
    k=x['id']
    report=x['matched']+' pairs with '+x['opposite']+' reversals, '+x['ties']+' ties, '+x['different_label']+' differing label transitions and '+x['statuses']+' status pairs.'
    note='Check displayed context and the original outcome before generalizing. No independent learner evidence.'
    if int(x['unpaired']):note+=' Review '+x['unpaired']+' counterparts in the separate secondary study.'
    add('project',k,'G6–8 worked comparison','exploratory','review/transfer_check/summary.csv','python3 -B continuation/review/transfer_check/replay.py • '+k+' '+x['field'],report,note,'Check exact row labels, units, omissions and assumptions against '+x['table'])
    add('learning',k,'G10 transfer exercise','unassessed','review/transfer_check/index.html','Select '+k+' and check the original source rows.',report,note,'Record an independent prediction and defend the decision. With one match, specify a second setting.')
for item,artifact,issue in [('PH-02','floor','24 additional settings keep full-region benchmarks. No household inference.'),('PE-04','response','Six omitted control labels reuse three unit histories. No new observations.'),('HS-04','closing','Two pairs allow a plan change. The original comparison holds the plan fixed.')]:
    add('project',item,'G6–8 unmatched controls','exploratory','review/transfer_check/'+artifact+'.csv','python3 -B continuation/review/transfer_check/unmatched.py',issue,'These results depend on extra comparisons beyond the printed labels.','Inspect the separate design and test the decision in new conditions.')
for item,artifact,observation,need in [
    ('E01','primary_counts','Rounding can reconcile baseline percentages. Opposing frequency assignments remain disputed.','Require verified schedule, counts and window accounting.'),
    ('E02','loss_rates','Rounding and a common rescaling fail to reconcile the two published ETPC values.','Require counts and matched windows. Do not use either rate to calibrate.'),
    ('G11','lighting_units','The printed annual difference exceeds the fixed-light physical upper limit under the stated interpretation.','Require source calculation and correct units before an annual comparison.')]:
    add('paper',item,'G1 source audit','hold','review/'+artifact+'/README.md','python3 -B -m unittest discover -s continuation/review/'+artifact,observation,need,'Recheck versions and any official corrections. '+need)
kits={x['id']:x for x in csv.DictReader((C/'review/kit_lineage/by_case.tsv').read_text().splitlines(),delimiter='\t')}
boards=by('review/board_review/evidence.csv')
for x in rows(C/'review/source_rights/evidence.csv'):
    k=x['id'];a=kits[k];b=boards[k]
    add('project',k,'G3 provenance and scope','review open','review/source_rights/evidence.csv','python3 -B continuation/review/source_rights/run.py',x['assignment_scope']+'. '+x['boundary'],x['limitation'],'Review '+x['source_note']+' with the original inputs and determine rights and review requirements before any use beyond the exercise.')
    add('project',k,'G7 input comparison','technical only','review/kit_lineage/by_case.tsv','python3 -B -m unittest discover -s continuation/review/kit_lineage',a['selected_rows']+' rows. '+a['role'],'Instructor dependencies, learner performance and validation are separate.','Compare the '+a['assignment']+' inputs with the module files and save an independent calculation.')
    add('project',k,'G11 board decision','unassessed','review/board_review/evidence.csv','python3 -B -m unittest discover -s continuation/review/board_review','Price '+b['resource_to_price']+'. See '+b['board']+' and '+b['memo']+'.','Actual costs, alternatives and executive performance unverified.',b['decision_check'])
for x in rows(C/'review/citation_paths/candidates.csv'):
    k=x['candidate']
    add('paper',k,'G1 citation extension','hold','review/citation_paths/guide.md','python3 -B -m unittest discover -s continuation/review/citation_paths',x['distinct_med']+' distinct MED identifiers in citation routes. '+x['to_read']+' distinct priorities across routes and supplementary search.','Review linked notices. No comprehensive search, exact permissions, novelty judgment or full appraisal assumed.',x['assessment']+'. Check source identities and any amendments before use.')
for k,folder,observation,hold in [
    ('A02','errata','Possible correction linked by issue and page. Duration bound requires common observation windows.','Identify notice body and episode definitions.'),
    ('G11','errata','Test statistics are assigned to different dimensions in the available summaries.','Inspect the actual correction and bilingual text.'),
    ('G14','errata','The projected upper cost total differs from the summary.','Inspect the actual correction before using any cost projection.'),
    ('G18','errata','The corrected table uses seven jurisdictions with five explicit medication answers.','Verify corrected field definitions, coverage and timing before comparison.'),
    ('B05','threshold_units','The same 223-site plan has two reported medians on different sides of 30 minutes.','Require actual scenario keys, travel matrix and service weights.'),
    ('G03','threshold_units','A 560-minute rule is explicit in the table note. One printed contrast fails arithmetic closure.','Recover the actual weekly means and time comparison rules. No evidence of payroll effects.'),
    ('C04','assistive_evidence','Expanded to 43 unique records. Thirty-one retraction signals.','Require current version verification, intended and unintended event windows and a qualified user evaluation.'),
    ('G06','journey_evidence','One retracted report excluded from nine hits. Synthetic waiting totals depend on captured events.','Verify case definitions, event clocks and the published denominator discrepancies.'),
    ('G08','republished_trial','Retraction and republication are linked to the original event coding problem.','Do not use the withdrawn findings. Independently verify revised counts and the notice scope.')]:
    add('paper',k,'G1 versions and units','hold','review/'+folder+'/README.md','python3 -B -m unittest discover -s continuation/review/'+folder,observation,hold,'Preserve the earlier record. '+hold)
routes36={'Health Systems':'systems_routes','Journal of Simulation':'systems_routes','JAMIA Open':'clinical_routes','Health Affairs Scholar':'clinical_routes','PLOS ONE':'plos_routes','JMIR Formative Research':'alternate_routes','JMIR Medical Informatics':'alternate_routes','Preventing Chronic Disease':'alternate_routes'}
checked36=[]
for k,r in pub.items():
    for pick in ['primary','alternate']:
        venue=r[pick]
        if venue not in routes36:continue
        folder=routes36[venue]
        checked36.append((k,venue))
        add('paper',k,'G9 '+pick+' preflight','hold','review/'+folder+'/README.md','python3 -B -m unittest discover -s continuation/review/'+folder,venue+' files and policy review. No manuscript revision.',r['issue'],'Recheck exact evidence in '+folder+' and obtain verified human contributions and prior-use record.')
assert len(checked36)==63
tracks=[
('labs/index.html','Operations, research, quality and finance cases','Validate cost assumptions and test alternative staffing policies.'),
('review/exchange_versions/README.md','504 clock histories for one exchange exercise plus the earlier receiver checks.','Validate the local contract independently with a separate implementer and approved examples.'),
('review/precision_bounds/README.md','Earlier calibration results retained. Tested precision order on summary norms. Implementation unresolved.','No calibrated sensor or human validation. Add independent reference equipment only with approval.'),
('review/reading_d01/README.md','206 areas screened, 201 positive household bases and two separately computed contrast families. Retain travel checks and no verified journeys.','Review local survey estimation and address access only with authorization.'),
('center/backup_shift/index.html','Single absence following the shared worker comparison. Retain shared_shift and payment_close timing checks.','Assess daily worker availability, coverage and deadlines on approved evidence.'),
('catalog/README.md','171 practice inputs, 934 fields and scoped status codes','Recheck rights, version-specific dictionaries and assumptions.'),
('records/privacy.md','Repository isolated. Version exposure recorded.','Continue local checkpoints and retain human edits.'),
('review/primary/README.md','Fifty additional evidence reviews and a corrected D01 author list alongside the 50 original leads. Retain the initial 55 references, 1,225 overlap checks and D01, A05, A02, B02 and F03 comparator audits','Adjudicate all sources and author affiliations with primary records. No honorary citations.'),
('audit/20270101-r36.json','Clean code reruns and separate calculations. See review/numeric_review for 554 reconciled table checks and 18 abstract locators.','Separate independent human and external replications remain open.'),
('review/deliverables/index.html','120 deliverable reviews, five linked supplements, 139 linked follow-ups and private downloads','Recheck keyboard and screen-reader use with an independent tester.'),
('learning/workshops/index.html','139 supplementary exercises in 71 packets across 120 projects. See records/learning.csv for base guides, answers and oral prompts.','Test independently. Preserve attempts outside this repository.'),
('career/next_cycle/README.md','Eight programs mapped to practice cases. Retain the January packet check, four evidence exercises, board and voting exercises.','Check timing, assessor agreement and live eligibility before any reliance.'),
('career/quarter_close/index.html','Four interactive simulated controller reports. Keep the prior packet and authority limits in records/administration.md.','Document actual role authority and decisions only when real.'),
('review/packets/index.html','Fifty blank candidate review forms plus earlier dossiers and all holds in review/venue_status.csv','Full evidence, designated journal requirements and review needed.'),
('review/dispatch/README.md','Four internal plans and a mock version recall. Prior exposure and privacy limits in records/privacy.md.','Review reuse with authors. No external action.'),
('audit/desktop/README.md','LibreOffice recalculated the 2246 grant schedules and 27 payment comparisons using disposable copies. Input and result checks retained.','Native Microsoft Excel unavailable. Check chart, display and worksheet behavior independently.')]
trackrows=[['track','scope','evidence','what_exists','open_condition']]
for r,(path,state,reason) in zip(rows(H/'control/tracks.csv'),tracks):
    trackrows.append([r['track'],r['acceptance_evidence'],exists(path),state,reason])
    add('track',r['track'],'track','partial',path,'file and scope review',state,reason,reason)
assert len(trackrows)==17
save('tracks.csv',trackrows);save('acceptance.csv',ledger)
print(len(ledger)-1,'entries, no approvals')
