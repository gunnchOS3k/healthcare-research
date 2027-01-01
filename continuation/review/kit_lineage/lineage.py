"""Rebuild G7 stage fingerprints virtually. All project and archive files stay read-only."""
import csv
import hashlib
import io
from collections import defaultdict
from pathlib import Path
import sys
import zipfile

HERE = Path(__file__).resolve().parent
C = HERE.parents[1]
ROOT = C.parent


def need(ok, detail):
    if not ok:
        raise ValueError(str(detail))


def digest(data):
    return hashlib.sha256(data).hexdigest()


def verify_inputs():
    manifest = HERE / 'source.sha256'
    need(digest(manifest.read_bytes()) == (HERE / 'frozen.txt').read_text().splitlines()[1].split()[0],
         'freeze record')
    for line in manifest.read_text().splitlines():
        key, name = line.split('  ', 1)
        need(key == digest((HERE / name).read_bytes()), name)


def parse(data):
    return list(csv.DictReader(io.StringIO(data.decode('utf-8-sig'), newline='')))


def read(path):
    return parse(path.read_bytes())


def index(rows, key):
    out = {}
    for row in rows:
        ident = key(row) if callable(key) else row[key]
        need(ident and ident not in out, ('invalid or duplicate key', ident))
        out[ident] = row
    return out


def report(header, body):
    stream = io.StringIO()
    writer = csv.writer(stream, delimiter='\t', lineterminator='\n')
    writer.writerow(header.split())
    writer.writerows(body)
    return stream.getvalue().encode()


def kits(master):
    """Select by folder and file. Do not infer membership from equal hashes elsewhere."""
    bundled = {}
    folders = {r['order'].zfill(3)+'-'+k: k for k, r in master.items()}
    local = index(read(C/'labs/catalog.csv'), 'id')
    replay = index(read(C/'audit/applied_rebuild.csv'), 'project')
    need(master.keys() == local.keys(), 'studio IDs')
    expected = {'INDEX.csv', 'BEGIN.txt'}
    with zipfile.ZipFile(C/'learning/Independent-practice.zip') as combined:
        names = combined.namelist()
        need(len(set(names)) == len(names) and combined.testzip() is None, 'combined inventory')
        listing = parse(combined.read('INDEX.csv'))
        need([r['folder'] for r in listing] == list(folders), 'ordering')
        for folder, k in folders.items():
            based = C/'labs'/k/'practice.zip'
            need(digest(based.read_bytes()) == local[k]['kit_sha256'], (k, 'kit digest'))
            payload = {}
            with zipfile.ZipFile(based) as single:
                need(single.namelist() == local[k]['allowlist'].split('; '), (k, 'allowlist'))
                for name in single.namelist():
                    path = folder+'/'+name
                    need(path not in expected and Path(name).name == name, path)
                    expected.add(path)
                    data = combined.read(path)
                    need(single.read(name) == data, path)
                    if name == 'challenge.md':
                        m = replay[k]['module']
                        source = ROOT/'projects'/k if m in REFERENCES else C/m if m == 'benchmark' else C/m/k
                        prompt = (source/'challenge.md').read_bytes().rstrip()
                        need(prompt and data.startswith(prompt+b'\n\n## Reconstruction notes\n'),
                             ('assignment version', k))
                    elif name != 'START.txt':
                        payload[name] = data
            bundled[k] = payload
        need(expected == set(names), 'unrecognized combined archive members')
        raw = {digest(combined.read(name)) for name in names}
        held = [C/m/path for m, names in EXTRA.items() for path in names]
        held.extend(C/'operations'/path for names in UPSTREAM.values() for path in names)
        need(all(digest(p.read_bytes()) not in raw for p in held), 'a separate dependency is now bundled')
    return bundled


