import csv,sys
from pathlib import Path
import enrich
from enrich import D,read_separate,qtext
OUT=D/'corrected'
def topics():
    with (D/'separate.tsv').open() as f:
        rows=list(csv.DictReader(f,delimiter='\t',quoting=csv.QUOTE_NONE))
    for r in rows:
        for k in ('first','second','third'):
            for w in r[k].split(' OR '):
                if ' ' in w and not (w.startswith('"') and w.endswith('"') and w.count('"')==2):
                    raise ValueError((k,w))
    return rows
def revised():
    old={x['id']:x for x in read_separate()}
    return [r for r in topics() if qtext(r)!=qtext(old[r['id']])]
def file_for(k):
    s=OUT if k in {r['id'] for r in revised()} else D/'metadata'
    return s/(k+'.json')
if __name__=='__main__':
    print('changed',len(revised()))
    if sys.argv[1:]==['--fetch']:
        OUT.mkdir(exist_ok=True);enrich.DIR=OUT
        for r in revised():enrich.collect(r['id'],qtext(r),12)
