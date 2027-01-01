"""Small offline figures with accessible titles and text labels."""
import csv


def charts(out):
    for name,metric,cap,limit in [('CP-01','retained',10,9),('PH-02','above_both',201,10),
                                   ('PH-03','missing_hours',5,12),('CP-04','on_time',10,6)]:
        with (out/(name+'.csv')).open() as f:
            rows=list(csv.DictReader(f))[:limit]
        title=name+' · '+dict(retained='Sites retained against equal rates (out of ten)',
            above_both='Tracts exceeding both benchmarks',missing_hours='Pages lacking clear intake hours',
            on_time='Simulated handoffs on time (out of ten)')[metric]
        lines=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 820 {110+36*len(rows)}" role="img" font-family="sans-serif" fill="#14364a"><title>{title}</title><rect width="100%" height="100%" fill="#f7faf9"/>',
               f'<text x="20" y="34" font-size="21">{title}</text>']
        for j,r in enumerate(rows):
            x=int(r[metric])
            width=x*300/cap
            y=76+36*j
            suffix=' of '+r['pages'] if 'pages' in r else ''
            lines.append(f'<text x="20" y="{y}" font-size="14">{r["setting"]}</text><rect x="442" y="{y-14}" width="{width:.2f}" height="16" fill="#007562"/><text x="{450+width:.2f}" y="{y}" font-size="14">{x}{suffix}</text>')
        (out/(name+'.svg')).write_text('\n'.join(lines+['</svg>\n']))
