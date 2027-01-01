"""Recreate the three training audits in fresh storage."""
import argparse
from pathlib import Path
from common import ROOT,check,packet,export
import cards
import onboarding
import leadership


def run(out):
    check()
    controls = cards.replay()+onboarding.replay()+leadership.replay()
    out.mkdir(exist_ok=False,parents=True)
    export(out,'controls','source rows exact_matches',controls)
    for study in (cards,onboarding,leadership):
        study.run(out)
    packet(out)


if __name__=='__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--output',type=Path,default=ROOT/'results')
    run(p.parse_args().output)