# The relative names here describe the actual staging destinations, never just similar filenames.
FLAT = {'HA-01': ['HA-01/visits.csv'], 'HA-03': ['HA-03/requests.csv', 'HA-04/discharges.csv'],
        'HA-04': ['HA-04/discharges.csv'], 'FS-02': ['FS-02/releases.csv'],
        'HF-01': ['HF-01/inputs.json'], 'HF-02': ['HF-02/terms.json'],
        'PH-02': ['tracts.csv', 'replicates.csv'], 'CP-01': ['tracts.csv', 'vehicles.csv'],
        'PH-03': ['directory.csv'], 'CP-04': ['routing.csv', 'referrals.csv'], 'HQ-01': ['input.csv']}
# Additional files outside the payload, by use in the scheduled replay.
SUPPORT = {'accessflow': ['plot.py'], 'community': ['draw.py'], 'queues': ['generate.py'],
           'forecast': ['generate.py'], 'informatics': ['receiver.cjs', 'requirements.txt', 'fhir.schema.json.zip']}
EXTRA = {'extensions/people': ['itinerary.csv'], 'community': ['codes.csv'],
         'training': ['features.csv', 'rubric.md']}
UPSTREAM = {'benchmark': ['HA-01/daily.csv', 'HA-01/results.csv']}
REFERENCES = {'extensions/people', 'extensions/ops', 'extensions/tech'}
PROTOCOLS = 'design.md protocol.md freeze.txt design.sha256 protocol.sha256 freeze.sha256'.split()

# Reading guide based on the project-specific source functions. Distinguish stage from use.
ROLES = {
    'HA-01': 'Rounded day-one sample outside stage. Stress grid generates arrivals.',
    'HA-03': 'Shares discharges with HA-04. Includes both source files.',
    'FS-02': 'Releases checked against discharge-derived times. Batch also uses HA-04.',
    'HF-01': 'Same reference assumptions. New budget and uptake grid.',
    'PH-01': 'Households feed a side table. Travel comparison needs separate itinerary.',
    'PH-02': 'Adds replicate file. Shared vehicle check unnecessary for primary ranking.',
    'CP-01': 'Shares tracts with PH-02. Vehicle fields affect the score here.',
    'PH-03': 'Page identities only. Historical coding withheld for new assessment.',
    'HE-04': 'Scripts and case only. Instructor features score historical classifications.',
    'HQ-01': 'Batch includes separate HA-01 audit. Its two outputs do not feed HQ-01.',
    'HQ-04': 'Form is a blank template. Register and events supply the model.',
    'HI-05': 'Same two inputs staged twice for reference writer and receiver checks.',
    'HI-02': 'Shared trials file. Full external parser needs a separate runtime.',
    'HI-03': 'New edits use clean records. Historical fault list remains staged.',
    'WR-01': 'Staged reference traces, rotations and masks. Stress signals generated anew.',
    'OR-01': 'Staged 200-day reference file. Extension generates separate 400-day stream.',
    'EX-01': 'Reference configuration retained. New generated arrivals drive stress grid.',
    'DH-01': 'Rebuilt reference sessions check controls. Extension creates new schedules.',
    'AI-01': 'Original demand and regenerated baseline. New paths extend series.',
    'AI-04': 'Shared inventory comparison with AI-05 is checked in the group.',
    'AI-05': 'Shared inventory comparison with AI-04 is checked in the group.',
}


def source_paths(k, module, original):
    base = C / module
    if k in FLAT:
        return [base / name for name in FLAT[k]]
    if module in REFERENCES:
        return [ROOT/'projects'/k/path for path in original[k]['inputs'].split('|')]
    return sorted(p for p in (base/k/'inputs').iterdir() if p.is_file() and not p.name.startswith('.'))


def signature(fingerprints):
    return digest(''.join(f'{p}\t{h}\n' for p, h in sorted(fingerprints.items())).encode())


