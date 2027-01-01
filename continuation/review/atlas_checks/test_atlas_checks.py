"""Offline independent tests. Node is optional only for the embedded JS check."""
from pathlib import Path
from tempfile import TemporaryDirectory
from fractions import Fraction as F
from collections import defaultdict
from itertools import combinations
from unittest import TestCase,skipUnless
import importlib.util,json,shutil,subprocess

HOME=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('ph02_atlas',HOME/'atlas.py')
a=importlib.util.module_from_spec(spec)
spec.loader.exec_module(a)
NODE=shutil.which('node')
OUTPUT=HOME/'results'

class AtlasCheck(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw=a.read(a.BASE/'tracts.csv')
        cls.data=a.build(cls.raw)
        cls.rows=cls.data['rows']
        cls.csv=a.read(OUTPUT/'intervals.csv')
        cls.index={(r['rule'],int(r['minimum']),int(r['min_n'])):r for r in cls.csv}
        cls.html=(OUTPUT/'index.html').read_text()

    def test_data_and_denominators(self):
        a.inputs()
        self.assertEqual(len(self.rows),206)
        self.assertEqual({r['county'] for r in self.rows},set(a.COUNTIES))
        self.assertEqual(len({r['id'] for r in self.rows}),206)
        self.assertEqual(sum(not r['n'] for r in self.rows),5)
        self.assertTrue(all('rank' not in r for r in self.rows if not r['n']))
        self.assertEqual(self.data['totals'],dict(n=307402,b=29304,d=16438))
        # Rebuild point ordering directly by integer fractions using the three component counts.
        expected={}
        for t in self.raw:
            N=int(t['B28002_E001'])
            if N:
                nob=sum(int(t['B28002_E'+k]) for k in ('003','012','013'))
                nod=int(t['B28001_E011'])
                expected[t['GEO_ID']]=min(F(nob*307402,29304*N),F(nod*307402,16438*N))
        true_order=sorted(expected,key=lambda g:(-expected[g],g))
        self.assertEqual(sum(v>1 for v in expected.values()),65)
        for r in self.rows:
            if r['n']:self.assertEqual(true_order[r['rank']['point_joint']-1],r['id'])

    def test_control_replay(self):
        records=a.controls(self.data)
        self.assertEqual(len(records),14)
        self.assertEqual(records[5]['observed'],13269)
        self.assertEqual(records[9]['observed'],'-117.28911633 to -13.40558028')
        self.assertEqual(records[-1]['observed'],'-72.00447759 to -5.61112964')
        self.assertEqual(sum(r['bf'] for r in self.rows if r['n']),34)
        self.assertEqual(sum(r['df'] for r in self.rows if r['n']),0)
        self.assertEqual(sum(r['values']['lower_joint']==0 for r in self.rows if r['n']),91)

    def test_all_integer_regions_by_split(self):
        # Alternate calculation enumerates all 66 nonnegative county allocations summing to ten.
        self.assertEqual(len(self.csv),3880)
        self.assertEqual(len(self.index),len(self.csv))
        for t in self.data['thresholds']:
            eligible=[r for r in self.rows if r['n']>=t]
            removed=[sum(r[k] for r in self.rows if r['n']<t) for k in 'nbd']
            for rule in a.RULES:
                groups=[[r for r in eligible if r['county']==c] for c in a.COUNTIES]
                order=[sorted(r['rank'][rule] for r in group) for group in groups]
                options=[]
                for i in range(11):
                    for j in range(11-i):
                        counts=i,j,10-i-j
                        trial=sorted(rank for subset,n in zip(order,counts) for rank in subset[:n])
                        if len(trial)==10:options.append((trial,min(counts)))
                for m in range(4):
                    best=min((trial for trial,minimum in options if minimum>=m),default=None)
                    record=self.index[rule,m,t]
                    cells=[r for r in eligible if r['rank'][rule] in (best or [])]
                    cells.sort(key=lambda r:r['rank'][rule])
                    self.assertEqual([r['id'] for r in cells],record['selection'].split())
                    self.assertEqual(int(record['eligible']),len(eligible))
                    self.assertEqual([int(record['excluded_'+k]) for k in 'nbd'],removed)
                    self.assertEqual(bool(cells),bool(int(record['feasible'])))
                    if cells:
                        self.assertEqual([int(record['selected_'+k]) for k in 'nbd'],[sum(r[k] for r in cells) for k in 'nbd'])
                        self.assertEqual(int(record['shared_original']),sum(r['rank']['point_joint']<=10 for r in cells))
                    else:self.assertEqual(record['selected_n'],'')

    def test_transition_and_infeasibility(self):
        by_rule=defaultdict(list)
        for r in self.csv:by_rule[r['rule'],r['minimum']].append(r)
        for (rule,m),rows in by_rule.items():
            self.assertEqual(rows[0]['min_n'],'1')
            self.assertEqual(rows[-1]['through'],'unbounded')
            failed=False
            for current,following in zip(rows,rows[1:]):
                self.assertEqual(int(current['through'])+1,int(following['min_n']))
                if current['feasible']=='0':failed=True
                if failed:self.assertEqual(following['feasible'],'0')
            self.assertEqual(next(int(r['min_n']) for r in rows if r['feasible']=='0'),[2530,2530,2295,2218][int(m)])
        self.assertEqual(self.index['point_joint',0,41]['Lake'],'10')
        self.assertEqual(self.index['point_joint',1,41]['Lake'],'8')
        self.assertEqual(self.index['point_joint',0,498]['excluded_n'],'3498')
        self.assertEqual(self.index['lower_joint',0,306]['feasible'],'1')

    def test_guardrails(self):
        for k,replacement in [('B28001_E001','0'),('B28002_E003','-1'),('B28002_E004','4000')]:
            with self.assertRaises(ValueError):a.build([{**self.raw[0],k:replacement}])
        with self.assertRaises(ValueError):a.build(self.raw+self.raw[:1])
        with self.assertRaises(ValueError):a.margin(20,20,2,2)
        t=next(r for r in self.rows if r['id']=='1400000US18091042602')
        self.assertEqual((t['n'],t['b'],t['d']),(40,17,17))
        self.assertEqual([t['rank'][s] for s in a.RULES[:3]],[4,177,1])
        self.assertEqual(t['values']['lower_joint'],0)
        self.assertEqual(t['values']['upper_broadband'],100)
        for k in a.RULES:
            tied=[dict(id=c,county=c,n=10,rank={k:i+1}) for i,c in enumerate(a.COUNTIES)]
            self.assertEqual(a.shortlist(tied,k,1,0,k=2),tied[:2])

    def test_offline_scope(self):
        self.assertIn("default-src 'none'",self.html)
        self.assertNotRegex(self.html,r'(?i)\bsrc=|fetch\(|XMLHttpRequest|sendBeacon|localStorage|sessionStorage|document.cookie|indexedDB|geolocation|<iframe|<link |@import')
        self.assertNotIn('B28003',self.html)
        self.assertNotIn('Marion',self.html)
        self.assertEqual(json.loads(self.html.split('const data=')[1].split(';')[0]),self.data)
        for r in self.rows:
            x=346+(r['lon']+87.045)*725*a.math.cos(41.505*a.math.pi/180)
            y=224-(r['lat']-41.505)*725
            self.assertTrue(73<=x<=618 and 24<=y<=422)

    @skipUnless(NODE,'Node required for embedded script comparisons')
    def test_actual_embedded_engine(self):
        code=self.html.split('<script>')[1].split('const el=')[0]+"""
const result=[];
for(const t of data.thresholds) for(const rule of rules) for(let m=0;m<4;m++){
 const s=compareAtlas(data,t,m,rule);
 result.push([t,rule,m,s.selected.map(r=>r.id),s.next,s.stop,s.removed,s.retained]);
}
for(const t of [0,NaN,1.5,3174]){
 let failed=false;
 try{compareAtlas(data,t,0,rules[0])}catch(e){failed=true}
 if(!failed)throw Error("failed guard")
}
console.log(JSON.stringify(result));"""
        actual=json.loads(subprocess.run([NODE,'-'],input=code,text=True,check=True,capture_output=True).stdout)
        self.assertEqual(len(actual),len(self.csv))
        for t,rule,m,ids,next_t,stop,removed,retained in actual:
            row=self.index[rule,m,t]
            self.assertEqual(row['selection'].split(),ids)
            self.assertEqual([int(row['excluded_'+k]) for k in 'nbd'],removed)
            self.assertEqual(stop,[2530,2530,2295,2218][m])
            later=(v for v in self.data['thresholds'] if v>t)
            change=next((v for v in later if self.index[rule,m,v]['selection']!=row['selection']),None)
            self.assertEqual(next_t,change)
            self.assertEqual(retained,int(row['shared_original']) if ids else None)

    def test_regenerate(self):
        with TemporaryDirectory(dir=HOME) as tmp:
            dest=Path(tmp)/'check'
            a.run(dest)
            for name in ['index.html','checks.csv','intervals.csv']:
                self.assertEqual((dest/name).read_bytes(),(OUTPUT/name).read_bytes())
