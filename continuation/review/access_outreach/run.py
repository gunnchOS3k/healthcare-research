"""Create only a fresh private output folder."""
import argparse
from pathlib import Path
import allocation
import handoff
import workshop
import displays
from common import ROOT,export,packet,verify


def run(out):
    verify()
    checks = allocation.control()+handoff.control()+workshop.control()
    out.mkdir(parents=True,exist_ok=False)
    export(out,'controls','source rows exact_matches',checks)
    for study in (allocation,handoff,workshop):
        study.run(out)
    displays.render(out)
    packet(out/'inputs.zip')


if __name__=='__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--output',type=Path,default=ROOT/'results')
    run(p.parse_args().output)
