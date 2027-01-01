"""Focused numerical checks. No model imports. No external calls or page recoding."""
from collections import defaultdict
from decimal import Decimal as D
from itertools import product
import random
from zipfile import ZipFile

from lineage import C, digest, index, kits, need, parse, read, report


def workshop(k, exercise, entry):
    refs = [r for r in read(C/'learning/workshops/packets.csv')
            if r['project'] == k and r['exercise'] == exercise]
    need(len(refs) == 1, (k, exercise))
    ref = refs[0]
    path = C/ref['packet']
    need(digest(path.read_bytes()) == ref['packet_sha256'], path)
    with ZipFile(path) as pack, ZipFile(C/'learning/workshops/Independent-workshops.zip') as master:
        one = pack.read('inputs/'+entry)
        need(one == master.read('cases/'+ref['folder']+'/inputs/'+entry), 'workshop link')
        return one


def compare(k, made, tolerance=0):
    """Compare only calculated columns. Keys must cover every stored setting."""
    expected = index(read(C/'labs'/k/'comparison.csv'), 'setting')
    need(expected.keys() == made.keys(), (k, 'settings'))
    for key, values in made.items():
        for field, estimate in values.items():
            stored = expected[key][field]
            if isinstance(estimate, str):
                ok = estimate == stored
            elif isinstance(estimate, int):
                ok = int(stored) == estimate
            else:
                ok = abs(estimate - D(stored)) <= D(str(tolerance))
            need(ok, (k, key, field, stored, estimate))


def regional(kit):
    tracts = index(parse(kit['tracts.csv']), 'GEO_ID')
    repl = index(parse(kit['replicates.csv']), lambda r: (r['GEO_ID'], r['table'], r['line']))
    need(len(tracts) == 206 and len(repl) == 824, 'tract frame')
    local = {}
    for geo, row in tracts.items():
        n = int(row['B28001_E001'])
        need(n == int(row['B28002_E001']), 'unmatched denominator')
        local[geo] = n, int(row['B28001_E011']), n - int(row['B28002_E004'])
    base_n, a, b = map(sum, zip(*local.values()))
    point = D(a)/base_n, D(b)/base_n
    deviations = [D(0), D(0)]
    for j in range(1, 81):
        col = 'Var_Rep'+str(j)

        def total(table, line):
            return sum(int(repl[geo, table, line][col]) for geo in local)

        need(all(repl[g, 'B28001', '1'][col] == repl[g, 'B28002', '1'][col] for g in local),
             'replicate denominators')
        pop = total('B28001', '1')
        rates = D(total('B28001', '11'))/pop, 1-D(total('B28002', '4'))/pop
        for i in (0, 1):
            deviations[i] += (rates[i]-point[i])**2
    bounds = []
    for mean, squares in zip(point, deviations):
        margin = D('1.645')*(squares/20).sqrt()
        bounds.append({'central': mean, 'upper': mean+margin, 'lower': mean-margin})

    def ranking(x, y, minimum):
        score = {g: min(D(dev)/x, D(net)/y)/n for g, (n, dev, net) in local.items() if n >= minimum}
        return score, sorted(score, key=lambda g: (-score[g], g))

    original = ranking(*point, 1)[1]
    made = {}
    for size, left, right, floor in product([5, 10, 20], bounds[0], bounds[1], [1, 500]):
        if floor != 1 and (left, right) != ('central', 'central'):
            continue
        x, y = bounds[0][left], bounds[1][right]
        scores, order = ranking(x, y, floor)
        picked = order[:size]
        key = f'{size} sites, device {left}, broadband {right}, floor {floor}'
        made[key] = dict(device_pct=x*100, broadband_pct=y*100, eligible=len(scores),
                         above_both=sum(v > 1 for v in scores.values()),
                         retained=len(set(picked) & set(original[:size])),
                         cutoff_ties=list(scores.values()).count(scores[picked[-1]])-1,
                         detail=' '.join(picked))
    compare('PH-02', made, '1e-11')
    return made


def lists(data):
    days = defaultdict(list)
    for r in parse(data):
        d = int(r['day'])
        need(int(r['position']) == 1+len(days[d]), 'case position')
        days[d].append((int(r['procedure_min']), int(r['recovery_min'])))
    need(sorted(days) == list(range(1, len(days)+1)), 'day order')
    return dict(days)


def generated(seed, days):
    rng = random.Random(seed)
    result = {}
    for d in range(1, days+1):
        work = []
        for _ in range(4+int(3*rng.random())):
            duration = int(61*rng.random())+45
            work.append((duration, duration+10+int(71*rng.random())))
        result[d] = work
    return result


def booking(days, beds, carry, buffer):
    n = sum(len(work) for work in days.values())
    overtime = deferred = lost = 0
    waiting = []
    for d in sorted(days):
        need(d % 2 == 0 or not waiting, 'spill between pairs')
        tasks = waiting + days[d]
        waiting = []
        open_at = [0]*beds
        room = 0
        for i, (work, recovery) in enumerate(tasks):
            plan = i*(80+buffer)
            start = max(room, plan)
            if start <= min(plan+45, 410):
                transfer = max(start+work, min(open_at))
                open_at.remove(min(open_at))
                open_at.append(transfer+recovery)
                room = transfer+10
            else:
                deferred += 1
                if carry and d % 2 == 1:
                    waiting.append((work, recovery))
                else:
                    lost += 1
        overtime += max(0, room-480)
    need(not waiting, 'truncated pair')
    return dict(original_cases=n, unresolved=lost, deferrals=deferred, overtime_min=overtime,
                score_min=D(overtime+60*deferred)/n)


