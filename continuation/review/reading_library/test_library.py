"""Offline cross-checks of bibliographic identity, not article validity."""
from collections import Counter
import csv
from pathlib import Path
import re
from subprocess import run
import sys
from tempfile import TemporaryDirectory
import unittest

import verify as catalog

HOME=Path(__file__).resolve().parent


class Library(unittest.TestCase):
    def setUp(self):
        with (HOME/'library.csv').open(encoding='utf-8',newline='') as f:
            self.rows=list(csv.DictReader(f))
        self.bykey={r['key']:r for r in self.rows}

    def test_reconcile_and_access(self):
        self.assertEqual(catalog.check(self.rows),(50,55))
        self.assertEqual(len(self.bykey),12)
        self.assertEqual(Counter(r['role'] for r in self.rows),{'lead':4,'comparator':7,'watch':1})
        self.assertEqual(Counter(r['access'] for r in self.rows)['abstract'],4)
        for r in self.rows:
            self.assertTrue(all(r[k] for k in ('metadata_url','evidence_url','access','locator','application',
                                              'rights','notice_status','withheld')))
            self.assertEqual(r['reviewed_utc'],'2027-01-01')
            self.assertTrue(all(r[k].startswith('https://') for k in ('metadata_url','evidence_url')))
        self.assertEqual(self.bykey['ZhanCapacity2026']['access'],'metadata_only')

    def test_primary_source_tuples(self):
        # Second compact transcription from the seven NLM citation headers.
        expected={
            '18387699':('PMC7252622','10.1016/j.annemergmed.2007.12.011',7),
            '19716629':('PMC2800127','10.1016/j.annemergmed.2009.06.006',17),
            '41048154':('PMC13386445','10.1080/08959420.2025.2568439',5),
            '41135583':('PMC12552068','10.1055/a-2701-5819',10),
            '37406674':('PMC10322225','10.1055/s-0043-1768995',4),
            '37036406':('PMC10427069','10.1097/CORR.0000000000002643',6),
            '35340826':('PMC8939402','10.1007/s10479-022-04645-z',4)}
        self.assertEqual(expected,{r['pmid']:(r['pmcid'],r['doi'],len(r['authors'].split(' and ')))
                                  for r in self.rows if r['pmid']})
        self.assertEqual([r['doi'] for r in self.rows if not r['pmid']],
                         ['10.23055/ijietap.2021.28.1.6365','10.1007/s00291-024-00788-6',
                          '10.1016/j.tre.2019.05.016','','10.1016/j.cor.2025.107368'])
        self.assertEqual(self.bykey['IserBlocking2008']['provisional_doi'],'10.1109/WSC.2008.4736243')
        self.assertEqual(self.bykey['AdelhuetteReturns2025']['year'],'2025')
        self.assertEqual(self.bykey['AdelhuetteReturns2025']['online_date'],'2024-09-10')

    def test_normalized_duplicates(self):
        for field,dirty in [('doi','https://doi.org/10.1016/J.ANNEMERGMED.2007.12.011'),
                            ('pmid','18387699'),('title',self.rows[0]['title'].upper()+'.')]:
            rows=[dict(r) for r in self.rows]
            rows[1][field]=dirty
            with self.assertRaises(ValueError):
                catalog.check(rows)
        rows=[dict(r) for r in self.rows]
        rows[0]['pmcid']='PMC9999999'
        with self.assertRaisesRegex(ValueError,'Lead identity'):
            catalog.check(rows)

    def test_parse_bibtex_views(self):
        for name,roles in [('library',('lead','comparator')),('comparators',('comparator',)),('watch',('watch',))]:
            b=(HOME/(name+'.bib')).read_text(encoding='ascii')
            entries=re.findall(r'^@(\w+)\{(\w+),\n(.*?)^\}$',b,re.S|re.M)
            self.assertEqual([key for _,key,_ in entries],[r['key'] for r in self.rows if r['role'] in roles])
            self.assertNotIn('4736243',b)
            for typ,key,body in entries:
                r=self.bykey[key]
                self.assertEqual(typ,r['type'])
                fields={}
                for line in body.splitlines():
                    m=re.fullmatch(r'  (\w+)\s+= \{(.+)\},',line)
                    self.assertIsNotNone(m)
                    k,text=m.groups()
                    self.assertEqual(text.count('{'),text.count('}'))
                    self.assertNotIn(k,fields)
                    fields[k]=text.replace(r'\&','&').replace(r'{\"u}','ü')
                self.assertEqual(fields['title'],'{'+r['title']+'}')
                self.assertEqual(fields['author'],r['authors'])
                self.assertEqual(fields.get('journal',fields.get('booktitle')),r['venue'])
                for k,column in [('doi','doi'),('pmcid','pmcid'),('pmid','pmid'),('eid','article_number'),
                                 ('year','year'),('volume','volume'),('number','issue')]:
                    self.assertEqual(fields.get(k,''),r[column])
                self.assertEqual(fields.get('pages','').replace('--','-'),r['pages'])
                self.assertNotIn('abstract',fields)
                if key=='leadD02pm41048154':
                    self.assertFalse({'number','volume','pages'} & fields.keys())
                if typ=='inproceedings':
                    self.assertEqual(fields['pages'],'1601--1608')
                    self.assertNotIn('doi',fields)

    def test_rebuild(self):
        with TemporaryDirectory(dir=HOME) as tmp:
            folder=Path(tmp)/'exports'
            run([sys.executable,'-B',str(HOME/'verify.py'),'--new',str(folder)],check=True,capture_output=True)
            self.assertEqual({p.name:p.read_bytes() for p in folder.iterdir()},
                             {p.name:p.read_bytes() for p in HOME.glob('*.bib')})


if __name__=='__main__':
    unittest.main()
