"""Independent controls. Uses a chronological list and separately defined log partition."""
import csv
import tempfile
import unittest
from collections import Counter,defaultdict
from itertools import combinations,permutations
from pathlib import Path
import audit
import questions

BASE=Path(__file__).resolve().parent
ED=('base','count','loss','speed')
TOK=('R4','K3','A8','Z1')


def rows(name):
    with (BASE/name).open(newline='') as f:
        return list(csv.DictReader(f))


def history():
    for a,b,c in combinations(range(1,10),3):
        for order in permutations((1,2,3)):
            timeline=tuple(zip((a,b,c),order))
            winner=([0]+[v for t,v in timeline if t<6])[-1]
            times=[next(t for t,id in timeline if id==v) for v in (1,2,3)]
            bucket=tuple(1+(t>3)+(t>6) for t in times)
            earlier=tuple(t<6 for t in times)
            yield times,bucket,order,earlier,winner


def query_mask(times):
    a,b,c=times
    return (a<6,b<6,c<6,a<b,a<c,b<c)


def confirms(members,depth):
    # Is any tree at most this deep sufficient? Check feasibility with no
    # traversal of the stored solution tree or its selected questions.
    if len({e for _,e in members})<=1:
        return True
    if depth<1:
        return False
    for col in range(6):
        left=[r for r in members if r[0][col]]
        right=[r for r in members if not r[0][col]]
        if left and right and confirms(left,depth-1) and confirms(right,depth-1):
            return True
    return False


class Decisions(unittest.TestCase):
    def test_log_partition_and_errors(self):
        summaries=rows('results/summary.csv')
        self.assertEqual(len(summaries),9)
        for record in summaries:
            rule=record['rule']
            grouped=defaultdict(list)
            for times,bins,order,flags,winner in history():
                signature={'labels':None,'bucket':bins,'order':(bins,order),'boundary':(bins,flags),
                    'both':(bins,flags,order),'reference':(bins,winner),'exact':tuple(times),
                    'last_label':None,'early_stamp':bins}[rule]
                grouped[signature].append((bins,winner))
            accurate=wrong=unclear=hold_good=hold_wrong=0
            for h in grouped.values():
                candidates={v for bins,v in h}
                for bins,winner in h:
                    if rule=='last_label':
                        candidates={3}
                    elif rule=='early_stamp':
                        candidates={max((b,TOK[i],i) for i,b in enumerate((0,*bins)) if b<3)[2]}
                    if len(candidates)>1:
                        unclear+=1
                        hold_good+=1
                        hold_wrong+=len(candidates)-1
                    elif winner in candidates:
                        accurate+=1
                    else:
                        wrong+=1
            self.assertEqual((len(grouped),accurate,wrong,unclear,wrong,wrong,hold_good,hold_wrong),
                tuple(int(record[k]) for k in ('patterns','correct','wrong','ambiguous',
                      'false_agree','false_differ','hold_true','hold_other')))
            self.assertEqual(sum(int(record[k]) for k in ('true_agree','false_agree','true_differ',
                             'false_differ','hold_true','hold_other')),2520)
        self.assertTrue(all(r['count+speed']=='differ' for r in rows('results/patterns.csv')))

    def test_time_counterexamples(self):
        a,b=(4,5,1),(4,6,1)
        self.assertEqual(audit.observe(a,'order'),audit.observe(b,'order'))
        self.assertEqual((audit.actual(a),audit.actual(b)),('loss','count'))
        self.assertNotEqual(audit.observe(a,'boundary'),audit.observe(b,'boundary'))
        self.assertEqual(audit.observe(a,'boundary'),audit.observe((5,4,1),'boundary'))
        self.assertEqual(audit.actual((5,4,1)),'count')
        self.assertEqual(audit.actual((9,8,7)),'base')
        self.assertEqual(audit.observe((4,6,5),'both'),'b222 o132 f101')
        for invalid in ((1,1,4),(2,3,10),(0,1,2),(True,4,5)):
            with self.assertRaises(ValueError):
                audit.observe(invalid,'order')

    def test_authority_and_complete_set(self):
        ver,cand,_=audit.catalog()
        self.assertEqual(audit.resolve(('loss','count'),ver,'speed'),())
        self.assertEqual(audit.resolve(('count',),('base','count')),())
        self.assertEqual(audit.response((),ver,cand['count']),'invalid')
        self.assertEqual(audit.response(('base','count'),ver,cand['base']),'hold')
        self.assertEqual(audit.response(('base','count'),ver,cand['speed']),'differ')
        self.assertEqual(audit.response(('count',),ver,cand['count']),'agree')
        self.assertEqual(sum(x[0] for x in ver['loss']),566)
        self.assertEqual(sum(x[1] is not None for x in ver['base']),11)

    def test_label_permutation(self):
        baseline=Counter()
        forced_matches=set()
        for labels in permutations(TOK):
            groups=defaultdict(set)
            for times,bins,order,flags,winner in history():
                encoded=tuple(sorted((labels[i],b) for i,b in enumerate(bins,1)))
                groups[encoded].add(labels[winner])
            baseline[tuple(sorted(map(len,groups.values())))]+=1
            forced_matches.add(sum(labels[winner]==max(labels) for *_,winner in history()))
        self.assertEqual(len(baseline),1)
        self.assertEqual(sum(baseline.values()),24)
        self.assertEqual(forced_matches,{24,160})

    def test_minimum_questions(self):
        logs=defaultdict(set)
        for times,bins,order,flags,winner in history():
            b='b'+''.join(map(str,bins))
            o=' o'+''.join(map(str,order))
            f=' f'+''.join(str(int(flag)) for flag in flags)
            for key in (b,b+o,b+f,b+o+f):
                logs[key].add((query_mask(times),winner))
        for r in rows('facts.csv'):
            members=logs.pop(r['log'])
            d=int(r['depth'])
            self.assertTrue(confirms(members,d))
            if d:
                self.assertFalse(confirms(members,d-1))
            for size in range(7):
                feasible=False
                for sub in combinations(range(6),size):
                    grouped=defaultdict(set)
                    for mask,winner in members:
                        grouped[tuple(mask[j] for j in sub)].add(winner)
                    if all(len(v)==1 for v in grouped.values()):
                        feasible=True
                        break
                if feasible:
                    break
            self.assertEqual(size,int(r['fixed_depth']))
        self.assertFalse(logs)
        bucket=[r for r in rows('facts.csv') if r['rule']=='bucket']
        self.assertEqual(sum(int(r['actual_queries']) for r in bucket),586)
        self.assertEqual(sum(int(r['fixed_queries']) for r in bucket),738)

    def test_rebuild(self):
        with tempfile.TemporaryDirectory(dir=BASE) as td:
            d=Path(td)
            audit.generate(d/'results')
            questions.generate(d/'facts.csv')
            self.assertEqual((BASE/'facts.csv').read_bytes(),(d/'facts.csv').read_bytes())
            self.assertEqual({p.name:p.read_bytes() for p in (BASE/'results').glob('*')},
                             {p.name:p.read_bytes() for p in (d/'results').glob('*')})


if __name__=='__main__':
    unittest.main()
