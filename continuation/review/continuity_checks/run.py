"""Keep independent vacancy and handoff records in separate CSV tables."""
import argparse
import csv
import hashlib
from pathlib import Path
import staffing
import handoff

HERE = Path(__file__).resolve().parent
HW = 'posts action vacancy_weeks relief_h price_usd '
HQ = 'reviewers dispatch review_min resolution followup_min '


def save(out,name,fields,rows):
    with (out/name).open('x',newline='') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(fields.split())
        w.writerows(rows)


def run(out):
    for line in (HERE/'freeze.sha256').read_text().splitlines():
        digest,name = line.split('  ',1)
        if hashlib.sha256((HERE/name).read_bytes()).hexdigest()!=digest:
            raise ValueError(f'Changed input: {name}')
    posts = staffing.openings()
    source,legs = handoff.load()
    original = staffing.controls(posts)
    audit = handoff.controls(legs)
    out.mkdir(parents=True,exist_ok=False)
    save(out,'HW-controls.csv','setting recruitment_usd training_usd relief_h agency_h total_usd '
         'possible_count all_count two_low_usd two_high_usd',original)
    case,trace = staffing.experiment(posts)
    save(out,'HW-03.csv',HW+'last_week base52_usd changed52_usd base_final_usd changed_final_usd '
         'base_agency_h changed_agency_h net52_usd net_final_usd first_week stable_week reversal '
         'covered52 covered_final lost_coverage',case)
    save(out,'HW-trace.csv',HW+'week baseline_usd changed_usd net_usd',trace)
    save(out,'HQ-controls.csv','setting cleared_chains false_clears held valid_chains missed_fields '
         'invalid_legs delay_losses review_min',audit)
    totals,queue,completion = handoff.experiment(source,legs)
    save(out,'HQ-04.csv',HQ+'active_review_min new_confirmations late_legs no_timely_final_leg '
         'failed_chains timely_chains active_followup_min timely_finishes late_finishes '
         'without_timely_finish last_review_min',totals)
    save(out,'HQ-legs.csv',HQ+'case unit received acknowledged available deadline issues reviewer '
         'start finish fresh locally_timely',queue)
    save(out,'HQ-followup.csv',HQ+'case owner due pass_B pass_C release start finish timely',completion)


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('new_directory',type=Path)
    run(parser.parse_args().new_directory)
