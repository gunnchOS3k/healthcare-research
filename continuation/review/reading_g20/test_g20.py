"""Independent checks from project report §5.2 and published course results."""
import csv
from collections import Counter
from fractions import Fraction
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations,product
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

ROOT=Path(__file__).resolve().parent
spec=spec_from_file_location('reading_g20_compute',ROOT/'compute.py')
calc=module_from_spec(spec)
spec.loader.exec_module(calc)

def read(name):
    with (ROOT/'results'/(name+'.csv')).open(newline='') as f:
        return list(csv.DictReader(f))

# Separate transcription of successful counts and scopes from the STARS
# project report, section 5.2, in report order rather than figure order.
REPORT=[(16,17),(3,8),(9,9),(10,10),(1,1),(4,5),(1,8),(5,5)]

class ExternalChecks(unittest.TestCase):
    def test_scope_identity_and_rounded_percentages(self):
        pairs=calc.load()
        self.assertEqual(Counter(pairs),Counter(REPORT))
        # Table 4 and Figure 3 display the partial rates to at most one decimal.
        self.assertEqual([calc.pct(Fraction(a,b),'0.1') for a,b in pairs if a!=b],
                         ['94.1','80.0','37.5','12.5'])
        tab={r['metric']:r for r in read('heather')}
        self.assertEqual([r['percent'] for r in tab.values()],['50.00','100.00','77.78'])
        self.assertEqual((tab['items_pooled']['numerator'],tab['items_pooled']['denominator']),('49','63'))

    def test_all_assignments_without_independence(self):
        # Any designated subset of size k could be the required one. Enumerate
        # subsets per study and combine only the possible pass/fail statuses.
        for d in read('requirements'):
            k=int(d['required'])
            choices=[]
            for successes,total in REPORT:
                if total>=k:
                    flags=[1]*successes+[0]*(total-successes)
                    choices.append([int(all(group)) for group in combinations(flags,k)])
            statuses={sum(v) for v in product(*(set(x) for x in choices))}
            self.assertEqual(statuses,set(range(int(d['guaranteed']),int(d['possible'])+1)))
            self.assertEqual(statuses, set(range(3,7)) if k==2 else set(range(4,9)))
            self.assertEqual(len(choices),int(d['eligible']))
            self.assertEqual(8-len(choices),int(d['outside_scope']))
            self.assertEqual(sum(map(sum,choices)),int(d['successful_sets']))
            self.assertEqual(sum(map(len,choices)),int(d['total_sets']))
            self.assertEqual(sum(Fraction(sum(c),len(c)) for c in choices)/len(choices),
                             Fraction(d['equal_study_fraction']))
            self.assertEqual(Fraction(sum(map(sum,choices)),sum(map(len,choices))),
                             Fraction(d['each_set_fraction']))

    def test_ties_and_empty_eligibility(self):
        with self.assertRaises(ValueError):
            calc.selection([(1,1),(0,1)],2)
        r=calc.selection([(1,2),(2,2),(0,2)],2)
        self.assertEqual((r['guaranteed'],r['possible'],r['equal_study_fraction']),(1,1,'1/3'))

    def test_course_selection_and_contact(self):
        # Check against independent narrative counts and cases 10 and 19.
        clinical={r['metric']:(int(r['numerator']),int(r['denominator'])) for r in read('seibold')}
        self.assertEqual(clinical['included_from_search'],(11,57))
        self.assertEqual([clinical[k] for k in ('full','partial','unsuccessful')],[(6,11),(2,11),(3,11)])
        self.assertEqual(clinical['full_or_partial'],(8,11))
        self.assertEqual(clinical['queried_during_rebuild'],(9,11))
        self.assertEqual(clinical['full_and_no_followup_query'],(2,11))
        self.assertEqual(clinical['full_and_query'],(4,11))

    def test_all_rebuilt(self):
        with TemporaryDirectory() as name:
            calc.build(Path(name))
            content=lambda p:{f.name:f.read_bytes() for f in p.glob('*.csv')}
            self.assertEqual(content(ROOT/'results'),content(Path(name)))

if __name__=='__main__':
    unittest.main()
