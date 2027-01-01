"""Reconstruct summaries from independent fixtures, calendars and transfer costs."""
import json
import re
import shutil
import subprocess
import unittest
from collections import Counter
from fractions import Fraction as F
from itertools import combinations,product
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree
from zipfile import ZipFile

from common import ROOT,PILOT,read
from run import run


def table(name):
    return read(ROOT/'results'/(name+'.csv'))


def numbers(row,keys):
    return tuple(int(row[k]) for k in keys.split())


def matches(rows,head,n):
    return [r for r in rows if list(r.values())[:n]==list(head.values())[:n]]


def apportion(h,w,choices):
    # Integer numerators and one common denominator avoid the production Fraction arithmetic.
    population = (5,3,2)
    need = tuple(n+m*p//100 for n,m,p in zip((200,300,500),(400,120,40),choices))
    denominator = 100*10*sum(need)
    targets = [((100-w)*a*sum(need)+10*w*b)*(h//2) for a,b in zip(population,need)]
    assigned = [x//denominator for x in targets]
    residues = [x%denominator for x in targets]
    while sum(assigned)<h//2:
        index = residues.index(max(residues))
        assigned[index] += 1
        residues[index] = -1
    return tuple(v*2 for v in assigned),need


class Area(unittest.TestCase):
    def test_profiles_and_conservation(self):
        profiles = table('profiles')
        self.assertEqual(len(profiles),1875)
        unique = set()
        for r in profiles:
            h,w,*u = numbers(r,'hours weight west_pct center_pct east_pct')
            values,need = apportion(h,w,u)
            self.assertEqual(numbers(r,'west_h center_h east_h'),values)
            self.assertEqual(sum(values),h)
            self.assertEqual(tuple(float(r[x+'_need']) for x in ('west','center','east')),need)
            for i,x in enumerate(('west','center','east')):
                share = (100-w)*(0.5,0.3,0.2)[i]/100+w*need[i]/(100*sum(need))
                self.assertAlmostEqual(share,float(r[x+'_share']),delta=0.00000051)
            unique.add((h,w,*u))
        self.assertEqual(len(unique),1875)

    def test_range_witnesses(self):
        rows = table('PH-04')
        self.assertEqual(len(rows),90)
        for r in rows:
            h,w = numbers(r,'hours weight')
            i = ('West','Center','East').index(r['area'])
            profiles = [u for u in product((0,25,50,75,100),repeat=3)
                        if r['pattern']=='independent' or u[0]==u[1]==u[2]]
            pairs = [apportion(h,w,u) for u in profiles]
            visits = [p[0][i] for p in pairs]
            baseline = apportion(h,0,(0,0,0))[0][i]
            lo,hi = min(visits),max(visits)
            self.assertEqual(numbers(r,'baseline_h min_h max_h min_change max_change profiles'),
                             (baseline,lo,hi,lo-baseline,hi-baseline,len(profiles)))
            self.assertEqual(numbers(r,'gains ties losses'),
                             (sum(x>baseline for x in visits),visits.count(baseline),sum(x<baseline for x in visits)))
            self.assertAlmostEqual(float(r['min_h_per100']),min(100*p[0][i]/p[1][i] for p in pairs),delta=0.00000051)
            for key,extreme in [('low_profile',lo),('high_profile',hi)]:
                self.assertEqual(tuple(map(int,r[key].split('/'))),profiles[visits.index(extreme)])


def simulate(review,slots,mode,cap):
    original = (3,None,1,6,4,None,2,3)
    lag = (2,2,1,2,1,1,4,1)
    states = [['School',None,None,None,0,0] for _ in original]
    held = []
    # Event-by-event replay does not inspect future replies to decide whom to reserve.
    for d in range(1,21):
        for i,reply in enumerate(original):
            if reply==d and states[i][1] is None:
                states[i][:3] = ['Original',d,d+lag[i]]
        if d==review:
            held = [i for i,s in enumerate(states) if s[1] is None][:slots]
            for i in held:
                states[i][4]=1
        if d==review+1:
            candidates = [i for i,s in enumerate(states) if s[1] is None]
            if mode=='reserve':
                candidates = [i for i in candidates if i in held]
            for i in candidates[:slots]:
                states[i][:3] = ['Backup',d,d+lag[i]]
                states[i][5] = int(i not in held)
        due = sorted((s[2],i) for i,s in enumerate(states) if s[2] and s[2]<=d and s[3] is None)
        for _,i in due[:cap]:
            states[i][3] = d
    return states


class Referrals(unittest.TestCase):
    def test_every_event_and_deadline(self):
        rows,trace = table('CP-03'),table('tickets')
        self.assertEqual((len(rows),len(trace)),(72,576))
        for r in rows:
            day,review,n,c = numbers(r,'target review slots update_capacity')
            expected = simulate(review,n,r['dispatch'],c)
            base = simulate(review,n,'reserve',c)
            selected = matches(trace,r,5)
            self.assertEqual(len(selected),8)
            categories = Counter()
            for i,(t,state) in enumerate(zip(selected,expected)):
                owner,accepted,ready,post,reserved,recycled = state
                self.assertEqual(t['ticket'],'R'+str(i+1))
                self.assertEqual(t['final_owner'],owner)
                self.assertEqual([t[k] for k in ('accepted_day','ready_day','posted_day')],
                                 [str(x or '') for x in (accepted,ready,post)])
                category = ('logged' if post and post<=day else 'await_desk' if ready and ready<=day else
                            'await_lag' if accepted and accepted<=day else 'await_acceptance')
                self.assertEqual(t['owner_at_target'],owner if accepted and accepted<=day else 'School')
                self.assertEqual(numbers(t,'reserved recycled'),(reserved,recycled))
                self.assertEqual(t['status'],category)
                categories[category] += 1
            def posted(b):
                return {j for j,s in enumerate(b) if s[3] and s[3]<=day}
            old,new = posted(base),posted(expected)
            self.assertEqual(numbers(r,'accepted updates await_acceptance await_lag await_desk gained displaced'),
                             (8-categories['await_acceptance'],len(new),categories['await_acceptance'],
                              categories['await_lag'],categories['await_desk'],len(new-old),len(old-new)))
            taken = sum(s[0]=='Backup' for s in expected)
            self.assertEqual(numbers(r,'filled unused recycled'),(taken,n-taken,sum(s[5] for s in expected)))

    def test_hidden_swap(self):
        a,b = [simulate(2,4,policy,2) for policy in ('reserve','recycle')]
        self.assertEqual((a[1][3],b[1][3]),(5,6))
        self.assertEqual((a[5][3],b[5][3]),(None,4))
        self.assertEqual((a[0][0],b[0][0]),('Original','Original'))


class Workshop(unittest.TestCase):
    def test_shared_budgets(self):
        grid,details = table('HE-05'),table('checklist')
        self.assertEqual((len(grid),len(details)),(192,576))
        for row in grid:
            speed,limit,cap = numbers(row,'kbps seconds kb_limit')
            payload = (75,375,1000) if row['version']=='Standard' else (25,100,225)
            retries = {'None':(0,0,0),'Schedule':(0,1,0),'Every':(1,1,1)}[row['failure']]
            kb = [F(n)+F(n*x,2) for n,x in zip(payload,retries)]
            # Use time times connection rate to avoid rounding or division by zero.
            ticks = [(2+5*x)*speed+8*size for size,x in zip(kb,retries)]
            best = None
            for n in range(4):
                for tasks in combinations(range(3),n):
                    amount = sum(kb[i] for i in tasks)
                    wait = sum(ticks[i] for i in tasks)
                    if wait>limit*speed or amount>cap:
                        continue
                    rank = (int(row['priority']=='preparation' and 2 in tasks),n,-wait,-amount,
                            tuple(-i for i in tasks))
                    if best is None or rank>best[0]:
                        best = rank,tasks,amount,wait
            _,tasks,amt,wait = best
            chosen = tuple(int(i in tasks) for i in range(3))
            self.assertEqual(numbers(row,'locator schedule preparation'),chosen)
            self.assertEqual(numbers(row,'digital alternatives single_35'),(len(tasks),3-len(tasks),
                             sum(t<=35*speed for t in ticks)))
            self.assertEqual(F(row['time_used']),F(wait,speed) if speed else 0)
            self.assertEqual(F(row['kb_used']),amt)
            records = matches(details,row,6)
            self.assertEqual(len(records),3)
            for i,x in enumerate(records):
                self.assertEqual(F(x['standalone_seconds']),F(ticks[i],speed) if speed else -1)
                self.assertEqual(int(x['chosen']),chosen[i])
                self.assertEqual(bool(x['fallback']),not chosen[i])

    def test_boundary_and_zero(self):
        for r in table('HE-05'):
            if not int(r['kbps']):
                self.assertEqual(numbers(r,'digital alternatives'),(0,3))
            if list(r.values())[:5]==['100','Compact','None','35','350']:
                self.assertEqual(numbers(r,'digital alternatives'),(3,0))
                self.assertEqual(float(r['kb_used']),350)


class Offline(unittest.TestCase):
    def test_clean_outputs(self):
        control = table('controls')
        self.assertEqual(sum(int(r['rows']) for r in control),594)
        self.assertTrue(all(r['rows']==r['exact_matches'] for r in control))
        with TemporaryDirectory(dir=ROOT) as d:
            new = Path(d)/'replay'
            run(new)
            old = ROOT/'results'
            self.assertEqual(sorted(f.name for f in new.iterdir()),sorted(f.name for f in old.iterdir()))
            for f in new.iterdir():
                self.assertEqual(f.read_bytes(),(old/f.name).read_bytes(),f.name)
            with self.assertRaises(FileExistsError):
                run(new)

    def test_inputs_only_and_links(self):
        with ZipFile(ROOT/'results/inputs.zip') as archive:
            expected = {f'{p.parents[1].name}/{p.name}':p for p in PILOT.glob('*/inputs/*.csv')}
            self.assertEqual(len(expected),3)
            self.assertEqual(sorted(archive.namelist()),sorted(expected))
            for name,path in expected.items():
                self.assertEqual(archive.read(name),path.read_bytes())
        svg = ElementTree.parse(ROOT/'results/area_map.svg').getroot()
        self.assertEqual(len(svg.findall('.//{*}rect')),13)
        for f in ROOT.glob('*.md'):
            for target in re.findall(r'\]\(([^)]+)\)',f.read_text()):
                self.assertTrue((ROOT/target).is_file(),target)

    def test_dashboard_data(self):
        for name,project,n in [('dashboard','CP-03',5),('workshop','HE-05',6)]:
            text = (ROOT/'results'/(name+'.html')).read_text()
            self.assertNotRegex(text,r'https?:|fetch\(|XMLHttpRequest|localStorage|sessionStorage')
            raw = re.search(r'<script id="records" type="application/json">(.*?)</script>',text)[1]
            rows = json.loads(raw)
            self.assertEqual(rows,table(project))
            keys = re.findall(r'<select id="(.*?)">',text)
            self.assertEqual(keys,list(rows[0])[:n])
            self.assertEqual(len({tuple(r[k] for k in keys) for r in rows}),len(rows))
            for key,options in re.findall(r'<select id="(.*?)">(.*?)</select>',text):
                self.assertEqual(set(re.findall(r'<option value="(.*?)"',options)),{r[key] for r in rows})
                self.assertEqual(options.count(' selected'),1)

    @unittest.skipUnless(shutil.which('node'),'Optional Node runtime for local selector checks')
    def test_all_selector_states(self):
        for name in ('dashboard','workshop'):
            page = (ROOT/'results'/(name+'.html')).read_text()
            raw = re.search(r'<script id="records" type="application/json">(.*?)</script>',page)[1]
            code = re.search(r'<script>(.*?)</script>',page,re.S)[1]
            pre = """
            const pageRows=DATA;
            const nodes={records:{textContent:JSON.stringify(pageRows)},result:{innerHTML:''}};
            Object.keys(pageRows[0]).forEach(k=>nodes[k]={value:pageRows[0][k],addEventListener(ev,fn){this.update=fn}});
            const document={getElementById(id){return nodes[id]}};
            """.replace('DATA',raw)
            post = """
            rows.forEach(r=>{
              keys.forEach(k=>nodes[k].value=r[k]);
              controls[0].update();
              if(selectRow()!==r || !mount.innerHTML || /undefined|NaN/.test(mount.innerHTML)) throw Error(JSON.stringify(r));
              if('updates' in r && !mount.innerHTML.includes('Updates logged<strong>'+r.updates+' / 8')) throw Error('update');
              if('digital' in r && !mount.innerHTML.includes('Digital tasks<strong>'+r.digital+' / 3')) throw Error('tasks');
            });
            """
            result = subprocess.run([shutil.which('node'),'-'],input=pre+code+post,text=True,
                                    capture_output=True,timeout=10)
            self.assertEqual(result.returncode,0,result.stderr[-1000:])


if __name__=='__main__':
    unittest.main()
