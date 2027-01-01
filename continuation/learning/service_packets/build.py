"""Build eleven private standalone learner archives from an exact allowlist."""
import csv
import hashlib
import io
from pathlib import Path
import re
import zipfile

ROOT = Path(__file__).resolve().parent
CONT = ROOT.parents[1]
VERSION = '1.0 · 2027-01-01 UTC'
PACKETS = {
    'community_weights':'CP-01',
    'continuity_checks':'HW-03 HQ-04',
    'service_commitment':'HS-02 DH-02',
    'directory_referral':'PH-03 CP-04',
    'arrival_service':'HA-02 HA-05',
    'resource_planning':'OR-02 OR-03',
    'event_order':'PE-02 HI-04',
    'quality_denominators':'HQ-01 HQ-02 HQ-03',
    'voice_response':'PE-01 PE-04 HS-05',
    'payment_windows':'HF-03 HF-04 VC-02',
    'contract_cases':'VC-03 VC-04 VC-05',
}
SPECIAL = {
    'community/tracts.csv':'CP-01', 'community/vehicles.csv':'CP-01',
    'community/directory.csv':'PH-03','community/codes.csv':'PH-03',
    'community/referrals.csv':'CP-04','community/routing.csv':'CP-04',
    'benchmark/input.csv':'HQ-01',
}
NOTES = {
    'community_weights':'These are retained 2020–24 ACS tract aggregates for three Indiana counties. Use them only for this ranking exercise. Coordinates are supplied source metadata.',
    'directory_referral':'PH-03 uses historical public page codes. Its directory omits only the external URL column. CP-04 is entirely fictional. There is no link between the populations.',
    'quality_denominators':'HQ-01 uses a cached public Indiana facility panel. HQ-02 and HQ-03 are separate fictional exercises. Do not identify or rank institutions.',
    'voice_response':'HS-05 has a separate evaluate_later folder. Lock the operational schedule before inspecting those assessment dates. They must never affect scheduling.',
}
# Explicit, checked removal of references to old outputs and derived coverage hints.
EDITS = {
    'community_weights':[
        ('Exclude only the five zero-household rows.', 'Exclude only zero-household rows from ranking.'),
        ('matching household margins and original top-ten sets.', 'matching household margins and reproducible top-ten sets.'),
        ('Compare with independent small-case checks of rankings, closest changes, polygon area, constrained selection and held historical outputs.', 'Use independent small-case checks of rankings, closest changes, polygon area and constrained selection.'),
        ('exhausting the lowest coordinates first', 'using the largest positive incumbent advantages as donors first')],
    'directory_referral':[
        ('No source has a verified current-status timestamp in the retained fields. Keep that absence visible.', 'Check the available timestamp fields before drawing any conclusion about current status.'),
        ('1 January 2027 (age five), 26 January (age 30), 27 January (age 31)', '1 January 2027, 26 January 2027, 27 January 2027')],
    'quality_denominators':[
        ('Count 114 target facilities as the coverage denominator.', 'Count all distinct target facility IDs as the coverage denominator.')],
    'event_order':[
        ('Never count the replacement sentinel for a skipped second registration as a second event.', 'A skipped registration is not an event.'),
        ('Match the 16 previous trials and action-count controls.', 'Reconstruct the 16 trials and action counts described in the lesson.')],
    'payment_windows':[
        ('These values straddle the specified gates and a downside case.', 'Inspect how the revised amounts compare to each threshold.')],
}


def sha(blob):
    return hashlib.sha256(blob).hexdigest()


def sources(name):
    """Only input subfolders and seven literal public or community paths qualify."""
    folder = CONT/'review'/name
    manifest = folder/'inputs.sha256'
    if not manifest.is_file():
        manifest = folder/'freeze.sha256'
    for line in manifest.read_text(encoding='utf-8').splitlines():
        fingerprint, path = line.split('  ',1)
        original = (folder/path).resolve()
        local = original.relative_to(CONT).as_posix()
        if path == 'design.md':
            project = 'design'
        elif local in SPECIAL:
            project = SPECIAL[local]
        elif m := re.fullmatch(r'[a-z]+/([A-Z]{2}-\d{2})/inputs/[a-z_]+\.csv',local):
            project = m[1]
        else:
            continue
        data = original.read_bytes()
        if sha(data)!=fingerprint or (project!='design' and project not in PACKETS[name].split()):
            raise ValueError('Unverified source '+local)
        yield project,original.name,data


