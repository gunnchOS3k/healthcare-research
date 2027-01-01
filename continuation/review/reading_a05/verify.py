"""A05. Verify frozen paired choices and printed aggregate arithmetic only."""
import csv
import hashlib
import json
from collections import defaultdict
from decimal import Decimal as D
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parents[2]/'projects/HF-01'
FINANCE = HERE.parents[1]/'finance'
BOARD = HERE.parent/'finance/results/board.csv'
FOUR = ((70000,30000), (90000,30000), (70000,35000), (90000,35000))


def require(condition, name):
    if not condition:
        raise ValueError(name)


def read(path):
    with path.open(newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def locked():
    for line in (HERE/'inputs.sha256').read_text().splitlines():
        digest, path = line.split('  ')
        require(hashlib.sha256((HERE/path).read_bytes()).hexdigest() == digest, path)


def cents(x):
    result = D(x)
    require(result.is_finite() and result == result.quantize(D('.01')), x)
    return result


def verify_rows(rows, terms, board=None):
    prior = board is None
    if not prior:
        require(len(rows) == len(board), 'board length')
    groups = defaultdict(dict)
    for line, r in enumerate(rows, 2):
        if prior:
            initial, steady = D(r['adoption_y1']), D(r['adoption_y2_to_y5'])
            path = (initial,steady,D(0),D(0),D(r['conversion_pct'])/100,initial,steady)
            cap, annual = int(r['capital_limit']), int(r['annual_operating_limit'])
        else:
            path = tuple(map(D, (r['initial'],r['steady'],r['months'],r['downtime'],r['conversion'])))
            path += (D(str(terms['base']['adoption_y1'])),D(str(terms['base']['adoption_y2_to_y5'])))
            cap, annual = int(r['capital']), int(r['annual'])
        allowed = {'manual': D(0)}
        offers = {}
        for name in ('subscribe', 'purchase'):
            option = terms['options'][name]
            fits = cap >= option['capital'] and annual >= option['annual_fee'] + option['training']
            status = r[name+('_feasible' if prior else '_permitted')]
            require(status == (str(fits) if prior else str(int(fits))), ('gross eligibility', line, name))
            offers[name] = cents(r[name+('_npv_usd' if prior else '_usd')])
            if fits:
                allowed[name] = offers[name]
        winner = max(allowed, key=allowed.get)
        require(r['preferred' if prior else 'choice'] == winner, ('choice', line))
        if prior:
            require(cents(r['winner_npv_usd']) == allowed[winner], ('selected value',line))
        else:
            earlier = board[line-2]
            alternative = allowed.get('subscribe', D(0))
            other = max(D(0), alternative)
            require(int(earlier['case']) == line-1 and earlier['choice'] == winner, ('board key',line))
            require(cents(earlier['best_other_usd']) == other, ('board comparator',line))
            require(cents(earlier['purchase_advantage_usd']) == offers['purchase']-other,
                    ('board advantage',line))
        require((cap,annual) not in groups[path], ('duplicate',line))
        groups[path][cap,annual] = (line, winner, allowed[winner], offers, set(allowed))
    expected = set(FOUR)
    if prior:
        expected.update({(88000,30000),(88000,35000)})
    for key, cells in groups.items():
        require(set(cells)==expected, ('partial group',key))
        require(all(c[3]==cells[FOUR[0]][3] for c in cells.values()), ('offer changes',key))
        if prior:
            for op in (30000,35000):
                require(cells[88000,op][1:]==cells[90000,op][1:],('capital duplicates',key))
    return groups


def verify_named(original):
    cases = read(ORIGINAL/'results/decisions.csv')
    seen = defaultdict(set)
    for line,r in enumerate(cases, 2):
        a,b = D(r['adoption_y1']),D(r['adoption_y2_to_y5'])
        group = (a,b,D(0),D(0),D(r['conversion']),a,b)
        cap = int(r['capital_limit']),int(r['annual_operating_limit'])
        _, choice, _, bids, eligible = original[group][cap]
        who = r['option']
        require(r['preferred'] == str(choice == who) and r['feasible'] == str(who in eligible)
                and cents(r['npv_usd']) == bids.get(who, D(0)), ('named decision',line))
        seen[r['scenario']].add(who)
    require(len(seen)==7 and len(cases)==21 and all(v == {'subscribe','purchase','manual'}
            for v in seen.values()), 'named completeness')


def paired(source, groups):
    for key, cells in groups.items():
        ll, hl, lh, hh = (cells[limits] for limits in FOUR)
        base, capital, operating, both = (c[2] for c in (ll,hl,lh,hh))
        c1, c2 = capital-base, both-operating
        o1, o2 = operating-base, both-capital
        overlap = c1-c2
        require(0 <= overlap == o1-o2 and min(c2,o2)>=0, ('budget monotonicity',key))
        first = 'neither' if both==0 else 'tie' if c1==o1 else 'capital' if c1>o1 else 'annual'
        amounts = (base,capital,operating,both,c1,c2,o1,o2,overlap)
        yield (source, *(str(x) for x in key), ll[0], hl[0], lh[0], hh[0],
               *(f'{v:.2f}' for v in amounts), first)


def printed():
    """Amounts from the original board presentation, EPR capital update and primary lead."""
    # Each row returns the audited quantity, printed comparator if available and residual.
    def row(label, locator, unit, value, published=None):
        delta = '' if published is None else value - published
        return label, locator, unit, value, '' if published is None else published, delta
    annual_n = 1420+1453+1393+1412
    yield row('years_to_table','Modi_Table1','hospital_years',annual_n,5678)
    yield row('years_to_abstract','Modi_Results','hospital_years',annual_n,5768)
    # Subsequent full-text check after the design freeze. Do not infer exclusions.
    yield row('years_to_methods','Modi_Methods','hospital_years',annual_n,5897)
    # Sheffield Health and Social Care NHS Foundation Trust, 22 December 2021.
    yield row('capital_year0','FBC_p4','GBP',300000-479979,-179979)
    yield row('capital_total','FBC_p4','GBP',6736000-4254367,2481633)
    pressure = 906995 - (470970+904884+1696241+985852)
    yield row('income_expenditure_0_to_3','FBC_p4','GBP',pressure,-3150952)
    cost, benefits = 12610978, 13604925
    yield row('nominal_balance','FBC_p4','GBP',benefits-cost,993947)
    yield row('half_realization','FBC_p8','GBP',D(benefits)/2-cost)
    yield row('nominal_break_even','FBC_p4','percent',round(D(cost)*100/benefits,6))
    yield row('discounted_gross_sum','FBC_p7','GBP',3604362+5050910,8655273)
    benefit_pv = 10822155+23568454
    yield row('economic_value','FBC_p7','GBP',benefit_pv-8655273,25735336)
    yield row('benefit_to_cost','FBC_p7','ratio',round(D(benefit_pv)/8655273,1),D('4.0'))
    yield row('three_deduction_check','FBC_p7','GBP',25735336-1138843-939715-3209790,21386702)
    yield row('revised_epr_only','Capital_section8','GBP_000',624+951,1575)


def save(path, fields, rows):
    with path.open('w', encoding='utf8',newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(fields.split())
        w.writerows(rows)


def build(out):
    locked()
    terms = json.loads((ORIGINAL/'inputs.json').read_text())
    require(terms == json.loads((FINANCE/'HF-01/inputs.json').read_text()), 'terms')
    original = verify_rows(read(ORIGINAL/'results/grid.csv'),terms)
    verify_named(original)
    extension = verify_rows(read(FINANCE/'results/HF-01.csv'),terms,read(BOARD))
    common = set(original)&set(extension)
    for k in common:
        for b in FOUR:
            require(original[k][b][1:]==extension[k][b][1:], ('shared outcome',k,b))
    require((len(original),len(extension),len(common))==(42,96,4), 'scope')
    out.mkdir(exist_ok=True)
    save(out/'paired.csv',
         'source purchase_first purchase_later months downtime conversion subscription_first '
         'subscription_later line_LL line_HL line_LH line_HH LL HL LH HH capital_first '
         'capital_second annual_first annual_second overlap greater_first_gain',
         (r for tag, table in [('original',original),('extension',extension)] for r in paired(tag,table)))
    save(out/'printed.csv', 'calculation location unit computed printed computed_minus_printed', printed())


if __name__=='__main__':
    build(HERE/'results')
