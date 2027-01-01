"""Offline checks of the original plans, pair decomposition and conditional bounds."""
from decimal import Decimal
from fractions import Fraction as F
from pathlib import Path
from itertools import combinations
from unittest import TestCase,skipUnless
import subprocess,shutil,importlib.util,json,re
HOME=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('cp02_scorecard_build',HOME/'build.py')
build=importlib.util.module_from_spec(spec)
spec.loader.exec_module(build)
PAGE=(HOME/'index.html').read_text()
SCRIPT=PAGE.split('<script>')[1].split('</script>')[0]
ENGINE=SCRIPT.split('const data=')[0]
DATA=json.loads(SCRIPT.split('const data=')[1].split(';')[0])
NODE=shutil.which('node')
def execute(js):
    run=subprocess.run([NODE,'-'],input=js,text=True,capture_output=True,check=True)
    return json.loads(run.stdout)
def names(label):
    return set() if label=='none' else set(label.split('+'))
def count(weights,codes):
    return sum(weights[g] for g in codes)
def rights(x,y,a,b,i):
    # Fill exclusive territories first. The forced inner groups can be disjoint only if they fit.
    force_left=max(0,x-(a-i))
    force_right=max(0,y-(b-i))
    less=max(0,force_left+force_right-i)
    more=min(min(x,i),min(y,i))
    return less,more,y-more,y-less

