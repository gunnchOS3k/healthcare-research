"""Read as a learner, without importing the assembler, control map or tutor.

Output stays on stdout and contains derived verifier expectations only.
"""
import csv
from decimal import Decimal, ROUND_HALF_UP
import json
from pathlib import Path
import re

LABS = Path(__file__).resolve().parents[2]/'labs'


def require(ok, context):
    if not ok:
        raise ValueError(context)


def parse(pattern, block):
    match = re.search(pattern, block, re.MULTILINE)
    require(match is not None, (pattern, block[:160]))
    return match.groups()


def csv_rows(filename):
    with filename.open(encoding='utf-8-sig', newline='') as source:
        return list(csv.DictReader(source))


def label_pairs(text):
    return [s.split(' = ', 1) for s in re.split(r' · (?=[A-Za-z0-9 ]+ = )', text)]


def rounded(number):
    value = number.quantize(Decimal('0.000001'), rounding=ROUND_HALF_UP)
    return format(value, ',f').rstrip('0').rstrip('.')


def check(base):
    k = base.name
    prompt = (base/'lesson.md').read_text().rsplit('## First practice session · read a comparison', 1)[1]
    first, label = parse(r'^Open Experiment\. Select (.+?)\. Choose Keep for comparison\. Find (.+?)\. Write down', prompt)
    second, = parse(r'^Select (.+?)\. Read the labels as printed', prompt)
    measure, = parse(r'^2\. What happened to (\w+)\?', prompt)
    require(measure.replace('_', ' ') == label, k+' reading name')
    a,b = map(int, parse(r'^Use All settings to check lines (\d+) and (\d+)', prompt))
    table = csv_rows(base/'comparison.csv')
    expected = [label_pairs(first), label_pairs(second)]
    columns = list(table[0])[:len(expected[0])]
    require(measure not in columns, k+' outcome also used as control')
    values = []
    for pairs, line in zip(expected, (a,b)):
        require([name.replace('_',' ') for name in columns]==[name for name, v in pairs],
                k+' written controls')
        matching = [n for n,r in enumerate(table, 2) if [r[name] for name in columns] ==
                    [v for name,v in pairs]]
        require(matching == [line], (k, matching, line))
        values.append(table[line-2][measure])
    require(a != b and all(values) and values[0]!=values[1], k+' distinct pair')
    key = (base/'key.md').read_text().rsplit('## Comparison check',1)[1].split('## Oral review')[0]
    printed, = parse(rf'^2\. {measure} on lines {a} and {b} — (.+?)\. Interpret as ', key)
    board = (base/'board.md').read_text().rsplit('## Evidence to put on the board',1)[1]
    evidence = f'Read {measure} from lines {a} and {b} of comparison.csv. The values are {values[0]} and {values[1]}.'
    require(evidence in board, k+' printed briefing')
    if ' → ' in printed:
        require(printed == ' → '.join(values), k+' printed statuses')
        require('Read the exact second status' in prompt, k+' category instructions')
        checks = dict(answer=values[1], reverse=values[0], display=values, kind='label')
    else:
        one,two = map(Decimal, values)
        answer = two - one
        minuend,subtrahend,shown = parse(r'^(.+) − \((.+)\) = (.+)$', printed)
        require([minuend,subtrahend]==[values[1],values[0]] and Decimal(shown)==answer and answer,
                k+' printed subtraction')
        require('Subtract the first reading from the second' in prompt, k+' ordering')
        display = [rounded(one), rounded(two)]
        screen = Decimal(display[1].replace(',','')) - Decimal(display[0].replace(',',''))
        require(abs(screen-answer) <= Decimal('.000001'), k+' display precision')
        checks = dict(answer=shown, reverse=str(-answer), display=display, kind='number',
                      visible_difference=str(screen), rounded=str(answer.quantize(
                          Decimal('.000001'), rounding=ROUND_HALF_UP)))
    # Target status readings that can be confused with arithmetic. A blank,
    # explicit undefined result and valid signed minus one have different meanings.
    statuses, codes = [], {}
    if '## Reading the export' in prompt:
        fields, message = parse(r'^In (.+?), the value −1 is a status code[.] (.+?)[.] Leave it', prompt)
        codes = {name: message for name in fields.split(', ')}
        require(set(codes) <= set(table[0]), k+' missing legend fields')
    for name in list(table[0])[len(columns):]:
        for n, row in enumerate(table, 2):
            raw = row[name]
            if raw == '':
                require((k,name)==('HI-02','after_field'), k+' unexpected missing field')
                value = 'Not available'
            elif raw == 'undefined':
                require((k,name)==('HP-04','fee_floor_usd'), k+' unexpected undefined')
                value = raw
            elif raw == '-1' and name in codes:
                value = codes[name]
            elif raw == '-1':
                require((k,name)==('HE-02','count_error'), k+' unexpected minus one')
                value = raw
            else:
                continue
            statuses.append(dict(field=name, value=value, raw=raw, line=n,
                                 knobs=[row[f] for f in columns]))
    return dict(id=k, measure=measure, selectors=expected, field=label,
                lines=[a,b], printed=printed, evidence=evidence, probes=statuses, **checks)


def main():
    ids = [r['id'] for r in csv_rows(LABS/'catalog.csv')]
    require(len(ids)==len(set(ids))==120, '120 studies expected')
    for k in ids:
        require(re.fullmatch(r'[A-Z]{2}-[0-9]{2}', k), 'unexpected study label')
        for name in ['lesson.md', 'key.md', 'board.md', 'comparison.csv']:
            file = LABS/k/name
            require(file.resolve() == file and file.is_file(), 'exercise path changed')
    results = [check(LABS/k) for k in ids]
    probes = [p for x in results for p in x['probes']]
    require(len(probes)==276 and sum(p['value']=='-1' for p in probes)==20,
            'status or signed count coverage changed')
    require(sum(x['kind']=='number' for x in results)==115, 'expected 115 arithmetic drills')
    return results


if __name__ == '__main__':
    print(json.dumps(main()))
