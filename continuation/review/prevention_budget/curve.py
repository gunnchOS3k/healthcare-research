"""Explanatory plot drawn from the hypothetical VC-05 contrasts."""
from html import escape
import renewal as model


def draw():
    model.freeze()
    source,_=model.inputs()
    cases=[model.increments(source,40,b,100,1) for b in range(41)]
    x=lambda b:112+20*b
    y=lambda dollars:298-0.039*float(dollars)
    navy='#172f45'
    blue='#14659b'
    amber='#99410f'
    teal='#006558'
    out=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 984 589" role="img" aria-labelledby="h d">',
         '<title id="h">VC-05 hypothetical incremental cash value at the end of year three</title>',
         '<desc id="d">Renewal maintains 40 hypothetical avoided visits. As stopping preserves more, incremental value falls. Through year five it stays negative. Including year six it first goes negative at 18 preserved visits per year.</desc>',
         '<rect width="984" height="589" fill="#f9fbfc"/>',
         '<g font-family="Arial, Helvetica, sans-serif">']
    def label(a,b,t,color=navy,size=16,align='start',weight=400):
        out.append(f'<text x="{a}" y="{b}" font-size="{size}" fill="{color}" font-weight="{weight}" text-anchor="{align}">{escape(t)}</text>')
    def line(x1,y1,x2,y2,c,w=1,dash='none'):
        out.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}" stroke-dasharray="{dash}"/>')
    label(36,40,'How much of the effect would continue after stopping?',navy,27,weight=700)
    label(36,73,'Renewal maintains 40 hypothetical units annually. Values are incremental USD at the year 3 decision.',navy,18)
    line(111,107,149,107,blue,4)
    label(160,113,'All payments through year 6',blue,17,weight=700)
    line(481,107,519,107,amber,4,'8 5')
    label(532,113,'Only payments through year 5',amber,17,weight=700)
    for amount in [4000,2000,0,-2000,-4000]:
        line(112,y(amount),912,y(amount),navy if amount==0 else '#c5d3df',1.6 if amount==0 else 1)
        text=('−' if amount<0 else '')+'$'+f'{abs(amount):,}'
        label(97,y(amount)+6,text,navy,16,'end')
    for k in range(0,41,5):
        line(x(k),454,x(k),460,navy)
        label(x(k),482,str(k),navy,16,'middle')
    for key,color,dash in [('net_to_y6_usd',blue,'none'),('net_to_y5_usd',amber,'9 6')]:
        coords=' '.join(f'{x(b)},{y(ledger[key]):.3f}' for b,(_,_,ledger) in enumerate(cases))
        out.append(f'<polyline id="{key}" points="{coords}" stroke="{color}" fill="none" stroke-width="4" stroke-dasharray="{dash}"/>')
    for b,color in [(17,teal),(18,amber)]:
        value=cases[b][1]
        out.append(f'<circle cx="{x(b)}" cy="{y(value)}" r="6" stroke="#fff" stroke-width="2" fill="{color}"/>')
    line(455,281,505,188,teal,2)
    line(505,188,539,188,teal,2)
    label(549,194,'17 retained    +$'+model.money(cases[17][1]),teal,17,weight=700)
    label(549,224,'18 retained    −$'+model.money(-cases[18][1]),amber,17,weight=700)
    line(540,218,527,218,amber,2)
    line(527,218,478,289,amber,2)
    label(512,514,'Hypothetical units retained per year if the program stops',navy,18,'middle',700)
    label(36,548,'One-year payment delay   •   $2,000 at each year start   •   5% discount   •   $100 per unit converted',navy,16)
    label(36,574,'Fictional scenario. Annual budget limits and the cash needed before settlement are separate tests.',navy,16)
    return '\n'.join(out+['</g></svg>'])+'\n'


if __name__=='__main__':
    (model.ROOT/'results/renewal.svg').write_text(draw(),encoding='utf8')
