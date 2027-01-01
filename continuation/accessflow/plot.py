"""Wait-tail comparison. Recreate after the analytical tables."""
import csv


def plot(dest):
    with (dest/'HA-02.csv').open() as f:
        rows=list(csv.DictReader(f))
    body=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 780 630" role="img" font-family="sans-serif" fill="#153044"><title>95th percentile wait in hours by administrative group</title>',
          '<rect width="100%" height="100%" fill="white"/><text x="22" y="31" font-size="22">95th percentile waits · hours</text>',
          '<text x="22" y="61">Top bar priority • Bottom bar routine • Each pair pools twelve synthetic days</text>']
    for i,r in enumerate(rows):
        y=88+44*i
        body.append(f'<text x="22" y="{y+10}">{r["setting"]}</text>')
        for j,(k,color) in enumerate((('p_p95_h','#076457'),('r_p95_h','#a14c16'))):
            h=int(r[k])
            top=y-10+16*j
            body.append(f'<rect x="192" y="{top}" width="{h*38}" height="12" fill="{color}"/><text x="{202+h*38}" y="{top+11}" font-size="13">{h}</text>')
    (dest/'tails.svg').write_text('\n'.join(body+['</svg>']))
