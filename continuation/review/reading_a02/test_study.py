import unittest,csv,math,statistics,collections
from training import train,D,V
import score,reference
class Decisions(unittest.TestCase):
    def test_workers(self):
        self.assertEqual(score.direct([(0,20,12),(15,5,20),(15,3,14)],2,1,1),[(0,0,20,60,72,82),(15,15,20,82,102,112),(15,20,23,112,126,136)])
        with self.assertRaises(ValueError):score.direct([],1,1,2)
    def test_training(self):
        source=list(csv.DictReader((V/'results/daily.csv').read_text().splitlines()))
        spots=collections.defaultdict(list)
        for r in source:
            if (r['rate'],r['shape'],r['scale'])==('1','uniform','0.8'):
                spots[int(r['rush']),int(r['occupied'])].append(float(r['diff_min']))
        self.assertEqual(sum(map(len,spots.values())),5400)
        for r in train():
            for k,axes in {'fixed':(), 'both':(0,1),'rush_only':(0,),'count_only':(1,)}.items():
                vals=[x for key,data in spots.items() if all(key[j]==(r['rush'],r['occupied'])[j] for j in axes) for x in data]
                self.assertEqual(r[k],'desk' if sum(vals)>0 else 'bay')
    def test_rebuild(self):
        for k,v in score.run().items():self.assertEqual((D/k).read_bytes(),v,k)
    def test_inference(self):
        z=reference.read('paths.csv')
        self.assertEqual(len(z),24576)
        self.assertEqual(len({(r['regime'],r['draw'],r['rush'],r['occupied']) for r in z}),24576)
        by=collections.defaultdict(list)
        for r in z:by[r['regime'],r['draw']].append(r)
        scores={(r['regime'],r['rule']):r for r in reference.read('scores.csv')}
        for env in score.LABELS:
            for key,p in [('both',0),('stale_25',.25),('stale_50',.5),('stale_75',.75),('stale',1)]:
                daily=[]
                for i in range(1,1025):
                    b=by[env,str(i)]
                    self.assertEqual(len(b),6)
                    self.assertEqual(len({r['visits'] for r in b}),1)
                    daily.append(sum((float(r['desk'])-float(r['bay']))*(p if int(r['occupied']) else 1) for r in b if int(r['rush']))/6)
                s=scores[env,key]
                self.assertAlmostEqual(statistics.mean(daily),float(s['change_min']))
                self.assertAlmostEqual(statistics.stdev(daily)/32,float(s['mcse']))
        self.assertEqual(sum(1 for r in scores.values() if r['lower']!=''),1)
        self.assertEqual(sum(1 for row in reference.read('sensitivity.csv') if row['break_even_pct']),1)
    def test_public(self):
        for n,b in reference.reconstruct().items():self.assertEqual((D/n).read_bytes(),b)
        from datetime import datetime,timedelta
        dates=[datetime(2006,1,1)+timedelta(minutes=i*10) for i in range(52560)]
        self.assertEqual(dates[-1],datetime(2006,12,31,23,50))
        self.assertEqual([int(r['days_implied']) for r in reference.read('clocks.csv')],[365,365,306])
        self.assertEqual(sum(int(r['sites_times_positions']) for r in reference.read('clocks.csv') if r['pmid']=='19716629'),254304)
        self.assertEqual([int(r['difference']) for r in reference.read('gaps.csv')],[1,4,0])
        self.assertEqual([int(r['outside_one_scenario_sd']) for r in reference.read('gaps.csv')],[1,1,0])
    def test_kit(self):
        import pack,zipfile
        self.assertEqual(pack.make(),(D/'Practice.zip').read_bytes())
        with zipfile.ZipFile(D/'Practice.zip') as f:
            self.assertIsNone(f.testzip())
            self.assertEqual(len(f.read('training.csv').splitlines()),7)
            self.assertEqual(len(f.read('evaluation/paths.csv').splitlines()),24577)
            self.assertEqual(len(f.namelist()),3)
