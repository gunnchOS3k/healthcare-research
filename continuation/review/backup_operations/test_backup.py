"""Independent counters and arithmetic based on the four small synthetic fixtures."""
import math
import re
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile
from xml.etree import ElementTree
from common import ROOT,PILOT,read
from run import run
import reconcile


def table(name):
    return read(ROOT/'results'/(name+'.csv'))


def nums(r,keys):
    return tuple(int(r[k]) for k in keys.split())


def via(rows,head,n):
    return [x for x in rows if list(x.values())[:n]==list(head.values())[:n]]


class Messages(unittest.TestCase):
    def test_all_ledger_totals_and_costs(self):
        grid,ledger = table('HC-04'),table('hourly')
        self.assertEqual((len(grid),len(ledger)),(96,320))
        for r in grid:
            h = int(r['hours'])
            loads = ((10,)*6 if r['profile']=='flat' else (2,4,19,10,7,18))[:h]
            lost = dict(none=0,first=1,peak=loads.index(max(loads))+1,last=h)[r['impairment']]
            cap,cost = (8,15+20*h) if r['link']=='satellite' else (4,5*h)
            area = backlog = priority = ordinary = 0
            logs = via(ledger,r,5)
            self.assertEqual(len(logs),h)
            for d,(n,record) in enumerate(zip(loads,logs),1):
                available = cap if d!=lost else 0
                transmitted = min(backlog+n,available)
                remains = backlog+n-transmitted
                fresh = min(n,available if r['dispatch']=='priority' else max(0,available-backlog))
                p = min((n+2)//3,fresh) if r['dispatch']=='priority' else (fresh+2)//3
                if d==h:
                    fresh,p = n,(n+2)//3
                else:
                    priority += p
                    ordinary += fresh-p
                area += backlog+n
                self.assertEqual(nums(record,'hour opening added capacity delivered_link delivered_restore timely priority_timely'),
                                 (d,backlog,n,available,transmitted,remains if d==h else 0,fresh,p))
                backlog = 0 if d==h else remains
                self.assertEqual(int(record['closing']),backlog)
            self.assertEqual(nums(r,'timely extra_priority extra_ordinary net_usd'),
                             (loads[-1]+priority+ordinary,priority,ordinary,priority*9+ordinary*3-cost))
            self.assertAlmostEqual(float(r['backup_mean_h']),area/sum(loads),delta=0.00000051)
            self.assertAlmostEqual(float(r['primary_mean_h']),sum(sum(loads[:j]) for j in range(1,h+1))/sum(loads),delta=0.00000051)
            if priority:
                self.assertAlmostEqual(float(r['break_even_priority']),(cost-3*ordinary)/priority,delta=0.00000051)
                self.assertAlmostEqual(float(r['cost_per_priority']),cost/priority,delta=0.00000051)
            else:
                self.assertEqual((r['cost_per_priority'],r['break_even_priority']),('',''))

    def test_restoration_boundary(self):
        for r in table('HC-04'):
            if int(r['hours'])==1:
                self.assertEqual(nums(r,'extra_priority extra_ordinary'),(0,0))
                self.assertEqual(r['primary_timely'],r['timely'])
                self.assertLess(int(r['net_usd']),0)


class Sync(unittest.TestCase):
    def test_byte_clock_and_decompositions(self):
        grid,logs = table('HC-05'),table('reports')
        self.assertEqual((len(grid),len(logs)),(216,864))
        for r in grid:
            buffer,rate = nums(r,'buffer_bytes rate')
            sizes = {'raw':[600,900,300,600],'summary':[60]*4,'mixed':[60,900,60,600]}[r['encoding']]
            off = {'clean':set(),'scattered':{1,6,11,16},'burst':{4,5,6,7}}[r['loss']]
            stored = 0
            ids = []
            for i,n in enumerate(sizes):
                if n+stored<=buffer:
                    ids.append(i)
                    stored += n
            completed = {}
            sent = 0
            amounts,waste = [0]*4,[0]*4
            for tick in range(rate*20):
                if len(completed)==len(ids):
                    break
                i = ids[len(completed)]
                if tick//rate in off:
                    if r['retry']=='restart':
                        waste[i] += amounts[i]
                        amounts[i] = 0
                    continue
                amounts[i] += 1
                sent += 1
                if amounts[i]==sizes[i]:
                    completed[i] = 240+(tick+1)/rate
            valid = [i for i in completed if i in (0,2) or r['encoding']!='summary']
            partial = sum(n for i,n in enumerate(amounts) if i not in completed)
            self.assertEqual(nums(r,'stored retained omitted sent wasted partial completed usable'),
                             (stored,len(ids),4-len(ids),sent,sum(waste),partial,len(completed),len(valid)))
            self.assertEqual(sent,partial+sum(waste)+sum(sizes[i] for i in completed))
            if valid:
                self.assertAlmostEqual(float(r['bytes_per_usable']),sent/len(valid),delta=0.00000051)
                self.assertAlmostEqual(float(r['mean_delay_s']),sum(completed[i]-60*(1+i) for i in valid)/len(valid),
                                       delta=0.00000051)
            else:
                self.assertEqual((r['bytes_per_usable'],r['mean_delay_s']),('',''))
            case = via(logs,r,5)
            self.assertEqual(len(case),4)
            for i,x in enumerate(case):
                self.assertEqual(nums(x,'kept progress discarded usable'),(i in ids,amounts[i],waste[i],i in valid))
                if i in completed:
                    self.assertEqual(float(x['completed_second']),completed[i])
                else:
                    self.assertFalse(x['completed_second'])

    def test_deadline_and_detail(self):
        records = table('reports')
        self.assertTrue(any(r['completed_second']=='260.0' and r['usable']=='1' for r in records))
        self.assertTrue(any(r['completed_second'] and r['disposition']=='insufficient_detail' for r in records))


class Schedule(unittest.TestCase):
    def test_independent_timeline(self):
        grid,logs = table('HG-03'),table('reconciliation')
        self.assertEqual((len(grid),len(logs)),(96,576))
        for r in grid:
            n,deadline = nums(r,'verifiers target_min')
            late = r['b_return']=='late'
            edit = r['c_edit_min']=='6'
            west = r['unit']=='West'
            expected_ok = {'B','C'} | ({'A','E'} if west else set())
            initial_ok = expected_ok-({'B'} if late else set())
            at_target = expected_ok-({'C'} if edit else set())
            first = sorted(initial_ok)
            other = sorted(set('ABCDEF')-initial_ok)
            order = {'alphabetic':list('ABCDEF'),'eligible_first':first+other,'exception_first':other+first}[r['order']]
            selected = via(logs,r,6)
            self.assertEqual([x['slot'] for x in selected],order)
            self.assertEqual(sorted(t for x in selected for t in x['tickets'].split('+')),list('12345678'))
            states = []
            for i,x in enumerate(selected):
                slot = x['slot']
                finish = 4*(i//n+1)
                if finish>deadline:
                    state = 'unreviewed'
                elif (slot=='C' and edit and finish<6) or (slot=='B' and late and finish<8):
                    state = 'changed'
                else:
                    state = 'eligible' if slot in at_target else 'exception'
                states.append(state)
                self.assertEqual(x['disposition'],state)
                self.assertEqual(int(x['finish']),finish)
                self.assertEqual(x['current_status']=='eligible',slot in at_target)
                if slot=='D':
                    self.assertEqual(x['current_status'],'conflict')
                if slot=='F':
                    self.assertEqual(x['current_status'],'absent')
            end = 24//n
            changed = states.count('changed')
            rechecked = max(deadline,end)+4*math.ceil(changed/n) if changed else end
            self.assertEqual(nums(r,'initial_end checked_end stale_eligible unresolved_after_review'),
                             (end,rechecked,states[order.index('C')]=='changed',6-len(at_target)))
            self.assertEqual(nums(r,'eligible exceptions unreviewed changed'),
                             tuple(states.count(k) for k in ('eligible','exception','unreviewed','changed')))

    def test_duplicate_order_independent(self):
        rows = read(PILOT/'HG-03/inputs/paper.csv')
        self.assertEqual(reconcile.group(rows)[0],reconcile.group(rows[::-1])[0])
        self.assertEqual(len(reconcile.group(rows)[0]['B']),1)
        self.assertEqual(len(reconcile.group(rows)[0]['D']),2)


class Artifacts(unittest.TestCase):
    def test_control_rebuild(self):
        rows = table('controls')
        self.assertEqual(sum(int(r['rows']) for r in rows),460)
        self.assertTrue(all(r['rows']==r['exact_matches'] for r in rows))
        with TemporaryDirectory(dir=ROOT) as temp:
            out = Path(temp)/'replay'
            run(out)
            original = ROOT/'results'
            self.assertEqual(sorted(p.name for p in out.iterdir()),sorted(p.name for p in original.iterdir()))
            for p in original.iterdir():
                self.assertEqual(p.read_bytes(),(out/p.name).read_bytes(),p.name)
            with self.assertRaises(FileExistsError):
                run(out)

    def test_packet_plot_and_links(self):
        expected = {f'{p.parents[1].name}/{p.name}':p for p in PILOT.glob('*/inputs/*.csv')}
        with ZipFile(ROOT/'results/inputs.zip') as z:
            self.assertEqual(len(expected),4)
            self.assertEqual(sorted(z.namelist()),sorted(expected))
            for name,path in expected.items():
                self.assertEqual(z.read(name),path.read_bytes())
        svg = ElementTree.parse(ROOT/'results/synchronization.svg').getroot()
        self.assertEqual(len(svg.findall('.//{*}rect')),13)
        for path in ROOT.glob('*.md'):
            for item in re.findall(r'\]\(([^)]+)\)',path.read_text()):
                self.assertTrue((ROOT/item).is_file(),item)


if __name__=='__main__':
    unittest.main()
