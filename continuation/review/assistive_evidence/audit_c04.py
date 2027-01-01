"""Private audit of aggregate source facts and synthetic response requirements."""
import csv
from decimal import Decimal as D, ROUND_HALF_UP
from fractions import Fraction
import hashlib
import io
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
SCREEN = HERE.parent/'citation_paths/corrected/C04.json'
TRANSFER = HERE.parent/'reading_c04/results/transfer.csv'


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def frozen():
    record = HERE/'sources.sha256'
    require(hashlib.sha256(record.read_bytes()).hexdigest() ==
            (HERE/'frozen.txt').read_text().splitlines()[1].split()[0], 'manifest')
    for line in record.read_text().splitlines():
        value, path = line.split('  ', 1)
        require(hashlib.sha256((HERE/path).read_bytes()).hexdigest() == value, path)


def read(path):
    with path.open(newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t' if path.suffix == '.tsv' else ','))


def tsv(fields, items):
    stream = io.StringIO()
    writer = csv.writer(stream, delimiter='\t', lineterminator='\n')
    writer.writerow(fields.split())
    writer.writerows(items)
    return stream.getvalue().encode()


def retractions(page, reverse):
    lookup = {(r['pmid'], r['doi']) for r in reverse}
    require(len(reverse) == len({r['pmid'] for r in reverse}) == len({r['doi'] for r in reverse}) == 32,
            'reverse inventory')
    records = page['records']
    require(len({r['pmid'] for r in records}) == len(records) == 12 and page['hits'] == 43, 'screen size')
    for r in records:
        require((r['pmid'], r['doi']) in lookup, 'reverse PMID/DOI')
        require('Retracted Publication' in r['pubTypeList']['pubType'], 'retraction type')
        require({'source': 'MED', 'id': '41640236', 'type': 'Retraction in'} in r['links'], 'forward notice')
    return tsv('notice_pmid query_hits inspected reverse_links confirmed_exclusions unexamined_here',
               [['41640236', page['hits'], len(records), len(reverse), len(records), page['hits']-len(records)]])


def display(v, places):
    return D(v).quantize(D('1').scaleb(-places), rounding=ROUND_HALF_UP)


def pct(n, total):
    return D(100)*n/total


def facts():
    rows = read(HERE/'counts.tsv')
    items = {r['field']: D(r['value']) for r in rows}
    require(len(items) == len(rows), 'duplicate fact')
    return items


def feasible(v, size):
    return [k for k in range(size+1) if display(pct(k, size), 2) == v]


def public(f, blink):
    n = f['participants']*f['levels']*f['trials_per_level']
    fail_a, fail_b = f['failures_lock'], f['failures_relock']
    lock, relock = pct(n-fail_a, n), pct(n-fail_b, n)
    require(display(lock, 1) == f['lock_success_pct'] and display(relock, 1) == f['relock_success_pct'],
            'results rounding')
    require(display(lock, 1) != f['lock_discussion_pct'], 'discussion now reconciles')
    out = [
        [38584852, 'success_lock', n-fail_a, n, lock, 'scheduled trials'],
        [38584852, 'success_relock', n-fail_b, n, relock, 'scheduled trials'],
        [38584852, 'failure_difference', fail_b-fail_a, n, pct(fail_b-fail_a, n), 'percentage points'],
        [38584852, 'wrong_trigger_difference_min', -fail_a, n, pct(-fail_a, n), 'conditional pp'],
        [38584852, 'wrong_trigger_difference_max', fail_b, n, pct(fail_b, n), 'conditional pp'],
    ]
    trials = int(f['trials_per_block']*f['blocks_per_cue_state'])
    for measure in ('TPR', 'FPR'):
        rates = [D(r['displayed_percent']) for r in blink if r['measure'] == measure
                 for _ in range(int(r['frequency']))]
        require(len(rates) == 11, 'cue table')
        total = sum(rates)
        require(display(total/len(rates), 2) == f['wink_'+measure+'_pct'], 'mean '+measure)
        out.append([33328950, 'displayed_mean_'+measure, total, len(rates),
                    display(total/len(rates), 6), 'unweighted displayed percentages'])
        possible = [feasible(v, trials) for v in rates]
        out.append([33328950, 'compatible_entries_'+measure, sum(map(bool, possible)), len(rates),
                    display(pct(sum(map(bool, possible)), len(rates)), 6), 'table rows only'])
        for v, allowed in zip(rates, possible):
            if not allowed:
                options = [(k, n) for n in range(1, trials+1) for k in feasible(v, n)]
                require(len(options) == 1, 'ambiguous denominator example')
                a, b = options[0]
                out.append([33328950, 'compatible_example_'+measure, a, b, display(pct(a, b), 6),
                            'arithmetic witness only'])
        if all(possible):
            require(all(len(opts) == 1 for opts in possible), 'multiple candidate counts')
            pooled = sum(opts[0] for opts in possible)
            out.append([33328950, 'conditional_pooled_'+measure, pooled, trials*len(rates),
                        display(pct(pooled, trials*len(rates)), 6), 'if all scheduled trials counted'])
    for name, part, other in [('unintended_per_negative', 'FP', 'TN'),
                              ('unintended_per_activation', 'FP', 'TP'),
                              ('miss_per_intended', 'FN', 'TP')]:
        numerator, count = f[part], f[part]+f[other]
        out.append([24607065, name, numerator, count, display(pct(numerator, count), 6),
                    'pooled event counts'])
    return tsv('pmid metric numerator denominator percent_or_pp unit_context', out)


def solve(rows):
    summary = []
    for group in ('full', 'small'):
        def arm(method):
            matches = [r for r in rows if (r['threshold'], r['window_ms'], r['test_fold'],
                       r['amplitude'], r['method']) == ('0.45', '500', 'both', group, method)]
            require(len(matches) == 1, 'missing or duplicate arm')
            result = {k: int(v) for k, v in matches[0].items() if k.startswith(('auto_', 'ask_', 'blocked_'))}
            for state in ('intended', 'idle'):
                require(all(result[p+state] >= 0 for p in ('auto_', 'ask_', 'blocked_')) and
                        sum(result[p+state] for p in ('auto_', 'ask_', 'blocked_')) == 60, 'denominator')
            return result

        target, case = arm('either5'), arm('support1')
        require(target['ask_intended'] == target['ask_idle'] == 0, 'control prompts')
        intended, idle = case['ask_intended'], case['ask_idle']
        minima = []
        for rule in ('approve', 'cancel'):
            valid = []
            for i in range(intended+1):
                for j in range(idle+1):
                    done = case['auto_intended'] + (i if rule == 'approve' else intended-i)
                    unwanted = case['auto_idle'] + (j if rule == 'approve' else idle-j)
                    if done >= target['auto_intended'] and unwanted <= target['auto_idle']:
                        valid.append((i+j, i, j))
            require(valid, 'target infeasible')
            total, i, j = min(valid)
            minima.append(total)
            summary.append([group, rule, intended, idle, target['auto_intended'], target['auto_idle'],
                            min(v[1] for v in valid), max(v[1] for v in valid),
                            min(v[2] for v in valid), max(v[2] for v in valid), total])
        threshold = Fraction(minima[1], sum(minima))
        for row in summary[-2:]:
            row.append(str(threshold))
    return tsv('range action intended_prompts idle_prompts intended_floor '
               'idle_ceiling intended_action_min intended_action_max idle_action_min idle_action_max '
               'min_actions_equal_mix crossing_intended_share', summary)


def build():
    frozen()
    return {'screen.tsv': retractions(json.loads(SCREEN.read_text()), read(HERE/'notice.tsv')),
            'comparators.tsv': public(facts(), read(HERE/'wink.tsv')),
            'defaults.tsv': solve(read(TRANSFER))}


if __name__ == '__main__':
    require(sys.argv[1:] in ([], ['--save']), 'usage: python3 -B audit_c04.py [--save]')
    for name, data in build().items():
        if sys.argv[1:]:
            (HERE/name).write_bytes(data)
        else:
            require((HERE/name).read_bytes() == data, name)
        print(name, len(data.splitlines())-1, hashlib.sha256(data).hexdigest())
