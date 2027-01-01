"""Independent checks on ledger coverage, archived lists, staffing and payroll."""
from collections import Counter,defaultdict
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
import csv
import importlib.util
import json
import statistics
import unittest

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
spec=importlib.util.spec_from_file_location('ops_lens',HERE/'ledger.py')
ledger=importlib.util.module_from_spec(spec)
spec.loader.exec_module(ledger)


def read(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


class Provenance(unittest.TestCase):
    def test_all_tokens_have_line_and_position(self):
        rows=read(HERE/'results/tokens.csv')
        target={}
        for i,r in enumerate(read(HERE/'../number_inventory.csv'),2):
            if r['paper'] in ('A01','A02','G03','G05'):
                for j,x in enumerate(r['tokens_requiring_review'].split(),1):
                    target[i,j]=(r['line'],x)
        self.assertEqual(len(rows),550)
        for r in rows:
            match=target.pop((int(r['inventory_line']),int(r['token_number'])))
            self.assertEqual(match,(r['md_line'],r['token']))
            text=(ROOT/r['original']).read_text().splitlines()[int(r['md_line'])-1]
            self.assertTrue(text[int(r['character'])-1:].startswith(r['token']))
            self.assertTrue(r['source'] and r['source_lines'] and r['denominator'])
            for path in r['source'].split(' + '):
                self.assertTrue((ROOT/path).is_file())
        self.assertFalse(target)
        self.assertEqual(Counter(r['result'] for r in rows),{'match':439,'not evaluated':110,'stipulation only':1})

    def test_selected_comparisons_join_on_source_field(self):
        records=read(HERE/'results/prior.csv')
        index=read(HERE/'../tables/numeric.csv')
        self.assertEqual(len(set(r['prior_file_line'] for r in records)),131)
        self.assertEqual(Counter(r['paper'] for r in records),{'A01':40,'A02':40,'G03':24,'G05':27})
        for r in records:
            old=index[int(r['prior_file_line'])-2]
            original=read(ROOT/r['prior_source'])[int(r['prior_source_line'])-2][r['prior_field']]
            self.assertEqual(Decimal(original),Decimal(old['reference']))
            self.assertLessEqual(abs(Decimal(original)-Decimal(r['new_value'])),Decimal('.000002'))
            self.assertEqual(r['result'],'match')

    def test_original_ex_cost_conservation_and_lower_cap(self):
        folder=ROOT/'projects/EX-01'
        prices=json.loads((folder/'assumptions.json').read_text())
        counts=Counter((r['demand'],r['day']) for r in read(folder/'arrivals.csv'))
        daily=read(folder/'results/daily.csv')
        self.assertEqual(len(daily),1920)
        candidates=defaultdict(lambda:defaultdict(list))
        for r in daily:
            x=counts[r['demand'],r['day']]
            wage=sum((p['count']+int(r['plan']==k))*p['shift_usd'] for k,p in prices['roles'].items())
            self.assertEqual((int(r['visits']),int(r['done'])+int(r['remaining'])),(x,x))
            self.assertEqual((int(r['payroll_usd']),int(r['tracked_usd'])),(wage,wage+x*prices['kit_usd']))
            if wage<=3500:
                candidates[r['model'],r['reset_min'],r['demand']][r['plan']].append(float(r['wait_min']))
        self.assertEqual(len(candidates),12)
        for (model,reset,demand),by_plan in candidates.items():
            self.assertEqual(min(by_plan,key=lambda p:statistics.mean(by_plan[p])),
                             {'linked':'reset','split':'intake'}[model])

    def test_ex_elapsed_clock_from_arrivals(self):
        # A chronological event list dispatches independently of the original bay ordering.
        from bisect import insort
        folder=ROOT/'projects/EX-01'
        requests=defaultdict(list)
        for v in read(folder/'arrivals.csv'):
            requests[v['demand'],v['day']].append((float(v['arrival']),int(v['visit']),float(v['intake']),float(v['observation'])))
        for row in read(folder/'results/daily.csv'):
            events=sorted(requests[row['demand'],row['day']])
            desks=[0.]*(2+(row['plan']=='intake'))
            open_bays=6+(row['plan']=='bay')
            clean_workers=1+(row['plan']=='reset')
            active_clean=0
            queue=[]
            pending=peak=done=0
            wait=0.
            changes=[]
            # Event codes in ascending tie order: reset done, departure, intake done.
            for t,key,duration,stay in events:
                at=max(t,min(desks))
                desks[desks.index(min(desks))]=at+duration
                wait+=at-t
                insort(changes,(at+duration,2,key,stay))
            while changes:
                now,kind,key,stay=changes.pop(0)
                if kind==2:
                    queue.append((now,key,stay))
                elif kind==1:
                    done+=now<=600
                    pending+=1
                else:
                    active_clean-=1
                    open_bays+=1
                while pending and (row['model']=='split' or active_clean<clean_workers):
                    pending-=1
                    active_clean+=1
                    peak=max(peak,active_clean)
                    insort(changes,(now+int(row['reset_min']),0,0,0))
                while open_bays and queue:
                    arrival,key,stay=queue.pop(0)
                    wait+=now-arrival
                    open_bays-=1
                    insort(changes,(now+stay,1,key,0))
            self.assertEqual((pending,active_clean,len(queue)),(0,0,0))
            self.assertEqual((done,peak),(int(row['done']),int(row['peak_resets'])))
            self.assertLess(abs(wait/len(events)-float(row['wait_min'])),.00000051)
            self.assertLess(abs(max(0,now-600)-float(row['overrun_min'])),.00000051)

    def test_flow_baseline_paired_means_from_original_daily(self):
        folder=ROOT/'projects/HA-01/results'
        days=read(folder/'daily.csv')
        self.assertEqual(len(days),4000)
        for demand in ('usual','surge'):
            rows=[r for r in days if r['demand']==demand]
            by={(r['day'],r['policy']):float(r['total_min']) for r in rows}
            diffs=[by[str(day),'bay']-by[str(day),'intake'] for day in range(1,501)]
            sim=ledger.flow(demand,100,271828,500)
            self.assertEqual(sum(v<0 for v in diffs),sim['better_days'])
            self.assertLess(abs(statistics.mean(diffs)-sim['difference_min']),.000001)
        frame=ledger.flow('usual',80,90000,1000)
        baseline=ledger.flow('usual',80,271828,500)
        self.assertTrue(frame['difference_min']>0>baseline['difference_min'])
        for r in (frame,baseline):
            self.assertTrue(r['lower_min']<0<r['upper_min'])

    def test_reprice_hw_daily_from_raw_roles(self):
        folder=ROOT/'projects/HW-02'
        raw={(r['department'],r['day'],int(r['hour'])):r for r in read(folder/'arrivals.csv')}
        rosters={r['roster']:r for r in read(folder/'rosters.csv')}
        saved=read(folder/'results/daily.csv')
        self.assertEqual(len(saved),672)
        for r in saved:
            role,day,dept=r['role'],r['day'],r['department']
            starts=list(map(int,rosters[r['roster']][role.lower()+'_blocks'].split()))
            hourly=40 if role=='RN' else 20
            # Keep every task's arrival hour. Deferral is its service hour less arrival.
            q=[]
            wait=uncovered=total=0
            for h in range(1,13):
                jobs=int(raw[dept,day,h][role])+2*int(h>=11 and r['scenario']=='late wave')
                total+=jobs
                slots=4*(1+sum(t<=h<t+4 for t in starts))
                uncovered+=max(0,jobs-slots)
                q.extend([h]*jobs)
                wait+=sum(h-t for t in q[:slots])
                q=q[slots:]
            for j,t in enumerate(q):
                wait+=13+j//4-t
            target=(total,total-len(q),len(q),wait,uncovered/4,hourly*(12+4*len(starts)),((len(q)+3)//4)*hourly*1.5)
            self.assertEqual(target,tuple(float(r[k]) for k in 'arrivals completed closing wait_hours gap_hours scheduled_usd overtime_usd'.split()))

    def test_rebuild_or_all_lists(self):
        folder=ROOT/'projects/OR-01'
        days=defaultdict(list)
        for c in read(folder/'cases.csv'):
            days[c['day']].append((int(c['procedure_min']),int(c['recovery_min'])))
        rows=read(folder/'results/daily.csv')
        self.assertEqual(len(rows),7200)
        for r in rows:
            cases=days[r['day']]
            recovery=[t for p,t in cases]
            if r['pairing']=='rotated':
                recovery.append(recovery.pop(0))
            available=[0]*int(r['beds'])
            free=late=cutoff=blocked=delay=0
            for i,(duration,_) in enumerate(cases):
                due=(80+int(r['buffer']))*i
                start=max(free,due)
                if start>410:
                    cutoff+=1
                elif start-due>45:
                    late+=1
                else:
                    delay+=start-due
                    end=start+duration
                    available.sort()
                    transfer=max(end,available.pop(0))
                    blocked+=transfer-end
                    available.append(transfer+recovery[i])
                    free=transfer+10
            required=(len(cases),len(cases)-late-cutoff,late,cutoff,late+cutoff,max(0,free-480),blocked,delay)
            keys='scheduled completed late cutoff cancelled overtime blocked delay'.split()
            self.assertEqual(required,tuple(int(r[k]) for k in keys))

    def test_wrong_sign_count_and_rounding(self):
        self.assertEqual(ledger.adjudicate('−1.18',1.18)[-1],'unresolved')
        self.assertEqual(ledger.adjudicate('5',5.000001)[-1],'unresolved')
        self.assertEqual(ledger.adjudicate('4.38',4.375)[-1],'match')
        self.assertEqual(ledger.adjudicate('4.38',4.37499)[-1],'unresolved')
        self.assertEqual(ledger.numeric('$3,600,'),3600)

    def test_independent_bytes(self):
        with TemporaryDirectory(dir=HERE) as sub:
            fresh=Path(sub)/'fresh'
            ledger.run(fresh)
            self.assertEqual({x.name:x.read_bytes() for x in fresh.iterdir()},
                             {x.name:x.read_bytes() for x in (HERE/'results').iterdir()})


if __name__=='__main__':
    unittest.main()
