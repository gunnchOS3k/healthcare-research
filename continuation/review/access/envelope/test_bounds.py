import csv
from itertools import combinations_with_replacement as pairs,product
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from fractions import Fraction
import run


class Bounds(TestCase):
    def test_all_small_boxes(self):
        checked=0
        for box in product(list(pairs(range(1,4),2)),*([list(pairs(range(4),2))]*3)):
            pts=[(x,Fraction(x,n)) for n,d,g,c in product(*(range(a,b+1) for a,b in box))
                 for x in [d+c-g] if c<=g and d+c<=n and x>=0]
            if pts:
                self.assertEqual(run.extrema(box),tuple((min(v),max(v)) for v in zip(*pts)))
            else:
                with self.assertRaises(ValueError):
                    run.extrema(box)
            checked+=1
        self.assertEqual(checked,6000)

    def test_ties_and_overlap(self):
        iv={'a':(1,2),'b':(2,3),'c':(0,5),'d':(2,2)}
        ref={'a','d'}
        orders=[sorted(iv,key=lambda k:(-points[k],k))
                for values in product(*(range(a,b+1) for a,b in iv.values()))
                for points in [dict(zip(iv,values))]]
        for k,(l,h) in run.ranks(iv).items():
            ranks=[row.index(k)+1 for row in orders]
            self.assertEqual((l,h),(min(ranks),max(ranks)))
        overlaps=[len(set(row[:2])&ref) for row in orders]
        self.assertEqual(run.retain(iv,ref),(min(overlaps),max(overlaps)))

    def test_point_and_replay(self):
        with TemporaryDirectory() as tmp:
            run.main(Path(tmp))
            for f in ('support.csv','summary.csv'):
                self.assertEqual((run.ROOT/f).read_bytes(),(Path(tmp)/f).read_bytes())
            with (Path(tmp)/'summary.csv').open() as file:
                rows=list(csv.DictReader(file))
            self.assertEqual([r['fixed_joint_min'] for r in rows[:2]],['4','9'])
            self.assertEqual(rows[0]['total_min'],'13269')
            self.assertEqual(len(rows),8)
