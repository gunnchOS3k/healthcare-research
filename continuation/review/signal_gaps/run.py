"""Generate separate WR-01 and HI-03 tables without merging any observations."""
import argparse
import csv
import hashlib
from pathlib import Path
import motion
import receiver

HERE = Path(__file__).resolve().parent


def table(out,name,fields,data):
    with (out/name).open('x',newline='') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(fields.split())
        w.writerows(data)


def run(out):
    for line in (HERE/'freeze.sha256').read_text().splitlines():
        digest,name = line.split('  ',1)
        if hashlib.sha256((HERE/name).read_bytes()).hexdigest()!=digest:
            raise ValueError(f'Frozen input changed: {name}')
    raw,windows = motion.traces(),receiver.windows()
    wr,hi = motion.controls(raw),receiver.controls(windows)
    out.mkdir(parents=True,exist_ok=False)
    table(out,'WR_controls.csv','motion loss seed samples adjacent peak vector_rms',wr)
    cases,summary,example = motion.experiment(raw)
    common = 'motion gap cap_rule '
    table(out,'WR_cases.csv',common+'start_or_residue cap lower upper true_peak decision '
          'cap_violated peak_outside wrong_definite',cases)
    table(out,'WR_summary.csv',common+'masks true_peak minimum_lower maximum_upper above '
          'at_most unresolved cap_violated peak_outside wrong_definite',summary)
    table(out,'WR_example.csv','cap_rule sample visible lower upper true_speed',example)
    table(out,'HI_controls.csv','scenario rule minimum correct_release false_release '
          'false_hold correct_hold',hi)
    rows,summary,example = receiver.experiment(windows)
    table(out,'HI_views.csv','device minute missing_1 missing_2 retained_seq rows strict reconcile',rows)
    table(out,'HI_summary.csv','rule checks_per_view agreeing correct_release false_hold '
          'disagreeing false_release correct_hold any_missed '+' '.join('miss_pos_'+str(i)
          for i in range(8)),summary)
    table(out,'HI_example.csv','retained_index seq ms unit visible_value alternative_source agrees',example)


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('new_directory',type=Path)
    run(parser.parse_args().new_directory)
