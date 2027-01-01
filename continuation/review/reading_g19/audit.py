"""G19. Information-set planning on fictional tray edits, offline and deterministic."""
import csv
from functools import lru_cache
from hashlib import sha256
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
OLD = HERE.parents[1] / 'ergonomics'
PRIOR = HERE.parent / 'workplace_tasks' / 'results'
WORLDS = ('pending_Gold', 'pending_Blue', 'saved_Gold', 'saved_Blue')
KEYS = 'access inspection content undo reversal budget'
ACTIONS = ('Review', 'Set Gold', 'Undo', 'Save', 'Finish')


def read(path):
    with path.open(encoding='utf8', newline='') as file:
        return list(csv.DictReader(file))


def export(path, names, rows):
    with path.open('w', encoding='utf8', newline='') as file:
        writer = csv.writer(file, lineterminator='\n')
        writer.writerow(names.split())
        writer.writerows(rows)


def equal(path, expected, count=None):
    given = read(path)
    if len(given) != len(expected):
        raise ValueError(path)
    for i, (old, new) in enumerate(zip(given, expected), 2):
        if list(old.values())[:count] != [str(round(v, 6) if isinstance(v, float) else v) for v in new]:
            raise ValueError((path, i, old, new))
    return (path.parent.parent.name + '/' + path.name, len(given), len(expected[0]))


def controls(out):
    # Use independent item grouping and recompute the historical projections.
    rows = [list(map(int, r.values())) for r in read(OLD/'EX-03/inputs/entries.csv')]
    ledger, summary, access, examples, signals = [], [], [], [], []
    for uptake, repair in product((100, 50, 0), (20, 60, 180)):
        active = [r for r in rows if r[2] <= uptake and not r[6]]
        missing = sum(r[2] <= uptake and r[6] for r in rows)
        errors = [r for r in active if r[7]]
        saved = sum(m-a-v-repair*e for _, _, _, m, a, v, _, e in active) - (14400 if active else 0)
        for month, i, d, m, a, v, off, e in rows:
            path = 'manual' if d > uptake else 'fallback' if off else 'repair' if e else 'verified'
            use = int(path in ('repair', 'verified'))
            ledger.append((uptake, repair, month, i, path, use, use*e, m, (m, a+v+e*repair)[use]))
        for fee, factor in product((0, 300), (0.5, 0)):
            billed = fee if active else 0
            cutoff = saved/len(errors) + repair if errors else -1
            net = (saved/100)*(factor if saved > 0 else 1) - billed
            summary.append((f'{uptake}-{repair}-{fee}-{factor}', len(active), len(errors),
                            saved/60, cutoff, int(bool(errors)), billed, net, missing))
        if not uptake:
            continue
        for k, policy, route in product((0, 2, 5), ('checkpoint', 'restart'), ('both', 'text', 'voice', 'none')):
            hits = errors[k-1::k] if k else []
            text, voice = route in ('both', 'text'), route in ('both', 'voice')
            take = ('resume' if text else 'held') if policy == 'checkpoint' else (
                'repeat' if voice else 'manual' if text else 'held')
            lost = len(hits) if take == 'held' else 0
            keys = (uptake, repair, k, policy, route)
            access.append(keys + (len(active), missing, len(errors), len(hits), len(hits)-lost,
                                  lost, len(rows)-lost))
            if hits:
                month, i, _, m, a, v, _, _ = hits[0]
                rest = {'resume': 8+v+repair/2, 'repeat': a+v+repair, 'manual': m, 'held': 0}[take]
                if isinstance(rest, int):
                    rest = float(rest)
                examples.append(keys + (month, i, take, m, a, v, repair/2, rest,
                                        a+v+repair/2+rest, int(not lost)))
            if keys == (100, 20, 5, 'checkpoint', 'text'):
                signals = [(e[0], e[1], j*k) for j, e in enumerate(hits, 1)]
    # The prior interruption grid is in ascending uptake order.
    checks = [
        equal(OLD/'results/EX-03.csv', summary),
        equal(OLD/'results/replay.csv', ledger),
        equal(PRIOR/'EX-03.csv', sorted(access, key=lambda x: x[0]), 12),
        equal(PRIOR/'example.csv', sorted(examples, key=lambda x: x[0]))]
    export(out/'controls.csv', 'table rows fields_checked', checks)
    export(out/'triggers.csv', 'month entry global_mismatch', signals)