def design(name, body):
    title = body.splitlines()[0]
    sections = body[body.index('\n## '):]
    sections = re.split(r'\n## (?:Checks|Controls|Integrity|Verification|Validation)\n',sections)[0]
    for old,new in EDITS.get(name,[]):
        if sections.count(old)!=1:
            raise ValueError(old)
        sections = sections.replace(old,new)
    return (title+'\n\nPortable design '+VERSION+'. Use the pilot rules in lesson.md before each extension. '
            'Reproduce historical settings from the data. No comparison files are needed.\n'+sections.strip('\n')+'\n').encode()


def trim_url(blob):
    rows = list(csv.DictReader(io.StringIO(blob.decode())))
    buf = io.StringIO(newline='')
    fields = [k for k in rows[0] if k!='url']
    writer = csv.DictWriter(buf,fieldnames=fields,extrasaction='ignore',lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue().encode()


def make(name):
    ids = PACKETS[name].split()
    body = (ROOT/'lessons'/f'{name}.md').read_bytes()
    members = {'lesson.md':body}
    if re.findall(r'^## ([A-Z]{2}-\d\d)',body.decode(),re.M)!=ids:
        raise ValueError(name)
    files = {p:[] for p in ids}
    for p,filename,blob in sources(name):
        if p=='design':
            members['design.md'] = design(name,blob.decode())
            continue
        if filename=='directory.csv':
            blob = trim_url(blob)
        top = 'evaluate_later' if filename=='context.csv' else 'inputs'
        path = f'{top}/{p}/{filename}'
        if path in members:
            raise ValueError(path)
        files[p].append(path)
        members[path] = blob
    if any(not v for v in files.values()) or 'design.md' not in members:
        raise ValueError('Incomplete archive '+name)
    inventory = '\n'.join('- '+p+' uses '+', '.join(f'`{f}`' for f in sorted(files[p])) for p in ids)
    note = NOTES.get(name, 'All inputs in this packet are fictional administrative records.')
    start = f"""# Independent reconstruction · {' · '.join(ids)}

Private practice {VERSION}. Extract the whole archive first. Everything needed is here. {note}

{inventory}

1. Pick one project. Open `lesson.md` and read its seven stages. Keep `design.md` beside you for the settings and the decision criteria. Each project is separate.
2. Keep the CSV inputs unchanged. Use a new workbook or a local program. Read files as UTF-8 with a header. Preserve IDs as text, keep blanks distinct from zero and respect row order. The supplied records replace all random draws. No seed or download is needed.
3. Save a prediction, field dictionary, one manual trace and a small control table before building the full experiment. In the control table mark each setting and the unit of each measure. Use exact values for comparisons. Round only for presentation.
4. Start again from blank work for stage five. Cover every setting in the design. Keep a small decision table, supporting calculations and every exception including infeasible settings. Record the steps someone else would follow. Repeat in a fresh folder and compare sorted rows against your own first build.
5. Change just one boundary in a scratch example for stage six. Record expected and observed behavior before revising any rule. For stage seven give a one-minute defense, a counterexample and one unresolved evidence need. Keep all work private. No outreach, real decisions, submissions or claims of actual performance.

The file `files.sha256` records the version of these instructions and inputs. If a checksum utility is available, compare each file against its SHA-256 line before use.
"""
    members['START.md'] = start.encode()
    members['files.sha256'] = ''.join(f'{sha(b)}  {p}\n' for p,b in sorted(members.items())).encode()
    buf = io.BytesIO()
    with zipfile.ZipFile(buf,'w',compression=zipfile.ZIP_STORED) as archive:
        for filename,data in sorted(members.items()):
            if re.search(rb'https?://|www\.|\.\./|\]\(|/Users/|results/|[a-z_]+\.py\b',data,re.I):
                raise ValueError('External or solution reference '+filename)
            entry = zipfile.ZipInfo(filename, (2027,1,1,0,0,0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry,data)
    return buf.getvalue()


def write(out):
    for entry in (ROOT/'sources.sha256').read_text(encoding='utf-8').splitlines():
        digest, source = entry.split('  ', 1)
        if sha((ROOT/source).read_bytes()) != digest:
            raise ValueError('Changed source '+source)
    inventory = []
    for name in PACKETS:
        target = out/(name+'.zip')
        blob = make(name)
        with target.open('xb') as f:
            f.write(blob)
        inventory.append(f'{sha(blob)}  {target.name}\n')
    with (out/'archives.sha256').open('x',encoding='utf-8') as f:
        f.writelines(inventory)


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('directory',nargs='?')
    opt = parser.parse_args()
    if opt.directory and not opt.directory.isidentifier():
        parser.error('choose a fresh subfolder name')
    out = ROOT
    if opt.directory:
        out = ROOT/opt.directory
        out.mkdir()
    write(out)
