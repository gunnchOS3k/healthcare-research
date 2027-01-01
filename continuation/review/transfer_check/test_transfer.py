import unittest, re, csv, io
from fractions import Fraction
from collections import Counter,defaultdict
from itertools import groupby
import replay as r
import unmatched as u

def match_independently(project,labels,rule):
    """Group both arms by their untouched context. Never create synthetic partner strings."""
    p=r.PAIRS[project]
    def context(key,arm):
        first=p.first if arm==0 else p.second
        if len(key)>1:
            j,=[i for i in range(len(first)) if p.first[i]!=p.second[i]]
            if key[j]==first[j]:return key[:j]+key[j+1:]
        else:
            part=rule[arm]
            a='' if part.startswith('^') else '.*?'
            b='' if part.endswith('$') else '.*'
            pattern='('+a+')'+re.escape(part.strip('^$'))+'('+b+')'
            m=re.fullmatch(pattern,key[0])
            if m:return m.groups()
    groups=defaultdict(dict);excluded=0
    for i,row in enumerate(labels,2):
        for side in (0,1):
            g=context(tuple(row[:len(p.first)]),side)
            if g is not None:
                if side in groups[g]:raise ValueError('duplicate context')
                groups[g][side]=i
                break
        else:excluded+=1
    full=sorted((z[0],z[1]) for z in groups.values() if len(z)==2)
    orphans=sorted(next(iter(z.values())) for z in groups.values() if len(z)==1)
    return full,orphans,excluded