def staged(module, ids, original, artifacts):
    base = C / module
    code = [base/'run.py'] + [base/p for p in PROTOCOLS if (base/p).is_file()]
    code.extend(base/p for p in SUPPORT.get(module, []))
    data = []
    # List staging prerequisites separately from the per-kit path ownership rules.
    for k in ids:
        data.extend(p for p in (base/k/'inputs').glob('*') if not p.name.startswith('.'))
        if module in REFERENCES or k == 'HI-05':
            source = ROOT/'projects'/k
            data.extend(source/p for p in original[k]['inputs'].split('|'))
            if module != 'extensions/people':
                code.append(source/'run.py')
            if k in ('EX-01', 'OR-01'):
                code.append(source/'generate.py')
    flat = {'operations': 'HA-03/requests.csv HA-04/discharges.csv FS-02/releases.csv',
            'finance': 'HF-01/inputs.json HF-02/terms.json',
            'community': 'directory.csv referrals.csv replicates.csv routing.csv tracts.csv vehicles.csv',
            'benchmark': 'input.csv'}
    data.extend(base/name for name in flat.get(module, '').split())
    extra = [base/name for name in EXTRA.get(module, [])]
    upstream = []
    for name in UPSTREAM.get(module, []):
        p = C/'operations'/name
        item = artifacts['operations', name]
        need(item['status'] == 'identical' and digest(p.read_bytes()) == item['rerun_sha256']
             == item['stored_sha256'], ('upstream', name))
        upstream.append(p)
    total = code + data + extra + upstream
    need(len(total) == len(set(total)) and all(p.is_file() and not p.is_symlink() for p in total),
         ('stage inventory', module))
    return code, data, extra, upstream


def sig(mapping):
    return signature({path.relative_to(ROOT).as_posix(): digest(b) for path, b in mapping.items()})


def bind(mapping, path, payload):
    need(path.is_file() and not path.is_symlink() and path.read_bytes() == payload,
         ('assignment does not match source', path))
    need(path not in mapping or mapping[path] == payload, ('conflicting alias', path))
    mapping[path] = payload


def projection(k, row, artifacts, gate):
    module, name = row['module'], row['primary']
    item = artifacts[module, name]
    base = C/module if module == 'operations' else C/module/'results'
    payload = (base/name).read_bytes()
    need(item['status'] == row['status'] == 'identical' and
         digest(payload) == item['stored_sha256'] == item['rerun_sha256'] ==
         row['rerun_sha256'] == row['stored_sha256'], (k, 'primary artifact'))
    need(gate['status'] == 'matched' and gate['item_type'] == 'project'
         and gate['evidence_path'] == 'audit/applied_rebuild.csv' and
         gate['result'] == ' / '.join([module, name, digest(payload)]), (k, 'G7 gate'))
    header, *body = csv.reader(io.StringIO(payload.decode('utf-8-sig'), newline=''))
    if module == 'informatics':
        need(header[0] == 'project', 'project key')
        header, body = header[1:], [r[1:] for r in body if r[0] == k]
    need(len(body) == int(row['records']) > 0, (k, 'record count'))
    with (C/'labs'/k/'comparison.csv').open(encoding='utf-8-sig', newline='') as stream:
        need([header]+body == list(csv.reader(stream)), (k, 'learner projection'))
    return len(body)


