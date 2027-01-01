"""Deterministic, offline private G11 review. Writes generated files here only."""
from pathlib import Path
from itertools import product
from collections import Counter
import csv
import io
import re
import sheets

HERE = Path(__file__).resolve().parent
C = HERE.parents[1]
LAB = C / 'labs'
CAT = LAB / 'catalog.csv'
REGISTRY = C / 'inputs/handoff/control/projects_120.csv'
FEE_RAW = C / 'supplies/SC-05/inputs/packages.csv'
PHRASE = re.compile(
    r"Read (\S+) from lines (\d+) and (\d+) of comparison\.csv\. "
    r"The values are (.+?) and (.+?)\. Change (.+)\. Read as (.+)\. "
    r"This is a practice contrast\.")
# Descriptive text cue only. Even an explicit cap or receipt is not an intervention price.
MONEY = re.compile(r"(?:\$|USD )[\d,]+(?:\.\d+)?|\b\d[\d,]*(?:\.\d+)?[ -](?:thousand )?dollars?\b")
WORKED = set(sheets.CASES)


def require(ok, label):
    if not ok:
        raise ValueError(label)


def read(path, sep=','):
    with path.open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f, delimiter=sep))
    require(rows and all(None not in r and None not in r.values() for r in rows), path)
    return rows


