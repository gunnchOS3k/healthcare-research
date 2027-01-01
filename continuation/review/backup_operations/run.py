"""Recreate all fictional continuity artifacts in a fresh folder."""
import argparse
from pathlib import Path
from common import ROOT,check,packet,export
import messages
import chart
import storage
import reconcile


def run(out):
    check()
    controls = messages.replay()+storage.replay()+reconcile.replay()
    out.mkdir(exist_ok=False,parents=True)
    export(out,'controls','source rows exact_matches',controls)
    for study in (messages,storage,reconcile):
        study.run(out)
    chart.plot(out)
    packet(out)


if __name__=='__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--output',type=Path,default=ROOT/'results')
    run(p.parse_args().output)
