"""Offline decision tests. No outside contacts or individual records."""
from itertools import product
from random import Random
from unittest import TestCase

from allocation import analyze, compile_cuts, frontier, leader, summarize, value
from controls import HERE, histories, read, subsets
from network_check import network, verify, witness


class AssignmentChecks(TestCase):
    def test_manual_overlap(self):
        cuts = compile_cuts(('B','C'),{():0,('B',):3055,('C',):1707,('B','C'):4664})
        self.assertEqual(value(cuts,{'B':3000,'C':3000}),4664)
        self.assertEqual(value(cuts,{'B':2900,'C':3000}),4607)
        self.assertEqual(value(cuts,{'B':3000,'C':1664}),4664)

    def test_rerouting(self):
        weights = {'shared':3,'onlyA':3}
        access = {'A':{'shared','onlyA'},'B':{'shared'}}
        count, flows = network(weights,access,{'A':3,'B':3})
        self.assertEqual(count,6)
        self.assertEqual(flows,{('shared','B'):3,('onlyA','A'):3})

    def test_direct_exhaustive_small_instances(self):
        rng = Random(207)
        sites = ('A','B','C')
        for _ in range(160):
            # Each unit can be omitted or assigned once to any eligible site.
            access = {s:set() for s in sites}
            allowed = []
            for k in range(rng.randint(0,6)):
                options = [s for s in sites if rng.random()<0.55]
                for s in options:
                    access[s].add(k)
                allowed.append([None]+options)
            weights = {k:1 for k in range(len(allowed))}
            caps = {s:rng.randrange(4) for s in sites}
            brute = max(sum(s is not None for s in assignment) for assignment in product(*allowed)
                        if all(assignment.count(s)<=caps[s] for s in sites))
            reached = {p:len(set().union(*(access[s] for s in p))) for p in subsets(sites)}
            self.assertEqual(brute,value(compile_cuts(sites,reached),caps))
            self.assertEqual(brute,network(weights,access,caps)[0])

    def test_empty_and_unaffordable(self):
        costs, weights = {():0,('A',):10},{():0,('A',):3}
        cuts = {p:compile_cuts(p,weights) for p in weights}
        result = list(frontier(weights,range(9),9,weights,costs,cuts))
        self.assertTrue(all(row[1:]==((),(),0,0,0) for row in result))
        self.assertEqual(summarize(result,{})[0]['levels'],9)
        self.assertEqual(value(cuts[()],{}),0)

    def test_cost_and_label_ties(self):
        scores = {('A',):4, ('B',):4, ('C',):4}
        costs = {('A',):50, ('B',):40, ('C',):40}
        self.assertEqual(leader(scores,costs),('B',))
        self.assertEqual(leader(scores,costs,{('A',):5,('B',):4,('C',):4}),('A',))

    def test_reference_and_primary(self):
        old, groups, weights = histories()
        b, c = groups['day',30]['B'], groups['day',30]['C']
        self.assertEqual(sum(weights[k] for k in b&c),98)
        self.assertEqual(old['day',30]['A','C']['added_no_vehicle'],5608)
        rows = read(HERE/'tables'/'primary.csv')
        entry = {r['plan']:r for r in rows}
        self.assertEqual(int(entry['B+C']['overstatement']),43)
        self.assertTrue(all(int(r['distinct'])<=int(r['unlimited']) and
                            int(r['distinct'])<=int(r['naive']) for r in rows))

    def test_stress_and_boundaries(self):
        self.assertEqual(verify(),(74,81,4,3152))
        self.assertEqual(witness(),(HERE/'tables'/'witness.csv').read_bytes())
        changes = read(HERE/'tables'/'reversals.csv')
        self.assertEqual([int(r['first_loss']) for r in changes],[43,44,1336,1911])

    def test_byte_rebuild(self):
        for name,data in analyze().items():
            self.assertEqual((HERE/'tables'/name).read_bytes(),data)
