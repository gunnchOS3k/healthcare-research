"""Build new private files without changing earlier results."""
import argparse
from pathlib import Path
from common import ROOT,verify,export,packet
import motion
import displays
import roster
import recovery


def run(out):
    verify()
    controls = motion.control()+roster.control()+recovery.control()
    out.mkdir(parents=True,exist_ok=False)
    export(out,'controls','source rows exact_matches',controls)
    weights = motion.run(out)
    roster.run(out,weights)
    recovery.run(out)
    displays.render(out)
    packet(out)


if __name__=='__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--output',type=Path,default=ROOT/'results')
    run(p.parse_args().output)
