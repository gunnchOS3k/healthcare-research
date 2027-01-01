"""Independent interval, label-separation, held-out and decision checks."""
from collections import Counter,defaultdict
import csv
from itertools import product
from pathlib import Path
import sys
import tempfile
import unittest
from zipfile import ZipFile

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import audit
import requests_bound


def rows(name):
    with (HERE/name).open(encoding='utf8',newline='') as f:
        return list(csv.DictReader(f))


class Confirm(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        raw=defaultdict(list)
        for r in rows('../../movement/WR-04/inputs/signals.csv'):
            raw[r['trace']].append(float(r['value']))
        identities={r['trace']:r['original'] for r in rows('../movement_tasks/scoring_key.csv')
                    if r['project']=='WR-04'}
        origin={r['trace']:int(r['truth']) for r in rows('../../movement/WR-04/inputs/labels.csv')}
        cls.label={i:origin[name] for i,name in identities.items()}
        cls.amplitude={i:name.split('-')[0] for i,name in identities.items()}
        cls.codes={}
        for cut,ms in product(('0.45','0.75'),('350','500','700')):
            patterns={}
            for i,name in identities.items():
                hits=[p for p,v in enumerate(raw[name]) if v>=float(cut)]
                onset=min(hits,default=None)
                bits=tuple(p in hits for p in range(onset,onset+int(ms)//50+1)) if hits else ()
                patterns[i]=(bits,onset)
            cls.codes[cut,ms]=patterns
        cls.details=rows('results/decisions.csv')

    def test_absolute_and_relative_error_bound(self):
        for row in rows('results/bounds.csv'):
            records=self.codes[row['threshold'],row['window_ms']]
            bucket=defaultdict(Counter)
            for i,(bits,onset) in records.items():
                bucket[(bits,onset) if row['representation']=='absolute_index' else (bits,None)][self.label[i]]+=1
            undetected=bucket.pop(((),None),Counter())[1]
            mixed=0
            required=0
            # Dynamic program. For each attainable idle count maximize intended activations.
            gains={0:0}
            for freq in bucket.values():
                if freq[0] and freq[1]:
                    mixed+=1
                    required+=freq[0]+freq[1]
                for idle,yes in list(gains.items()):
                    total=idle+freq[0]
                    gains[total]=max(gains.get(total,0),yes+freq[1])
            least=min(120-n+idle for idle,n in gains.items())
            self.assertEqual(list(map(int,list(row.values())[3:])),
                             [len(bucket),mixed,undetected,gains[0],120-gains[0],least,required])

    def test_pooled_test_only_no_label_leakage(self):
        seen=set()
        for r in self.details:
            i=r['trace']
            cut,ms=r['threshold'],r['window_ms']
            pat=self.codes[cut,ms]
            bits,first=pat[i]
            method=r['method']
            parity=int(i[1:])%2
            self.assertEqual(r['test_fold'],('even','odd')[parity])
            seen.add((i,cut,ms,method))
            self.assertEqual((r['amplitude'],int(r['intended'])),(self.amplitude[i],self.label[i]))
            self.assertEqual('b'+''.join(str(int(v)) for v in bits) if bits else 'empty',r['word'])
            counts=Counter(self.label[j] for j,(v,_) in pat.items()
                           if int(j[1:])%2!=parity and v==bits)
            self.assertEqual([int(r['train_intended']),int(r['train_idle'])],[counts[1],counts[0]])
            result,delay='suppress',''
            if first is not None:
                delay=ms
                if method=='either5':
                    quiet=0
                    for t,v in enumerate(bits):
                        if v and (quiet>=2 or (t==4 and all(bits[:5]))):
                            result,delay='auto',str(50*t)
                            break
                        quiet=0 if v else quiet+1
                elif method=='ask_all':
                    result,delay='ask','0'
                elif counts[0]:
                    result='ask' if counts[1] else 'suppress'
                else:
                    result='auto' if counts[1]>=int(method[-1]) else 'ask'
            self.assertEqual((r['result'],r['stage_ms']),(result,delay))
        self.assertEqual(len(seen),len(self.details))
        self.assertEqual(len(seen),5760)

    def test_stage_coverage_and_conditional_envelope(self):
        by=defaultdict(list)
        for r in self.details:
            for split in (r['test_fold'],'both'):
                by[r['threshold'],r['window_ms'],r['amplitude'],split,r['method']].append(r)
        report=rows('results/transfer.csv')
        self.assertEqual(len(by),len(report))
        for r in report:
            k=tuple(r.values())[:5]
            events=by[k]
            previous=by[k[:4]+('either5',)]
            targets=Counter(e['intended'] for e in previous if e['result']=='auto')
            totals=Counter((e['intended'],e['result']) for e in events)
            counts=[totals[label,action] for action,label in product(('auto','ask','suppress'),('1','0'))]
            self.assertEqual(list(map(int,list(r.values())[5:11])),counts)
            a,b,p,q,miss,_=counts
            self.assertEqual(int(r['misses_without_response']),p+miss)
            possible=[(yes,idle) for yes in range(p+1) for idle in range(q+1)
                      if a+yes>=targets['1'] and b+idle<=targets['0']]
            self.assertEqual(int(r['feasible']),int(bool(possible)))
            if possible:
                self.assertEqual(int(r['need_accepted_intended']),min(v[0] for v in possible))
                self.assertEqual(int(r['allowed_accepted_idle']),max(v[1] for v in possible))
            if k[3]=='both':
                self.assertEqual(a+p+miss,60)
                self.assertEqual(b+q+counts[5],60)
            times=[int(e['stage_ms']) for e in events if e['intended']=='1' and e['stage_ms']]
            self.assertEqual(len(times),int(r['timed_intended']))
            if times:
                self.assertAlmostEqual(sum(times)/len(times),float(r['mean_stage_ms']),delta=.00000051)
            else:
                self.assertEqual(r['mean_stage_ms'],'')

    def test_lower_bound_with_independent_minimum_cost_table(self):
        words=defaultdict(Counter)
        for i,(word,_) in self.codes['0.45','500'].items():
            if word:
                words[word][self.amplitude[i] if self.label[i] else 'idle']+=1
        # Collect intended coverage and lowest request cost. A shared class can only be asked or suppressed.
        fees={(0,0):0}
        full=small=0
        for counts in words.values():
            if not counts['idle']:
                full+=counts['full']
                small+=counts['small']
            elif counts['full']+counts['small']:
                for (f,s),cost in list(fees.items()):
                    more=(f+counts['full'],s+counts['small'])
                    fees[more]=min(fees.get(more,1000),cost+sum(counts.values()))
        self.assertEqual((full,small),(32,33))
        table=rows('results/requests.csv')
        self.assertEqual(len(table),16)
        for i,r in enumerate(table):
            feasible=[c for (a,b),c in fees.items() if a>=49-full+i and b>=45-small+i]
            self.assertEqual(r['requests'],str(min(feasible)) if feasible else '')
            if feasible:
                chosen=[words[tuple(x=='1' for x in text[1:])] for text in r['words'].split('|')]
                self.assertEqual(sum(sum(v.values()) for v in chosen),min(feasible))
                self.assertEqual(int(r['idle_requests']),sum(v['idle'] for v in chosen))
        self.assertEqual([r['requests'] for r in table[4:7]],['45','81','98'])
        self.assertEqual(table[12]['requests'],'')

    def test_specific_false_activation_and_blocked_command(self):
        for i,cut,ms,label,expected in [('T056','0.75','350','0','auto'),
                                         ('T023','0.45','500','1','suppress'),
                                         ('T063','0.45','500','1','ask')]:
            one=[r for r in self.details if (r['threshold'],r['window_ms'],r['trace'],r['method'])
                 ==(cut,ms,i,'support1')]
            self.assertEqual(len(one),1)
            self.assertEqual((one[0]['intended'],one[0]['result']),(label,expected))

    def test_published_rates(self):
        # Cannanure et al., Table 1, real-world exposure. No conversion of WR-04 windows.
        hours=2*11
        self.assertEqual(round(2/hours,1),0.1)
        self.assertEqual(264/hours,12)
        self.assertEqual(round(2559/hours,2),116.32)
        self.assertNotEqual(round(2559/hours),51)

    def test_offline_practice(self):
        with ZipFile(HERE/'results/Practice.zip') as kit:
            self.assertEqual(sorted(kit.namelist()),['START.md','signals.csv'])
            signals=kit.read('signals.csv')
            self.assertNotIn(b'truth',signals)
            self.assertNotIn(b'full-',signals)
            self.assertNotIn(b'small-',signals)
            self.assertEqual(signals,audit.source())
            self.assertEqual(len(signals.splitlines()),9601)

    def test_rebuild_and_controls(self):
        with tempfile.TemporaryDirectory(dir=HERE) as tmp:
            out=Path(tmp)
            audit.build(out)
            requests_bound.build(out/'requests.csv')
            expected=HERE/'results'
            self.assertEqual(sorted(p.name for p in out.iterdir()),sorted(p.name for p in expected.iterdir()))
            for p in out.iterdir():
                self.assertEqual(p.read_bytes(),(expected/p.name).read_bytes())
        self.assertEqual([tuple(r.values()) for r in rows('results/controls.csv')],
                         [('pilot','12','1440'),('finite','60','7200')])


if __name__=='__main__':
    unittest.main()
