"""Recreate the two separate synthetic exercises locally. Defaults to read-only comparison."""
import argparse
from pathlib import Path
from common import ROOT, encode, freeze, require
import forms
import journey


def outputs():
    freeze()
    pe,days = journey.study()
    hi,orders = forms.study()
    fields = ('reviewers','spaced','duplicate','tie_policy','visits','mean_queue','mean_elapsed','mean_exit',
              'spacing_queue_delta','spacing_exit_delta','spacing_later_exit','spacing_later_despite_less_queue',
              'spacing_days_mean_exit_later','tie_changed_wait')
    compact = [{key:row[key] for key in fields} for row in pe]
    return {key+'.csv':encode(rows) for key,rows in dict(pe=compact,pe_detail=pe,pe_days=days,
                                                         hi=hi,hi_orders=orders).items()}


def run(new=None):
    tables = outputs()
    if new:
        new.mkdir(mode=0o700,exist_ok=False)
    for file,data in tables.items():
        if new:
            with (new/file).open('xb') as f:
                f.write(data)
        else:
            require((ROOT/'results'/file).read_bytes()==data,'Mismatch '+file)
        print('Created' if new else 'Matched',file, data.count(b'\n')-1,'data rows')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--new',type=Path,help='New local output directory')
    run(parser.parse_args().new)
