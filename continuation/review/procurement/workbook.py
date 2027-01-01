"""Build and inspect the standalone fictional scoring exercise with the local workbook runtime."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import os
from common import ROOT,check

DEFAULT = ROOT/'outputs/SC-04-20270101/Bid-comparison.xlsx'
DEPS = Path(os.environ.get('SHEET_DEPS',Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies'))
TOOLS = Path(os.environ.get('SHEET_TOOLS',Path.home()/'.codex/plugins/cache/openai-primary-runtime/spreadsheets/26.1130.10127/skills/spreadsheets/container_tools'))


def create(out):
    check()
    out.parent.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=ROOT) as name:
        tmp = Path(name)
        (tmp/'node_modules').symlink_to(DEPS/'node/node_modules')
        dest = tmp/out.name
        subprocess.run([DEPS/'node/bin/node','--input-type=module','-',ROOT,dest,out.parent],
            input=(ROOT/'build.mjs').read_bytes(),cwd=tmp,check=True)
        def utility(tool,*args):
            subprocess.run([DEPS/'python/bin/python3','-B',TOOLS/(tool+'.py'),dest,*args],cwd=tmp,check=True)
        print_rules = ['--middle','--print-output','Bids','--print-input','Deliveries']
        utility('set_default_font',*print_rules)
        utility('check_style',*print_rules,
                '--title','Bids!B2:I2','--title','Deliveries!B2:H2',
                '--gutter','Bids!A','--gutter','Deliveries!A',
                '--decision-range','Bids!B25:D27','--center-value','Bids!C26:C27',
                '--result-body','Deliveries!C8:H43','--result-body','Bids!C14:I16',
                '--result-body','Bids!C20:I22','--result-body','Bids!D26:D27',
                '--neutral-header','Bids!B13:I13','--neutral-header','Bids!B19:I19',
                '--neutral-header','Bids!B25:D25','--neutral-header','Deliveries!B7:H7')
        utility('check_formulas','--business-rule','Bids!C10','All four scoring inputs must be present',
                '--business-rule','Bids!C26:C27','A ranking needs valid inputs and an eligible bid')
        dest.replace(out)


if __name__=='__main__':
    arg = argparse.ArgumentParser()
    arg.add_argument('--output',type=Path,default=DEFAULT)
    create(arg.parse_args().output.resolve())
