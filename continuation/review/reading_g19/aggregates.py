"""Published aggregate reading check. No pooling across sources or use in the simulator."""
import csv
from hashlib import sha256
from itertools import product
from math import sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent


def rows():
    # Source locator and assumptions in aggregate_design.md.
    for name, a, b, s, u, report in [
        ('commands_per_task', 4.92, 3.67, .51, .48, '6.56'),
        ('failed_pct', 26.90, 13.70, 5.48, 5.05, '6.526')
    ]:
        corners = []
        for i,j,k,m in product((-.005, .005), repeat=4):
            pooled = (15*(s+k)**2 + 11*(u+m)**2)/26
            corners.append((a+i - (b+j))/sqrt(pooled*(1/16 + 1/12)))
        width = .5 * 10**(-len(report.split('.')[1]))
        overlap = float(report)-width <= max(corners) and float(report)+width >= min(corners)
        yield (name, a, b, s, u, f'{a-b:.2f}', f'{100*(a-b)/a:.6f}', report,
               f'{min(corners):.6f}', f'{max(corners):.6f}', int(overlap))


def write(path):
    if sha256((HERE/'aggregate_design.md').read_bytes()).hexdigest() != (HERE/'aggregate.sha256').read_text().split()[0]:
        raise ValueError('Modified evidence check')
    with path.open('w', encoding='utf8', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow('measure prior_mean later_mean prior_sd later_sd decrease relative_pct t_printed t_low t_high rounding_overlap'.split())
        w.writerows(rows())


if __name__ == '__main__':
    write(HERE/'published.csv')
