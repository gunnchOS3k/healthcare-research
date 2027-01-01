import unittest,csv,io
import compare as c

class Wording(unittest.TestCase):
    def test_recreate(self):
        for p,v in c.study().items():self.assertEqual((c.D/p).read_bytes(),v.encode())
    def test_original(self):
        values=[c.questions(x) for x in c.original().values()]
        self.assertEqual(sum(len(q.split()) for q,g in values),22)
        self.assertEqual(sum(len(g.split()) for q,g in values if g!='none'),8)
    def test_constructed_examples(self):
        data=c.inputs(c.D/'changes.csv')
        self.assertEqual([x['case'] for x in data],list('abcdefghijklmn'))
        for k,expected in [('exact_text','abcdefghij'),('context','efghijklmn'),('prompts','cdijkl'),('gaps','cijkl'),('letter_prompts','ijkl'),('letter_gaps','ijkl')]:
            self.assertEqual(''.join(x['case'] for x in data if int(x[k])),expected)
    def test_only_declared_field_changes(self):
        seen=c.inputs(c.D/'pairs.csv')
        for e,x,y in zip(c.inputs(c.D/'edits.csv'),seen[::2],seen[1::2]):
            self.assertEqual((x['id'],y['id']),(e['parent'],e['parent']))
            self.assertEqual(x['case'],e['case'])
            self.assertEqual(y['case'],e['case'])
            self.assertEqual([k for k in c.original()['1'] if x[k]!=y[k]],[e['field']])
            self.assertEqual(y[e['field']],e['replacement'])
        self.assertEqual(len(seen),28)
    def test_reverse_direction(self):
        r=c.original()['8'];reverse=dict(r,wording='Does not prevent disorder X')
        self.assertEqual(c.questions(r),c.questions(reverse))
        self.assertNotEqual(c.key(r),c.key(reverse))
    def test_population_unrecorded(self):
        r=c.original()['2']
        self.assertEqual(c.signatures(dict(r,population='A')),c.signatures(dict(r,population='B')))
    def test_other_omissions(self):
        x=c.original()['2']
        self.assertNotEqual(c.key(x),c.key(dict(x,screen='elsewhere')))
        self.assertEqual(c.key(x),c.key(dict(x,proof='')))
        self.assertNotEqual(c.questions(x),c.questions(dict(x,proof='')))
    def test_errors(self):
        r=c.original()['3']
        with self.assertRaises(ValueError):c.questions(dict(r,audience='other'))
        with self.assertRaises(ValueError):c.key(dict(r,wording=' ,'))
        with self.assertRaises(ValueError):c.changed(r,dict(field='proof',replacement=''))
        with self.assertRaises(ValueError):c.changed(r,dict(field='edition',replacement='A'))
    def test_sums(self):
        for row in c.inputs(c.D/'summary.csv'):
            for g,n in [('format',4),('meaning',6),('transfer',4)]:
                self.assertEqual(int(row[g+'_changed'])+int(row[g+'_same']),n)
            self.assertEqual(int(row['content_same']),10-int(row['meaning_changed'])-int(row['transfer_changed']))
if __name__=='__main__':unittest.main()
