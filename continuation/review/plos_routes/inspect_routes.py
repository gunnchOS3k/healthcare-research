"""Offline PLOS One route audit. Process only selected, reviewed local files."""
import csv
from hashlib import sha256
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
REVIEW = HERE.parent
BASE = REVIEW.parent
TREE = BASE.parent
HAND = BASE/'inputs/handoff/control'
CLI = dict(A01='replay.py --new fresh', B03='replay.py fresh',
           C01='replay.py fresh', C02='run_c02.py fresh', C05='run_c05.py fresh',
           D01='assess.py fresh', G17='forms.py', G20='compute.py fresh')


def rows(file):
    with file.open(encoding='utf-8-sig', newline='') as handle:
        return list(csv.DictReader(handle))


def indexed(file, key, expected=50):
    records = rows(file)
    index = {r[key]: r for r in records}
    if len(index) != expected or len(records) != expected:
        raise ValueError('Missing or repeated records in ' + str(file))
    return index


def check(condition, message):
    if not condition:
        raise ValueError(message)


def hashfile(path):
    return sha256(path.read_bytes()).hexdigest()


def validated(path, digest):
    if path.is_absolute() and path.is_symlink():
        raise ValueError('Unexpected symlink')
    path = path.resolve(strict=True)
    path.relative_to(TREE)
    check(hashfile(path) == digest, 'Digest changed ' + str(path))
    return path


def manifests(path):
    found = {}
    for line in path.read_text().splitlines():
        digest, name = line.split(maxsplit=1)
        check(not Path(name).is_absolute() and name not in found, 'Check path ' + name)
        found[name] = validated(path.parent/name, digest)
    return found


def routes():
    plan = indexed(HAND/'papers_50.csv', 'id')
    statuses = indexed(REVIEW/'venue_status.csv', 'candidate')
    papers = indexed(REVIEW/'papers.csv', 'id')
    packets = indexed(REVIEW/'packets/index.csv', 'candidate')
    provenance = indexed(REVIEW/'provenance_update/export/index.csv', 'paper_id')
    drafts = indexed(HAND/'draft_inventory_18.csv', 'manuscript', 18)
    for registry in (statuses, papers, packets, provenance):
        check(plan.keys() == registry.keys(), 'Registry drift')
    selected = []
    for cid in sorted(plan):
        a, b, c, d, e = (x[cid] for x in (plan, statuses, papers, packets, provenance))
        labels = (a['primary'], a['alternative'])
        joints = [(b['primary'], b['alternate']), (c['outlet'], c['alternate']),
                  (d['primary'], d['alternate'])]
        check(all(x == labels for x in joints), 'Unreconciled routes ' + cid)
        if 'PLOS ONE' not in labels:
            continue
        check(labels.count('PLOS ONE') == 1, 'Ambiguous role ' + cid)
        check(c['pilot'] == e['pilot'] and a['project_links'] == d['projects']
              and c['pilot'] in d['projects'].split('|'), 'Pilot change ' + cid)
        doc = drafts.get(cid, {})
        check(d['history'] == e['history'] and doc.get('document_id', '') == e['document_id']
              and (e['document_id'] or 'none') == b['document'], 'History change ' + cid)
        check((e['history'], b['role']) in {('standalone','teaching draft'),
              ('component_only','component'), ('no_text','no text')}, 'Type drift ' + cid)
        selected.append(dict(candidate=cid, pilot=c['pilot'],
                        position=('primary','alternate')[labels.index('PLOS ONE')],
                        other_route=next(x for x in labels if x != 'PLOS ONE'),
                        screen_type='Research Article', history=e['history'],
                        source_document=e['document_id'], followup_ai_record=e['use_scope'],
                        additional_projects='|'.join(v for v in d['projects'].split('|') if v != c['pilot']),
                        disposition='hold'))
    check([r['candidate'] for r in selected] == list(CLI), 'Revisit journal scope')
    return selected, drafts


