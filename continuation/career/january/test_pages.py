from pathlib import Path
import unittest,hashlib,csv
D=Path(__file__).resolve().parent
class Sheets(unittest.TestCase):
    def test_file_digest(self):
        for line in (D/'proof.sha256').read_text().splitlines():
            h,name=line.split('  ')
            self.assertEqual(hashlib.sha256((D/name).read_bytes()).hexdigest(),h)
        self.assertTrue((D/'output/pdf/January-fellowships.pdf').read_bytes().startswith(b'%PDF'))
    def test_program_pair(self):
        c={r['id']:r for r in csv.DictReader((D/'../next_cycle/programs.csv').read_text().splitlines())}
        self.assertEqual([k for k in c if c[k]['deadline']=='2027-01-29'],['CH','LH'])
        self.assertEqual([c[k]['time_et'] for k in ('CH','LH')],['23:59',''])
        self.assertIn('under 800 words',(D/'README.md').read_text())
        for name in ['README.md','print_guide.py']:
            for k in ('CH','LH'):self.assertIn(c[k]['source'],(D/name).read_text())
