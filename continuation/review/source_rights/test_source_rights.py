"""Independent cross-checks and deliberate failures. No stored rows outside the original kits."""
from collections import Counter
from hashlib import sha256
import re
import csv
import io
import unittest
from zipfile import ZipFile

import run
from checks import C,D,census,check_operations,mixed

def table(path):
    with path.open(encoding='utf-8-sig',newline='') as fp:
        return list(csv.DictReader(fp))

def changed(files,k,n,row,field,val):
    name=(k,n)
    t=list(csv.reader(io.StringIO(files[name].decode('utf-8-sig'))))
    t[row][t[0].index(field)]=val
    f=io.StringIO()
    csv.writer(f,lineterminator='\n').writerows(t)
    return {**files,name:f.getvalue().encode()}


class Audit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.evidence={r['id']:r for r in table(D/'evidence.csv')}
        cls.inputs={}
        for k in cls.evidence:
            with ZipFile(C/'labs'/k/'practice.zip') as z:
                for n in z.namelist():
                    if n not in ('START.txt','challenge.md'):
                        cls.inputs[k,n]=z.read(n)

    def test_end_to_end_and_isolated_generators(self):
        output=run.build()
        self.assertEqual(set(output), {'lineage.csv','evidence.csv','shared.csv','controls.csv'})
        for name,contents in output.items():
            self.assertEqual(contents,(D/name).read_bytes())
        control={r['check']:int(r['count']) for r in table(D/'controls.csv')}
        self.assertEqual((control['regenerated_files'],control['projects_with_generator']),(31,24))

    def test_scope_and_review_holds(self):
        t=self.evidence
        self.assertEqual(set(t),{r['id'] for r in table(C.parent/'registry/projects.csv')})
        self.assertEqual(len({r['limitation'] for r in t.values()}),120)
        self.assertTrue(all(r['ethics']=='Human assessment open' and
                            r['intended_use'].endswith('Release held.') for r in t.values()))
        a={r['id'] for r in t.values() if r['source_review']!='fixture'}
        b={r['id'] for r in t.values() if r['decision_context']!='Synthetic exercise'}
        self.assertEqual(a,{'CP-01','CP-02','PH-01','PH-02','PH-03','HQ-01','GH-01','GH-03','GH-04','HP-01'})
        self.assertEqual(b-a,{'GH-05'})
        self.assertFalse(a-b)
        for r in t.values():
            for key in ('source_note','linked_decision','primary_table','supporting_record'):
                self.assertTrue((C/r[key]).is_file())

    def test_review_routes_and_local_links(self):
        text=(D/'README.md').read_text()
        routes={r['human_review_route'] for r in self.evidence.values()}
        self.assertEqual(routes,set('area facility directory survey policy worker sensor user research system terms flow'.split()))
        for topic in routes:
            self.assertIn('| '+topic+' |', text)
        for page in D.glob('*.md'):
            for path in re.findall(r'\]\(([^)]+)\)',page.read_text()):
                if not path.startswith('https://'):
                    self.assertTrue((D/path).is_file(),path)

    def test_members_and_sharing_without_catalog_digests(self):
        links=table(D/'lineage.csv')
        self.assertEqual(len(self.inputs),171)
        self.assertEqual(len(set(self.inputs.values())),163)
        self.assertEqual(len(links),len(self.inputs))
        self.assertEqual({(r['id'],r['member']) for r in links},set(self.inputs))
        for r in links:
            self.assertEqual((C/r['direct_source']).read_bytes(),self.inputs[r['id'],r['member']])
        shared={frozenset('/'.join(k) for k,x in self.inputs.items() if x==v)
                for v,n in Counter(self.inputs.values()).items() if n>1}
        self.assertEqual(shared,{frozenset(r['members'].split('|')) for r in table(D/'shared.csv')})
        self.assertEqual(len(shared),7)
        self.assertIn(frozenset(('PH-01/tracts.csv','CP-01/vehicles.csv','CP-02/tracts.csv')),shared)

    def test_derived_times_and_source_mismatch(self):
        details=check_operations(self.inputs)
        self.assertEqual(list(details.values()),[45,28,16])
        for k,n,col in [('FS-02','releases.csv','departure900'),('HA-01','visits.csv','service'),
                        ('EX-01','arrivals.csv','arrival')]:
            with self.subTest(k=k),self.assertRaises(ValueError):
                check_operations(changed(self.inputs,k,n,1,col,'0'))

    def test_area_and_replicate_controls(self):
        self.assertEqual(census(self.inputs),dict(aligned_tracts=206,empty_tracts=5,replicate_denominator_pairs=16480))
        for k,n,col in [('PH-01','sizes.csv','households'),('PH-02','replicates.csv','Var_Rep80'),
                        ('CP-01','vehicles.csv','B08201_E001'),('PH-01','tracts.csv','lat')]:
            with self.subTest(k=k),self.assertRaises(ValueError):
                census(changed(self.inputs,k,n,1,col,'9999999'))

    def test_no_imputation_or_release_merge(self):
        self.assertEqual(mixed(self.inputs)['facility_measure_pairs'],228)
        for k,n,row,col,val in [('GH-03','indicators.csv',2,'reported_pct','0'),
                               ('GH-03','indicators.csv',1,'reported_pct','50'),
                               ('PH-03','directory.csv',1,'audited_utc','2027-01-01'),
                               ('HQ-01','input.csv',1,'Start Date','07/01/2023')]:
            with self.subTest(col=col), self.assertRaises(ValueError):
                mixed(changed(self.inputs,k,n,row,col,val))

    def test_fail_closed_catalog(self):
        k='CP-01'
        manifest={(r['id'],r['kit_input']):r for r in table(C/'catalog/inputs.csv')}
        reg=next(r for r in table(C/'labs/catalog.csv') if r['id']==k)
        doc=C/'community'/k
        src={name:C/'community'/name for name in ('tracts.csv','vehicles.csv')}
        with ZipFile(C/'labs'/k/'practice.zip') as z:members={n:z.read(n) for n in z.namelist()}
        run.check_kit(k,reg,manifest,doc,src,members)
        for bad in ({**members,'note.txt':b'example'},
                    {n:b for n,b in members.items() if n!='vehicles.csv'},
                    {**members,'vehicles.csv':members['tracts.csv']}):
            with self.assertRaises(ValueError):
                run.check_kit(k,reg,manifest,doc,src,bad)
        manifest[k,'vehicles.csv']['implementation']='community/PH-02'
        with self.assertRaisesRegex(ValueError,'catalog route'):
            run.check_kit(k,reg,manifest,doc,src,members)
        with self.assertRaisesRegex(ValueError,'duplicate'):
            run.index([reg,reg],'id')

    def test_supplement_is_separate(self):
        row=next(r for r in table(C/'review/decisions/cases.csv') if r['project']=='PH-01')
        run.linked('PH-01',row)
        with self.assertRaisesRegex(ValueError,'supplemental version'):
            run.linked('PH-01',{**row,'sha256':sha256(self.inputs['PH-01','tracts.csv']).hexdigest()})
        with self.assertRaisesRegex(ValueError,'supplemental path'):
            run.linked('PH-01',{**row,'source':'review/benefit_overlap'})

if __name__=='__main__':unittest.main()