def inspect_doc(cid, doc, ledger):
    source = validated(TREE/doc['path'], doc['sha256'])
    text = source.read_text(encoding='utf-8-sig')
    headings = re.findall(r'(?m)^# (.+)$', text)
    check(len(headings) == 1, 'Title review ' + cid)
    check(headings[0].strip() == doc['document_id'] + ' · ' + doc['draft_title'],
          'Reconcile title marker ' + cid)
    abstract = re.search(r'(?ms)^## Abstract\s*\n(.+?)^## ', text).group(1)
    tables = re.findall(r'(?m)(?:^[ \t]*\|.+(?:\n|$))+', text)
    captions = re.findall(r'(?im)^(?:\*\*)?Table \d+\.', text)
    links = [s for s in re.findall(r'\]\((.*?)\)', text) if not re.match(r'(?:[a-z]+:|#)',s)]
    valid = [(source.parent/s).resolve() for s in links]
    check(all(TREE in p.parents for p in valid), 'Unexpected link outside private copy')
    prev = [r for r in ledger if r['prior_path'] == doc['path']]
    return dict(candidate=cid, document=doc['document_id'], unit=doc['role'],
                file=doc['path'], digest=doc['sha256'],
                historical_versions=len(set(r['digest'] for r in prev)),
                previous_digest_matches=sum(r['digest']==doc['sha256'] for r in prev),
                title_characters=len(doc["draft_title"]), abstract_tokens=len(abstract.split()),
                tables=len(tables), numbered_caption_starts=len(captions),
                markdown_images=text.count('!['), local_link_occurrences=len(links),
                unresolved_local_links=sum(not p.is_file() for p in valid),
                short_title=int(bool(re.search(r'(?i)short title|running (?:head|title)', text))),
                corresponding_cue=int(bool(re.search(r'(?i)corresponding author|correspondence', text))),
                ai_cue=int(bool(re.search(r'\bAI\b|artificial intelligence', text, re.I))))


def replay(cid, locked):
    src = REVIEW / ('reading_' + cid.lower())
    files = [p for p in locked.values() if src in p.parents]
    code = [p for p in files if p.suffix == '.py']
    cmd = CLI[cid].split()
    check(src/cmd[0] in code and src/'inputs.sha256' in files, 'Unpinned ' + cid)
    expected = {p.name:p for p in files if p.suffix in {'.csv','.svg'}}
    deps = manifests(src/'inputs.sha256')
    outside = {name:p for name,p in deps.items() if src not in p.parents}
    for arm in ('followup_only', 'all_declared'):
        to_copy = [*code, src/'inputs.sha256']
        to_copy.extend(p for name,p in deps.items() if arm == 'all_declared' or name not in outside)
        check(set(to_copy).isdisjoint(expected.values()), 'Output contamination')
        with TemporaryDirectory(dir=HERE, prefix='trial_') as temp:
            dest = Path(temp) / src.relative_to(TREE)
            for origin in to_copy:
                path = Path(temp) / origin.relative_to(TREE)
                path.parent.mkdir(parents=True,exist_ok=True)
                path.write_bytes(origin.read_bytes())
            proc = subprocess.run([sys.executable,'-B','-E','-s','-S',*cmd],
                                  cwd=dest,capture_output=True,timeout=120,text=True)
            root = dest if cid=='G17' else dest/'fresh'
            actual = {p.name:p for p in root.glob('*') if p.is_file()
                      and (cid!='G17' or p.name not in [q.name for q in to_copy])}
            matches = sum(name in actual and path.read_bytes()==actual[name].read_bytes()
                          for name,path in expected.items())
            gate = ''
            state = 'exact' if set(actual)==set(expected) and matches==len(expected) else 'different'
            if proc.returncode:
                state = 'execution_error'
                if 'FileNotFoundError' in proc.stderr and arm == 'followup_only':
                    gate = next((s for s in outside if s in proc.stderr.splitlines()[-1]), '')
                    if gate:
                        state = 'missing_declared_path'
                if state == 'execution_error':
                    print(cid,arm,proc.stderr,file=sys.stderr)
            yield dict(candidate=cid, arm=arm, outside_declared=len(outside),
                       staged=len(to_copy), expected=len(expected), written=len(actual),
                       byte_equal=matches, outcome=state, first_missing_path=gate,
                       largest_target_bytes=max(p.stat().st_size for p in expected.values()))


def tabulate():
    selected, drafts = routes()
    prior = rows(BASE/'records/prior_versions.csv')
    docs = [inspect_doc(cid,drafts[cid],prior) for cid in CLI if cid in drafts]
    lock = manifests(HERE/'scope.sha256')
    rebuilt = [r for cid in CLI for r in replay(cid,lock)]
    return {'routes.csv':selected, 'documents.csv':docs, 'replays.csv':rebuilt}


def write_tables(where):
    for name, batch in tabulate().items():
        with (where/name).open('w',encoding='utf-8',newline='') as file:
            writer = csv.DictWriter(file, fieldnames=list(batch[0]), lineterminator='\n')
            writer.writeheader()
            writer.writerows(batch)


if __name__ == '__main__':
    write_tables(HERE)
