"""Descriptive plot of two prespecified synthetic comparisons in local coordinates."""
from math import hypot
from xml.sax.saxutils import escape


def draw(out,motions,state):
    pieces = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 485" width="1000" height="485" role="img" aria-labelledby="t d">',
              '<title id="t">Two reasons a reported angular speed can differ from the reference</title>',
              '<desc id="d">A changing mount raises the measured cycle peak. Removing samples 80 through 119 hides the pulse peak. Both examples use synthetic signals.</desc>',
              '<rect width="1000" height="485" fill="#f8faf9"/>',
              '<g font-family="system-ui,sans-serif" fill="#17364a">']
    def text(x,y,value,size=14,color='#17364a',anchor='start',weight=400):
        pieces.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}">{escape(value)}</text>')
    def line(x1,y1,x2,y2,stroke='#cad6d9',extra=''):
        pieces.append(f'<line x1="{x1}" x2="{x2}" y1="{y1}" y2="{y2}" stroke="{stroke}" {extra}/>')
    teal = '#09665c'
    orange = '#b14111'
    text(34,36,'Why a peak can be wrong',24,weight=700)
    text(34,62,'Synthetic examples with matching instrument calibration. Both charts use degrees per second and the same scale.')
    for panel,kind in enumerate(('cycle','pulse')):
        left = 75+481*panel
        x = lambda i: left+i*2
        y = lambda a: 353-a*.49
        text(left,102,['A rotating mount adds speed','A central gap hides the pulse'][panel],18,weight=600)
        if panel:
            pieces.append(f'<rect x="{x(80)}" y="132.5" width="80" height="220.5" fill="#fee7d3"/>')
        for value in (0,100,200,300,400):
            line(left,y(value),x(200),y(value),stroke='#8e7d6d' if value==200 else '#d8e2e4',extra='stroke-dasharray="4 4"' if value==200 else '')
            text(left-10,y(value)+4,str(value),12,anchor='end')
        for t in range(5):
            text(x(50*t),376,str(t),12,anchor='middle')
        text(left+200,395,'Elapsed seconds',12,anchor='middle')
        source = [hypot(*w) for w in motions[kind]]
        altered = [hypot(a,b,c+state('fast',i/50)[1]) for i,(a,b,c) in enumerate(motions[kind])]
        def series(values,ids,color,width,dash=''):
            points = ' '.join(f'{x(i)},{y(values[i]):.2f}' for i in ids)
            pieces.append(f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="{width}" {dash}/>')
        if panel:
            series(source,range(200),teal,2.3,'stroke-dasharray="4 4"')
            series(source,range(80),orange,2.6)
            series(source,range(120,200),orange,2.6)
            measured = max(source[:80]+source[120:])
        else:
            series(source,range(200),teal,2.3)
            series(altered,range(90,111),orange,3.2)
            measured = max(altered)
        text(left,423,f'Body reference   {max(source):.2f}°/s',15,teal,weight=600)
        label = 'Retained peak' if panel else 'With mount rotation'
        text(left,446,f'{label}   {measured:.2f}°/s',15,orange,weight=600)
    text(34,473,'Dashed horizontal line at 200°/s marks the classroom threshold. Shading marks missing observations.',12)
    pieces.append('</g></svg>')
    with (out/'comparison.svg').open('x',encoding='utf-8') as f:
        f.write('\n'.join(pieces)+'\n')
