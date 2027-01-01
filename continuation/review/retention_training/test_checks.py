from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from zipfile import ZipFile
from controls import HERE,PACKET,load,prior_workforce,prior_teaching
from independent import workforce,teaching,resolve
from retention import window
from teaching import schedules
from run import build


class Checks(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cohorts,cls.tasks=load()
        cls.decisions={(row['shared'],row['budget'],row['priority']):row for row in schedules(cls.tasks)['training']}

    def test_prior(self):
        self.assertEqual(prior_workforce(self.cohorts)['lab_rows'],5)
        self.assertEqual([x['original_rows'] for x in prior_teaching(self.tasks)],[24,88,4])

    def test_held(self):
        for i in (2,3,4):
            with self.assertRaises(ValueError):
                window(self.cohorts[0],self.cohorts[i],0,0)
        for k,r in [(-1,0),(1,6),(1,1.5)]:
            with self.assertRaises(ValueError):
                window(self.cohorts[0],self.cohorts[1],k,r)

    def test_threshold(self):
        x,s=self.cohorts[0],self.cohorts[-1]
        for cap,r,high,order in [(9,0,'-0.7500','lower'),(10,0,'0.5000','unresolved'),(10,1,'-0.5000','lower')]:
            a,_=window(x,s,cap,r)
            self.assertEqual((a['gap_high_pp'],a['order'],a['equal_possible']),(high,order,0))

    def test_exact_equality(self):
        x,y=self.cohorts[:2]
        a,_=window(x,y,0,3)
        self.assertEqual((a['order'],a['equal_possible'],a['min_x_verified']),('unresolved',1,4))
        self.assertEqual(window(x,y,3,5)[0]['min_x_verified'],'impossible')

    def test_enumerate(self):
        self.assertEqual(workforce()[0],204)
        self.assertEqual(teaching(),(192,156,210))

    def test_first_full_coverage(self):
        for overlap,threshold in ((0,38),(1,30)):
            for policy in ('coverage','exam'):
                expected=2 if overlap and policy=='exam' else 1
                self.assertEqual(self.decisions[overlap,threshold-1,policy]['incomplete'],expected)
                plan=self.decisions[overlap,threshold,policy]
                self.assertEqual((plan['incomplete'],plan['participants']),(0,38))

    def test_priorities(self):
        for rule,gaps,exam in [('coverage',1,1),('exam',2,0)]:
            p=self.decisions[1,22,rule]
            self.assertEqual((p['incomplete'],p['exam_only']),(gaps,exam))
        self.assertEqual(self.decisions[0,30,'coverage']['tied'],2)

    def test_cards(self):
        self.assertEqual(resolve('practice'),([('B','10','east'),('D','13','west')],['E'],[('F',16),('A',17)]))
        self.assertEqual(resolve('assessment'),([('Q','10','east'),('R','11','west'),('U','15','west')],
                                               ['T'],[('V',17),('P',18)]))

    def test_archive(self):
        with ZipFile(HERE/'results/practice.zip') as packet:
            self.assertEqual(sorted(packet.namelist()),sorted(['GH-05/workforce.csv','HE-01/tasks.csv',
                             'HE-01/requests.csv','HE-01/slots.csv','HE-01/visits.csv']))
            for name,path in PACKET.items():
                self.assertEqual(packet.read(name),path.read_bytes())

    def test_clean_rebuild(self):
        original=HERE/'results'
        with TemporaryDirectory(dir=HERE) as temp:
            new=Path(temp)/'results'
            build(new)
            self.assertEqual({p.name:p.read_bytes() for p in original.iterdir()},
                             {p.name:p.read_bytes() for p in new.iterdir()})