def schedules(kit):
    prior = lists(kit['cases.csv'])
    new = lists(workshop('OR-01', 'Overflow', 'blocks.csv'))
    need(prior == generated(271828, 200) and new == generated(9300000, 400), 'case draws')
    made = {f'{n}-{c}-{b}': booking(new, n, c, b)
            for n, c, b in product((1, 2), (0, 1), range(0, 26, 5))}
    compare('OR-01', made, '0.0000005')
    return made, booking(prior, 1, 0, 0)


def travel(data):
    trips = index(parse(data), 'trip')
    need(set(trips) == set('1234'), 'itinerary')
    last_return = max(int(r['stop_back']) for r in trips.values())
    result = {}
    for (day, close), walk, delay, visit in product([('Tue', 840), ('Wed', 1020)], [5, 15, 30],
                                                   [0, 30], [120, 180]):
        latest_start = min(close, last_return-walk)-visit
        indicators = {'trip'+i: int(max(540, int(r['stop_out'])+delay+walk) <= latest_start)
                      for i, r in trips.items()}
        key = f'{day} walk {walk} delay {delay} visit {visit}'
        result[key] = dict(compatible_departures=sum(indicators.values()), **indicators)
    return result


def historical(kit, data):
    dictionary = index(parse(data), 'page')
    need(dictionary.keys() == index(parse(kit['directory.csv']), 'page').keys(), 'page identities')
    result = {}
    for policy, missing in [('Strict', {'?', '0'}), ('Generous', {'0'})]:
        for omit in [None, *dictionary]:
            remaining = [r for k, r in dictionary.items() if k != omit]
            ids = ('intake', 'language', 'group')
            masks = [set(r['page'] for r in remaining if r[field] in missing) for field in ids]
            counts = [len(x) for x in masks]
            key = policy + (' without '+omit if omit else ' all pages')
            result[key] = dict(pages=len(remaining), missing_hours=counts[0], missing_language=counts[1],
                               missing_group=counts[2], complete=len(remaining)-len(set.union(*masks)))
    return result


def grading(kit, features):
    scripts = index(parse(kit['responses.csv']), 'code')
    need(features.keys() == scripts.keys(), 'coding identities')
    out = {}
    for linked, bonus, minimum, gate in product([0, 1], [0, 2, 4], range(4, 7), [0, 1]):
        supported, points = set(), {}
        for code, row in features.items():
            facts = [row['evidence'] == '1', row['initial_trade'] == '1' or
                     (bool(linked) and row['revised_trade'] == '1')]
            if linked:
                facts.append(row['carryover'] == '1')
            if all(facts):
                supported.add(code)
            points[code] = 2*sum(facts) + bonus*('|' in scripts[code]['first'])
        passed = {s for s, v in points.items() if v >= minimum and (not gate or s in supported)}
        key = f'linked {linked} style {bonus} threshold {minimum} gate {gate}'
        out[key] = dict(supported_margin=points['A']-points['C'], passes=len(passed),
                        slogan_pass=int('C' in passed), supported_fail=int('A' not in passed),
                        unsupported_passes=len(passed-supported), missed_supported=len(supported-passed))
    return out


def inspect():
    archive = kits(index(read(C/'inputs/handoff/control/projects_120.csv'), 'id'))
    areas = regional(archive['PH-02'])
    primary = areas['10 sites, device central, broadband central, floor 1']
    schedules_grid, baseline = schedules(archive['OR-01'])
    shift = schedules_grid['1-0-0']
    timetable = workshop('PH-01', 'Transit', 'itinerary.csv')
    need(timetable == (C/'extensions/people/itinerary.csv').read_bytes(), 'timetable identity')
    trips = travel(timetable)
    compare('PH-01', trips)
    coding = workshop('PH-03', 'Freshness', 'PH-03/codes.csv')
    need(coding == (C/'community/codes.csv').read_bytes(), 'historical coding identity')
    pages = historical(archive['PH-03'], coding)
    compare('PH-03', pages)
    features = index(read(C/'training/features.csv'), 'code')
    scores = grading(archive['HE-04'], features)
    compare('HE-04', scores)
    need(features['G']['carryover'] == '1', 'sensitivity source')
    alternate = grading(archive['HE-04'], {**features, 'G': dict(features['G'], carryover='0')})
    key = 'linked 1 style 0 threshold 6 gate 1'
    return report('id comparison extra_information checked_settings fields_per_setting sample_key measure '
                  'value contrast contrast_value', [
        ['PH-02', 'digital gaps', 'none', len(areas), len(primary),
         'central 10 sites floor 1', 'tracts above both', primary['above_both'],
         'eligible tracts', primary['eligible']],
        ['OR-01', 'schedule horizon', 'Overflow blocks.csv', len(schedules_grid), len(shift),
         'one bed no carry no buffer', 'extension cases', shift['original_cases'],
         'standalone cases', baseline['original_cases']],
        ['OR-01', 'changed demand', 'Overflow blocks.csv', len(schedules_grid), len(shift),
         'one bed no carry no buffer', 'unresolved', shift['unresolved'],
         'same rule on standalone demand', baseline['unresolved']],
        ['PH-01', 'timed return', 'Transit itinerary.csv', len(trips), 5,
         'Tue walk 5 delay 0 visit 120', 'compatible departures',
         trips['Tue walk 5 delay 0 visit 120']['compatible_departures'], 'departure options', 4],
        ['PH-03', 'historical codes', 'Freshness codes.csv', len(pages), 5,
         'all pages', 'strict missing hours', pages['Strict all pages']['missing_hours'],
         'generous missing hours', pages['Generous all pages']['missing_hours']],
        ['HE-04', 'script scores', 'instructor features.csv', len(scores), 6,
         key, 'passes', scores[key]['passes'], 'toggle G carryover to 0', alternate[key]['passes']]
    ])
