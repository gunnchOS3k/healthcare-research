"""Independent checks of counting, timed queues and correction paths."""
from pathlib import Path
from tempfile import TemporaryDirectory
from itertools import combinations,groupby,product
from collections import Counter
from zipfile import ZipFile
from xml.etree import ElementTree
import json,math,re,shutil,subprocess,unittest
from common import ROOT,WORK,MOVE,read
from run import run


def table(name):
    return read(ROOT/'results'/(name+'.csv'))


def nums(r,fields):
    return tuple(int(r[k]) for k in fields.split())


def key(r,n):
    return tuple(list(r.values())[:n])


class Motion(unittest.TestCase):
    def test_labels_and_counts(self):
        signals = {}
        for r in read(MOVE/'WR-05/inputs/signals.csv'):
            signals.setdefault(r['trace'],[]).append(float(r['value']))
        labels = {}
        spans = table('event_labels')
        self.assertEqual(len(spans),640)
        for r in spans:
            a,b = nums(r,'start stop_exclusive')
            trace = r['trace']
            lookup = labels.setdefault(trace,{})
            self.assertTrue(all(i not in lookup for i in range(a,b)))
            lookup.update((i,int(r['event'])) for i in range(a,b))
            if trace.startswith('fixed'):
                self.assertEqual(b-a,20 if trace.endswith('A') else 10)
            else:
                self.assertEqual(b-a,((10,30) if trace.endswith('A') else (8,12))[(int(r['event'])-1)%2])
        for trace,lookup in labels.items():
            missing = set(range(400,800)) if trace.endswith('20-B') else set()
            self.assertEqual(set(lookup),set(range(1200))-missing)
        rows = table('errors')
        self.assertEqual(len(rows),240)
        for r in rows:
            width,offset = nums(r,'window_s offset_samples')
            spacing = round(float(r['separation_s'])*20)
            trace = r['trace']
            signal = signals[trace]
            hits = []
            for _,indexes in groupby(range(1200),lambda i:(i-offset)//(width*20)):
                accepted = []
                for hot,run_samples in groupby(indexes,lambda i:signal[i]>.5):
                    if hot:
                        chosen = sorted(run_samples,key=lambda j:(-signal[j],j))[0]
                        if not accepted or chosen>=accepted[-1]+spacing:
                            accepted.append(chosen)
                hits.extend(accepted)
            counts = Counter(labels[trace].get(i) for i in hits)
            idle = counts.pop(None,0)
            n = max(labels[trace].values())
            self.assertEqual(nums(r,'truth counted missed duplicates quiet'),
                             (n,len(hits),n-len(counts),sum(counts.values())-len(counts),idle))
        for r in table('WR-05'):
            a,b = [x for x in rows if key(x,5)==key(r,5)]
            x,y = int(a['counted']),int(b['counted'])
            self.assertEqual(nums(r,'count_a count_b reversal tied abs_error'),
                             (x,y,int(x>y),int(x==y),abs(x-int(a['truth']))+abs(y-int(b['truth']))))

    def test_cancelling_errors(self):
        r, = [r for r in table('errors') if key(r,6)==('fixed','20','0.55','1','5','fixed-20-B')]
        self.assertEqual(nums(r,'truth counted missed duplicates'),(80,80,40,40))


class Schedules(unittest.TestCase):
    def test_all_optima_and_balanced_counts(self):
        source = read(WORK/'HW-05/inputs/work.csv')
        productive = [int(r['block']) for r in source if r['break']=='0']
        work = [nums(r,'block break scheduling review') for r in source]
        options = table('HW-05')
        self.assertEqual(len(options),36)
        for n in range(1,7):
            # Enumerate arbitrary positions and only then enforce equal assignment.
            candidates = []
            for cuts in combinations(range(1,28),n):
                edges = (0,*cuts,28)
                if sum(edges[i+1]-edges[i] for i in range(0,n+1,2))==14:
                    candidates.append(tuple(productive[i] for i in cuts))
            self.assertEqual(len(candidates),math.comb(13,n//2)*math.comb(13,(n-1)//2))
            for loss in (0,2,5):
                best = {}
                for changes in candidates:
                    worker = run_length = peak = pending = review = 0
                    counts = [0,0]
                    for b,off,jobs,checks in work:
                        worker ^= b in changes
                        available = 0 if off else 15-loss*(b in changes)
                        pending += jobs
                        review += checks
                        counts[worker] += min(available,pending)
                        pending = max(0,pending-available)
                        review = max(0,review-available)
                        if off or b in changes:
                            run_length = 0
                        run_length += available
                        peak = max(peak,run_length)
                    for goal in ('throughput','short_run'):
                        order = (pending+review,peak) if goal=='throughput' else (peak,pending+review)
                        rank = (*order,abs(counts[1]-counts[0]),changes)
                        if goal not in best or rank<best[goal][0]:
                            best[goal]=(rank,peak,pending,review,*counts)
                for r in options:
                    if nums(r,'handoffs loss_min')!=(n,loss):
                        continue
                    rank,*values = best[r['priority']]
                    self.assertEqual(int(r['schedules']),len(candidates))
                    self.assertEqual(tuple(map(int,r['change_blocks'].split('+'))),rank[-1])
                    self.assertEqual(nums(r,'assigned_run_min scheduling_left review_left worker1_min worker2_min'),
                                     tuple(values))

    def test_streaks_and_queues(self):
        rows=table('calendar')
        self.assertEqual(len(rows),1152)
        for r in table('HW-05'):
            schedule = [x for x in rows if key(x,3)==key(r,3)]
            active = []
            for x in schedule:
                owner,n,c = nums(x,'owner scheduled capacity')
                active.extend([0]*(15-c)+[owner]*n+[0]*(c-n))
            longest = max(len(list(g)) for owner,g in groupby(active) if owner)
            self.assertEqual(int(r['active_run_min']),longest)
            self.assertEqual(sum(int(x['scheduled']) for x in schedule)+int(r['scheduling_left']),398)
            self.assertEqual(sum(int(x['swap'])*2*int(r['loss_min']) for x in schedule),int(r['handoff_labor']))

    def test_transfer_labels(self):
        rows = table('transfer')
        self.assertEqual(len(rows),864)
        loads = Counter()
        for x in table('calendar'):
            loads[key(x,3),x['owner'],int(x['productive'])>14] += int(x['scheduled'])
        ref = {r['setting']:nums(r,'actual_A actual_B counted_A counted_B') for r in read(MOVE/'results/WR-05.csv')}
        for r in rows:
            a,b,x,y = ref['-'.join(key(r,7)[4:])]
            assignment = r['sequence']=='BA'
            actual = tuple(loads[key(r,3),worker,assignment]*v+loads[key(r,3),worker,not assignment]*w
                           for v,w in ((a,b),(x,y)) for worker in ('1','2'))
            self.assertEqual(nums(r,'truth1 truth2 estimate1 estimate2'),actual)
            self.assertEqual(int(r['reversal']),int((actual[0]-actual[1])*(actual[2]-actual[3])<0))


def entry_model(source,row,seconds):
    attempts,remaining,count,held = 0,0,0,0
    threshold,period = nums(row,'uptake interrupt_every')
    for draw,manual,capture,verify,off,err in source:
        if draw>threshold or off:
            continue
        attempts += 1
        remaining += manual-capture-verify
        if err:
            count += 1
            if not period or count%period:
                remaining -= seconds
                continue
            remaining -= seconds/2
            if row['policy']=='checkpoint' and row['access'] in ('text','both'):
                remaining -= 8+verify+seconds/2
            elif row['policy']=='restart' and row['access'] in ('voice','both'):
                remaining -= capture+verify+seconds
            elif row['policy']=='restart' and row['access']=='text':
                remaining -= manual
            else:
                held += 1
    return attempts,count,held,remaining-14400


class Recovery(unittest.TestCase):
    def test_time_and_fee_boundaries(self):
        source = [nums(r,'draw manual_s hands_free_s verify_s outage mismatch')
                  for r in read(WORK/'EX-03/inputs/entries.csv')]
        grid = table('EX-03')
        self.assertEqual(len(grid),144)
        for r in grid:
            attempts,n,held,seconds = entry_model(source,r,int(r['repair_s']))
            self.assertEqual(nums(r,'used mismatches held complete'),(attempts,n,held,2400-held))
            if held:
                self.assertFalse(any(list(r.values())[-6:]))
                continue
            base = entry_model(source,r,0)[-1]
            slope = (base-seconds)/int(r['repair_s'])
            self.assertEqual(float(r['repair_units']),slope)
            self.assertAlmostEqual(float(r['net_min']),seconds/60,delta=0.00000051)
            self.assertAlmostEqual(float(r['net_usd']),seconds*.01*(.5 if seconds>0 else 1)-300)
            for name,target in [('time_limit_s',0),('fee_limit_s',60000)]:
                if base<target:
                    self.assertFalse(r[name])
                else:
                    self.assertAlmostEqual(float(r[name]),(base-target)/slope,delta=0.00000051)

    def test_examples(self):
        for r in table('example'):
            correct = r['route']!='held'
            self.assertEqual(int(r['committed']),int(correct))
            self.assertEqual(float(r['elapsed_s']),sum(float(r[x]) for x in
                                                       ('capture_s','verify_s','spent_repair_s','next_s')))

    @unittest.skipUnless(shutil.which('node'),'Optional local interaction replay')
    def test_interactions(self):
        page = (ROOT/'results/workflow.html').read_text()
        self.assertNotRegex(page,r'https?://|fetch\(|localStorage|navigator\.')
        payload = re.search(r'<script id="examples" type="application/json">(.*?)</script>',page)[1]
        self.assertEqual(json.loads(payload),[r for r in table('example') if r['uptake']=='100' and r['interrupt_every']=='2'])
        before = """
        const payload=DATA,nodes={examples:{textContent:JSON.stringify(payload)}};
        for(const id of ['policy','access','repair','reset','next','stage'])
           nodes[id]={addEventListener(k,f){this.go=f}};
        nodes.policy.value='checkpoint';nodes.access.value='both';nodes.repair.value='60';
        const document={getElementById:id=>nodes[id]};
        """.replace('DATA',payload)
        after = """
        for (const r of payload) {
          nodes.policy.value=r.policy;nodes.access.value=r.access;nodes.repair.value=r.repair_s;
          nodes.policy.go();
          for(let i=0;i<4;i++){if(nodes.next.disabled)throw Error('early stop');nodes.next.go()}
          if(!nodes.next.disabled||!nodes.stage.innerHTML.includes(Number(r.elapsed_s)+' seconds elapsed'))throw Error('time');
          if(nodes.stage.innerHTML.includes('Room B committed')!==(r.committed==='1'))throw Error('save');
          nodes.reset.go(); if(nodes.next.disabled)throw Error('reset');
        }
        """
        script = re.search(r'<script>(.*?)</script>',page,re.S)[1]
        check = subprocess.run([shutil.which('node'),'-'],input=before+script+after,text=True,capture_output=True,timeout=10)
        self.assertEqual(check.returncode,0,check.stderr[-600:])


class Package(unittest.TestCase):
    def test_blind_zip_and_links(self):
        expected = {'WR-05/signals.csv':MOVE/'WR-05/inputs/signals.csv',
                    'WR-05/scoring/labels.csv':MOVE/'WR-05/inputs/labels.csv',
                    'HW-05/work.csv':WORK/'HW-05/inputs/work.csv',
                    'EX-03/entries.csv':WORK/'EX-03/inputs/entries.csv'}
        with ZipFile(ROOT/'results/inputs.zip') as z:
            self.assertEqual(sorted(z.namelist()),sorted(expected))
            for path,src in expected.items():
                self.assertEqual(z.read(path),src.read_bytes())
        svg = ElementTree.parse(ROOT/'results/rotation.svg').getroot()
        self.assertEqual(len(svg.findall('.//{*}rect')),77)
        for page in ROOT.glob('*.md'):
            for target in re.findall(r'\]\(([^)]+)\)',page.read_text()):
                self.assertTrue((ROOT/target).is_file(),target)

    def test_control_and_byte_rebuild(self):
        rows = table('controls')
        self.assertEqual(sum(int(r['rows']) for r in rows),23407)
        self.assertTrue(all(r['rows']==r['exact_matches'] for r in rows))
        with TemporaryDirectory(dir=ROOT) as temp:
            out = Path(temp)/'redo'
            run(out)
            reference = ROOT/'results'
            self.assertEqual(sorted(p.name for p in out.iterdir()),sorted(p.name for p in reference.iterdir()))
            for f in out.iterdir():
                self.assertEqual(f.read_bytes(),(reference/f.name).read_bytes(),f.name)
            with self.assertRaises(FileExistsError):
                run(out)


if __name__=='__main__':
    unittest.main()
