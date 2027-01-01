"""Compare two fictional recovery paths at an identical relief calendar."""
from common import read
from html import escape


def draw(out):
    rows = read(out/'daily.csv')
    lines = ['<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="615" viewBox="0 0 1120 615" '
             'role="img" aria-labelledby="title desc">',
             '<title id="title">An empty list can conceal missing work</title>',
             '<desc id="desc">Two simulated paths with a two-day outage. Without matching, 41 reports stay hidden '
             'after the visible queue empties. With reconciliation the full queue first clears on day seven.</desc>',
             '<rect width="1120" height="615" fill="#fbfaf7"/>',
             '<g font-family="Arial, sans-serif">']

    def label(x,y,value,size=16,color='#172e43',bold=False,anchor='start'):
        lines.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{700 if bold else 400}" '
                     f'fill="{color}" text-anchor="{anchor}">{escape(str(value))}</text>')

    label(44,34,'DH-03    /    ADMINISTRATIVE SIMULATION',14,'#056668',True)
    label(44,74,'An empty list can conceal missing work',34,bold=True)
    label(44,108,'Two staff, six minutes per summary, two days offline. A third staff member works days 3 through 9 in both panels.',17)
    label(44,157,'Reports open at daily close',16,bold=True)
    for x,color,dash,title in [(604,'#98431c','none','All pending'),(823,'#04696c','6 5','Visible when connected')]:
        lines.append(f'<path d="M{x} 150 h35" stroke="{color}" stroke-width="4" stroke-dasharray="{dash}"/>')
        label(x+45,156,title,16,color,True)

    for panel,(feed,caption) in enumerate([('unmatched','Without reconciliation'),('reconciled','After reconciliation on day 5')]):
        left = 84+537*panel
        x = lambda d:left+21.2*(d-1)
        y = lambda v:457-1.22*v
        series = [r for r in rows if (r['minutes'],r['outage'],r['feed'],r['shifts'])==('6','2',feed,'7')]
        label(left,207,caption,22,bold=True)
        lines.append(f'<rect x="{left-8}" y="231" width="40" height="226" fill="#e3e8e9"/>')
        for level in range(0,181,45):
            lines.append(f'<path d="M{left-8} {y(level)} H{x(21)+7}" stroke="#c8d3d9"/>')
            label(left-15,y(level)+5,level,14,anchor='end')
        for tick in (1,3,5,7,9,11,13,15,17,19,21):
            label(x(tick),479,tick,14,anchor='middle')
        for field,color,dash,width in [('actual','#98431c','none',5),('visible','#04696c','6 5',3)]:
            points = ' '.join(f"{x(int(r['day'])):.1f},{y(int(r[field])):.2f}" for r in series
                              if field=='actual' or int(r['day'])>2)
            lines.append(f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="{width}" '
                         f'stroke-dasharray="{dash}" stroke-linejoin="round"/>')
        label(left,511,'Calendar day',15,bold=True)
        label(left,544,'Day 21     '+series[-1]['visible']+' visible   /   '+series[-1]['actual']+' still open',18,bold=True)
    label(44,585,'Shading marks the outage. A dashed line over a solid line means the visible queue includes all outstanding reports.',16)
    lines.extend(['</g></svg>',''])
    (out/'recovery.svg').write_text('\n'.join(lines),encoding='utf-8')
