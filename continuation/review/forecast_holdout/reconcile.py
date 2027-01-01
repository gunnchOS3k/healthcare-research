"""Independent reconstruction of the original and the prior extension, no imported study code."""
from datetime import date, timedelta
from fractions import Fraction
from model import ORIGINAL, TECH, AREAS, GROUPS, DAY1, DEN, POINTS, check, read, load, predict


def replay(training, days, source):
    past = list(training)
    outputs = {}
    for t in range(days):
        weights, lags = predict(past[-63:], False, None)
        y = source(t)
        for i, area in enumerate(AREAS):
            for method, counts in weights.items():
                if method == 'frozen':
                    continue
                outputs[t+1, i, method] = (y[i], Fraction(counts[i], DEN[method]),
                                           lags[i] if method == 'neighbors3' else ())
        past.append(y)
    return outputs


def metrics(out, first, last, group, method):
    series = [out[t, i, method] for t in range(first, last+1) for i in GROUPS[group]]
    errors = [y-f for y, f, _ in series]
    total, n = sum(y for y, _, _ in series), len(series)
    gap, loss, misses = sum(max(e, 0) for e in errors), sum(abs(e) for e in errors), sum(e>0 for e in errors)
    return dict(days=n, actual=total, mae=loss/n, wape_pct=loss*100/total,
                under_days=misses, under_pct=Fraction(100*misses, n), shortfall=gap,
                shortfall_pct=gap*100/total, bias=-sum(errors)/n)


def verify(old):
    original = replay(old[:63], 112, lambda t: old[t+63])
    prior = read(ORIGINAL / 'results/predictions.csv')
    seen = set()
    for row in prior:
        i, method = AREAS.index(row['area']), row['model']
        target = date.fromisoformat(row['target'])
        t = 113 + (target - DAY1).days
        key = t, i, method
        check(key not in seen and key in original, 'Date or model mismatch')
        seen.add(key)
        y, f, selected = original[key]
        check(int(row['actual']) == y and row['forecast'] == f'{float(f):.6f}', 'Forecast mismatch')
        check(row['abs_error'] == f'{float(abs(y-f)):.6f}' and
              abs(float(row['shortfall']) - float(max(y-f,0))) <= 0.000000501, 'Score mismatch')
        check(tuple(map(int, row['selected_lags'].split())) == selected, 'Tie mismatch')
        check(row['origin'] == (target - timedelta(days=1)).isoformat(), 'Forecast origin mismatch')
    check(seen == original.keys(), 'Original rows missing')
    baseline = read(ORIGINAL / 'results/summary.csv')
    for row in baseline:
        values = metrics(original, 1, 112, row['group'], row['model'])
        check(all(abs(float(row[k])-float(v)) <= 0.000000501 for k, v in values.items()), 'Summary mismatch')

    previous = {'original': original}
    for arm in ('low_step', 'high_pulse'):
        def source(t):
            values = [(sum(series)+2)//4 for series in zip(*old[-28 + t % 7::7])]
            if arm == 'low_step' and 14 <= t < 28:
                values[0] += 6
                values[1] += 6
            elif arm == 'high_pulse' and t % 5 == 4:
                values[2] += 20
                values[3] += 20
            return values
        previous[arm] = replay(old, 56, source)
    rows = read(TECH / 'results/AI-01.csv')
    for row in rows:
        arm, period, group, method = row['setting'].split()
        first, last = map(int, period.split('-'))
        scores = metrics(previous[arm], first, last, group, method)
        check(all(abs(float(row[k])-float(v)) <= 0.00000000501 for k, v in scores.items()), row['setting'])
        check(POINTS[method] == int(row['explanation_points']), 'Rubric drift')
    check((len(prior), len(baseline), len(rows)) == (1792, 28, 196), 'Earlier evidence omitted')
    return len(prior), len(baseline), len(rows)


if __name__ == '__main__':
    print('Matched forecast rows, original summaries, extension scores', *verify(load()))
