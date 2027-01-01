"""Independent order accounting, lighting power differences, exhaustive policies, byte replay."""
from pathlib import Path
from itertools import product
from tempfile import TemporaryDirectory
from fractions import Fraction
import importlib.util, csv, unittest

HERE=Path(__file__).resolve().parent
def read(file):
    with (HERE/file).open(newline='') as f:
        return list(csv.DictReader(f))

def result(name):
    return read('results/'+name+'.csv')

def lights():
    lamps=read('../../energy/FS-04/inputs/lighting.csv')
    options=[]
    for flags in product((False,True),repeat=len(lamps)):
        mask=sum(int(item['id']) for item,flag in zip(lamps,flags) if flag)
        price=sum(int(item['capital']) for item,flag in zip(lamps,flags) if flag)
        values=[]
        for reduced in [False,True]:
            before=after=0
            for item,flag in zip(lamps,flags):
                hours=int(item['hours'])
                if reduced and item['area'] in ['entry','garage']:
                    hours//=2
                qty=hours*int(item['lamps'])
                before+=qty*int(item['old_W'])
                after+=qty*int(item['new_W' if flag else 'old_W'])
            values.append((before-after)//1000)
        options.append((mask,price,*values))
    return options

def twice(values):
    return sum(sorted([0,0]+list(values))[-2:])

def independent_packages(goods,extra):
    rows=[]
    for x in product(*(range(i[5]+1) for i in goods)):
        # Annual standard-only baseline less realized discounts at ordinary volume.
        cost=local=0
        premium=[]
        benefit=[]
        for (n,c,d,a,b,limit),light in zip(goods,x):
            cost+=(4*n+extra)*c+4*light*(d-c)
            local+=(4*n+extra)*a-4*light*(a-b)
            premium.append((35-d+c)*light)
            benefit.append((a-b)*light)
        rows.append((x,twice(x),cost+twice(premium),local,cost,local+twice(benefit)))
    return rows

def adjusted(goods,p,h):
    x=p[0]
    # Loss of a lighter item raises local mass but removes its upstream differential.
    # Worst state adds the two greatest positive changes, or fewer if negative.
    return p[3]+4*h*sum(x)+twice((g[3]-g[4]-h)*i for g,i in zip(goods,x))

class G11(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.goods=[tuple(map(int,list(r.values())[1:])) for r in read('../../supplies/SC-05/inputs/packages.csv')]
        cls.pack=[independent_packages(cls.goods,e) for e in (0,1)]
        cls.lamps=lights()

    def bill(self,x,extra,loss):
        # Bill each actual quarter from scratch, counting all premium replacements.
        cost=g=changed=light=units=0
        for t in range(4):
            for i,(n,p,q,a,b,_) in enumerate(self.goods):
                shortage=t==3 and 'ABCDE'[i] in loss
                due=n+int(t==3)*extra
                shipped=0 if shortage else x[i]
                units+=due
                light+=shipped
                changed+=x[i]-shipped
                cost+=p*(due-shipped)+q*shipped
                g+=a*(due-shipped)+b*shipped
        self.assertEqual(units,92+extra*5)
        return cost+35*changed,g,changed,light

    def test_pairing_and_ledger(self):
        checked=set()
        empty=0
        for row in result('comparison'):
            key=tuple(map(int,list(row.values())[:6]))
            self.assertNotIn(key,checked)
            checked.add(key)
            cap,floor,extra,k,late,h=key
            best=None
            count=0
            minimum=10**8
            # Enumerate the cross product. No reduction to a single bundle per package.
            supplies=[(adjusted(self.goods,p,h),p) for p in self.pack[extra] if p[1]<=k+late]
            for mask,capital,full,saved in self.lamps:
                if saved<floor:
                    continue
                for combined,p in supplies:
                    total=p[2]+capital
                    if total<minimum:
                        minimum=total
                    if total>cap:
                        continue
                    count+=1
                    rank=(combined,-saved,total,p[3],mask,p[0])
                    if best is None or rank<best:
                        best=rank
                        witness=p,capital,full
            self.assertEqual([count,minimum,max(0,minimum-cap),92+5*extra],
                  [int(row[t]) for t in ['feasible_pairs','min_funding','shortfall','annual_lots']])
            if best is None:
                empty+=1
                self.assertTrue(all(v=='' for v in list(row.values())[10:]))
                continue
            p,capital,full=witness
            self.assertEqual(best,(int(row['combined_peak_g']),-int(row['min_kwh']),int(row['peak_total_usd']),
                   int(row['normal_local_g']),int(row['mask']),tuple(int(row[i]) for i in 'ABCDE')))
            self.assertEqual([capital,full,p[4],p[2],p[5],p[1],max(p[1]-k,0),23+5*extra-max(p[1]-k,0)],
                    [int(row[t]) for t in ['capital','full_kwh','base_orders_usd','peak_orders_usd','peak_local_g',
                                            'max_replacements','max_late','min_q4_on_time']])
            self.assertEqual(self.bill(p[0],extra,row['cash_loss'])[0],p[2])
            _,g,_,light=self.bill(p[0],extra,row['mass_loss'])
            self.assertEqual((g,light*h,g+light*h),(int(row['local_at_peak_g']),int(row['supplier_at_peak_g']),best[0]))
        self.assertEqual((len(checked),empty),(384,84))
        self.assertEqual(checked,set(product((11000,11500,12500,13500),(0,14100,15000,20100),(0,1),(4,9),(0,2),(0,300,800))))

    def test_service_and_thresholds(self):
        states=result('states')
        for floor,x,cap,mask in [(14100,(2,2,2,2,2),5150,24),(15000,(0,0,0,1,1),5850,20)]:
            losses=set()
            for r in states:
                if int(r['floor_kwh'])!=floor:
                    continue
                loss=r['loss']
                losses.add(loss)
                cost,g,replaced,light=self.bill(x,1,loss)
                self.assertEqual([mask,replaced,28-max(0,replaced-4),light,cost,cap,cap+cost,g],
                                 list(map(int,list(r.values())[2:])))
            self.assertEqual(len(losses),16)
            limit=92360
            all_plans=[c+p[2] for _,c,_,s in self.lamps for p in self.pack[1]
                       if s>=floor and p[1]<=4 and p[5]<=limit]
            row=next(r for r in result('thresholds') if int(r['floor_kwh'])==floor)
            self.assertEqual((int(row['mass_limit_g']),int(row['minimum_holding_mass'])),(limit,min(all_plans)))
        self.assertEqual([int(r['minimum_holding_mass']) for r in result('thresholds')],[11325,12025])

    def test_all_4002_supplier_cases(self):
        for f in (14100,15000):
            choices={}
            for mask,cost,_,kwh in self.lamps:
                if kwh>=f:
                    for p in self.pack[1]:
                        if p[1]<=4 and p[2]+cost<=11500:
                            key=(-kwh,cost+p[2],p[3],mask,p[0])
                            if p[0] not in choices or key<choices[p[0]][0]:
                                choices[p[0]]=key,p
            expected=0
            for r in result('bands'):
                if int(r['floor_kwh'])!=f:
                    continue
                lo,hi=int(r['from_g']),int(r['through_g'])
                self.assertEqual(lo,expected)
                for h in range(lo,hi+1):
                    pairs=[(adjusted(self.goods,p,h),key) for key,p in choices.values()]
                    value,best=min(pairs)
                    self.assertEqual((best[0],best[1],best[3],best[4]),
                               (-int(r['min_kwh']),int(r['total_usd']),int(r['mask']),tuple(int(r[j]) for j in 'ABCDE')))
                    self.assertEqual(sum(mass==value for mass,_ in pairs),int(r['tied_pack_vectors']))
                    if h==lo:
                        self.assertEqual(int(r['first_g']),value)
                    if h==hi:
                        self.assertEqual(int(r['last_g']),value)
                expected=hi+1
            self.assertEqual(expected,2001)

    def test_source_scale(self):
        records={r['check']:r for r in result('published')}
        for label,count,annual in [('same',34,138500),('reduced',17,69000)]:
            self.assertEqual(round(100*(Fraction(82000,annual)-1)),
                             int(records[label+'_change']['published']))
            arithmetic=Fraction(count*24*31*365,2000)
            self.assertEqual(arithmetic,Fraction(records[label+'_baseline']['recalculated']))
            self.assertGreater(annual,count*24*24*365/1000)
        for name,count,power in [('same',34,24),('reduced',17,24),('tunable',34,32)]:
            self.assertEqual(Fraction(records[name+'_continuous']['recalculated']),Fraction(count*power*24*365,1000))
        self.assertEqual(Fraction(records['set']['published']),Fraction(158+366,10))
        self.assertEqual(Fraction(records['single']['published']),Fraction(598+856,10))

    def test_controls_and_rebuild(self):
        spec=importlib.util.spec_from_file_location('run_g11',HERE/'run_g11.py')
        model=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(model)
        with TemporaryDirectory(dir=HERE) as tmp:
            model.save(Path(tmp))
            def snapshot(root):
                return {p.name:p.read_bytes() for p in root.glob('*.csv')}
            self.assertEqual(snapshot(HERE/'results'),snapshot(Path(tmp)))
        self.assertEqual([int(r['rows']) for r in result('controls')],[12,24,144,12,384,27,27])
        self.assertTrue(all(r['differences']=='0' for r in result('controls')))

if __name__=='__main__':
    unittest.main()
