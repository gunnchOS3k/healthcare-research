"""B01. Independent validity checks on labels, reversal witnesses and reader records."""
from collections import Counter,defaultdict
import csv
from decimal import Decimal
from itertools import product
from pathlib import Path
import sys
import tempfile
import unittest
from zipfile import ZipFile
import re

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import check
from receiver import Packet,decode
import alignment

RESULTS=ROOT/'results'
SOURCE=ROOT/'../../../projects/WR-01'


def rows(path):
    with path.open(encoding='utf8',newline='') as f:
        return list(csv.DictReader(f))


def independent_signal():
    vectors=defaultdict(list)
    for row in rows(SOURCE/'traces.csv'):
        vectors[row['motion']].append(tuple(Decimal(row[k]) for k in ('wx','wy','wz')))
    result={}
    for r in rows(SOURCE/'masks.csv'):
        holes=set(map(int,r['missing'].split()))
        for name,trace in vectors.items():
            result[name,r['loss'],r['seed']]=[v if i not in holes else None for i,v in enumerate(trace)]
    return result


def ref_chars(data,t):
    return ''.join('?' if v is None else '1' if sum(x*x for x in v)>t*t else '0' for v in data)


def trace_label(chars,k):
    if '1'*k in chars:
        return 'yes'
    return 'open' if '1'*k in chars.replace('?','1') else 'no'


def code(chars,w):
    result=[]
    for i in range(0,len(chars),w):
        fields=[]
        for b in ('0','1'):
            streaks=chars[i:i+w].replace('?',b).split('0')
            fields.extend((len(max(streaks,key=len)),len(streaks[0]),len(streaks[-1])))
        result.append(''.join(format(min(x,15),'x') for x in fields))
    return '.'.join(result)


def turn(data,w,seq):
    clone=data.copy()
    for p,bit in enumerate(seq[1:]):
        if bit=='0':
            continue
        start=p*w
        for t in range(start,(p+1)*w+1):
            if t==(p+1)*w or data[t] is None:
                clone[start:t]=data[start:t][::-1]
                start=t+1
    return clone


