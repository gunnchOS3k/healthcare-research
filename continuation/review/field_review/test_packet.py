import unittest,zipfile,csv,json,io,tempfile
from decimal import Decimal
from collections import Counter
from packet import build,D
from pathlib import Path
class Exercise(unittest.TestCase):
    def test_independent_values(self):
        with tempfile.TemporaryDirectory() as d:
            target=Path(d)/'exercise.zip'
            build(target)
            self.assertEqual(target.read_bytes(),(D/'Checklist-practice.zip').read_bytes())
            with zipfile.ZipFile(target) as z:
                self.assertEqual(set(z.namelist()),{'Start.md','development.csv','challenge.csv','inventory.csv'})
                def read(name):
                    return list(csv.DictReader(io.StringIO(z.read(name+'.csv').decode())))
                master=read('inventory')
                self.assertEqual(len(set(q['call'] for q in master)),123)
                for phase in ('development','challenge'):
                    tally=Counter()
                    values=read(phase)
                    self.assertEqual(set(values[0]),set('call path row field source observed source_type observed_type'.split()))
                    self.assertEqual({q['call'] for q in values},{q['call'] for q in master if q['phase']==phase and q['gate']=='comparable'})
                    for q in values:
                        v,w=[json.loads(q[k],parse_float=Decimal) for k in ('source','observed')]
                        ok=(q['observed_type'] in {'int','float','Decimal'} and Decimal(v)==w) if q['source_type']=='Decimal' else (q['source_type']==q['observed_type'] and v==w)
                        if not ok:tally[q['call']]+=1
                    expected={f'Q{i:03d}':int(q['different']) for i,q in enumerate(csv.DictReader(io.StringIO((D/'results/inventory.csv').read_text())),1) if q['phase']==phase and int(q['different'])}
                    self.assertEqual(dict(tally),expected)
