import csv,unittest
from pathlib import Path
import reader
D=Path(__file__).parent
class ReadingUpdates(unittest.TestCase):
    def test_operational_controls(self):
        def rows(f):
            return list(csv.DictReader((D.parent/f).read_text().splitlines()))
        p=[r for r in rows('stale_allocation/results/bounds.csv') if r['objective']=='vs_direct_mean_min' and r['scope']=='separate' and r['percent']=='50']
        self.assertEqual([round(60*float(r['vs_direct_mean_min']),2) for r in p],[-35.70,23.82])
        scope=rows('provenance_update/export/index.csv')
        self.assertEqual({r['paper_id'] for r in scope},{r['candidate'] for r in rows('primary/current.csv')})
        self.assertIn('unresolved',{r['margins'] for r in rows('joint_replay/results/EX-01.csv')})
        self.assertTrue((D.parents[1]/'career/quarter_close/index.html').exists())

    def test_precision_and_dates(self):
        q=list(csv.DictReader((D.parent/'precision_bounds/results/summary.csv').read_text().splitlines()))
        self.assertEqual([row['joint_strict_of_six'] for row in q],['6','6'])
        self.assertEqual([row['half_outside'] for row in q],['8','12'])
        v=list(csv.DictReader((D.parent/'identifier_audit/date_views.csv').read_text().splitlines()))
        self.assertEqual([r['volume_or_collection'] for r in v],['2025','2025','2024','2024'])
        self.assertEqual({r['pmid'] for r in v},{'41726443'})
        p=list(csv.DictReader((D.parent/'line_context/results/lines.csv').read_text().splitlines()))
        self.assertEqual(len(p),58)
        self.assertEqual([(a['document'],a['line']) for a in p if a['scope']=='qualified'],[('B02','51')])

    def test_amendment_clocks(self):
        table={r['rule']:r for r in csv.DictReader((D.parent/'exchange_versions/results/summary.csv').read_text().splitlines())}
        self.assertEqual([table[k]['correct'] for k in ('bucket','order','boundary','both')],['60','126','384','504'])
        self.assertEqual(table['early_stamp']['wrong'],'179')

    def test_update_scope(self):
        updates=list(csv.DictReader((D/'updates.tsv').read_text().splitlines(),delimiter='\t'))
        self.assertEqual(len(updates),50)
        self.assertEqual({r['id'] for r in updates},{'A01','A02','A03','A04','A05','A06','A07','B01','B02','B03','B04','B05','C01','C02','C03','C04','C05','D01','D02','D03','D04','E01','E02','E03','E04','E05','F01','F02','F03','F04','G01','G02','G03','G04','G05','G06','G07','G08','G09','G10','G11','G12','G13','G14','G15','G16','G17','G18','G19','G20'})
        initial={r['candidate']:r for r in csv.DictReader((D/'register.csv').read_text().splitlines())}
        self.assertEqual(initial['G20']['screening_position'],'exclude')
        self.assertEqual(initial['E03']['screening_position'],'unavailable')
        for r in updates:
            sub=D.parent/('reading_'+r['id'].lower())
            self.assertTrue((sub/'README.md').is_file())
            self.assertTrue(r['evidence'] and r['lesson'] and r['next'])
        self.assertEqual(len(initial),50)
        self.assertTrue((D.parent/'reading_library'/'README.md').is_file())
    def test_page(self):
        page=reader.build()
        self.assertEqual(page,(D/'index.html').read_text())
        self.assertEqual(page.count('"update":null'),0)
        self.assertEqual(page.count('"update":{"id":'),50)
    def test_values_in_summaries(self):
        def rows(p):
            with (D.parent/p).open() as f:return list(csv.DictReader(f))
        a,=[r for r in rows('reading_a02/scores.csv') if r['regime']=='usual_short' and r['rule']=='both']
        self.assertEqual((round(-float(a['change_min'])*60,1),round(float(a['change_over_60_pp']),3)),(15.8,.214))
        d,=[r for r in rows('reading_d02/checks.csv') if r['check']=='ride_weighted']
        self.assertEqual((float(d['rounded_pct']),d['agreement']),(34.7,'outside'))
        e,=[r for r in rows('reading_e03/results/decisions.csv') if r['fields']=='SLID' and r['repeat']=='1' and r['stage']=='four']
        self.assertEqual((e['histories'],e['all_exact']),('77760','31104'))
        f,=[r for r in rows('reading_e05/results/counts.csv') if r['attribute']=='unplanned']
        self.assertEqual((f['count'],f['denominator']),('196','204'))
        g=[r for r in rows('reading_g05/results/endpoints.csv') if r['sample']=='original' and r['pairing']=='linked' and r['buffer']=='15' and r['beds']=='1']
        self.assertEqual({r['method']:int(r['cancelled']) for r in g},{'immediate':220,'handoff':252})
        h,=[r for r in rows('reading_g20/results/requirements.csv') if r['required']=='2']
        self.assertEqual((h['eligible'],h['guaranteed'],h['possible']),('7','3','6'))
    def test_verified_author_correction(self):
        import current
        for file,content in current.corrected().items():
            self.assertEqual(content,(D/file).read_text())
        before,after=[list(csv.DictReader((D/file).read_text().splitlines())) for file in ('register.csv','current.csv')]
        self.assertEqual([(x['candidate'],k) for x,y in zip(before,after) for k in x if x[k]!=y[k]],[('D01','indexed_authors')])
        self.assertEqual(next(x for x in after if x['candidate']=='D01')['indexed_authors'].count('Fabius'),1)
        self.assertNotIn('Fabius CD, Fabius CD',reader.build())
    def test_capacity_claims(self):
        def rows(p):
            with (D.parent/p).open() as f:return list(csv.DictReader(f))
        a=rows('reading_a01/results/links.csv')
        self.assertEqual((len(a),sum(int(r['wrong']) for r in a)),(3801,776))
        x=rows('reading_d01/results/summary.csv')[1]
        self.assertEqual((x['pass_both'],x['in_ten']),('10','7'))
        e=[r for r in rows('reading_e04/results/campaign.csv') if r['link']=='satellite' and r['dispatch']=='priority']
        self.assertEqual((len(e),sum(int(r['positive']) for r in e)),(720,180))
        self.assertLess(467-24*20,0)
        self.assertGreater(467-23*20,0)
        b=rows('reading_g02/results/bounds.csv')[2]
        self.assertEqual((b['roster'],b['clean_min'],b['common_delta_max']),('standard','60','694'))
        c=[r for r in rows('reading_g03/results/comparison.csv') if (r['period'],r['wave'],r['service'])==('second','late','cycle')]
        self.assertEqual({int(r['closing_min_change']) for r in c},{20,-40,0})
        f=[r for r in rows('reading_g08/results/deadlines.csv') if (r['fallback'],r['stagger'],r['rule'],r['release_minutes'])==('30','0','fifo','15')]
        self.assertEqual([(r['no_timely_acceptance'],r['all_gaps']) for r in f[-2:]],[('2','2'),('2','4')])
    def test_resource_numbers(self):
        from collections import defaultdict
        def rows(p):
            with (D.parent/p).open() as f:return list(csv.DictReader(f))
        grouped=defaultdict(list)
        for r in rows('payment_windows/results/VC-02.csv'):
            grouped[tuple(r[k] for k in ('gate','structure','fee','revision_usd'))].append(r)
        self.assertEqual(len(grouped),96)
        self.assertEqual(sum(len({float(r['december_cash'])<0 for r in group})>1 for group in grouped.values()),48)
        self.assertTrue(all(len({r['lowest_cash'] for r in group})==1 for group in grouped.values()))
        c=[r for r in rows('reading_g10/results/plans.csv') if r['opening']=='12' and r['stress']=='delay' and
           (r['policy']=='local' or r['policy']=='protect' and r['transfer_cap']=='8' and r['travel_lag']=='0')]
        self.assertEqual([(r['peak_gap'],r['kit_hours']) for r in c],[('19','91'),('16','91'),('21','91')])
        h=[r for r in rows('reading_g14/results/main.csv') if r['cap_h']=='80' and r['policy']=='stay' and r['minimum_h'] in ('0','40')]
        self.assertEqual([int(r['net_usd']) for r in h],[4600,-200])
    def test_information_checks(self):
        def rows(p):return list(csv.DictReader((D.parent/p).read_text().splitlines()))
        loss={r['block']:r for r in rows('reading_b03/results/summary.csv') if (r['layout'],r['lost'],r['rule'],r['tolerance_deg_s'])==('original','2','reconcile8','2.5')}
        self.assertEqual((loss['low']['false_release'],loss['high']['correct_release']),('48','48'))
        e,=[r for r in rows('reading_e02/results/pairs.csv') if (r['shape'],r['grace'],r['hidden_notices'],r['failed_slot'])==('Burst','12','4','last')]
        self.assertEqual([e[x] for x in ('oldest','certified','losses')],['27','30','9'])
        s,=[r for r in rows('reading_g13/results/comparison.csv') if (r['budget'],r['cap'],r['late_bc'],r['recusal'],r['charge'])==('130000','84','none','0','0')]
        self.assertEqual([s[x] for x in ('advance_count','common_count','common','advance')],['119','114','BCEG','BCEG'])
        a,=[r for r in rows('reading_g15/pairs.csv') if r['higher_income_ward']=='3' and r['lower_income_ward']=='8']
        self.assertEqual((round(float(a['activation_gap_pp']),2),a['first_strict_floor_pct']),(29.92,'63'))
        self.assertLess(float(a['prior_min_gap_pp']),0)
    def test_comparator_checks(self):
        def rows(p):return list(csv.DictReader((D.parent/p).read_text().splitlines()))
        a={r['local_nights']:r for r in rows('reading_a06/results/summary.csv') if (r['pool'],r['startup_weeks'],r['dispatch'])==('2','3','rank')}
        self.assertEqual([a['AB']['same_last'],a['BC']['minimum_slower']],['330','25'])
        b=[r for r in rows('reading_b05/results/envelope.csv') if (r['path'],r['feed'],r['pct'],r['block'])==('shift','lag7low','100','all')]
        self.assertEqual({r['model']:r['lower_inclusive'] for r in b},{'frozen':'1','neighbors3':'1475/1163','weekday4':'365/187'})
        d=[r for r in rows('reading_d03/results/offers.csv') if (r['unit'],r['endpoint'])==('flag_required','offer')]
        self.assertEqual([(r['network'],r['confirmed_without_low']) for r in d],[('131','80')]*2)
        g={r['per_site']:r for r in rows('reading_g09/paired.csv')}
        self.assertEqual([g[k]['strict'] for k in ['3000','3500']],['0','1'])
    def test_source_time(self):
        def rows(p):return list(csv.DictReader((D.parent/p).read_text().splitlines()))
        b=rows('reading_b02/results/inventory.csv')
        diff=[r for r in b if r['disposition']=='changed']
        self.assertEqual(sum(int(r['differences']) for r in diff),12)
        self.assertEqual(sum(r['disposition']=='held' and r['differences']=='' for r in b),78)
        self.assertEqual((len(diff),len({r['trial'] for r in diff})),(9,6))
        g={r['budget']:r for r in rows('reading_g19/results/choices.csv') if (r['access'],r['inspection'],r['content'],r['undo'],r['reversal'])==('voice','either','both','either','protect')}
        self.assertEqual((g['6']['solved'],g['5']['saved_blue_unresolved']),('4','1'))
        q={r['floor']:r for r in rows('reading_g01/totals.csv') if (r['copy_pct'],r['persist_pct'],r['rule'],r['afternoon_eighths'])==('0','0','pooled','2')}
        self.assertEqual((q['4']['overall98'],q['0']['overall98']),('849','849'))
        self.assertEqual([int(q['4'][x])-int(q['0'][x]) for x in ('AM_miss','PM_miss')],[2765,-2709])
        t={r['lag']:r for r in rows('reading_g16/results/intervals.csv') if (r['review'],r['E_owner'],r['backup_limit'],r['order'],r['tie'],r['rule'])==('D','0','5','ascending','ascending','handoff')}
        self.assertEqual((t['0']['through'],t['0']['captured'],t['6']['captured']),('5','2','1'))
    def test_measurement_boundaries(self):
        def rows(p):return list(csv.DictReader((D.parent/p).read_text().splitlines()))
        a=rows('reading_a04/results/ratio_envelope.csv')
        self.assertEqual((len(a),sum(float(r['lower_pp'])<0<float(r['upper_pp']) for r in a)),(220,128))
        b,=[r for r in rows('reading_a05/results/paired.csv') if r['source']=='original' and float(r['conversion'])==.55 and float(r['downtime'])==float(r['months'])==0 and r['purchase_first']=='0.5' and r['purchase_later']=='0.8']
        self.assertEqual(b['overlap'],'18610.60')
        c={r['form_group']:r for r in rows('reading_g06/paired.csv') if (r['space'],r['staff'],r['width'])==('0','2','15')}
        self.assertEqual([c[g]['upper'] for g in ('all','0')],['-292','253'])
        d=[r for r in rows('reading_g07/results/comparison.csv') if [r[k] for k in ('limit','delay','max_sites','unit_floor','require_closure','peak_floor')]==['45','20','2','1/3','1','7/10']]
        self.assertEqual({r['policy']:r['min_credits'] for r in d},{'pooled':'66','each':'72'})
    def test_hidden_errors(self):
        def rows(p):return list(csv.DictReader((D.parent/p).read_text().splitlines()))
        a,=[r for r in rows('reading_b01/results/summary.csv') if (r['width'],r['threshold'],r['k'],r['subset'])==('50','200','10','all')]
        self.assertEqual((a['yes'],a['local_yes_to_no'],a['local_yes_to_open'],a['edges_conflict']),('18','3','15','0'))
        b={r['method']:r for r in rows('reading_c01/results/summary.csv') if r['case']=='slide'}
        self.assertEqual([b[k]['pass_both'] for k in ('position','sampled','late')],['4','18','12'])
        c=rows('reading_c05/results/comparison.csv')
        self.assertEqual((len(c),sum(int(r['role_reversal']) for r in c),sum(int(r['plan_change']) for r in c)),(2160,467,968))
        for v in ('prior','revised'):
            d=[r for r in rows('reading_d04/results.csv') if r['version']==v]
            self.assertEqual(tuple(sum(int(r[k]) for r in d) for k in ('completed','stale_invalid','stale_location_message','stale_time_message','consistent_toggle')),(32,32,32,32,0) if v=='prior' else (32,0,0,0,4))
        f={r['policy']:tuple(int(r[k]) for k in ('true_late','batch_late','receipt_late','pass_phases','display_pass_phases')) for r in rows('reading_f01/delays.csv') if r['delay_s']=='60'}
        self.assertEqual((f['single'],f['paired']),((312,312,0,0,60),(320,0,0,0,60)))
    def test_decision_changes(self):
        def rows(p):return list(csv.DictReader((D.parent/p).read_text().splitlines()))
        b={r['batch']:r for r in rows('reading_b04/results/appeals.csv') if (r['reader'],r['order'],r['cost'],r['rule'],r['appeal'])==('specialist','cues','4','inclusive','D10')}
        self.assertEqual((b['whole']['high_missed'],b['late']['high_missed'],b['late']['displaced']),('0','1','D11'))
        c,=[r for r in rows('reading_c04/results/transfer.csv') if (r['threshold'],r['window_ms'],r['amplitude'],r['test_fold'],r['method'])==('0.45','500','small','both','support1')]
        self.assertEqual([c[x] for x in ('ask_intended','ask_idle','need_accepted_intended','allowed_accepted_idle')],['27','40','19','7'])
        g={r['floor_kwh']:r for r in rows('reading_g11/results/comparison.csv') if (r['cap_usd'],r['extra_per_item'],r['rush_capacity'],r['late_limit'],r['supplier_g'])==('11500','1','4','0','0')}
        self.assertEqual(int(g['15000']['combined_peak_g'])-int(g['14100']['combined_peak_g']),15850)
        a=rows('reading_g18/schedules.csv')
        self.assertEqual(len(a),1560)
        for rule,expected in [('physical',(338,185,96)),('mapped',(277,117,0)),('confirm',(162,0,0))]:
            self.assertEqual(tuple(sum(int(r[k]) for r in a if r['rule']==rule) for k in ('move','failed','gap')),expected)
    def test_availability(self):
        def rows(p):return list(csv.DictReader((D.parent/p).read_text().splitlines()))
        c={(r['schedule'],r['clock']):r for r in rows('reading_c02/results/comparison.csv') if r['loss']=='none'}
        self.assertEqual([c[x]['fit_hits'] for x in [('sparse','1'),('selected','1'),('selected','0.5')]],['37','40','16'])
        u,=[r for r in rows('reading_c03/results/agreement.csv') if (r['pace'],r['separation'])==('usual','40')]
        self.assertEqual((u['equal'],u['equal_wrong'],u['pooled_slots_exact']),('5868','5868','7260'))
        e={r['actual_minutes']:r for r in rows('reading_e01/mixed.csv') if r['planned_minutes']=='3'}
        self.assertEqual([e[k]['resolved'] for k in ('2','3')],['55','136'])
        f=rows('reading_f04/choices.csv')
        self.assertEqual(len(f),768)
        feasible=[r for r in f if (r['path'],r['budget'],r['floor'],r['effect'],r['temp'],r['feasible'])==('heat','16','extended','100','65','1')]
        self.assertEqual([(r['sheet'],r['option'],r['hours']) for r in feasible],[('standard','archive','10')])
    def test_last_comparisons(self):
        def rows(p):return list(csv.DictReader((D.parent/p).read_text().splitlines()))
        a={r['risk']:r for r in rows('reading_a03/results/decisions.csv') if (r['teach'],r['floor'],r['style'])==('8','1/5','pooled')}
        self.assertEqual([a[k]['placements_ok'] for k in ('fixed','any3')],['220','286'])
        self.assertEqual(a['any3']['quarter_slots'],'104')
        b=rows('reading_a07/contracts.csv')
        self.assertEqual((len(b),sum(x['choose']!=y['choose'] for x,y in zip(b[::2],b[1::2]))),(84,28))
        f={r['rule']:r for r in rows('reading_f03/results/comparison.csv') if (r['identity'],r['scope'])==('shared','entry')}
        self.assertEqual([f[k]['errors'] for k in ('intersection','union','routed')],['10','4','0'])
        g,=[r for r in rows('reading_g12/results/renewal.csv') if [r[k] for k in ('age_days','term_years','maintenance','annual_tasks','fallback_cap','fallback_usd')]==['90','5','1.0','400','300','25']]
        self.assertEqual([g[k] for k in ('ten_year_difference_pv','first_difference_pv','switch_ceiling')],['4520.13','2534.38','3234.58'])
        s={r['rule']:r for r in rows('reading_g17/summary.csv') if r['shown']=='2'}
        self.assertEqual([s['observed']['wrong_pass'],s['exact']['held_forms']],['456','72'])
        self.assertEqual(sum(r['old']=='pass' and r['extended']=='hold' for r in rows('reading_g17/revision.csv')),12)
    def test_pilot_decisions(self):
        def rows(p):return list(csv.DictReader((D.parent/p).read_text().splitlines()))
        a={(r['frame'],r['mode'],r['choice']):r for r in rows('tract_decision/results/scores.csv')}
        for region,expected in [('NW',[11.09,49.08]),('Marion',[14.03,56.34])]:
            self.assertEqual([round(float(a[region,k,k+'_both_tasks']['larger']),2) for k in ('point','fixed')],expected)
        b,=[r for r in rows('queue_implementation/results/decisions.csv') if (r['regime'],r['handoff_min'],r['verify_min'],r['stale_pct'])==('usual_short','10','15','50')]
        self.assertEqual((round(-60*float(b['vs_direct_mean_min']),2),round(float(b['verify_over60_pp']),3)),(5.94,0.218))
        c={(r['exposure'],r['timing']):r for r in rows('contract_threshold/results/limits.csv') if [r[k] for k in ('block_minutes','subscribe_pattern','purchase_pattern','capital','annual','scope')]==['60','aligned','aligned','90000','35000','full']}
        self.assertEqual([c[exposure,timing]['first_possible'] for exposure in ('specific','common') for timing in ('locked','deferred')],['3','54','89',''])
