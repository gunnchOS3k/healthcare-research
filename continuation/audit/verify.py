"""Offline verification, read only apart from disposable copies and an optional log."""
import csv,json,hashlib,subprocess,sys,os,tempfile,shutil,datetime,re,platform,zipfile
from pathlib import Path
C=Path(__file__).resolve().parents[1]
R=C.parent
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def csvrows(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def verify(out):
    report={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'python':sys.version,'platform':platform.platform(),'node':subprocess.check_output(['node','--version'],text=True).strip(),'commands':[]}
    def run(folder,*cmd):
        p=subprocess.run([sys.executable,'-B',*cmd],cwd=R/folder,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        text=p.stdout.decode(errors='replace')
        n=sum(int(m) for m in re.findall(r'Ran (\d+) tests?',text))
        record=[folder,'python3 -B '+' '.join(cmd),p.returncode,n]
        report['commands'].append(record)
        print(*record,flush=True)
        if p.returncode:
            print(text[-900:]);raise SystemExit(p.returncode)
        return text
    snapshot=json.loads((C/'audit/initial/snapshot.json').read_text())
    changed=[k for k,v in snapshot.items() if not (R/k).exists() or digest(R/k)!=v]
    if changed:raise ValueError(('Baseline differs. Retain and review.',changed))
    report['frozen_files']=len(snapshot)
    run('','continuation/inputs/handoff/checks/verify.py','.')
    run('','continuation/inputs/handoff/checks/recheck.py','.')
    run('','scripts/check.py')
    added=['review/'+d for d in ['ward_chain','scheduling','revisions','community_weights','continuity_checks','service_commitment','directory_referral','arrival_service','resource_planning','event_order','quality_denominators','voice_response','payment_windows','contract_cases','access/contact_limits']]+['center/desk_window','review/finance/benchmarks','career/review_panel']
    added+=['center/closeout']+['review/'+d for d in (
        'flow/holding','field_review','allocation','office_limits','launch_support','service_lifecycle',
        'arrival_audit','oversight_limits','access_outreach','navigation_checks','population_capacity','care_coordination',
        'movement_tasks','workplace_tasks','retention','choice_review','service_recovery','backup_operations','crosswalk',
        'policy_endpoints','procurement','facility_plans','continuity_costs',
        'distribution_network','retention_training','teaching_evidence','decisions','kit_addenda')]+['career/closeout_vote']
    added+=['center/intake','career/decision_day']+['review/'+d for d in ('receiver_trial','retention_overlap','travel_access','protected_service','signal_reference','shared_ward','shared_visits')]
    added+=['review/fee_alignment','review/shared_tracts']+['learning/'+d for d in ('core_packets','field_packets','service_packets','applied_guides','technical_guides','workshops')]
    added+=['review/'+d for d in ('ledger_ops','ledger_access','ledger_finance','ledger_methods','numeric_review','ledger_sources')]
    added+=['review/'+d for d in ('forecast_choice','roster_heatmap','partner_scorecard','payment_workbook')]+['career/board_corrections']
    added+=['review/'+d for d in ('order_service','atlas_checks','room_frontier','claims_delay')]
    added+=['center/payment_close','learning/decisions']+['review/'+d for d in ('exchange_rates','trace_maps','resolution','energy_rank','deliverables')]
    added+=['career/evidence_rounds']+['review/reading_'+d for d in ('a02','d02','e03','e05','g05','g20','library')]
    added+=['center/shared_shift']+['review/reading_'+d for d in ('a01','d01','e04','f02','g02','g03','g08')]
    added+=['audit/desktop']+['review/reading_'+d for d in ('g04','g10','g14')]
    added+=['review/reading_'+d for d in ('b03', 'e02', 'g13', 'g15')]
    added+=['review/reading_'+d for d in ('a06', 'b05', 'd03', 'g09')]
    added+=['review/reading_'+d for d in ('b02', 'g19', 'g01', 'g16')]
    added+=['review/reading_'+d for d in ('a04', 'a05', 'g06', 'g07')]
    added+=['learning/rounds']
    added+=['review/reading_'+d for d in ('b01', 'c01', 'c05', 'd04', 'f01')]
    added+=['review/reading_'+d for d in ('b04', 'c04', 'g11', 'g18')]
    added+=['review/reading_'+d for d in ('c02', 'c03', 'e01', 'f04')]
    added+=['review/reading_'+d for d in ('a03', 'a07', 'f03', 'g12', 'g17')]
    added+=['center/backup_shift','review/tract_decision','review/queue_implementation','review/contract_threshold']
    added+=['review/exchange_versions','career/next_cycle','career/january']
    added+=['learning']
    added+=['review/identifier_audit','review/line_context','review/precision_bounds','review/dispatch','career/research_office']
    added+=['review/stale_allocation','review/joint_replay','review/provenance_update','career/quarter_close']
    added+=['review/clock_counts','review/directory_counts','review/chicago_denominator','review/packets']
    added+=['review/quality_context','review/label_uncertainty','review/prevention_budget','review/shared_response','review/wording_change']
    added+=['review/primary_counts','review/loss_rates','review/lighting_units','review/transfer_check']
    added+=['review/source_rights','review/board_review','review/kit_lineage','review/citation_paths']
    added+=['review/errata','review/threshold_units','review/republished_trial','review/assistive_evidence','review/journey_evidence']
    added+=['review/alternate_routes','review/clinical_routes','review/plos_routes','review/systems_routes']
    for d in [*added,'operations','finance','informatics','community','extensions/ops','extensions/tech','extensions/people','benchmark','center','review/finance','review/access/envelope','review/flow','review/adoption','review/community','review/workforce','center/capacity','review/flow/validation','review/checklist','career/committee','review/primary','review/workforce/linkage','review/signal_gaps','review/benefit_overlap','review/grant_calendar','review/shift_budget','review/payment_timing','review/overflow','review/supply_joint','review/transport_bound','review/relief_roster','review/forecast_holdout','review/workflow_timing','review/access/robust','review/source_match','review/finance/realization','review/independent','review/guard12','review/reconstruction','review/finance/thresholds','center/feedback',*[r['module'] for r in csvrows(C/'modules.csv')]]:
        run('continuation/'+d,'-m','unittest','discover','-v')
        assert report['commands'][-1][3]>0
    for d,cmd in [('catalog','check.py'),('learning','practice.py'),('learning','instructions.py'),('review/tables','reconcile.py'),('review/access','check.py'),('review/exchange','verify11.py'),('career','verify.py'),('','model_check.py')]:
        run('continuation/'+d,cmd)
    for policy,record in [('access','preflight.csv'),('devices','preflight.csv'),('management','checks.txt'),('systems',''),('cambridge',''),('informatics','')]:
        outtext=run('continuation/review/policy_'+policy,'check.py')
        if record:assert outtext==(C/'review'/('policy_'+policy)/record).read_text(),policy
    for file in ['resumption.py','decisions.py']:
        run('continuation/records',file)
    run('continuation/review/scheduling','chart.py')
    run('continuation/review','crosscheck.py')
    replay=run('','continuation/audit/rebuild_applied.py')
    report['applied_clean_rerun']=replay.strip()
    cases=csvrows(C/'labs/catalog.csv');ids=[r['id'] for r in cases]
    assert len(set(ids))==len(ids)==120
    assert ids==[r['id'] for r in csvrows(C/'inputs/handoff/control/projects_120.csv')]
    report['project_settings']=sum(int(r['rows']) for r in cases)
    report['total_unittests']=sum(r[3] for r in report['commands'])
    rows=csvrows(C/'review/claims.csv')
    assert len({r['paper_id'] for r in rows})==50
    for r in rows:
        assert digest(C/r['source_location'])==r['source_version']
        assert (C/'review/dossiers'/(r['paper_id']+'.md')).is_file()
    for r in cases:
        k=r['id'];p=C/'labs'/k/'practice.zip'
        assert digest(p)==r['kit_sha256']
        with zipfile.ZipFile(p) as z:
            assert sorted(z.namelist())==r['allowlist'].split('; '),k
            for e in z.infolist():
                assert e.filename==Path(e.filename).name and not e.extra and not e.comment
                assert e.filename.endswith(('.txt','.csv','.json','.md')),(k,e.filename)
                if e.filename.endswith('.md'):
                    t=z.read(e).decode()
                    assert not re.search(r'\]\([^)]*(?:results/|answers\.md|key\.md|run\.py|memo\.md|\.zip)',t),k
    with tempfile.TemporaryDirectory() as f:
        fresh=Path(f)/'compiled'
        run('continuation','assemble.py',str(fresh))
        files=lambda d:{str(p.relative_to(d)):digest(p) for p in d.rglob('*') if p.is_file() and not p.name.startswith('.')}
        a=files(C/'labs');b=files(fresh)
        assert a==b,[k for k in set(a)|set(b) if a.get(k)!=b.get(k)][:10]
        report['byte_identical_studio_files']=len(a);report['commands'][-1][1]='python3 -B assemble.py <new-temporary-path>'
        # Use only the original inputs and code in a scratch copy. Do not read a stored answer from this copy.
        base=(R/'registry/cases.csv')
        for item in csvrows(base):
            k=item['project'];dest=Path(f)/k;src=R/'projects'/k
            dest.mkdir()
            for p in [src/'run.py']+[src/n for n in item['inputs'].split('|')]:
                shutil.copy2(p,dest/p.name)
            run(str(dest),'run.py','--output','rerun')
            report['commands'][-1][0]='clean copy of '+k
            assert files(dest/'rerun')==files(src/'results'),k
        report['byte_identical_original_results']=len(json.loads((C/'audit/initial/rebuild.json').read_text()))
    print('OK',report['total_unittests'],report['byte_identical_studio_files'],report['byte_identical_original_results'])
    if out:
        with Path(out).open('x') as f:json.dump(report,f,indent=2)
if __name__=='__main__':verify(sys.argv[1] if len(sys.argv)>1 else '')