def bridge():
    verify_inputs()
    master = index(read(C/'inputs/handoff/control/projects_120.csv'), 'id')
    replay = index(read(C/'audit/applied_rebuild.csv'), 'project')
    artifacts = index(read(C/'audit/applied_files.csv'), lambda r: (r['module'], r['artifact']))
    refs = index(read(ROOT/'registry/cases.csv'), 'project')
    gates = index((r for r in read(C/'records/acceptance.csv') if r['gate'] == 'G7 technical replay'), 'item_id')
    need(len(master) == 120 and master.keys() == replay.keys() == gates.keys(), '120 IDs')
    need(len(refs) == 18 and refs.keys() == {k for k, r in master.items() if r['baseline'] == 'reference'},
         'reference crosswalk')
    bundles = kits(master)
    group = defaultdict(list)
    for k in master:
        group[replay[k]['module']].append(k)

    ids_out, groups_out = {}, []
    for module, members in sorted(group.items()):
        code, data, extra, upstream = staged(module, members, refs, artifacts)
        manifest = {p: p.read_bytes() for p in code+data+extra+upstream}
        stamp = sig(manifest)
        bound = {}
        for k in members:
            entry, kit = replay[k], bundles[k]
            need(entry['kind'] == ('reference extension' if k in refs else 'applied'), (k, 'kind'))
            need(len(manifest) == int(entry['staged_files']) and stamp == entry['staged_sha256'],
                 (module, 'manifest'))
            rows = projection(k, entry, artifacts, gates[k])
            sources = source_paths(k, module, refs)
            need(len(sources) == len(kit) and {p.name for p in sources} == kit.keys(), (k, 'files'))
            links = []
            for p in sources:
                targets = [p]
                if k == 'HI-05':
                    targets.append(ROOT/'projects'/k/p.name)
                for t in targets:
                    if k == 'HA-01':
                        need(t not in data and t.read_bytes() == kit[p.name], ('day sample', t))
                    else:
                        need(t in data, (k, 'unexpected destination', t))
                        bind(bound, t, kit[p.name])
                links.append(' + '.join(t.relative_to(ROOT).as_posix() for t in targets))
            prior = 'new project'
            if k in refs:
                old = [ROOT/'projects'/k/f for f in refs[k]['inputs'].split('|')]
                matched = sum(t.read_bytes() == kit.get(t.name) for t in old)
                need(matched == (0 if k == 'HA-01' else len(old)), (k, 'prior input'))
                prior = ('different sample' if k == 'HA-01' else
                         'reference plus replicate data' if k == 'PH-02' else 'reference bytes')
            target = ('reference challenge' if module in REFERENCES else
                      'one day' if k == 'HA-01' else 'extension challenge' if k in refs else
                      'new coding' if k in ('PH-03', 'HE-04') else 'applied challenge')
            role = ROLES.get(k, 'Reference input with extension rules.' if k in refs else
                             'Case payload present in the grouped stage.')
            ids_out[k] = (k, module, entry['primary'], rows, prior, target, len(kit),
                          0 if k == 'HA-01' else len(kit), ' | '.join(links), role)
        need(bound.keys() == set(data), (module, 'unmapped staged case payload'))
        partial = {p: manifest[p] for p in code}
        partial.update(bound)
        enough = sig(partial) == stamp
        need(enough == (not extra and not upstream), (module, 'missing data test'))
        complete = {**partial, **{p: manifest[p] for p in extra+upstream}}
        need(sig(complete) == stamp, (module, 'substitution'))
        display = lambda seq: ' | '.join(p.relative_to(ROOT).as_posix() for p in seq) or 'none'
        groups_out.append((module, len(members), len(manifest), len(code), len(bound), len(extra), len(upstream),
                           'yes' if enough else 'no', display(extra), display(upstream), 'yes'))
    return {
        'by_case.tsv': report('id module primary selected_rows historical_inputs assignment kit_members '
                              'staged_members source_paths role', [ids_out[k] for k in master]),
        'by_stage.tsv': report('module ids staged_paths support_paths from_archive other_inputs generated_paths '
                               'matches_with_support additional_inputs upstream_inputs matches_after_additions', groups_out)
    }


def run(save=False):
    from exceptional_inputs import inspect
    output = bridge()
    output['exceptions.tsv'] = inspect()
    for name, data in output.items():
        if save:
            (HERE/name).write_bytes(data)
        else:
            need((HERE/name).read_bytes() == data, ('result drift', name))
        print(name, len(data.splitlines())-1, digest(data))


if __name__ == '__main__':
    need(sys.argv[1:] in ([], ['--save']), 'usage: python3 -B lineage.py [--save]')
    run(bool(sys.argv[1:]))
