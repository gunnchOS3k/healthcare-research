"""Render compact static vector figures directly from generated tables."""
from html import escape
from common import read


class Figure:
    def __init__(self,title,description):
        self.parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="570" '
                      'viewBox="0 0 1120 570" role="img" aria-labelledby="title desc">',
                      f'<title id="title">{escape(title)}</title><desc id="desc">{escape(description)}</desc>',
                      '<rect width="1120" height="570" fill="#f9f8f3"/>',
                      '<g font-family="Arial, sans-serif" fill="#173247">']
        self.text(44,64,title,31,bold=True)

    def text(self,x,y,label,size=16,anchor='start',color='#173247',bold=False):
        self.parts.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" '
                          f'font-weight="{700 if bold else 400}" fill="{color}">{escape(str(label))}</text>')

    def line(self,x,y,x2,y2,color='#c7d4da'):
        self.parts.append(f'<path d="M{x} {y} L{x2} {y2}" stroke="{color}" stroke-width="1"/>')

    def save(self,path):
        path.write_text('\n'.join(self.parts+['</g></svg>','']),encoding='utf-8')


def frontier(out):
    rows = read(out / 'frontier.csv')
    fig = Figure('The timing of a district guarantee changes available visits',
                 'Two step plots of attainable visits as the weekly budget rises. With three staff hours lost, '
                 'a floor of two visits each week in each district is impossible at any budget.')
    fig.text(44,30,'HF-05   /   FICTIONAL SCHEDULES',13,color='#0a6868',bold=True)
    fig.text(44,98,'Two visits per district per week or four in a two-week block. Three teaching hours protected each week.',18)
    fig.text(44,139,'Two-week visits',16,bold=True)
    fig.text(635,139,'●  Weekly minimum',17,color='#9c4811',bold=True)
    fig.text(850,139,'■  Two-week minimum',17,color='#08696b',bold=True)
    for lost,left in [(0,86),(3,636)]:
        fig.text(left,181,'No staffing loss' if lost==0 else 'Three hours lost in week two',21,bold=True)
        x = lambda v:left+(v-800)*0.70
        y = lambda v:435-(v-11)*33
        for tick in range(12,19,2):
            fig.line(left,y(tick),x(1400),y(tick))
            fig.text(left-13,y(tick)+5,tick,15,'end')
        for tick in range(800,1401,100):
            fig.text(x(tick),461,tick,14,'middle')
        fig.line(left,435,x(1400),435,'#173247')
        for window,color in [('fortnight','#08696b'),('weekly','#9c4811')]:
            points = [(int(r['min_weekly_usd']),int(r['visits'])) for r in rows if
                      (r['teaching_h'],r['lost_h'],r['floor'],r['window'])==('3',str(lost),'2',window)]
            if not points:
                fig.text(left,241,'Weekly minimum infeasible',17,color=color,bold=True)
                fig.text(left,267,'The second week has 10 hours for service.',16)
                fig.text(left,289,'The minimum requires 11 hours.',16)
                continue
            path = f'M{x(points[0][0])} {y(points[0][1])}'
            for budget,count in points[1:]:
                path += f' H{x(budget)} V{y(count)}'
            path += f' H{x(1400)}'
            width = 7 if window=='fortnight' else 3
            fig.parts.append(f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{width}"/>')
            for budget,count in points:
                if window=='fortnight':
                    fig.parts.append(f'<rect x="{x(budget)-7}" y="{y(count)-7}" width="14" height="14" fill="{color}"/>')
                else:
                    fig.parts.append(f'<circle cx="{x(budget)}" cy="{y(count)}" r="5" fill="{color}" stroke="white"/>')
    fig.text(560,500,'Equal weekly spending limit (illustrative USD)',18,'middle',bold=True)
    fig.text(44,544,'Lines begin at the first feasible budget. Blank space below it indicates infeasibility. Slots measure planned capacity.',16)
    fig.save(out/'frontier.svg')


def map_slots(out):
    rows = read(out/'slot_map.csv')
    fig = Figure('Which partners cover the same evening hours?',
                 'Zone and time matrix showing the current service and bids from Bridge, East and West. '
                 'The last column is excluded by the earlier cutoff. Hill and Park are priority zones.')
    fig.text(44,30,'HS-04   /   FICTIONAL AREA-HOURS',13,color='#0a6868',bold=True)
    fig.text(44,98,'C  Current service      B  Bridge      E  East      W  West      —  No listed service',18)
    fig.text(44,142,'Zone and day',17,bold=True)
    for h in range(17,21):
        fig.text(331+203*(h-17),142,f'{h}:00 to {h+1}:00',17,'middle',bold=True)
    for i,zone in enumerate(('Hill','Park','River')):
        for j,day in enumerate(('Mon','Tue')):
            y = 156+51*(2*i+j)
            fig.text(44,y+30,zone + '   ·   ' + day,18,bold=j==1)
            for hour in range(17,21):
                r, = [r for r in rows if (r['end_hour'],r['zone'],r['day'],r['hour'])==('21',zone,day,str(hour))]
                names = ' + '.join(c for k,c in [('current','C'),('Bridge','B'),('East','E'),('West','W')] if r[k]=='1')
                fill = '#f5e2d3' if hour==20 else '#d0dce4' if r['current']=='1' else '#c6e9e0' if names else '#eceeea'
                x = 232+203*(hour-17)
                fig.parts.append(f'<rect x="{x}" y="{y}" width="198" height="46" fill="{fill}"/>')
                fig.text(x+99,y+30,names or '—',17,'middle',bold=bool(names))
    fig.text(44,493,'Hill and Park are priority zones. Each occupied cell counts once. Ignore cells already served by C when adding hours.',16)
    fig.text(44,528,'Cutoff 20 drops the final column. A shared Tuesday closure also removes all Tuesday partner entries from 19:00.',16)
    fig.save(out/'partner_map.svg')
