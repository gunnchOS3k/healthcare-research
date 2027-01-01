"""Produce a standalone, offline study aid with source references."""
import json,sys,html
from collections import defaultdict
from replay import D,C,read,check

def create():
    cases={x['id']:x for x in read(C/'inputs/handoff/control/projects_120.csv')}
    table=defaultdict(list)
    for row in read(D/'pairs.csv'):
        k=row.pop('id')
        del row['field']
        table[k].append(row)
    data=[]
    for r in read(D/'summary.csv'):
        k=r['id'];rows=table[k]
        lesson,=[x for x in rows if x['lesson']=='1']
        more=[x for x in rows if x!=lesson]
        order=['opposite','status','different label','tie','same']
        more.sort(key=lambda x:order.index(x['comparison']))
        check(str(len(more)+1)==r['matched'],k)
        data.append(dict(**r,title=cases[k]['title'],lesson=lesson,more=more))
    buf=json.dumps(data,separators=(',',':'),ensure_ascii=False)
    return (D/'page.in').read_text().replace('@@DATA@@',buf.replace('<','\\u003c')).encode()
if __name__=='__main__':
    p=D/'index.html'
    if '--write' in sys.argv:p.write_bytes(create())
    check(create()==p.read_bytes(),'viewer')
