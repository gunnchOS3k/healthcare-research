"""Fixed paired views from the saved contrasts, separate scales."""
import sys
from pathlib import Path
from measure import D,read
def render():
    cases=[
        ('HG-01','Unnecessary visibility','field-minutes',('source','2','task'),('0','5'),('Immediate close','Five-minute delay'),'excess',80),
        ('HG-02','Observations retained','ticks',('summary','120'),('early','late'),('Oldest first','Newest first'),'retained',10),
        ('HG-04','Documented support through day 30','vendor-days',('60',),('0','7'),('Prompt posting','Posted seven days later'),'vendor_days',31)]
    mark=['<svg xmlns="http://www.w3.org/2000/svg" width="750" height="596" viewBox="0 0 750 596" role="img" aria-labelledby="t desc"><title id="t">Three separate administrative decisions</title><desc id="desc">Additional visibility, retained ticks, and documented vendor-days have different scales. Figures are fictional.</desc><rect width="750" height="596" fill="#f8f6ef"/><g font-family="Helvetica,Arial,sans-serif" fill="#12384a"><text x="30" y="38" font-size="16" letter-spacing="2">PRIVATE   /   FICTIONAL INVENTORIES</text>']
    for i,(code,name,unit,prefix,contrast,labels,field,cap) in enumerate(cases):
        y=93+171*i
        rows=read(D/'results'/(code+'.csv'))
        mark.append(f'<text x="30" y="{y}" font-size="22" font-weight="bold">{code}   {name}</text><text x="718" y="{y}" text-anchor="end" font-size="16">{unit}</text>')
        for j,key in enumerate(contrast):
            filtered=[row for row in rows if tuple(list(row.values())[:len(prefix)+1])==prefix+(key,) and row.get('decision','30')=='30']
            assert len(filtered)==1
            v=int(filtered[0][field]);shade=['#15576b','#9d4d27'][j]
            yy=y+43+j*43
            mark.append(f'<text x="30" y="{yy}" font-size="17">{labels[j]}</text><rect x="260" y="{yy-17}" height="20" width="390" fill="#dee3df"/><rect x="260" y="{yy-17}" height="20" width="{390*v/cap:.2f}" fill="{shade}"/><text x="716" y="{yy}" font-size="19" text-anchor="end">{v}</text>')
    return '\n'.join(mark+['<text x="30" y="570" font-size="15">Read each pair separately. The chart uses three different units.</text></g></svg>'])+'\n'
if __name__=='__main__':
    with Path(sys.argv[1]).open('x') as f:f.write(render())
