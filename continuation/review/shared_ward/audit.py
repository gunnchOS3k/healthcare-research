"""Private accounting against fixed source rows. No ward simulator imports."""
import argparse
import csv
import hashlib
import itertools
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
WARD = HERE.parent / 'ward_chain'
DECISIONS = HERE.parent / 'decisions'
DATA = WARD / 'results'
TABLE = DATA / 'comparison.csv'
REGISTRY_FILE = 'review/ward_chain/results/comparison.csv'
KEYS = 'early roster metres reserve cut_pct clean_min'.split()
OTHER = 'A02 G05 G18'.split()
FACTORS = 'RDC'
LEVELS = tuple(itertools.product(('0', '2'), ('0', '50'), ('45', '30')))
CONTEXTS = tuple(itertools.product(map(str, range(17)), ('standard', 'staggered'), ('300', '900')))
MEASURES = ('wait_min', 'early_wait_min', 'late_wait_min', 'night_min', 'board')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def records(path):
    with path.open(newline='', encoding='utf-8') as fd:
        return list(csv.DictReader(fd, strict=True))


def write(path, fields, rows):
    with path.open('x', newline='', encoding='utf-8') as fd:
        writer = csv.writer(fd, lineterminator='\n')
        writer.writerow(fields)
        writer.writerows(rows)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify(path):
    for entry in path.read_text().splitlines():
        expected, name = entry.split('  ', 1)
        require(digest(path.parent / name) == expected, 'changed input ' + name)


def extract(row, keys=KEYS):
    return tuple(row[k] for k in keys)


def unique(rows, keys):
    result = {extract(row, keys): row for row in rows}
    require(len(result) == len(rows), 'duplicate keys')
    return result


def blocks(rows):
    by_key = unique(rows, KEYS)
    require(set(by_key) == {k + v for k in CONTEXTS for v in LEVELS}, 'unbalanced blocks')
    return {k: {mask: by_key[k + v] for mask, v in enumerate(LEVELS)} for k in CONTEXTS}


def reconcile(cubes):
    """Read original summary controls, including both signs of the reservation comparison."""
    interaction = unique(records(DATA / 'interaction.csv'), KEYS[:4])
    protection = unique(records(DATA / 'reservation.csv'), KEYS[:3] + KEYS[4:])
    for context, cube in cubes.items():
        for h in (0, 4):
            src = interaction.pop(context + (cube[h]['reserve'],))
            for m in (*MEASURES, 'turnover_usd'):
                base, c, d, dc = [int(cube[h + j][m]) for j in range(4)]
                require(d + c - base - dc == int(src['interaction_' + m]), 'timing control')
                if m == 'wait_min':
                    require([base - d, base - c, base - dc] == [
                        int(src[k + '_saved_min']) for k in ('discharge_only', 'clean_only', 'both')
                    ], 'two-factor control')
                    for j in range(4):
                        row = cube[h + j]
                        require(int(row['wait_saved_min']) == base - int(row[m]), 'local baseline')
        for j in range(4):
            src = protection.pop(context + LEVELS[j][1:])
            for m in (*MEASURES, 'turnover_usd'):
                require(int(cube[j+4][m]) - int(cube[j][m]) == int(src['held_minus_pool_' + m]),
                        'reservation control')
    require(not interaction and not protection, 'extra control')


