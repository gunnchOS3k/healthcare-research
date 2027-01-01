"""Private instructor checks for eight offline learning packets."""
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_STORED
from unittest import TestCase
from hashlib import sha256
import importlib.util
import re

HOME=Path(__file__).resolve().parent
EXERCISES={
    'access_outreach':'PH-04 CP-03 HE-05',
    'navigation_checks':'PH-05 PE-03 PE-05',
    'care_coordination':'SP-03 SP-05 EX-04',
    'policy_endpoints':'GH-04 HP-01 HP-04',
    'procurement':'SC-02 SC-03 SC-04',
    'retention_training':'GH-05 HE-01',
    'travel_access':'PH-01',
    'protected_service':'HF-05'
}


def module(name):
    spec=importlib.util.spec_from_file_location('applied_guides_'+name,HOME/(name+'.py'))
    obj=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj


build,replay=module('build'),module('replay')


class Packets(TestCase):
    def test_unchanged_source_data(self):
        self.assertEqual(set(EXERCISES),{p.stem for p in HOME.glob('*.zip')})
        self.assertEqual(EXERCISES.keys(),replay.METHODS.keys())
        self.assertEqual(EXERCISES.keys(),build.pinned('protocols.sha256').keys())
        count=0
        for name,source in build.pinned('raw.sha256').items():
            with ZipFile(source) as raw, ZipFile(HOME/(name+'.zip')) as z:
                self.assertIsNone(z.testzip())
                allowed=['START.md','design.md','lesson.md','files.sha256']
                for path in raw.namelist():
                    allowed.append('inputs/'+path)
                    self.assertEqual(z.read('inputs/'+path),raw.read(path))
                    self.assertIn(Path(path).name.encode(),z.read('design.md'))
                    self.assertIn(('inputs/'+path).encode(),z.read('START.md'))
                    count+=1
                self.assertEqual(sorted(allowed),z.namelist())
                listed=set()
                for line in z.read('files.sha256').decode().splitlines():
                    h,path=line.split(maxsplit=1)
                    self.assertNotIn(path,listed)
                    listed.add(path)
                    self.assertEqual(sha256(z.read(path)).hexdigest(),h)
                self.assertEqual(listed,set(allowed)-{'files.sha256'})
        self.assertEqual(count,32)

    def test_seven_stages_per_exercise(self):
        projects=set()
        for name,codes in EXERCISES.items():
            with ZipFile(HOME/(name+'.zip')) as z:
                start=z.read('START.md').decode()
                self.assertIn(build.VERSION,start)
                self.assertIn('No redistribution rights',start)
                guide=z.read('lesson.md').decode()
                rules=z.read('design.md').decode()
                self.assertEqual(re.findall(r'^## ([A-Z]{2}-\d\d)',guide,re.M),codes.split())
                for section in re.split('^## ',guide,flags=re.M)[1:]:
                    self.assertEqual(re.findall(r'^(\d+)\. \S',section,re.M),list('1234567'))
                for project in codes.split()+(['RA-03'] if name=='protected_service' else []):
                    self.assertNotIn(project,projects)
                    projects.add(project)
                    for doc in [start,guide,rules]:
                        self.assertIn(project,doc)
        self.assertEqual(len(projects),20)

    def test_member_safety_and_leakage(self):
        for name in EXERCISES:
            with ZipFile(HOME/(name+'.zip')) as z:
                for entry in z.infolist():
                    self.assertEqual(entry.date_time,(2027,1,1,0,0,0))
                    self.assertEqual(entry.compress_type,ZIP_STORED)
                    self.assertEqual(entry.external_attr>>16,0o100644)
                    p=PurePosixPath(entry.filename)
                    self.assertFalse(p.is_absolute())
                    self.assertNotIn('..',p.parts)
                    text=z.read(entry).decode()
                    self.assertNotRegex(text,r'(?i)https?:|www\.|mailto:|\.py\b|/Users/|\]\(|\.\./|answer key|solutions?/|results/|comparison\.csv')
                    if p.suffix=='.md':
                        self.assertNotRegex(text,r'(?i)92\.050691|94\.162826|10,?137|nine versus eight|seven vs eight|0\.7500|0\.5000|137 slots|65 slots|−72|\$51\.00|105 minutes|160 minutes|792→724')

    def test_distinct_assumptions(self):
        for name,required in {
            'navigation_checks':('Tuesday 09:00','No real appointment'),
            'policy_endpoints':('simplified teaching assumptions','No current policy'),
            'retention_training':('assessment','held slot','reassessment'),
            'protected_service':('own ceiling','paid separately','No weight'),
            'travel_access':('No linkage','continuous ranges','ACS','Michigan City Transit')
        }.items():
            with ZipFile(HOME/(name+'.zip')) as z:
                for term in required:
                    self.assertIn(term,z.read('design.md').decode())

    def test_rebuild_and_no_overwrite(self):
        with TemporaryDirectory(dir=HOME) as temp:
            dest=Path(temp)
            blobs=build.write(dest)
            self.assertEqual(len(blobs),9)
            for file in blobs:
                self.assertEqual((dest/file).read_bytes(),(HOME/file).read_bytes())
            with self.assertRaises(FileExistsError):
                build.write(dest)

    def test_access_outreach(self):
        self.assertEqual(replay.evaluate('access_outreach'),3)

    def test_navigation_checks(self):
        self.assertEqual(replay.evaluate('navigation_checks'),3)

    def test_care_coordination(self):
        self.assertEqual(replay.evaluate('care_coordination'),3)

    def test_policy_endpoints(self):
        self.assertEqual(replay.evaluate('policy_endpoints'),3)

    def test_procurement(self):
        self.assertEqual(replay.evaluate('procurement'),3)

    def test_retention_training(self):
        self.assertEqual(replay.evaluate('retention_training'),2)

    def test_travel_access(self):
        self.assertEqual(replay.evaluate('travel_access'),1)

    def test_protected_service(self):
        self.assertEqual(replay.evaluate('protected_service'),1)
