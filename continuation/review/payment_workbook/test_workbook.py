"""Offline reader checks for the saved VC-01 supplement. No dependency on the builder."""
import csv
import re
from decimal import Decimal as D
from itertools import product
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET
from zipfile import ZipFile

BASE = Path(__file__).resolve().parent
ORIGINAL = BASE.parents[2] / 'projects/VC-01'
X = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
C = '{http://schemas.openxmlformats.org/drawingml/2006/chart}'
A = '{http://schemas.openxmlformats.org/drawingml/2006/main}'

def rows(filename):
    with (ORIGINAL/filename).open(newline='',encoding='utf-8') as f:
        return list(csv.DictReader(f))

def key(record):
    return (record['plan'], *(int(record[name]) for name in ['lag','share_pct','outside_pct']))

class Verification(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.months = [tuple(map(int,row.values())) for row in rows('months.csv')]
        cls.source = rows('results/summary.csv')
        cls.cash = rows('results/cash.csv')
        path, = list((BASE/'outputs').glob('*/VC-01.xlsx'))
        with ZipFile(path) as z:
            cls.parts = {n:ET.fromstring(z.read(n)) for n in z.namelist() if n.endswith(('.xml','.rels'))}
        cls.summary, cls.calendar, cls.terms = [
            {c.get('r'): c for c in cls.parts[f'xl/worksheets/sheet{i}.xml'].iter(X+'c')}
            for i in [1,2,3]]

    @staticmethod
    def val(sheet,address):
        return D(sheet[address].findtext(X+'v'))

    def test_preserved_inputs_and_controls(self):
        starter = rows('starter.csv')
        self.assertEqual(208,sum(s.startswith('=') for row in starter for s in row.values()))
        self.assertEqual([int(starter[0][name]) for name in ('linked_lag','share_pct','outside_pct','opening_cash')],
                         [self.val(self.terms, f'C{j}') for j in range(8,12)])
        self.assertEqual([tuple(self.val(self.terms, f'{c}{i}') for c in 'BCDEF') for i in range(22,34)],self.months)
        self.assertEqual([self.val(self.terms, f'G{i}') for i in range(8,17)],
                         [140,14,10,D('.9'),D('1.04'),D('.96'),6000,75,1])
        terms = self.parts['xl/worksheets/sheet3.xml']
        self.assertEqual({v.get('sqref'):v.findtext(X+'formula1') for v in terms.iter(X+'dataValidation')},
                         {'C8':'"0,1,3"','C9':'"0,50,100"','C10':'"80,100,120"','C11':'0'})

    def test_universe_and_all_original_cash_identities(self):
        expected = {('visit',1,0,100)} | set(product(['linked'],[0,1,3],[0,50,100],[80,100,120]))
        self.assertEqual(len(self.source),len(expected))
        self.assertEqual({key(r) for r in self.source},expected)
        self.assertEqual(len(self.cash),16*len(expected))
        for r in self.source:
            periods=[row for row in self.cash if key(row)==key(r)]
            self.assertEqual([int(a['month']) for a in periods],list(range(1,17)))
            ordinary=cost=cumulative=D(0)
            for m in periods:
                cumulative+=D(m['net_earned'])
                ordinary+=D(m['ordinary'])
                cost+=D(m['cost'])
                self.assertEqual(D(30000)+cumulative,D(m['pending'])+D(m['closing']))
            self.assertEqual((ordinary,cost,cumulative),tuple(D(r[k]) for k in ['ordinary','cost','margin']))
            self.assertEqual(D(periods[-1]['pending']),0)
            self.assertEqual(cumulative+D(30000),D(r['close16']))

    def test_saved_summary_and_flow(self):
        for col,case in [('C',('visit',1,0,100)),('D',('linked',3,50,100))]:
            ref, = [r for r in self.source if key(r)==case]
            for j,name in enumerate(list(ref)[4:],8):
                value=self.val(self.summary,col+str(j))
                self.assertEqual(self.summary[col+str(j)].findtext(X+'f'),f'Calendar!{col}{j+44}')
                if j==13:
                    self.assertAlmostEqual(value*100,D(ref[name]),places=6)
                else:
                    self.assertEqual(value,D(ref[name]))
            for i,row in enumerate([r for r in self.cash if key(r)==case],27):
                closed,pending=('F','I') if col=='C' else ('G','J')
                self.assertEqual(self.val(self.summary,closed+str(i)),D(row['closing']))
                self.assertEqual(self.val(self.summary,pending+str(i)),D(row['pending']))
        for i in range(27,43):
            self.assertEqual(self.val(self.summary,f'H{i}'),self.val(self.summary,f'G{i}')-self.val(self.summary,f'F{i}'))

    def test_direct_annual_and_timing_arithmetic(self):
        # Compute by aggregating member-months above and below cutoff and counting only paid service months.
        total=sum(m for _,m,*_ in self.months)
        higher=sum(m for _,m,_,process,_ in self.months if process>=90)
        bonus=D(10*total-sum(r[-1] for r in self.months))/2
        annual=D(14)*(D('.96')*total+D('.08')*higher)
        costs=12*6000+75*sum(r[2] for r in self.months)
        unpaid=sum(D(14)*r[1]*D('1.04' if r[3]>=90 else '0.96') for r in self.months[9:])+bonus
        self.assertEqual(annual+bonus-costs,self.val(self.summary,'D12'))
        self.assertEqual(unpaid,self.val(self.summary,'D15'))
        self.assertEqual(annual+bonus+30000-costs-unpaid,self.val(self.summary,'D14'))
        self.assertEqual(bonus,self.val(self.calendar,'N19'))
        self.assertEqual(bonus,self.val(self.calendar,'R28'))
        self.assertEqual(sum(self.val(self.calendar,c+'28') for c in 'CDEFGHIJKLMNOPQ'),0)

    def test_native_series_and_saved_points(self):
        chart, = [doc for name,doc in self.parts.items() if '/charts/chart' in name]
        series = list(chart.iter(C+'ser'))
        self.assertEqual(len(series),2)
        self.assertIsNone(chart.find('.//'+C+'catAx/'+C+'majorGridlines'))
        for sr,col,swatch,dash in zip(series,'CD',['233B50','336B87'],['dash','solid']):
            self.assertEqual([node.text for node in sr.iter(C+'f')],
                             ["'Summary'!$B$27:$B$38",f"'Summary'!${col}$27:${col}$38"])
            stroke=sr.find('.//'+A+'ln')
            self.assertEqual(stroke.find('.//'+A+'srgbClr').get('val'),swatch)
            self.assertEqual(stroke.find(A+'prstDash').get('val'),dash)
            self.assertEqual([v.text for v in sr.find('.//'+C+'strCache').iter(C+'v')],[f'M{i}' for i in range(1,13)])
            self.assertEqual([D(v.text) for v in sr.find('.//'+C+'numCache').iter(C+'v')],
                             [self.val(self.summary,f'{col}{i}') for i in range(27,39)])

    def test_lesson_and_local_links(self):
        for name in ['README.md','practice.md','answers.md']:
            for rel in re.findall(r'\]\(([^)]+)\)',(BASE/name).read_text()):
                self.assertTrue((BASE/rel).is_file(), rel)
        answer = (BASE/'answers.md').read_text()
        for case in [(3,50,100),(1,50,100),(3,50,120)]:
            ref, = [r for r in self.source if key(r)==('linked',*case)]
            fmt = lambda x: ('−' if D(x)<0 else '')+f'${abs(D(x)):,.2f}'
            values = [fmt(ref['margin']),fmt(ref['close12']),ref['low_month'],fmt(ref['low_cash']),fmt(ref['close16'])]
            self.assertIn('| '+' | '.join(values)+' |',answer)

    def test_local_package_integrity(self):
        book=self.parts['xl/workbook.xml']
        self.assertEqual([s.get('name') for s in book.iter(X+'sheet')],['Summary','Calendar','Terms'])
        self.assertEqual(book.find(X+'calcPr').get('calcMode'),'autoNoTable')
        for doc in self.parts.values():
            self.assertFalse(any(r.get('TargetMode')=='External' for r in doc.iter()))
        for sheet in (self.summary,self.calendar,self.terms):
            for a,cell in sheet.items():
                self.assertNotEqual('e',cell.get('t'),a)
                if cell.find(X+'f') is not None:
                    self.assertIsNotNone(cell.findtext(X+'v'),a)
        pane=next(self.parts['xl/worksheets/sheet2.xml'].iter(X+'pane'))
        self.assertEqual((pane.get('topLeftCell'),pane.get('state')),('C6','frozen'))

if __name__=='__main__':
    unittest.main()