def linkage(table):
    """Map exact table rows after the shared-project exclusion."""
    edge_rows = records(DECISIONS / 'edges.csv')
    cases = {r['project']: r for r in records(DECISIONS / 'cases.csv')}
    questions = {r['candidate']: r for r in records(DECISIONS / 'questions.csv')}
    prior = unique(records(DECISIONS / 'pairs.csv'), ['a', 'b'])
    path_hash = digest(TABLE)
    assigned = {}
    for name in ['G02', *OTHER]:
        assigned[name] = set(questions[name]['projects'].split('|'))
        edges = [r for r in edge_rows if r['candidate'] == name]
        require(len(edges) == len(assigned[name]) and {r['project'] for r in edges} == assigned[name],
                'project mismatch')
        for edge in edges:
            case = cases[edge['project']]
            require(edge == dict(case, candidate=name) and name in case['papers'].split('|'),
                    'edge mismatch')
    out, endpoints = [], {}
    required = [('HA-03', 'reserve'), ('HA-04', 'cut_pct'), ('FS-02', 'clean_min')]
    for project, column in required:
        case = cases[project]
        require((case['file'], case['sha256'], int(case['settings'])) ==
                (REGISTRY_FILE, path_hash, len(table)), 'primary source mismatch')
        i, j = endpoints[project] = tuple(int(case['row_' + side]) for side in 'ab')
        require(2 <= i <= len(table)+1 and 2 <= j <= len(table)+1, 'bad line')
        a, b = table[i-2], table[j-2]
        require([k for k in KEYS if a[k] != b[k]] == [column], 'more than one control changed')
        m = case['field']
        for r, side in ((a, 'a'), (b, 'b')):
            require(r[column] == case['setting_'+side] and r[m] == case['value_'+side],
                    'setting or outcome mismatch')
        delta = int(b[m]) - int(a[m])
        require(delta == int(case['change']), 'signed mismatch')
        out.append((project, case['papers'], i, j, column, a[column], b[column], m, a[m], b[m],
                    delta, a['wait_min'], b['wait_min'], int(a['wait_min']) - int(b['wait_min']),
                    REGISTRY_FILE, path_hash))
    pairs = []
    for other in OTHER:
        g = assigned['G02']
        o = assigned[other]
        pair = prior[tuple(sorted(('G02', other)))]
        require(int(pair['projects']) == len(g & o) == 0 and pair['folders'] == '1', 'pair mismatch')
        def selected(remaining):
            return {p for p in remaining if cases[p]['file'] == REGISTRY_FILE
                    and cases[p]['sha256'] == path_hash}
        left, right = selected(g - o), selected(o - g)
        require(left == {'HA-04', 'FS-02'} and right == {'HA-03'}, 'wrong remaining projects')
        a, b = ({endpoints[p] for p in side} for side in (left, right))
        x, y = (set().union(*side) for side in (a, b))
        def pipes(values):
            return '|'.join(map(str, sorted(values)))
        pairs.append(('G02', other, len(o & g), pipes(left), pipes(right), pipes(x), pipes(y),
                      pipes(x & y), len(a & b), len(x | y), REGISTRY_FILE, path_hash))
    return out, pairs


def decompose(values):
    """Subset bit order R=4, D=2, C=1. Iterate in increasing mask order."""
    terms = {}
    for i in range(1, 8):
        saving = values[0] - values[i]
        terms[i] = saving - sum(term for j, term in terms.items() if j & i == j)
    joint = values[0] - values[7]
    alone = sum(terms[i] for i in (4, 2, 1))
    return [values[0], values[7], *(terms[i] for i in (4, 2, 1, 6, 5, 3, 7)), alone, joint, joint-alone]


def margins(values):
    for order in itertools.permutations(FACTORS):
        mask = 0
        contributions = {}
        for factor in order:
            next_mask = mask | {'R':4, 'D':2, 'C':1}[factor]
            contributions[factor] = values[mask] - values[next_mask]
            mask = next_mask
        total = sum(contributions.values())
        require(total == values[0] - values[7], 'path mismatch')
        yield (''.join(order), *(contributions[x] for x in FACTORS), total)


def run(out):
    for path in (HERE / 'inputs.sha256', WARD / 'proof.sha256', WARD / 'freeze.sha256'):
        verify(path)
    table = records(TABLE)
    require(len(TABLE.read_bytes().splitlines()) == len(table) + 1, 'nonphysical source rows')
    links, pairs = linkage(table)
    cubes = blocks(table)
    reconcile(cubes)
    effects, paths, summaries = [], [], []
    for context, cube in cubes.items():
        values = {m: [int(cube[j][m]) for j in range(8)] for m in MEASURES}
        changes = {m: decompose(v) for m, v in values.items()}
        for m, row in changes.items():
            effects.append((*context, m, *row))
        orders = list(margins(values['wait_min']))
        paths.extend((*context, *row) for row in orders)
        summary = []
        for column in range(1, 4):
            values_by_order = [x[column] for x in orders]
            lo, hi = min(values_by_order), max(values_by_order)
            summary += [lo, hi, Fraction(sum(values_by_order), 6), int(lo < 0 < hi)]
        opposite = changes['early_wait_min'][-2] * changes['late_wait_min'][-2] < 0
        summaries.append((*context, *summary, int(opposite)))
    out.mkdir(exist_ok=False)
    write(out/'links.csv', 'project candidates line_a line_b control a b field value_a value_b '
          'reported_change_b_minus_a wait_a wait_b wait_saved_a_minus_b file sha256'.split(), links)
    write(out/'pairs.csv', 'left right common_projects left_ward_projects right_ward_projects '
          'left_lines right_lines shared_lines identical_directed_pairs unique_lines file sha256'.split(), pairs)
    write(out/'effects.csv', KEYS[:3] + 'outcome base final R D C RD RC DC RDC single_sum joint residual'.split(), effects)
    write(out/'paths.csv', KEYS[:3] + 'order R D C joint'.split(), paths)
    write(out/'ranges.csv', KEYS[:3] + [
        a + '_' + b for a in FACTORS for b in ('min', 'max', 'average', 'both_signs')
    ] + ['opposed_group_joint_signs'], summaries)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('fresh_output_folder')
    name = parser.parse_args().fresh_output_folder
    if not name.isidentifier():
        parser.error('choose a new subdirectory name, e.g. replay')
    run(HERE / name)
