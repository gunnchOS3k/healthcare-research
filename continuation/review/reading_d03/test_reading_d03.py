"""Independent set placement, source-margin arithmetic and deterministic rebuild."""
from pathlib import Path
from tempfile import TemporaryDirectory
from itertools import combinations
from decimal import Decimal,ROUND_HALF_UP
import csv,importlib.util,unittest

BASE=Path(__file__).resolve().parent
def rows(path):
    with (BASE/path).open(newline='') as f:
        return list(csv.DictReader(f))
def output(name):
    return rows('results/'+name+'.csv')
def counts(r):
    return tuple(int(r[k]) for k in ['calls','network','offer','in_person'])
def combine(group):
    return tuple(map(sum,zip(*map(counts,group))))

class VerifyD03(unittest.TestCase):
    def test_margins_by_plan_and_scenario(self):
        # Separately read plan totals from Tables 1-13. The detail file records each profile.
        totals=[(20,7,3,1),(26,6,2,2),(20,10,7,6),(44,18,8,5),(20,9,3,2),(20,9,3,2),
                (60,17,8,4),(20,7,1,0),(20,4,2,1),(22,8,3,1),(40,10,3,2),(24,9,0,0),(60,30,13,6)]
        detail=rows('ny_detail.csv')
        self.assertEqual(len(detail),36)
        self.assertEqual(len({(r['table'],r['city'],r['profile']) for r in detail}),36)
        for i,t in enumerate(totals,1):
            self.assertEqual(combine([r for r in detail if int(r['table'])==i]),t)
        pub=rows('ny_summary.csv')
        self.assertEqual(combine(pub[1:3]),counts(pub[0]))
        self.assertEqual(combine(pub[3:]),counts(pub[0]))
        groups={'all':[(396,143,56,33),(396,144,56,32)],
                'A':[(240,79,35,22),(246,82,37,23)],
                'B':[(156,64,21,11),(150,62,19,9)],
                'Rochester':[(20,8,3,3),(20,9,3,2)],
                'flag_required':[(356,131,51,29)]*2}
        for r in pub[3:6]:
            groups[r['unit']]=[counts(r)]*2
        measures=['calls','network','offer','in_person']
        expected={(k,field):(a,b,b-a) for k,margins in groups.items()
                  for field,(a,b) in zip(measures,zip(*margins))}
        for r in output('reconciliation'):
            self.assertEqual(expected.pop((r['unit'],r['field'])),
                             tuple(int(r[k]) for k in ['summary_basis','detail_basis','detail_minus_summary']))
        self.assertFalse(expected)
        decisions=set()
        for r in output('offers'):
            k=(r['unit'],r['source'],r['endpoint'])
            self.assertNotIn(k,decisions)
            decisions.add(k)
            n,c,y,f=groups[k[0]][['summary','detail'].index(k[1])]
            o=y if k[2]=='offer' else f
            self.assertEqual((n,c,o,n-o),tuple(int(r[z]) for z in ['calls','network','with_offer','without_offer']))
            # Exhaust every nonnegative 2 x 2 joint table compatible with the reported margins.
            candidates=[]
            for missing in range(c+1):
                both=c-missing
                only_offer=o-both
                neither=n-c-only_offer
                if min(both,only_offer,neither)>=0:
                    candidates.append(missing)
                    if only_offer==0:
                        self.assertEqual(missing,int(r['confirmed_without_if_nested']))
            self.assertEqual((min(candidates),max(candidates)),tuple(int(r[z]) for z in
                              ['confirmed_without_low','confirmed_without_high']))
        self.assertEqual(len(decisions),32)
    def test_paired_placements(self):
        codes={r['page']:r for r in rows('../../community/codes.csv')}
        places={r['page']:r['region'] for r in rows('../../community/directory.csv')}
        observed=set()
        for r in output('paired'):
            k=int(r['assumed_usable'])
            key=(r['region'],r['coding'],r['required'],k)
            self.assertNotIn(key,observed)
            observed.add(key)
            fields=set(r['required'].split('+'))
            p=[z for z in codes if key[0]=='all' or key[0]==places[z]]
            self.assertEqual(len(p),int(r['pages']))
            clear={z:{f for f,v in codes[z].items() if v=='1' or
                           (v=='?' and key[1]=='generous')} for z in p}
            pre={z for z in p if fields<=clear[z]}
            post={z for z in p if fields<=clear[z]|{'language'}}
            self.assertEqual((len(pre),len(post)),(int(r['documented_before']),int(r['documented_after'])))
            outcomes=[]
            for usable in combinations(p,k):
                a=len(pre.intersection(usable))
                b=len(post.intersection(usable))
                outcomes.append((a,b,b-a))
            for tag,values in zip(['before','after','added'],zip(*outcomes)):
                self.assertEqual((min(values),max(values)),(int(r[tag+'_low']),int(r[tag+'_high'])))
        self.assertEqual(len(observed),182)
    def test_contact_threshold(self):
        actual=output('repair')
        self.assertEqual(len(actual),4)
        for r in actual:
            y=56 if r['endpoint']=='offer' else (33 if r['source']=='summary' else 32)
            attainable={y+s for s in range(94)}
            self.assertLess(2*max(attainable),396)
            self.assertEqual(tuple(int(r[x]) for x in ['original','ceiling','half','still_needed']),
                             (y,max(attainable),198,198-max(attainable)))
    def test_printed_denominators(self):
        a,b,*counts=output('lead')
        for r,p,q in [(a,43,101),(b,13,77)]:
            def pct(x):
                return (Decimal(x*100)/q).quantize(Decimal(1),rounding=ROUND_HALF_UP)
            self.assertEqual(pct(p),int(r['reconstructed']))
            self.assertEqual([x for x in range(q+1) if pct(x)==int(r['printed'])],
                             list(map(int,r['compatible_numerators'].split())))
        self.assertEqual([int(r['reconstructed'])-int(r['printed']) for r in counts],[-3,1,0])
    def test_rebuild(self):
        spec=importlib.util.spec_from_file_location('private_d03',BASE/'check_d03.py')
        study=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(study)
        with TemporaryDirectory(dir=BASE) as td:
            dest=Path(td)
            study.save(dest)
            tables=lambda root:{p.name:p.read_bytes() for p in root.glob('*.csv')}
            self.assertEqual(tables(dest),tables(BASE/'results'))
        self.assertEqual([(r['rows'],r['differences']) for r in output('controls')],[('12','0'),('128','0')])

if __name__=='__main__':
    unittest.main()
