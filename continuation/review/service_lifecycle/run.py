"""Create fresh outputs without writing inside any earlier study."""
from pathlib import Path
import argparse
from common import ROOT,check,packet,put
import staffing
import features
import gates
import chart


def build(out):
    check()
    refs = staffing.control()+features.control()+gates.control()
    out.mkdir(exist_ok=False,parents=True)
    put(out,'controls','file rows exact_matches',refs)
    for study in (staffing,features,gates):
        study.run(out)
    chart.draw(out)
    packet(out/'inputs.zip')


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,default=ROOT/'results')
    build(parser.parse_args().output)