class Verify(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=independent_signal()
        cls.results=rows(RESULTS/'cases.csv')
        cls.ref={(key,t):ref_chars(data,t) for key,data in cls.data.items() for t in (150,200)}

    def test_all_three_state_words_length_eight(self):
        for chars in product('01?',repeat=8):
            raw=''.join(chars)
            slots=[i for i,v in enumerate(raw) if v=='?']
            sizes=[]
            for replacement in product('01',repeat=len(slots)):
                filled=list(raw)
                for i,x in zip(slots,replacement):
                    filled[i]=x
                sizes.append(max(map(len,''.join(filled).split('0'))))
            messages=[Packet(i*4,4,200,bytes.fromhex(v)) for i,v in enumerate(code(raw,4).split('.'))]
            for k in range(1,5):
                expected='yes' if min(sizes)>=k else 'no' if max(sizes)<k else 'open'
                self.assertEqual(decode(messages,200,k,8),expected)

    def test_reader_guardrails(self):
        packets=[Packet(i,50,200,bytes(3)) for i in (0,50,100,150)]
        for bad in [packets[:-1],packets[::-1],packets+packets[:1],
                    [Packet(0,50,200,b'\x00')]+packets[1:],
                    [Packet(0,50,200,bytes.fromhex('700500'))]+packets[1:]]:
            with self.assertRaises(ValueError):
                decode(bad,200,10)
        for t,k in [(150,10),(200,16),(200,0)]:
            with self.assertRaises(ValueError):
                decode(packets,t,k)

    def test_raw_answer_and_payload(self):
        self.assertEqual(len(self.results),1476)
        for r in self.results:
            w,t,k=[int(r[n]) for n in ('width','threshold','k')]
            key=tuple(r[n] for n in ('motion','loss','seed'))
            chars=self.ref[key,t]
            self.assertEqual(r['reference'],trace_label(chars,k))
            self.assertEqual(code(chars,w),r['payload'])
            self.assertIn(r['cautious'],('open',r['reference']))
            self.assertEqual(r['edges_conflict'],'0')

    def test_conflicts_are_real(self):
        witness=rows(RESULTS/'witness.csv')
        self.assertEqual(len(witness),361)
        for r in witness:
            w,t,k=[int(r[n]) for n in ('width','threshold','k')]
            key=tuple(r[n] for n in ('motion','loss','seed'))
            self.assertNotEqual(r['answer_a'],r['answer_b'])
            signals=[]
            for letter in ('a','b'):
                raw=turn(self.data[key],w,r['sequence_'+letter])
                signals.append(raw)
                symbols=ref_chars(raw,t)
                self.assertEqual(trace_label(symbols,k),r['answer_'+letter])
                self.assertEqual(code(symbols,w),r['payload_'+letter])
            self.assertEqual([v is None for v in signals[0]],[v is None for v in signals[1]])
            for i in range(0,200,w):
                a,b=[v[i:i+w] for v in signals]
                self.assertEqual(Counter(a),Counter(b))
                def edges(block):
                    return Counter(tuple(sorted((x,y))) for x,y in zip(block,block[1:])
                                   if x is not None and y is not None)
                self.assertEqual(edges(a),edges(b))
            if r['report']=='maxima':
                self.assertEqual(r['payload_a'].replace('.','')[::3],
                                 r['payload_b'].replace('.','')[::3])

    def test_alignment_by_residue_intersection(self):
        counts=defaultdict(Counter)
        for key in self.data:
            text=self.ref[key,200]
            per_definition=[]
            for fill in ('0','1'):
                # A qualifying window is cut at its interior positions only.
                cuts=[{(a+i)%50 for i in range(1,10)}
                      for a in range(191) if text[a:a+10].replace('?',fill)=='1'*10]
                per_definition.append(set.intersection(*cuts) if cuts else set(range(50)))
            confirmed,possible=per_definition
            reference=trace_label(text,10)
            for offset in range(50):
                answer='yes' if offset not in confirmed else 'open' if offset not in possible else 'no'
                counts[offset][answer]+=1
                counts[offset][reference+'_to_'+answer]+=1
        for i,row in enumerate(rows(RESULTS/'alignment.csv')):
            self.assertEqual(int(row['offset']),i)
            for k in ('local_yes','local_open','local_no','yes_to_open','yes_to_no','open_to_no'):
                self.assertEqual(int(row[k]),counts[i][k.replace('local_','')])
        self.assertEqual([i for i in range(50) if counts[i]['yes']==18],list(range(5,44)))

    def test_primary_and_expert_denominator(self):
        report=rows(RESULTS/'summary.csv')
        self.assertEqual(len(report),84)
        row=next(r for r in report if tuple(r.values())[:4]==('50','200','10','all'))
        self.assertEqual(list(map(int,list(row.values())[4:])),[123,18,42,63,3,15,17,18,26,19,0])
        self.assertEqual(16*100/25,64)
        self.assertEqual(12*100/16,75)
        self.assertEqual(270-2-1,267)
        self.assertEqual(round(1236/267,1),4.6)
        # Orme et al., absolute increments only. Relative bases differ.
        self.assertEqual((6*60+33)+(9*60+19),15*60+52)
        self.assertEqual((60+35)+(3*60+44),5*60+19)

    def test_practice(self):
        with ZipFile(RESULTS/'Practice.zip') as z:
            self.assertEqual(set(z.namelist()),{'START.md','design.md','traces.csv','masks.csv'})
            for f in ('traces.csv','masks.csv'):
                self.assertEqual(z.read(f),(SOURCE/f).read_bytes())
            self.assertNotIn('../',z.read('design.md').decode())
            cards=re.findall(r'^\| [ABCD] \| (.+) \|$',z.read('START.md').decode(),flags=re.M)
            self.assertEqual(len(cards),4)
            answers=[decode([Packet(i*50,50,200,bytes.fromhex(code)) for i,code in enumerate(r.split(' | '))],
                            200,10) for r in cards]
            self.assertEqual(answers,['open','yes','no','yes'])

    def test_rebuild(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as directory:
            out=Path(directory)
            check.build(out)
            alignment.calculate(out/'alignment.csv')
            self.assertEqual(sorted(x.name for x in RESULTS.iterdir()),sorted(x.name for x in out.iterdir()))
            for new in out.iterdir():
                self.assertEqual(new.read_bytes(),(RESULTS/new.name).read_bytes())


if __name__=='__main__':
    unittest.main()
