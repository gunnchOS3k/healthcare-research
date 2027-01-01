"""Private packet assembly from explicit pinned files only. No source program is executed."""
import argparse
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile,ZipInfo,ZIP_STORED
from io import BytesIO
import re

HERE=Path(__file__).resolve().parent
VERSION='1.0 · 1 January 2027 UTC'
TRACTS='../../review/access/robust/tract_counts.csv'
PACKETS={
    'robust':('PH-02','Which tract list limits the worst missed opportunity?',{
        'tract_counts.csv':TRACTS,
        'northwest_devices.csv':'../../../projects/PH-02/tracts.csv',
        'northwest_cross.csv':'../../review/access/B28003.csv'}),
    'contact_limits':('PH-02','How does a contact limit change which areas are reviewed?',{'tract_counts.csv':TRACTS}),
    'forecast_holdout':('AI-01','Where do the available tickets go?',{'demand.csv':'../../../projects/AI-01/demand.csv'}),
    'transport_bound':('PH-01','Can one fixed time withstand a delay?',{
        'itinerary.csv':'../../extensions/people/itinerary.csv',
        'households.csv':'../../../projects/PH-01/households.csv'}),
    'benefit_overlap':('CP-02','What can shared catchments actually accommodate?',{
        'tracts.csv':'../../../projects/CP-02/tracts.csv','partners.csv':'../../../projects/CP-02/partners.csv'}),
    'payment_timing':('VC-01','When does the same payment arrive?',{'months.csv':'../../../projects/VC-01/months.csv'}),
    'scheduling':('HF-02','When can released hours offset paid overtime?',{'terms.json':'../../finance/HF-02/terms.json'})}
NOTES={
    'robust':'Public Census tract estimates and count margins. This is a sensitivity exercise.',
    'contact_limits':'Public Census tract estimates. Rebuild capacity, denominator stress and county representation from the same input.',
    'forecast_holdout':'Fictional history. Use Python 3.10 or later with its standard library for exact repeatability of the specified random stream.',
    'transport_bound':'Historical public timetable facts and Census aggregates. No route, appointment or current timetable is represented as verified.',
    'benefit_overlap':'Public Census aggregates with fictional options. No real service, enrollment, affiliation or funding is asserted.',
    'payment_timing':'Fictional service records, transfers and processing dates. Classroom arithmetic only.',
    'scheduling':'Fictional administrative offer and payroll calendars. Classroom arithmetic only.'}


def sha(blob):
    return sha256(blob).hexdigest()


def verify():
    for filename in ('sources.sha256','source_designs.sha256'):
        entries={p:d for d,p in (line.split(maxsplit=1) for line in (HERE/filename).read_text().splitlines())}
        if filename=='sources.sha256' and set(entries)!={p for _,_,spec in PACKETS.values() for p in spec.values()}:
            raise ValueError('Input list changed')
        for path,expected in entries.items():
            if sha((HERE/path).read_bytes())!=expected:
                raise ValueError('Source change '+path)


def start(name):
    project,question,spec=PACKETS[name]
    files='\n'.join('- inputs/'+path for path in spec)
    return f"""# {project} · {question}

Private reconstruction exercise · version {VERSION}. {NOTES[name]}

Extract all files into a new private folder. Read lesson.md in order and keep design.md beside it. The following are the complete input records for this exercise.

{files}

Use a blank workbook or a local program. Files use UTF-8. CSVs have a header. Preserve field names, row order, exact units and leading zeros. Keep blanks distinct from zero. Save the untouched files separately from your work. Where available, compare each file with its entry in files.sha256 using a local SHA-256 utility. No network access is needed.

Record your prediction and one hand calculation first. For the independent stage rebuild the stated grid in fresh work. Save a decision table with controls first, supporting calculations, edge cases, and enough steps to repeat your run. Compare a second calculation before rounding. Explain discrepancies, including ties and infeasible comparisons. Finish with a short oral defense of one decision, a counterexample and one unresolved evidence need.

For private learning only. Preserve source attribution and existing permissions. No redistribution rights are granted. Do not identify or contact people or organizations, collect records, act on these scenarios or share materials externally.
"""


def assemble(name):
    project,question,spec=PACKETS[name]
    heading=f'# {project} · {question}\n\n'
    common=(HERE/'designs/tract_common.md').read_text()+'\n' if name in ('robust','contact_limits') else ''
    doc=heading+common+(HERE/'designs'/f'{name}.md').read_text()
    guide=heading+(HERE/'lessons'/f'{name}.md').read_text()
    if re.findall(r'^## (\d+)\. ',guide,re.M)!=list('1234567'):
        raise ValueError('Lesson structure '+name)
    members={'START.md':start(name).encode(),'lesson.md':guide.encode(),'design.md':doc.encode()}
    for file,src in spec.items():
        members['inputs/'+file]=(HERE/src).read_bytes()
    members['files.sha256']=''.join(f'{sha(b)}  {file}\n' for file,b in sorted(members.items())).encode()
    buf=BytesIO()
    with ZipFile(buf,'w',compression=ZIP_STORED) as z:
        for file,b in sorted(members.items()):
            if re.search(rb'https?://|www\.|\.\./|\]\(|/Users/|results/|[a-z_]+\.py\b|answers?\.md',b,re.I):
                raise ValueError(file+' external or answer reference')
            entry=ZipInfo(file,date_time=(2027,1,1,0,0,0))
            entry.create_system=3
            entry.external_attr=0o100644<<16
            z.writestr(entry,b)
    return buf.getvalue()


def build(out):
    verify()
    all_files={k+'.zip':assemble(k) for k in PACKETS}
    all_files['archives.sha256']=''.join(f'{sha(b)}  {k}\n' for k,b in sorted(all_files.items())).encode()
    if any((out/k).exists() for k in all_files):
        raise FileExistsError('Use a fresh output folder')
    for key,blob in all_files.items():
        with (out/key).open('xb') as dst:
            dst.write(blob)
    return all_files


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--new')
    args=parser.parse_args()
    folder=HERE
    if args.new:
        if not args.new.isidentifier():
            parser.error('Supply one unused local folder name')
        folder=HERE/args.new
        folder.mkdir()
    for name,blob in build(folder).items():
        print(name,len(blob),'bytes')