class Lessons(unittest.TestCase):
    def test_all_regenerated(self):
        for path,payload in r.outputs().items():self.assertEqual((r.D/path).read_bytes(),payload)
    def test_independent_pairs_and_signs(self):
        spec=r.rules()
        allpairs=r.read(r.D/'pairs.csv');unmatched=r.read(r.D/'unpaired.csv')
        for s in r.read(r.D/'summary.csv'):
            k=s['id'];col=s['field']
            with (r.C/s['table']).open(newline='') as f:header,*body=csv.reader(f)
            full,gaps,rest=match_independently(k,body,spec.get(k))
            pairs=[x for x in allpairs if x['id']==k]
            self.assertEqual(full,[(int(x['first_row']),int(x['second_row'])) for x in pairs])
            self.assertEqual(gaps,[int(x['row']) for x in unmatched if x['id']==k])
            self.assertEqual(rest,int(s['other_levels']))
            def values(a,b):return tuple(body[i-2][header.index(col)] for i in (a,b))
            lesson,=[values(a,b) for (a,b),x in zip(full,pairs) if x['lesson']=='1']
            for (a,b),x in zip(full,pairs):
                left,right=values(a,b)
                self.assertEqual((left,right),(x['first_value'],x['second_value']))
                if k in {'GH-05','HI-01','HI-02','HI-04','HI-05'}:
                    outcome='same' if (left,right)==lesson else 'different label'
                    self.assertFalse(x['delta'])
                elif k in ('SC-05','HF-05','HC-02') and '-1' in [left,right]:
                    outcome='status'
                    self.assertEqual(x['delta'],'')
                else:
                    difference=Fraction(right)-Fraction(left)
                    self.assertEqual(difference,Fraction(x['delta']))
                    product=difference*(Fraction(lesson[1])-Fraction(lesson[0]))
                    outcome='tie' if not product else 'opposite' if product<0 else 'same'
                self.assertEqual(x['comparison'],outcome)
    def test_grids(self):
        s,p,u0=r.audit()
        self.assertEqual(sum(x['total'] for x in s),4940)
        self.assertEqual(len(p),1529)
        self.assertEqual(Counter(x['id'] for x in u0),{'PH-02':24,'PE-04':6,'HS-04':4})
        self.assertEqual({x['id'] for x in s if x['opposite']},set('AI-01 SC-01 OR-01 PE-01 PE-04 HS-01 RA-05 GH-04 SC-03 OR-04 OR-05'.split()))
        self.assertEqual(Counter(x['comparison'] for x in p),{'same':1140,'tie':299,'status':3,'opposite':84,'different label':3})
        self.assertEqual(sum(x['ties']>0 for x in s),46)
        self.assertEqual(sum(x['matched']==1 for x in s),5)
    def test_sign_boundaries(self):
        self.assertEqual(r.effect('SC-01','difference_days','-1','0'),('1','up'))
        self.assertEqual(r.effect('SC-05','waste_g','-1','-1'),('','status'))
        self.assertEqual(r.effect('HE-01','a','0.001','0.001000')[1],'tie')
        self.assertEqual(r.effect('HI-01','outcome','3/4','hold'),('','3/4 → hold'))
        with self.assertRaises(ValueError):r.effect('AI-01','a','','3')
        with self.assertRaises(ValueError):r.effect('AI-01','a','NaN','3')
    def test_match_boundaries(self):
        self.assertIsNone(r.replacement('10-0','^0-','^2-'))
        self.assertIsNone(r.replacement('x-10','-1$','-2$'))
        self.assertEqual(r.replacement('x offset 0',' offset 0$',' offset -1$'),'x offset -1')
        with self.assertRaises(ValueError):r.replacement('0-0-0-0','-0-','-1-')
        with self.assertRaises(ValueError):r.index([dict(key='1',x='2'),dict(key='1',x='3')],1,'x')
    def test_printed_extremes(self):
        def change(k,a,b):
            rows=r.read(r.C/'labs'/k/'comparison.csv')
            f=next(x['field'] for x in r.read(r.D/'summary.csv') if x['id']==k)
            return Fraction(rows[b-2][f])-Fraction(rows[a-2][f])
        self.assertEqual(change('OR-01',2,3),-16)
        self.assertEqual(change('OR-01',8,9),21)
        self.assertEqual(change('PE-01',56,57),Fraction('-19.895833'))
        self.assertEqual(change('SC-01',15,17),Fraction('0.0575'))
        self.assertEqual(change('OR-04',6,7),8)
    def test_secondary_rebuild(self):
        results=u.tables()
        for name,rows in results.items():
            self.assertEqual((r.D/name).read_bytes(),r.encode(rows))
        absent=r.read(r.D/'unpaired.csv')
        self.assertEqual({x['setting'] for x in results['added.csv']},{x['absent'] for x in absent if x['id']=='PH-02'})
        self.assertEqual(len(results['added.csv']),24)
    def test_lists_from_exact_central_counts(self):
        t=r.read(r.C/'community/tracts.csv')
        n=sum(int(x['B28001_E001']) for x in t)
        a=sum(int(x['B28001_E011']) for x in t)
        b=n-sum(int(x['B28002_E004']) for x in t)
        def order(floor):
            ranks=[]
            for x in t:
                m=int(x['B28001_E001'])
                if m<floor:continue
                d=Fraction(int(x['B28001_E011']),m*a)
                h=Fraction(m-int(x['B28002_E004']),m*b)
                ranks.append((-min(d,h),x['GEO_ID']))
            return [k for _,k in sorted(ranks)]
        self.assertEqual((len(order(1)),len(order(500))),(201,189))
        self.assertEqual([len(set(order(1)[:i])&set(order(500)[:i])) for i in (5,10,20)],[2,6,12])
        self.assertEqual(Counter(x['difference'] for x in u.population()[0]),{-3:9,-4:9,-7:3,-8:6})
    def test_counterfactuals(self):
        a=u.routes()
        self.assertEqual([x['difference'] for x in a],[-3,-3,1,-3,2,2,3,4,5])
        for x in a:self.assertEqual(x['newly_late']-x['recovered'],x['difference'])
        b=u.hours()
        self.assertEqual(len(b),8)
        self.assertEqual(sum(x['choice_changed'] for x in b),2)
        self.assertEqual([x['price_usd_delta'] for x in b],6*[0]+[-240,-240])
        for x in b:self.assertEqual(x['priority_hours_20_fixed'],x['priority_hours_20_optimal'])

class Interface(unittest.TestCase):
    def test_verify_viewer(self):
        import build
        self.assertEqual((r.D/'index.html').read_bytes(),build.create())
    def test_instructor_examples(self):
        lines=[x for x in (r.D/'answers.md').read_text().splitlines() if x.startswith('| [')]
        pairs={(x['id'],x['first_row'],x['second_row']):x for x in r.read(r.D/'pairs.csv')}
        self.assertEqual(len(lines),11)
        for line in lines:
            _,title,first,second,question,_=line.split('|')
            k=title.split('[')[1].split(']')[0]
            for idx,txt in enumerate([first,second]):
                a,b,delta=re.match(r' *(\d+)(?:–| and )(\d+), ([+−0-9.,]+)',txt).groups()
                match=pairs[k,a,b]
                self.assertEqual(Fraction(delta.replace('−','-').replace(',','')),Fraction(match['delta']))
                self.assertEqual(match['comparison'],('same','opposite')[idx])
                self.assertEqual(match['lesson'],str(1-idx))
    def test_count_by_kind(self):
        rows=r.read(r.D/'pairs.csv')
        self.assertEqual(sum(x['comparison']=='same' and x['id'] not in r.LABEL for x in rows),1134)
        self.assertEqual(sum(x['comparison']=='same' and x['id'] in r.LABEL for x in rows),6)

if __name__=='__main__':unittest.main()