def tabulate(rows):
    out = io.StringIO(newline='')
    writer = csv.DictWriter(out, list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue()


def after(lines, label):
    require(lines.count(label) == 1, label)
    n = lines.index(label) + 1
    return n+1, lines[n]


def verify_pair(sentence, rows):
    m = PHRASE.fullmatch(sentence)
    require(m, sentence)
    field, i, j, x, y, change, unit = m.groups()
    a, b = int(i)-2, int(j)-2
    require(0 <= a < len(rows) and 0 <= b < len(rows) and a != b, sentence)
    require(rows[a].get(field) == x and rows[b].get(field) == y and x != y, sentence)
    return dict(field=field, first_line=i, first_value=x, second_line=j, second_value=y,
                unit=unit, practice_change=change)


def evidence():
    projects = read(REGISTRY)
    catalog = read(CAT)
    notes = read(HERE / 'notes.psv', '|')
    ids = [r['id'] for r in projects]
    require(len(ids) == len(set(ids)) == 120 and [r['id'] for r in notes] == ids
            and [r['id'] for r in catalog] == ids, 'inventory')
    result = []
    for n, (r, lab, note) in enumerate(zip(projects, catalog, notes), 1):
        key = r['id']
        folder = LAB / key
        memo = (folder / 'memo.md').read_text(encoding='utf-8').strip()
        board = (folder / 'board.md').read_text(encoding='utf-8')
        table = folder / 'comparison.csv'
        rows = read(table)
        require(len(rows) == int(lab['rows']) and
                len(table.read_text().splitlines()) == len(rows)+1, key+' table')
        require(n == int(r['order']) and memo and
                board.startswith('# '+key+' • Board discussion · '+lab['evidence']+'\n') and
                '## 2. Evidence\n'+memo in board, key+' memo or evidence class')
        lines = board.splitlines()
        decision_line, question = after(lines, '## 1. Decision')
        practice_line, prompt = after(lines, '## Evidence to put on the board')
        cost_line, cost = after(lines, '## Cost, distribution and next measurement')
        challenge_line, challenge = after(lines, '## 3. Challenge')
        portfolio_line, portfolio = after(lines, '## Portfolio record')
        require(question == r['question'] and '?' in cost and
                r['planned_output'] in portfolio and 'No individual achievement is recorded.' in portfolio, key+' board')
        require('Put resource use and actual cash outlays on separate lines.' in lines[cost_line], key)
        first_field = next(iter(rows[0])).replace('_', ' ')
        require(challenge.startswith(f'Which assumption about {first_field} is most fragile?'), key+' challenge')
        anchor = note['memo_anchor']
        require(anchor and note['priority'] in ('S','C','R') and
                note['resource_to_price'] and note['decision_check'], key+' review')
        memo_line = next((k for k, t in enumerate((folder/'memo.md').read_text().splitlines(),1)
                          if anchor in t), 0)
        require(memo_line, key+' memo source changed')
        cue = MONEY.search(memo)
        result.append(dict(order=n, id=key, priority=note['priority'],
                           resource_to_price=note['resource_to_price'], decision_check=note['decision_check'],
                           worked_aid=key+'.html' if key in WORKED else '',
                           memo=f'labs/{key}/memo.md', memo_line=memo_line, anchor=anchor,
                           memo_currency_example=cue.group() if cue else '',
                           board=f'labs/{key}/board.md', decision_line=decision_line,
                           practice_line=practice_line, cost_line=cost_line,
                           challenge_line=challenge_line, challenge_label=first_field,
                           portfolio_line=portfolio_line, source_type=lab['evidence'],
                           comparison=f'labs/{key}/comparison.csv', **verify_pair(prompt, rows)))
    return result


def fee_options(halved=0, extra=0):
    goods = read(FEE_RAW)
    require([g['item'] for g in goods] == list('ABCDE'), 'item order')
    parts = []
    for good in goods:
        n, base, light, grams, small, limit = (int(good[field]) for field in
            ('required_lots','standard_usd','light_usd','standard_g','light_g','light_limit'))
        n += extra
        parts.append([((n-k)*grams+k*small, ((n-k)*base+k*light)*100, k)
                      for k in range(min(n, limit//(1+halved))+1)])
    return [(sum(a),sum(b),tuple(k)) for choice in product(*parts) for a,b,k in [zip(*choice)]]


def quote(pool, cap, cents):
    require(type(cents) is int and cents >= 0 and type(cap) is int and cap >= 0, 'integer cents')
    adjusted = [(g, cost+sum(k)*cents, k) for g,cost,k in pool]
    feasible = [p for p in adjusted if p[1] <= cap]
    if not feasible:
        return dict(cap_cents=cap, fee_cents=cents, feasible=0, funding_gap_cents=min(r[1] for r in adjusted)-cap,
                    light_mix='', light_lots='', spend_cents='', grams='')
    g, cost, k = min(feasible)
    return dict(cap_cents=cap, fee_cents=cents, feasible=len(feasible), funding_gap_cents=0,
                light_mix='/'.join(map(str,k)), light_lots=sum(k), spend_cents=cost, grams=g)


def funding():
    rows = []
    for r in read(LAB / 'SC-05/comparison.csv'):
        cap, half, extra = map(int,r['setting'].split('-'))
        calc = quote(fee_options(half,extra),cap*100,0)
        require(calc['feasible'] == int(r['feasible_mixes']) and
                calc['funding_gap_cents'] == 100*int(r['funding_gap_usd']), r)
        if calc['feasible']:
            require(calc['light_mix'] == '/'.join(r[c] for c in 'ABCDE') and
                    calc['grams'] == int(r['waste_g']) and calc['spend_cents'] == 100*int(r['spend_usd']),r)
        else:
            require(all(r[c]=='-1' for c in ['waste_g','spend_usd',*'ABCDE']), r)
        rows.append(dict(case=r['setting'], **calc))
    pool = fee_options()
    ordinary = quote(pool,150000,0)
    limit = (150000-ordinary['spend_cents'])//ordinary['light_lots']
    for fee in [limit,limit+1]:
        rows.append(dict(case='1500-0-0', **quote(pool,150000,fee)))
    return rows


def export():
    return {'evidence.csv':tabulate(evidence()), 'orders.csv':tabulate(funding()),
            **{key+'.html': sheets.render(key) for key in sorted(WORKED)}}


if __name__ == '__main__':
    files = export()
    for filename, body in files.items():
        (HERE/filename).write_bytes(body.encode('utf-8'))
    print('entries by review priority', Counter(r['priority'] for r in evidence()))
