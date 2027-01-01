import unittest,csv,itertools
from desks import D,REF,receipts,split_day,build,replay
def data(p):return list(csv.DictReader(p.read_text().splitlines()))
class DeskService(unittest.TestCase):
    def test_units_individually(self):
        for stock,a,b,level in itertools.product(range(7),repeat=4):
            for flex in [False,True]:
                if flex and b>level:continue
                pile=list(range(stock));wait=[];failure=0;later=0
                for i in range(a):
                    if len(pile)>level:pile.pop()
                    elif flex and len(wait)<len(pile):wait.append(i)
                    else:failure+=1
                for _ in range(b):
                    if pile:pile.pop()
                    else:later+=1
                recovered=0
                for _ in wait:
                    if pile:pile.pop();recovered+=1
                    else:failure+=1
                self.assertEqual(split_day(stock,a,b,level,flex),(failure,later,len(pile),len(wait),recovered))
        with self.assertRaises(ValueError):split_day(3,2,4,2,True)
    def test_wrong_source(self):
        row=data(REF)[0]
        with self.assertRaisesRegex(ValueError,'source mismatch'):receipts(dict(row,blocked='9999'))
    def test_paired_conservation_and_direct_priority(self):
        inputs=data(REF)[:1024]
        stored=data(D/'primary.csv')
        self.assertEqual(len(stored),len(inputs))
        for row,output in zip(inputs,stored):
            trace=receipts(row)
            morning=afternoon=0;on_hand=100
            for n,arrival in trace:
                on_hand+=arrival
                later=n//4;earlier=n-later
                afternoon+=max(later-on_hand,0)
                on_hand=max(on_hand-later,0)
                morning+=max(earlier-on_hand,0)
                on_hand=max(on_hand-earlier,0)
            self.assertEqual([int(output[k+'_close']) for k in ('AM_miss','PM_miss','ending_stock')],[morning,afternoon,on_hand])
            self.assertEqual(morning+afternoon,int(row['lost']))
            self.assertEqual(int(output['holding_cents_close']),int(row['holding_cents']))
            self.assertEqual(output['purchases'],row['purchases'])
            for k in ('four','eight'):
                d=int(output['total_miss_'+k])-int(row['lost'])
                self.assertGreaterEqual(d,0)
                self.assertEqual(int(output['ending_stock_'+k])-int(row['close']),d)
    def test_overall_target_can_hide_class_changes(self):
        rows=[r for r in data(D/'totals.csv') if (r['afternoon_eighths'],r['policy'],r['copy_pct'],r['persist_pct'],r['rule'])==('2','split-90','0','0','pooled')]
        self.assertEqual([int(r['overall98']) for r in rows],[849,849,836,849])
        self.assertEqual([int(r['AM98']) for r in rows],[901,835,760,805])
        self.assertEqual([int(r['PM98']) for r in rows],[626,873,986,940])
        self.assertEqual(int(rows[1]['total_miss'])-int(rows[0]['total_miss']),56)
        self.assertEqual(len(set(r['purchased_usd'] for r in rows)),1)
    def test_no_scarcity(self):
        for k in (0,4,8,'close'):
            self.assertEqual(replay([(16,0)],2,k),(12,4,0,0,0,84,336,0,0,1,1,1))
    def test_clean_bytes(self):
        for name,body in build().items():self.assertEqual(body.encode(),(D/name).read_bytes())

class Release(unittest.TestCase):
    def test_two_day_defense(self):
        from release import release
        e=receipts(data(REF)[21])
        self.assertEqual(e[-2:],[(13,0),(15,0)])
        self.assertEqual(release(e[:58],'carry')[:4],(0,2,2,4))
        self.assertEqual(release(e,'carry')[:3],(22,4,26))
        self.assertEqual(release(e,'daily')[:3],(21,5,26))
    def test_formula_replay(self):
        # A four-unit hold followed by return leaves exactly the pooled closing stock.
        from release import results
        for name,v in results().items():self.assertEqual((D/name).read_bytes(),v.encode())
        rows=data(D/'release_seasons.csv')
        for r,q in zip(data(REF)[:1024],rows):
            e=receipts(r);s=100;fail=0
            for n,add in e:
                s+=add
                fail+=max(n//4-(s-min(n-n//4,max(0,s-4))),0)
                s=max(0,s-n)
            self.assertEqual(int(q['daily_PM']),fail)
            self.assertEqual(int(q['daily_total']),int(r['lost']))
            self.assertEqual(int(q['daily_end']),s)
            self.assertEqual(q['last_PM'],q['carry_PM'])
            self.assertEqual(int(q['carry_total'])-int(q['last_total']),int(q['last_returned']))
    def test_outputs(self):
        rows=data(D/'release.csv')
        self.assertEqual([int(r['total_missed']) for r in rows],[11975,11955,11919])
        self.assertEqual([int(r['PM_worse_than_carry']) for r in rows],[0,0,21])
        self.assertEqual([int(r['returned']) for r in rows],[0,20,104])
