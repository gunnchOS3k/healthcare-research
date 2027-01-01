"""Read-only controls from the private comparison exercises."""
from csv import DictReader
from hashlib import sha256
from itertools import product
from pathlib import Path

HOME = Path(__file__).resolve().parent
ROOT = HOME.parents[1]
PREV = ROOT / 'comparison'
FILES = {'GH-04':'itineraries.csv', 'HP-01':'reviews.csv', 'HP-04':'demand.csv'}


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def read(path):
    with path.open(newline='', encoding='utf-8') as stream:
        return list(DictReader(stream))


def inputs():
    require(sha256((HOME/'inputs.sha256').read_bytes()).hexdigest() ==
            (HOME/'frozen.txt').read_text().splitlines()[1].split()[0], 'Manifest changed')
    for line in (HOME/'inputs.sha256').read_text().splitlines():
        digest, path = line.split(maxsplit=1)
        require(sha256((HOME/path).read_bytes()).hexdigest() == digest, f'Input changed {path}')
    data = []
    for key, filename in FILES.items():
        rows = read(PREV/key/'inputs'/filename)
        ids = [row.get('id',row.get('month')) for row in rows]
        require(rows and len(set(ids))==len(ids) and all(ids), 'Missing or duplicate identifier')
        data.append(rows)
    return data


def historical_trips(rows):
    for row, delta in product(rows, (0, -1, 1)):
        key = row['id']
        km = int(row['km_one_way']) + delta
        count = int(row['same_week_returns'])
        total = 2 * km * count
        east = int(km >= 100 or (count >= 2 and total >= 200))
        west = int(km >= 101)
        yield [f'{key} offset {delta}', east-west, km, total, east, west]


def historical_reviews(rows):
    for row, area, mode in product(rows, ('US', 'UK'), ('one','full')):
        subject = 'treatment_checked' if area=='US' else 'service_checked'
        fields = [subject,'channel_checked']
        if row['notice']=='offer':
            fields.append('promotion_reviewed')
        defects = [row[field]=='0' for field in fields]
        visible = sum(defects[:1] if mode=='one' else defects)
        held = int(any(defects))
        yield [f"{row['id']} {area} {mode}", visible, held * (visible==0), held]


def historical_fees(rows):
    months = [int(r['visits']) for r in rows]
    summaries, details = [], []
    for loss, price, delay in product((0,20,35,100), (30,45,60), (0,1)):
        label = f'denial {loss} fee {price} lag {delay}'
        costs = [2400+12*n for n in months]
        units = [n*(100-loss)//100 for n in months]
        earned = [n*price for n in units]
        bank = [0]
        for m in range(1,len(rows)+1):
            cash = earned[m-1-delay] if m > delay else 0
            bank.append(sum(earned[:m-delay])-sum(costs[:m]))
            due = sum(earned[:m])-sum(earned[:m-delay])
            details.append([label,m,months[m-1],units[m-1],costs[m-1],cash,bank[-1],due])
        paid = sum(units)
        required = -(-sum(costs)*100//paid)/100 if paid else 'undefined'
        summaries.append([label,paid,sum(costs),required,bank[-1],due,min(bank),sum(earned)-sum(costs)])
    return summaries, details


def replay(trips, messages, volumes):
    summaries, months = historical_fees(volumes)
    out = []
    for key, rows in zip((*FILES,'payments'),(list(historical_trips(trips)),
                                              list(historical_reviews(messages)),summaries,months)):
        path = PREV/'results'/(key+'.csv')
        actual = [list(map(str, r)) for r in rows]
        require(actual==[list(r.values()) for r in read(path)], f'Prior row mismatch {key}')
        if key != 'payments':
            require(path.read_bytes()==(ROOT/'labs'/key/'comparison.csv').read_bytes(), f'Lab mismatch {key}')
            out.append(dict(project=key, prior_rows=len(rows), lab_rows=len(rows),
                            month_rows=len(months) if key=='HP-04' else 0))
    return out
