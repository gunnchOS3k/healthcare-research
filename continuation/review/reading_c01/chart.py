"""A static, accessible teaching illustration using the already calculated main trace."""
from pathlib import Path


def draw(filename, rows):
    visible = [r for r in rows if 88 <= r['sample'] <= 112]
    items = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 650" role="img" aria-labelledby="title desc">',
        '<title id="title">A sliding mount changes the timing of the acceleration peak</title>',
        '<desc id="desc">Synthetic pulse, 5 mm outward over 200 milliseconds. The nominal peak at 2 seconds is 2.70 metres per second squared. The translated sensor peaks at 3.30 forty milliseconds later. A delayed correction leaves a larger error than a synchronized one. Values are tabulated in pulse.csv.</desc>',
        '<rect width="960" height="650" fill="#fbfaf7"/>',
        '<g font-family="Arial, sans-serif" fill="#192f3f">']
    def label(x,y,w,size=16,weight=400,color='#192f3f',anchor='start'):
        items.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}" text-anchor="{anchor}">{w}</text>')
    def line(x1,y1,x2,y2,color,width=1,dash='none'):
        items.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{width}" stroke-dasharray="{dash}"/>')
    def x(i):
        return 96+33*(i-88)
    def panel(y,height,maximum,unit):
        items.append(f'<rect x="{x(95)}" y="{y-height}" width="330" height="{height}" fill="#f7e8cf"/>')
        for tick in range(5):
            yp = y-tick*height/4
            line(96,yp,888,yp,'#c6cdd0')
            label(78,yp+5,f'{tick*maximum/4:.2f}',14,400,'#4b6170','end')
        for i in range(88,113,4):
            line(x(i),y-height,x(i),y,'#d5d9d9')
            label(x(i),y+23,f'{i/50:.2f}',14,400,'#4b6170','middle')
        label(36,y-height-15,unit,17,700)
    def series(key,y,height,maximum,color,dash='none'):
        points = ' '.join(f'{x(r["sample"])},{y-height*r[key]/maximum:.4f}' for r in visible)
        items.append(f'<polyline id="{key}" points="{points}" stroke="{color}" stroke-width="3.4" stroke-dasharray="{dash}" fill="none" stroke-linejoin="round"/>')
    def legend(xp,yp,label_,color,dash='none'):
        line(xp,yp-5,xp+33,yp-5,color,3.4,dash)
        label(xp+42,yp,label_,15,600,color)
    teal = '#00655a'
    rust = '#9e371b'
    navy = '#324e9b'
    label(36,35,'C01   /   SYNTHETIC PULSE     •     50 Hz',14,700,teal)
    label(36,72,'A 5 mm slide moves the measured peak by 40 ms',31,700)
    label(36,100,'The shaded interval marks the outward slide from 50 to 55 mm. All values are simulated.',16)
    panel(335,174,4,'Acceleration magnitude, m/s²')
    legend(453,146,'Fixed reference',teal)
    legend(650,146,'Moving mount',rust,'9 5')
    series('ref_norm_m_s2',335,174,4,teal)
    series('measured_model_norm_m_s2',335,174,4,rust,'9 5')
    for i,key,color,text,tx,ty in [(100,'ref_norm_m_s2',teal,'2.70',417,205),
                                   (102,'measured_model_norm_m_s2',rust,'3.30',601,184)]:
        yp = 335-174*visible[i-88][key]/4
        items.append(f'<circle cx="{x(i)}" cy="{yp:.4f}" r="4" fill="{color}"/>')
        line(x(i),yp,tx+(48 if tx<x(i) else -4),ty-4,color)
        label(tx,ty,text,16,700,color)
    panel(555,138,.6,'Residual vector magnitude, m/s²')
    legend(393,402,'Synchronized',navy)
    legend(577,402,'20 ms late',rust,'9 5')
    legend(740,402,'0.1 mm grid',teal,'3 4')
    for key,color,dash in [('sampled_error_m_s2',navy,'none'),('late_error_m_s2',rust,'9 5'),('rounded_error_m_s2',teal,'3 4')]:
        series(key,555,138,.6,color,dash)
    label(492,607,'Time in seconds',16,700,anchor='middle')
    label(36,635,'Both panels show samples 88–112. The screen uses all 200 samples in the original four seconds.',14)
    items.append('</g></svg>')
    Path(filename).write_text('\n'.join(items)+'\n',encoding='utf-8')
