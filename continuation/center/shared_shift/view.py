from shifts import D,read
import json,sys
from pathlib import Path

def build():
    choices={r['name']:r for r in read('frontier/scores.csv')}
    weeks=read('frontier/calendars.csv')
    results=read('weeks_review.csv')
    table={}
    for r in read('budgets.csv'):
        key=r['max_ward']+'-'+r['budget']
        if r['feasible']=='0':continue
        table[key]={**choices[key],'ward':r['ward_shifts'],'delay':r['block_weeks'],'first':r['first'],
                    'changes':[round(float(v['mean']),2) for v in results if v['left']==key and v['right']=='clear' and v['week']!='all'],
                    'weeks':[[x[k] for k in ('week','mon','tue','wed','done','open')] for x in weeks if x['name']==key]}
    data=dict(clear=choices['clear'],limit=choices['limit2'],plans=table)
    return (D/'board.html').read_text().replace('/*data*/',json.dumps(data,separators=(',',':')).replace('<','\\u003c'))
if __name__=='__main__':Path(sys.argv[1]).write_text(build())
