"""Rebuild all private tables and figures in a new directory."""
import argparse
from pathlib import Path
from common import check_inputs, put, ROOT
import districts
import partners
import strategy
import figures


def run(out):
    check_inputs()
    controls = districts.control()+strategy.control()+partners.control()
    out.mkdir(parents=True,exist_ok=False)
    put(out,'controls','source original_rows exact_matches',controls)
    for model in (districts,strategy,partners):
        model.run(out)
    figures.frontier(out)
    figures.map_slots(out)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--output',type=Path,default=ROOT / 'results')
    run(p.parse_args().output)
