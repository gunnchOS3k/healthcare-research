"""Portable applied practice packets. Reads pinned archives with a strict member list."""
from argparse import ArgumentParser
from pathlib import Path,PurePosixPath
from hashlib import sha256
from zipfile import ZipFile,ZipInfo,ZIP_STORED
from io import BytesIO
import csv
import re

HOME=Path(__file__).resolve().parent
VERSION='1.0 · 1 January 2027 UTC'
PACKETS={
 'access_outreach':('Outreach, updates and mobile tasks',
        'PH-04/areas CP-03/referrals HE-05/tasks'),
 'navigation_checks':('Repair planning, language support and rechecking choices',
        'PH-05/steps PE-03/labels PE-05/controls'),
 'care_coordination':('Ownership, family schedules and evidence',
        'SP-03/tasks SP-05/families SP-05/windows EX-04/rubric EX-04/files'),
 'policy_endpoints':('Dates, review records and payment periods',
        'GH-04/itineraries HP-01/reviews HP-04/demand'),
 'procurement':('Orders, replacement calendars and vendor comparisons',
        'SC-02/orders SC-03/fleet SC-03/costs SC-03/terms SC-04/bids'),
 'retention_training':('Employer continuity and role-specific teaching',
        'GH-05/workforce HE-01/tasks HE-01/requests HE-01/slots HE-01/visits'),
 'travel_access':('Return schedules and household estimates',
        'walkin/timetable walkin/windows households/areas households/vehicle households/device households/cross'),
 'protected_service':('Additional service under two academic commitments',
        'districts quarter')}
NOTES={
 'travel_access':'Historical public timetable facts and 2020–2024 U.S. Census Bureau ACS household estimates are separate inputs. No route is recommended. Use the timepoints only as dates and times for the exercise.',
 'policy_endpoints':'Use the simplified conventions in this historical classroom model only. They give no current legal, eligibility or financial determination.',
 'retention_training':'Keep the records labeled assessment separate until the practice has been completed. No actual employee or trainee is represented.',
 'navigation_checks':'Language labels are unreviewed examples. Use no real service, location or personal details. Work strictly offline.',
 'protected_service':'The two fictional sources are compared separately first, then joined under an explicitly hypothetical time constraint.'}


def digest(b):
    return sha256(b).hexdigest()


def pinned(label):
    records={}
    for line in (HOME/label).read_text().splitlines():
        expected,rel=line.split(maxsplit=1)
        source=HOME/rel
        key=source.parent.name if label=='protocols.sha256' else source.parents[1].name
        if key in records or digest(source.read_bytes())!=expected:
            raise ValueError('Unreviewed source change '+key)
        records[key]=source
    if records.keys()!=PACKETS.keys():
        raise ValueError('Incomplete source record')
    return records


def instruction(name,files,projects):
    note=NOTES.get(name,'All inputs are fictional administrative examples.')
    listing='\n'.join('- '+f for f in files)
    return f"""# Private independent practice · {PACKETS[name][0]}

Version {VERSION}. {' · '.join(projects)}

{note}

Extract the archive first. Use lesson.md to work through seven stages of each exercise. Read design.md beside your lesson for the precise inputs, scenario rules, tie decisions and measures. All paths within those rules are relative to the inputs folder. No download or external software service is required.

{listing}

Use a blank local workbook, paper or a local program. Read CSVs as UTF-8 with headers. Keep exact identifier strings, input order and missing values. Check for duplicate keys, invalid dates, negative amounts where prohibited and inconsistent flags. Preserve the originals. The internal files.sha256 manifest records exact file versions for optional local verification.

Record a prediction before calculating. Build one small worked example and check it by hand. Begin stage five again from blank work. Retain a compact comparison with the controls first, your calculations, edge cases and a repeatable sequence of steps. Use full precision until display. Recheck a decision independently. Compare only like settings. Keep failed cases and contrary findings. Scenarios have no probability weights. Explain one unresolved assumption in a brief oral defense.

Private learning only. Retain attribution and existing permissions. No redistribution rights are granted. Do not collect personal data, contact anyone, open live services or use these examples for actual administrative, clinical or financial decisions.
"""


def assemble(name,archive):
    title,stems=PACKETS[name]
    original=[p+'.csv' for p in stems.split()]
    parts={}
    with ZipFile(archive) as z:
        if sorted(z.namelist())!=sorted(original):
            raise ValueError('Unexpected member for '+name)
        for p in original:
            b=z.read(p)
            rows=list(csv.reader(b.decode('utf-8-sig').splitlines(),strict=True))
            if len(rows)<2 or any(len(r)!=len(rows[0]) for r in rows):
                raise ValueError('Malformed CSV')
            parts['inputs/'+p]=b
    guide=(HOME/'lessons'/f'{name}.md').read_text()
    design=(HOME/'designs'/f'{name}.md').read_text()
    projects=re.findall(r'^## ([A-Z]{2}-\d\d)',guide,re.M)
    if not projects or len(projects)!=len(set(projects)):
        raise ValueError('Missing project')
    for section in guide.split('## ')[1:]:
        if re.findall(r'^(\d+)\. ',section,re.M)!=list('1234567'):
            raise ValueError('Seven steps '+name)
    if any(PurePosixPath(file).name not in design for file in original):
        raise ValueError('Missing instructions for raw files '+name)
    parts['START.md']=instruction(name,list(parts),projects+(['RA-03'] if name=='protected_service' else [])).encode()
    parts['lesson.md']=('# Independent reconstruction · '+title+'\n\n'+guide).encode()
    parts['design.md']=('# Study rules · '+title+'\n\n'+design).encode()
    parts['files.sha256']=''.join(f'{digest(b)}  {file}\n' for file,b in sorted(parts.items())).encode()
    result=BytesIO()
    with ZipFile(result,'w',compression=ZIP_STORED) as z:
        for file,b in sorted(parts.items()):
            if re.search(rb'https?:|mailto:|www\.|\]\(|\.\./|/Users/|\.py\b|results/|answer key',b,re.I):
                raise ValueError('External or instructor material '+file)
            entry=ZipInfo(file,date_time=(2027,1,1,0,0,0))
            entry.create_system=3
            entry.external_attr=0o100644<<16
            z.writestr(entry,b)
    return result.getvalue()


def write(dest):
    pinned('protocols.sha256')
    sources=pinned('raw.sha256')
    blobs={k+'.zip':assemble(k,sources[k]) for k in PACKETS}
    blobs['archives.sha256']=''.join(f'{digest(b)}  {name}\n' for name,b in sorted(blobs.items())).encode()
    if any((dest/k).exists() for k in blobs):
        raise FileExistsError('Use a fresh output folder')
    for file,b in blobs.items():
        with (dest/file).open('xb') as f:
            f.write(b)
    return blobs


if __name__=='__main__':
    parser=ArgumentParser()
    parser.add_argument('--new')
    args=parser.parse_args()
    dest=HOME
    if args.new:
        if not args.new.isidentifier():
            parser.error('Choose an unused simple local folder name')
        dest=HOME/args.new
        dest.mkdir()
    for filename,blob in write(dest).items():
        print(filename,len(blob),'bytes')
