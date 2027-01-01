"""Link new analyses to the preserved cases without rewriting any teaching draft."""
from pathlib import Path
import csv,json,sys
D=Path(__file__).resolve().parent;C=D.parent
sys.path.insert(0,str(C))
from studio.seminars import cases
def refreshed():
    with (D/'20270101.tsv').open() as f:items=list(csv.DictReader(f,delimiter='\t'))
    with (C.parent/'registry/cases.csv').open() as f:old=list(csv.DictReader(f))
    links={x['id']:x for x in cases()}
    assert len(items)==len(old)==18
    for x,o in zip(items,old):
        assert (x['id'],x['paper'])==(o['project'],o['series_entry'])
        case=links[x['lab']]
        assert case['host']==x['id'] and case['source']=='review/'+x['path'] and x['paper'] in case['papers'].split('|')
    return {x['id']:x for x in items}
def render():
    page=['# Eighteen follow-up decisions','',
    '1 January 2027 · Private exploratory research. Select a project to open its interactive comparison. The linked paper ID opens the reading room. The study source link gives assumptions, calculations and limitations. A01’s separate medical center exercise is also available under [relief coverage](../labs/index.html#Relief). The 18 original results and drafts have not been edited.','',
    'The table summarizes synthetic exercises and hypothetical decisions. Census household counts and a historical timetable are identified in their respective studies. None of the decisions has been empirically validated for use in practice.','',
    '| Exercise | Reading | What changed under the stated assumptions | Evidence still needed |','|---|---|---|---|']
    for k,x in refreshed().items():
        page.append('| [{id}](../labs/index.html#{lab}) · [Source](../review/{path}/README.md) | [{paper}](../review/primary/index.html#{paper}) | {finding} | {next_measurement} |'.format(**x))
    return '\n'.join(page)+'\n'
if __name__=='__main__':
    p=D/'followups.md'
    if '--write' in sys.argv:p.write_text(render())
    else:assert p.read_text()==render()
    print(len(refreshed()),'preserved cases with linked follow-ups')