def available(route, access):
    return access != 'none' and (route == 'either' or (route == 'text' and access in ('both', 'text')))


def show(world, content):
    return world if content == 'both' else world.split('_')[int(content == 'value')]


def transition(state, command, undo, allow):
    """A response is observable only after a command valid throughout the belief set."""
    phase, value = state.split('_')
    if command == 'Review' and phase == 'pending':
        return 'reviewed_' + value, value
    if command == 'Set Gold' and phase in ('pending', 'reviewed'):
        return 'pending_Gold', 'written'
    if command == 'Undo' and undo and phase == 'saved' and (value == 'Blue' or allow):
        return 'pending_' + value, 'reopened'
    if command == 'Save' and state == 'reviewed_Gold':
        return 'saved_Gold', 'saved'
    if command == 'Finish' and state == 'saved_Gold':
        return 'done', 'finished'
    return None


@lru_cache(None)
def plan(states, left, undo, allow):
    """AND across possible observations, OR across feasible actions, with worst length."""
    if states == ('done',):
        return 0, ''
    if left == 0:
        return None
    best = None
    for cmd in ACTIONS:
        moves = [transition(s, cmd, undo, allow and len(states) > 1) for s in states]
        if None in moves:
            continue
        branches = {}
        for dest, label in moves:
            branches.setdefault(label, set()).add(dest)
        options = [plan(tuple(sorted(group)), left-1, undo, allow) for group in branches.values()]
        if None in options:
            continue
        length = 1 + max(opt[0] for opt in options)
        if best is None or length < best[0]:
            best = (length, cmd)
    return best


def replay(access, inspection, content, undo, reversal, budget, world):
    if not available(inspection, access):
        return world, 'unavailable', 0, '', 0, 0
    observed = show(world, content)
    states = tuple(sorted(s for s in WORLDS if show(s, content) == observed))
    seq, state, needless = ['Inspect'], world, 0
    route, allow = available(undo, access), reversal == 'allow'
    while state != 'done':
        answer = plan(states, budget-len(seq), route, allow)
        if answer is None:
            if len(seq) > 1:
                raise RuntimeError('Unfinishable partial plan')
            return world, observed, 0, 'Inspect', 1, 0
        cmd = answer[1]
        needless += int(cmd == 'Undo' and state == 'saved_Gold')
        moves = {s: transition(s, cmd, route, allow and len(states) > 1) for s in states}
        state, label = moves[state]
        states = tuple(sorted({dest for dest, seen in moves.values() if seen == label}))
        seq.append(cmd)
    return world, observed, 1, '|'.join(seq), len(seq), needless


def build(out):
    for line in (HERE/'inputs.sha256').read_text().splitlines():
        expected, path = line.split('  ')
        if sha256((HERE/path).read_bytes()).hexdigest() != expected:
            raise ValueError(path)
    out.mkdir(exist_ok=True)
    controls(out)
    grid, traces = [], []
    for keys in product(('both', 'text', 'voice', 'none'), ('text', 'either'),
                        ('value', 'state', 'both'), ('absent', 'text', 'either'),
                        ('protect', 'allow'), (5, 6)):
        rows = [replay(*keys, world) for world in WORLDS]
        traces.extend(keys + r for r in rows)
        solved = [r[4] for r in rows if r[2]]
        grid.append(keys + (len(solved), 4-len(solved), 1-rows[3][2],
                            sum(r[5] for r in rows), max(solved, default='')))
    export(out/'choices.csv', KEYS+' solved held saved_blue_unresolved avoidable_undos worst_solved', grid)
    export(out/'traces.csv', KEYS+' world observation solved commands steps avoidable_undos', traces)


if __name__ == '__main__':
    build(HERE/'results')
