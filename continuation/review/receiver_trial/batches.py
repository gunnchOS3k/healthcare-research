"""Prepare the inherited teaching fixtures and new collections in a process separate from extraction."""
from pathlib import Path
import json
import sys
import tempfile
from interventions import HERE,generate


def messages():
    # Inherited harness imports live in this child process only.
    sys.path.insert(0,str(HERE.parent/'guard12'))
    tempfile.tempdir = str(HERE)
    import audit12
    records = list(audit12.get())
    first = next(r for key,r in records if key[1:3]==('A','clean'))
    historical = [(list(k),r) for k,r in records]
    additions = list(generate())
    for items in (historical,additions):
        labels,wire = zip(*items)
        yield labels,json.dumps(wire,separators=(',',':'))
        if items is historical:
            for name,text in audit12.lexical(first):
                yield [('lexical','A',name,'reject')],text


if __name__=='__main__':
    for meta,raw in messages():
        print(json.dumps((meta,raw),separators=(',',':')))
