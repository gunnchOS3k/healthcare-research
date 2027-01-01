"""Local B02 value audit. Read source rows, never call a receiver or validator."""
import csv
import hashlib
from collections import Counter
from datetime import datetime
from decimal import Decimal as D
from itertools import product
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
OLD = HERE.parents[2] / 'projects/HI-05'
LAB = HERE.parents[1] / 'informatics'
ROOT = 'https://example.org/fhir/'
SESSION = 'lab-12'
UCUM = 'http://unitsofmeasure.org'
IDS = ('series', 'stream', 'trial')


def require(test, reason):
    if not test:
        raise ValueError(reason)


def pinned():
    for line in (HERE / 'inputs.sha256').read_text().splitlines():
        digest, path = line.split('  ', 1)
        require(hashlib.sha256((HERE / path).read_bytes()).hexdigest() == digest, path)


def rows(path):
    with (HERE / path).open(newline='', encoding='utf-8') as file:
        return list(csv.DictReader(file))


def dump(folder, name, table):
    with (folder / (name + '.csv')).open('x', newline='', encoding='utf-8') as file:
        writer = csv.DictWriter(file, fieldnames=list(table[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(table)


def index(table, keys=IDS):
    result = {tuple(r[k] for k in keys): r for r in table}
    require(len(result) == len(table), 'duplicate key')
    return result


def read(path):
    return json.loads(path.read_text(), parse_float=D)


def fixtures():
    # Isolate historical object construction. No old target, projection or comparator.
    program = """
import json, sys, tempfile
from pathlib import Path
tempfile.tempdir = str(Path.cwd())
sys.path.insert(0, str(Path.cwd().parent / 'guard12'))
from audit12 import get
for label, message in get():
    print(json.dumps([label[:3], message['wire']]))
"""
    lines = subprocess.check_output([sys.executable, '-B', '-c', program],
                                    cwd=HERE, text=True).splitlines()
    objects = {tuple(k): v for k, v in (json.loads(t, parse_float=D) for t in lines)}
    require(len(objects) == len(lines) == 100, 'object set')
    return objects


def seconds(s):
    d = datetime.fromisoformat(s.replace('Z', '+00:00'))
    require(d.tzinfo is not None and not d.microsecond, 'whole instant')
    return int(d.timestamp())


def point(q, unit):
    require(set(q) == {'code', 'system', 'unit', 'value'} and q['system'] == UCUM
            and q['code'] == q['unit'] == unit and type(q['value']) in (int, D),
            'point quantity')
    return D(q['value'])


def sources():
    motion, visits, locator = {}, {}, {}
    for name in ('windows.csv', 'session.json'):
        require((OLD / name).read_bytes() == (LAB / 'HI-05/inputs' / name).read_bytes(),
                'source divergence')
    for n, r in enumerate(rows(OLD / 'windows.csv'), 2):
        row = r['end_min']
        require(row not in motion, 'minute repeated')
        motion[row] = dict(expected=int(r['expected_packets']), received=int(r['received_packets']),
                           speed=D(r['mean_abs_gyro_dps']) if r['mean_abs_gyro_dps'] else None)
        locator[row] = 'projects/HI-05/windows.csv#L' + str(n)
    for name in ('people', 'visits'):
        for n, r in enumerate(rows(LAB / ('HI-02/inputs/' + name + '.csv')), 2):
            if name == 'people':
                row = 'Patient/' + r['patient']
                fields = dict(active={'true': True, 'false': False}[r['active']])
            else:
                row = 'Encounter/' + r['visit']
                fields = dict(patient=r['patient'], start=seconds(r['start']),
                              end=seconds(r['end']), minutes=int(r['minutes']))
            require(row not in visits, 'repeated visit or person')
            visits[row] = fields
            locator[row] = f'continuation/informatics/HI-02/inputs/{name}.csv#L{n}'
    return {'motion': motion, 'visits': visits}, locator


def unpack(bundle, session):
    """Selected mapped fields of already admitted bundles. Not a general reader."""
    require(bundle['resourceType'] == 'Bundle' and bundle['type'] == 'collection', 'collection')
    items, paths, out = {}, {}, {}
    for i, entry in enumerate(bundle['entry']):
        obj = entry['resource']
        rid = obj['resourceType'] + '/' + obj['id']
        require(entry['fullUrl'] == ROOT + rid and rid not in items, 'identity')
        items[rid] = (obj, f'/entry/{i}/resource/')
    if session is None:
        for rid, (obj, path) in items.items():
            if rid.startswith('Patient/'):
                require(type(obj['active']) is bool, 'active flag')
                out[rid] = dict(active=obj['active'])
                paths[rid] = dict(active=path + 'active')
                continue
            ref = obj['subject']['reference']
            require(rid.startswith('Encounter/') and ref.startswith(ROOT + 'Patient/')
                    and ref[len(ROOT):] in items, 'local subject')
            period = obj['period']
            minutes = point(obj['length'], 'min')
            start, end = seconds(period['start']), seconds(period['end'])
            require(start < end and minutes == int(minutes) and end-start == minutes * 60, 'span')
            out[rid] = dict(patient=ref.split('/')[-1], start=start, end=end, minutes=int(minutes))
            paths[rid] = dict(patient=path+'subject/reference', start=path+'period/start',
                              end=path+'period/end', minutes=path+'length/value')
    else:
        sid = session['session_id']
        device = 'Device/' + session['device_id']
        require(sid == SESSION and device in items, 'device')
        p, _ = items['Provenance/' + sid]
        targets = [e['reference'] for e in p['target']]
        require([a['who']['reference'] for a in p['agent']] == [ROOT + device]
                and seconds(p['recorded']) == seconds(session['recorded_utc']), 'origin')
        n = session['minutes']
        require(len(items) == n + 2 and len(targets) == len(set(targets)) == n, 'targets')
        for m in range(1, n + 1):
            key = f'Observation/{sid}-{m:03}'
            obs, path = items[key]
            require(ROOT+key in targets and obs['device']['reference'] == ROOT + device, 'link')
            t = seconds(session['start_utc']) + 60*(m-1)
            require([seconds(obs['effectivePeriod'][field]) for field in ('start', 'end')]
                    == [t, t+59], 'minute')
            def coding(code):
                single, = code['coding']
                require(single['system'] == ROOT + 'CodeSystem/lab-motion', 'local code')
                return single['code']
            require(coding(obs['code']) == 'mean-absolute-gyro-x', 'scope')
            fields, loc = {}, {}
            for i, comp in enumerate(obs['component']):
                f = {'expected-packets': 'expected', 'received-packets': 'received'}[coding(comp['code'])]
                require(f not in fields and type(comp['valueInteger']) is int, 'count')
                fields[f] = comp['valueInteger']
                loc[f] = path + f'component/{i}/valueInteger'
            require(0 <= fields['received'] <= fields['expected'] == session['packets_per_minute'], 'size')
            if fields['received']:
                require('dataAbsentReason' not in obs, 'missing flag')
                fields['speed'] = point(obs['valueQuantity'], 'deg/s')
                loc['speed'] = path + 'valueQuantity/value'
            else:
                require('valueQuantity' not in obs and obs['dataAbsentReason']['coding'] ==
                        [dict(system='http://terminology.hl7.org/CodeSystem/data-absent-reason',
                              code='unknown')], 'missing status')
                fields['speed'] = None
                loc['speed'] = path + 'dataAbsentReason/coding/0/code'
            out[str(m)], paths[str(m)] = fields, loc
    return out, paths


def flags(ref, ret):
    require(ref.keys() == ret.keys() and all(ref[k].keys() == ret[k].keys() for k in ref),
            'unpaired keys')
    return [(k, f) for k in sorted(ref) for f in sorted(ref[k])
            if type(ref[k][f]) != type(ret[k][f]) or ref[k][f] != ret[k][f]]


def controls(ref, movies, objects, guard):
    trips = rows(OLD / 'results/roundtrip.csv')
    edits = rows(OLD / 'results/mutations.csv')
    session = read(OLD / 'session.json')
    for stream, source in [('visits', LAB/'results/visits.json'),
                           ('A', OLD/'results/bundle-A.json'), ('B', OLD/'results/bundle-B.json')]:
        require(objects['original', stream, 'clean'] == read(source), 'wire control')
    counts = Counter()
    for r in trips:
        path, key = r['path'], r['minute']
        obs = movies['original', path[0], 'clean'][key]
        t = seconds(session['start_utc']) + 60 * (int(key)-1)
        state = 'missing' if obs['speed'] is None else 'positive' if obs['speed'] else 'zero'
        require(obs == ref[key] == dict(expected=int(r['expected']), received=int(r['received']),
                 speed=D(r['speed_dps']) if r['speed_dps'] else None)
                and r['state'] == state and r['matched'] == 'True'
                and r['device'] == session['device_id'] and seconds(r['start']) == t
                and seconds(r['end']) == t+59, 'trip reconciliation')
        counts[path, state] += 1
    paths = {'AA', 'AB', 'BA', 'BB'}
    require(set(index(trips, ('path','minute'))) == set(product(paths, ref)), 'path grid')
    trials = {label for family, stream, label in objects
              if family == 'original' and stream == 'A' and label != 'clean'}
    require(set(index(edits, ('path','trial'))) == set(product(paths, trials)), 'edit grid')
    for r in edits:
        p = r['path']
        require(guard['original', p[0], r['trial']]['v12'] == r['expected'] == r['outcome'], 'edit')
        counts[p, r['outcome']] += 1
    tables, log = {'roundtrip.csv': trips, 'mutations.csv': edits}, []
    for check in rows('../numeric_review/tables.csv'):
        if check['document'] != 'B02':
            continue
        table = tables[Path(check['original']).name]
        group = [table[int(n)-2] for n in check['source_rows'].split()]
        field = check['field']
        if field.startswith('state '):
            calculated = sum(r['state'] == field.split()[1] for r in group)
        elif field == 'sum matched':
            calculated = sum(r['matched'] == 'True' for r in group)
        elif field == 'distinct trials':
            calculated = len({r['trial'] for r in group})
        else:
            require(field in ('rows', 'cases'), field)
            calculated = len(group)
        require(calculated == int(check['reported']), 'prior table')
        log.append(dict(location='tables.csv prior_line '+check['prior_line'],
                        line=check['line'], field=field, value=calculated))
    require(len(log) == 36, 'prior checks')
    a, = (r for r in rows('../numeric_review/abstracts.csv') if r['draft'] == 'B02')
    require(a['token'] == a['earlier_value'] == a['new_value'] == str(len(trips))
            and (a['result_line'], a['character']) == ('15','18'), 'reference rows')
    log.append(dict(location='abstracts.csv B02', line=a['result_line'], field=a['calculation'],
                    value=len(trips)))
    metrics = summarize('motion', ref)
    zero = sorted(int(k) for k in ref if ref[k]['speed'] == 0)
    absent, = [int(k) for k in ref if ref[k]['speed'] is None]
    values = {(15,18):len(trips), (15,126):len(edits), (15,190):sum(r['outcome']=='reject' for r in edits),
              (72,36):metrics['received'], (72,43):sum(v['expected'] for v in ref.values()),
              (72,94):zero[0], (72,100):zero[1], (72,132):absent,
              (15,443):metrics['known_mean'], (15,509):metrics['scheduled_mean'],
              (87,47):metrics['speed_sum'], (87,78):metrics['known_mean'],
              (87,165):metrics['scheduled_mean'], (87,265):metrics['positive_mean'],
              (13,313):len(trials), (31,75):session['packets_per_minute'], (59,316):len(edits)}
    for i, r in enumerate(rows('../ledger_methods/checks.csv'), 2):
        if r['draft'] == 'B02':
            val = values.pop((int(r['line']), int(r['character'])))
            require(D(val) == D(r['printed']), 'numerical control')
            log.append(dict(location='checks.csv L'+str(i), line=r['line'],
                            field='character '+r['character'], value=val))
    require(not values, 'unreconciled numbers')
    return [dict(path=p, **{x:counts[p, x] for x in
            ('positive','zero','missing','match','mismatch','reject')}) for p in sorted(paths)], log


def summarize(schema, output):
    if schema == 'motion':
        known = [v['speed'] for v in output.values() if v['speed'] is not None]
        positive = [v for v in known if v > 0]
        def mean(den):
            return (sum(known) / den).quantize(D('.01')) if den else ''
        return dict(received=sum(v['received'] for v in output.values()), known=len(known),
                    positive=len(positive), speed_sum=sum(known), known_mean=mean(len(known)),
                    scheduled_mean=mean(len(output)), positive_mean=mean(len(positive)))
    encounters = [v for k, v in output.items() if k.startswith('Encounter/')]
    return dict(minutes=sum(v['minutes'] for v in encounters),
                active_minutes=sum(v['minutes'] for v in encounters if output['Patient/'+v['patient']]['active']),
                v2_start_epoch=output['Encounter/v2']['start'])


def projections(sources, locator):
    guard = index(rows('../guard12/results/paired.csv'))
    wire = fixtures()
    require(set(guard) - set(wire) ==
            {('lexical', 'A', name) for name in ('repeated field', 'rounded decimal')}
            and len(guard) == 102, 'request inventory')
    inventory, details, metrics, admitted = [], [], {'motion':[], 'visits':[]}, {}
    session = read(OLD / 'session.json')
    for key, old in guard.items():
        schema = 'visits' if key[1] == 'visits' else 'motion'
        ref, label = sources[schema], dict(zip(IDS, key))
        if old['v12'] == 'reject':
            inventory.append(dict(**label, disposition='held', fields=0, differences=''))
            continue
        record, pointer = unpack(wire[key], session if schema == 'motion' else None)
        diff = flags(ref, record)
        admitted[key] = record
        inventory.append(dict(**label, disposition='changed' if diff else 'equivalent',
                              fields=sum(map(len, ref.values())), differences=len(diff)))
        metrics[schema].append(dict(**label, **summarize(schema, record)))
        for k, f in diff:
            def fmt(v):
                if f == 'speed' and v is not None:
                    return str(v)
                return json.dumps(v)
            details.append(dict(**label, row=k, field=f, source_locator=locator[k],
                                wire_pointer=pointer[k][f], before=fmt(ref[k][f]), after=fmt(record[k][f])))
    # Join old labels after all projections have been completed.
    previous = index(rows('../source_match/results/cases.csv'))
    history = index(rows('../receiver_trial/results/history.csv'), ('family','stream','intervention'))
    panel = index([r for r in rows('../field_review/results/inventory.csv') if r['phase']=='development'])
    require(guard.keys() == previous.keys() == history.keys() == panel.keys(), 'prior ledgers')
    cells = index(rows('../source_match/results/fields.csv'), (*IDS,'row','field'))
    changes = index(rows('../source_match/results/changes.csv'), (*IDS,'row','field'))
    require(changes.keys() == index(details, (*IDS,'row','field')).keys(), 'changed field list')
    for key, r in index(inventory).items():
        status = r['disposition']
        class_ = {'changed':'mismatch','equivalent':'match','held':'reject'}[status]
        a, b, c = history[key], previous[key], panel[key]
        require(a['guard'] == a['receiver'] == guard[key]['v12'] == class_
                and b['status'] == c['status'] == status and
                a['compared_cells'] == b['compared_fields'] == c['locations'] == str(r['fields']),
                'status or mapped count')
        if status == 'held':
            continue
        require(a['changed_cells'] == b['changed_fields'] == c['different'] == str(r['differences']),
                'difference count')
        ref = sources['visits' if key[1] == 'visits' else 'motion']
        for k, fields in ref.items():
            for f, v in fields.items():
                slot = key + (k, f)
                old_field = cells.pop(slot)
                obs = admitted[key][k][f]
                for column, value in [('source', v), ('observed', obs)]:
                    prior = json.loads(old_field[column], parse_float=D)
                    if f == 'speed' and prior is not None:
                        prior = D(prior)
                    require(type(prior) == type(value) and prior == value, 'typed cell '+str(slot))
                require(int(old_field['changed']) == int(v != obs) and
                        (slot not in changes or old_field == changes[slot]), 'difference ledger')
    require(not cells, 'unmatched prior cells')
    paths, numbers = controls(sources['motion'], admitted, wire, guard)
    return dict(inventory=inventory, substitutions=details, **metrics, controls=paths,
                numbers=numbers), admitted


def build_catalog(schema, ref):
    # Enumerate whole source revisions and independently combinable candidates.
    def adjusted(alterations):
        result = {k: v.copy() for k, v in ref.items()}
        for k, field, value in alterations:
            result[k][field] = value
        return result
    if schema == 'motion':
        edits = {'count':[('2','received',58)], 'speed':[('2','speed',D('14.3'))],
                 'loss':[('2','received',0), ('2','speed',None)]}
    else:
        edits = {'active':[('Patient/sim-b','active',True)],
                 'subject':[('Encounter/v1','patient','sim-b')],
                 'time':[('Encounter/v2',f,ref['Encounter/v2'][f]+60) for f in ('start','end')]}
    catalog = {'base':ref, **{name:adjusted(actions) for name,actions in edits.items()}}
    cases = {}
    for bits in product((0,1), repeat=3):
        changes = [name for bit, name in zip(bits, edits) if bit]
        if 'loss' in changes and len(changes) > 1:
            continue
        cases['+'.join(changes) or 'base'] = adjusted([a for name in changes for a in edits[name]])
    return catalog, cases


def export_check(catalog, export, candidate):
    if export not in catalog:
        return None
    return not flags(catalog[export], candidate)


def sensitivity(sources, admitted):
    grid, summary, links = [], [], []
    for schema, ref in sources.items():
        catalog, cases = build_catalog(schema, ref)
        for key, projection in admitted.items():
            if (key[1] == 'visits') == (schema == 'visits'):
                matched, = [v for v in catalog if export_check(catalog, v, projection)]
                links.append(dict(**dict(zip(IDS, key)), matching_hypothetical=matched,
                                  matches_frozen=int(matched == 'base')))
        stats = Counter()
        for (label, ret), export, head in product(cases.items(), catalog, catalog):
            expected = export_check(catalog, export, ret)
            require(export_check(catalog, None, ret) is None, 'missing revision')
            diffs = {version:set(flags(fields, ret)) for version,fields in catalog.items()}
            whole = any(not changed for changed in diffs.values())
            per_row = all(any(all(k != row for k,_ in changed) for changed in diffs.values())
                          for row in ref)
            per_field = not set.intersection(*diffs.values())
            rules = dict(current=not diffs[head], any_snapshot=whole, any_row=per_row, any_field=per_field)
            grid.append(dict(schema=schema, candidate=label, export=export, current_snapshot=head,
                             agrees_export=int(expected), missing_export='undecided',
                             **{k:int(v) for k,v in rules.items()}))
            for method, yes in rules.items():
                group = 'same' if export == head else 'different'
                stats[group, method, expected, yes, whole] += 1
        for (group, method) in sorted({key[:2] for key in stats}):
            def n(test):
                return sum(v for (g,m,e,y,w),v in stats.items()
                           if (g,m) == (group, method) and test(e,y,w))
            summary.append(dict(schema=schema, current_vs_export=group, rule=method,
                                trials=n(lambda e,y,w: True), agreements_due=n(lambda e,y,w:e),
                                disagreements_due=n(lambda e,y,w:not e),
                                false_agreements=n(lambda e,y,w:y and not e),
                                false_disagreements=n(lambda e,y,w:e and not y),
                                novel_composites_accepted=n(lambda e,y,w:y and not w)))
    return dict(revisions=grid, summary=summary, catalog_link=links)


def run(folder):
    pinned()
    sources_, loc = sources()
    ledgers, admitted = projections(sources_, loc)
    tables = {**ledgers, **sensitivity(sources_, admitted)}
    folder = Path(folder).resolve()
    require(HERE in folder.parents, 'choose a new local subdirectory')
    folder.mkdir()
    for name, table in tables.items():
        dump(folder, name, table)


if __name__ == '__main__':
    run(sys.argv[1])
