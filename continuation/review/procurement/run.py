"""Rebuild the private arithmetic tables without opening a workbook."""
from pathlib import Path
import argparse
from common import ROOT,check,export,packet
import options
import fleet
import bids


def run(out):
    check()
    controls = options.replay()+fleet.replay()+bids.replay()
    out.mkdir(exist_ok=False,parents=True)
    export(out,'controls','source rows exact_matches',controls)
    for study in (options,fleet,bids):
        study.run(out)
    packet(out)


if __name__=='__main__':
    arg = argparse.ArgumentParser()
    arg.add_argument('--output',type=Path,default=ROOT/'results')
    run(arg.parse_args().output)
