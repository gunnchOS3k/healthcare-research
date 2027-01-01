"""Render sent-byte decomposition and usable count from generated tables."""
from common import read


def plot(out):
    rows = read(out/'HC-05.csv')
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="title desc" '
             'viewBox="0 0 1100 590" width="1100" height="590"><title id="title">Interrupted synchronization</title>'
             '<desc id="desc">Stacked bytes and usable reports for the mixed encoding. With a restart after each interruption, '
             'a single burst permits three reports and separated interruptions permit one.</desc>'
             '<rect width="1100" height="590" fill="#faf9f4"/><g font-family="Arial, sans-serif">']
    def text(x,y,value,size=16,color='#193349',bold=False,anchor='start'):
        parts.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{700 if bold else 400}" '
                     f'text-anchor="{anchor}" fill="{color}">{value}</text>')
    text(48,38,'HC-05    /    FICTIONAL REPORT SYNCHRONIZATION',14,'#075f59',True)
    text(48,81,'Equal downtime, different work lost to restarts',33,bold=True)
    text(48,118,'Mixed encoding, 1,800-byte buffer, 120 bytes per second. Each interrupted path loses four of the 20 seconds.',17)
    colors = ('#086b63','#58648e','#a74619')
    for i,caption in enumerate(('Completed payload','Unfinished bytes','Discarded progress')):
        x = 242+i*242
        parts.append(f'<rect x="{x}" y="150" width="20" height="20" fill="{colors[i]}"/>')
        text(x+29,166,caption)
    text(48,211,'Loss / handling',16,bold=True)
    text(242,211,'Bytes sent by the deadline',16,bold=True)
    text(1018,211,'Usable',16,bold=True,anchor='middle')
    selected = [('clean','resume'),('burst','resume'),('scattered','resume'),('burst','restart'),('scattered','restart')]
    for j,(kind,rule) in enumerate(selected):
        r, = [r for r in rows if list(r.values())[:5]==['1800','120','mixed',kind,rule]]
        y = 228+j*57
        text(48,y+24,kind.title()+' / '+rule)
        partial,waste = int(r['partial']),int(r['wasted'])
        x = 242
        for n,color in zip((int(r['sent'])-partial-waste,partial,waste),colors):
            width = n*.36
            if n:
                parts.append(f'<rect x="{x}" y="{y}" width="{width}" height="34" fill="{color}"/>')
                text(x+width/2,y+23,n,14,'white',True,'middle')
            x += width
        text(1018,y+24,r['usable']+' / 4',18,bold=True,anchor='middle')
    text(48,539,'All four reports fit storage. Each mixed report has the detail needed for its task. Bar widths show transmitted bytes.',16)
    text(48,565,'The clean case has no downtime. When a transfer restarts, only the unfinished report loses prior progress.',16)
    parts.extend(['</g></svg>',''])
    (out/'synchronization.svg').write_text('\n'.join(parts),encoding='utf-8')
