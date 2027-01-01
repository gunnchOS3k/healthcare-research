"""Offline rebuild of the three separate registered administrative exercises."""
import argparse
from pathlib import Path
import board
import dashboard
import recovery
import survey
from common import ROOT,verify,encode,check


def analyze():
    verify()
    feedback,coverage = survey.study()
    followup,cases = recovery.study()
    decisions,agenda = board.study()
    tables = {key+'.csv':encode(rows) for key,rows in dict(survey=feedback,coverage=coverage,
            recovery=followup,cases=cases,board=decisions,agenda=agenda).items()}


    tables['dashboard.html']=dashboard.build(tables)
    return tables


def run(new=None):
    tables = analyze()
    if new:
        new.mkdir(mode=0o700,exist_ok=False)
    for name,content in tables.items():
        if new:
            with (new/name).open('xb') as f:
                f.write(content)
        else:
            check(content==(ROOT/'results'/name).read_bytes(),'Stored output mismatch '+name)
        print('Created' if new else 'Matched',name,content.count(b'\n')-1 if name.endswith('.csv') else len(content), 'data rows' if name.endswith('.csv') else 'bytes')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--new',type=Path,help='Generate separate local tables in a new directory')
    run(parser.parse_args().new)
