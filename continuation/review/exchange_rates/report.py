from pathlib import Path
import csv,io,hashlib,sys,html
D=Path(__file__).resolve().parent
same=('survey','year','action','content','partner','boundary','frame')
screens={'core':same+('specialties',),'expanded':same,'narrow':same+('specialties','recruitment')}
def verify():
    for entry in (D/'inputs.sha256').read_text().splitlines():
        expected,name=entry.split('  ')
        assert hashlib.sha256((D/name).read_bytes()).hexdigest()==expected,name
def rows():return list(csv.DictReader((D/'historical.csv').read_text().splitlines()))
def screen(base,row,mode):
    reason=[k for k in screens[mode] if not base.get(k) or not row.get(k) or base[k]!=row[k]]
    for r in (base,row):
        if r.get('percent','')=='':reason.append('missing rate')
        elif not 0<=float(r['percent'])<=100:raise ValueError('rate')
    if reason:return [' / '.join(reason),'','','']
    x,y=int(base['percent']),int(row['percent'])
    return ['eligible',y-x,max(0,y-.5)-min(100,x+.5),min(100,y+.5)-max(0,x-.5)]
def outputs():
    verify()
    data=rows()
    anchor=data[0]
    stream=io.StringIO();w=csv.writer(stream,lineterminator='\n')
    w.writerow(['mode','base','other','status_or_difference','points','rounding_low','rounding_high'])
    for m in screens:
        for row in data[1:]:w.writerow([m,anchor['code'],row['code'],*screen(anchor,row,m)])
    labels=['Core comparison','Broader physician group','Match recruitment as well']
    notes=['The first two comparisons share the narrower specialty group. Recruitment still differs.','The US group also includes internists and pediatricians. This is a sensitivity check.','No comparison meets both restrictions. Recruitment matches only for the US, where the specialty mix changes.']
    blocks=[]
    for i,m in enumerate(screens):
        items=''
        for k,row in enumerate(data):
            reason,delta,low,high=screen(anchor,row,m)
            rate=int(row['percent'])
            eligible=reason=='eligible'
            note='Reference' if not k else f'+{delta} points · rounding range {low:g} to {high:g}' if eligible else 'Excluded · '+reason.replace('specialties','physician group')
            mark=f'<div class="bar"><b style="width:{rate}%"></b></div>' if eligible else '<div class="blank">No matched value</div>'
            items+=f'<div class="row"><div class="label">{html.escape(row["country"])}</div>{mark}<strong>{str(rate)+"%" if eligible else "—"}</strong><small>{note}</small></div>'
        blocks.append(f'<article><header>0{i+1} &nbsp; / &nbsp; 2015 survey</header><h2>{labels[i]}</h2><p>{notes[i]}</p><div class="scale"><span>0%</span><span>50%</span><span>100%</span></div>{items}</article>')
    page=(D/'shell.html').read_text().replace('<!--TABLES-->',''.join(blocks))
    return {'index.html':page.encode(),'screens.csv':stream.getvalue().encode()}
if __name__=='__main__':
    for k,v in outputs().items():
        if '--write' in sys.argv:(D/k).write_bytes(v)
        else:assert (D/k).read_bytes()==v