class Scorecard(TestCase):
    @classmethod
    def setUpClass(cls):
        tracts={r['GEO_ID']:r for r in build.source('tracts') if int(r['B08201_E001'])}
        cls.n={k:int(r['B08201_E001']) for k,r in tracts.items()}
        cls.x={k:int(r['B08201_E002']) for k,r in tracts.items()}
        cls.areas=[{g for g in tracts if g[9:14]==c} for c in ['18089','18127','18091']]
        cls.points={s['id']:s for s in build.source('partners')}
        cls.groups={}
        cls.squared={}
        for g,t in tracts.items():
            for k,s in cls.points.items():
                cls.squared[g,k]=sum(((Decimal(t[d])-Decimal(s[d]))*v)**2 for d,v in [('lat',111),('lon',83)])
        for w in ['day','evening']:
            active=[k for k,s in cls.points.items() if s[w]=='1']
            for c in [20,30,45]:
                cells={k:{g for g in tracts if cls.squared[g,k]*25*25 <= 64*(c-10)**2} for k in active}
                base=set().union(*(members for k,members in cells.items() if k.startswith('H')))
                candidates={k:members-base for k,members in cells.items() if not k.startswith('H')}
                cls.groups[w+str(c)]=base,candidates

    def test_regeneration_and_offline(self):
        self.assertEqual(build.render(),(HOME/'index.html').read_bytes())
        self.assertEqual(DATA,build.inputs())
        self.assertIn("default-src 'none'",PAGE)
        self.assertNotRegex(PAGE,r'(?i)https?:|<iframe|<form\b|\bsrc=|\bfetch\(|storage\b|XMLHttpRequest|sendBeacon|document.cookie|indexedDB|websocket')
        self.assertEqual(set(re.findall(r'<select id="(.*?)"',PAGE)),{'window','budget','cut','first','second','rate'})
        self.assertEqual(PAGE.count('</select></label>'),6)

    def test_minutes_and_denominators(self):
        self.assertEqual(len(self.x),201)
        self.assertEqual(sum(self.n.values()),307402)
        self.assertEqual([count(self.x,g) for g in self.areas],[14036,2320,2079])
        times=build.source('results/minutes')
        self.assertEqual({row['tract'] for row in times},set(self.n))
        for t in times:
            for k in self.points:
                exact=self.squared[t['tract'],k].sqrt()*Decimal(25)/8+10
                self.assertLessEqual(abs(exact-Decimal(t[k])),Decimal('0.0000000051'))

    def test_all_portfolios(self):
        seen=0
        historical={(r['window']+r['cutoff_min'],r['plan']):r for r in build.source('results/plans')}
        for group,rows in DATA.items():
            base,sites=self.groups[group]
            expected={'+'.join(s) or 'none' for length in range(len(sites)+1) for s in combinations(sorted(sites),length)}
            self.assertEqual({r['name'] for r in rows},expected)
            for p in rows:
                ids=names(p['name'])
                old=historical[group,p['name']]
                reached=set().union(*(sites[k] for k in ids))
                cost=sum(int(self.points[k]['cost_usd']) for k in ids)
                increment=count(self.x,reached)
                self.assertEqual(cost,p['cost'])
                self.assertEqual(increment,p['add'])
                self.assertEqual(count(self.n,reached),p['all'])
                self.assertEqual(count(self.x,base),p['base'])
                self.assertEqual(count(self.x,base|reached),int(old['final_no_vehicle']))
                self.assertEqual(sum(count(self.x,sites[k]) for k in ids)-increment,p['repeat'])
                for area,rate in zip(self.areas,p['counties']):
                    share=F(count(self.x,area&(base|reached))*100,count(self.x,area))
                    self.assertAlmostEqual(float(share),rate,delta=5.1e-9)
                self.assertAlmostEqual(min(p['counties']),float(old['floor_pct']))
                if cost:self.assertAlmostEqual(increment*10000/cost,float(old['per_10k']),delta=5.1e-9)
                else:self.assertEqual(old['per_10k'],'')
                seen+=1
        self.assertEqual(seen,144)

    def test_prior_winners(self):
        old=build.source('results/decisions')
        self.assertEqual(len(old),72)
        for result in old:
            group=result['window']+result['cutoff_min']
            viable=[p for p in DATA[group] if p['cost']<=int(result['budget_usd'])]
            def order(p):
                score={'floor_pct':min(p['counties']),'added_no_vehicle':p['add'],'added_households':p['all'],
                    'per_10k':F(p['add'],p['cost'] or 1)}[result['objective']]
                return -score,-p['add'],p['cost'],p['name']
            self.assertEqual(min(viable,key=order)['name'],result['plan'])

    def test_small_sharp_bounds(self):
        for i in range(5):
            for first in range(4):
                for second in range(4):
                    left=set(range(first+i))
                    right=set(range(first,first+i+second))
                    for x in range(len(left)+1):
                        for y in range(len(right)+1):
                            overlap={len(set(l)&set(r)) for l in combinations(left,x) for r in combinations(right,y)}
                            low,high,extra_l,extra_h=rights(x,y,len(left),len(right),i)
                            self.assertEqual(set(range(low,high+1)),overlap)
                            self.assertEqual({y-k for k in overlap},set(range(extra_l,extra_h+1)))

    @skipUnless(NODE,'Node needed for tests of embedded JavaScript')
    def test_embedded_all_pairs(self):
        # Compare actual engine with direct tract intersections for every ordered pair.
        js=ENGINE+'const data='+json.dumps(DATA)+';'+"""
let cases=[];
for(const [group,rows] of Object.entries(data)){
 for(const a of rows) for(const b of rows){
  const evalAt=(budget,rate)=>calculate(rows,a.name,b.name,budget,rate);
  const d=evalAt(90000,50);
  const rates=[],costs=[];
  for(let q=0;q<=100;q+=5){
   const m=evalAt(90000,q);
   rates.push([m.low,m.high,m.newLow,m.newHigh]);
  }
  for(const c of [60000,90000,120000]){
   const m=evalAt(c,50);
   costs.push([m.a.slack,m.b.slack,m.u.slack]);
  }
  cases.push([group,a.name,b.name,d.common,d.left,d.right,d.u.add,d.u.cost,d.a.eff,rates,costs]);
 }
}
console.log(JSON.stringify(cases));"""
        rows=execute(js)
        self.assertEqual(len(rows),3840)
        for group,left,right,i,only_a,only_b,total,cost,eff,rates,costs in rows:
            _,sites=self.groups[group]
            A,B=[set().union(*(sites[k] for k in names(s))) for s in (left,right)]
            def money(keys):return sum(int(self.points[k]['cost_usd']) for k in keys)
            a,b=count(self.x,A),count(self.x,B)
            self.assertEqual([i,only_a,only_b,total],[count(self.x,g) for g in [A&B,A-B,B-A,A|B]])
            ca,cb=money(names(left)),money(names(right))
            self.assertEqual(cost,money(names(left)|names(right)))
            self.assertEqual(eff,10000*a/ca if ca else None)
            self.assertEqual(costs,[[m-ca,m-cb,m-cost] for m in (60000,90000,120000)])
            self.assertEqual(rates,[list(rights(a*j//20,b*j//20,a,b,i)) for j in range(21)])

    @skipUnless(NODE,'Node needed for fail-closed checks')
    def test_invalid_controls(self):
        js=ENGINE+'const rows='+json.dumps(DATA['evening30'])+';'+"""
const invalid=[['B','A',90000,50],['A','C',0,50],['A','C',90000,51],['A','C',90000,NaN],['none','none',90000,-5]];
console.log(JSON.stringify(invalid.map(args=>{try{calculate(rows,...args);return false}catch(e){return true}})));"""
        self.assertEqual(execute(js),[True]*5)
