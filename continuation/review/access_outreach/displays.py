"""Generate fully offline case selectors and a corridor map using local result rows."""
from html import escape
import json
from common import read,data

STYLE = """
*{box-sizing:border-box}html{font-family:system-ui,sans-serif;color:#142c3d;background:#f6f6f2;font-size:100%;line-height:1.48}
body{max-width:68rem;margin:auto;padding:1rem clamp(.85rem,3vw,2.5rem) 2.2rem}
header{font-size:.8rem;font-weight:760;color:#075d59;letter-spacing:.09em;border-top:.35rem solid;padding:1rem 0 .3rem}
h1,h2{font-family:Georgia,serif;line-height:1.16}h1{font-size:clamp(2rem,5vw,3.1rem);margin:.7rem 0}
h2{font-size:1.55rem;margin:1.4rem 0 .7rem}p{margin:.55rem 0;max-width:75ch}
form{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,10rem),1fr));gap:.7rem;margin:1.3rem 0}
label{font-weight:700;font-size:.91rem}select{display:block;width:100%;min-height:3rem;border-radius:.37rem;border:1px solid #597178;background:white;color:#142c3d;font:inherit;font-size:1rem;padding:.4rem;margin-top:.35rem}
select:focus-visible,summary:focus-visible{outline:.2rem solid #9e460d;outline-offset:.2rem}
.cards{display:grid;gap:.65rem;grid-template-columns:repeat(auto-fit,minmax(min(100%,12rem),1fr))}
article,details{background:#fff;border:1px solid #b9c8c6;border-radius:.65rem;padding:1rem}
article strong{display:block;color:#075d59;font-size:1.7rem;font-variant-numeric:tabular-nums}
details{margin:.6rem 0}summary{font-size:1.02rem;cursor:pointer;font-weight:bold;min-height:2.6rem;padding:.4rem 0}
aside{border-left:.3rem solid #995019;background:#fff2e3;padding:.9rem 1rem;margin:1rem 0}
table{width:100%;border-collapse:collapse;background:white}th,td{text-align:left;padding:.68rem;border-bottom:1px solid #bdcdca}
td:last-child{text-align:right;font-variant-numeric:tabular-nums;font-weight:700}tr:last-child td{border-bottom:0}
footer{font-size:.91rem;border-top:1px solid #9eb3b2;margin-top:1.7rem;padding-top:.8rem}
@media(max-width:440px){form{grid-template-columns:1fr 1fr}select{font-size:1rem;min-width:0}label{min-width:0}.cards{grid-template-columns:1fr 1fr}article{padding:.7rem}article strong{font-size:1.3rem}th,td{padding:.5rem .35rem}}
@media(max-width:335px){form,.cards{grid-template-columns:1fr}}
@media print{html{background:white}body{font-size:10pt}article,details,table{break-inside:avoid}}
"""

CONFIG = {
 'CP-03':[
  ('target','Target day','5',{}),('review','Review day','2',{}),('slots','Backup slots','4',{}),
  ('dispatch','Released slots','recycle',{'reserve':'Let lapse','recycle':'Reassign'}),
  ('update_capacity','Updates per day','2',{})],
 'HE-05':[
  ('kbps','Speed (kbps)','100',{'0':'Offline'}),('version','Material','Compact',{}),
  ('failure','Retry','Every',{'Every':'All tasks','Schedule':'Schedule','None':'None'}),
  ('seconds','Session (s)','35',{}),('kb_limit','Data (kB)','350',{}),
  ('priority','Goal','coverage',{'coverage':'Most tasks','preparation':'Prep first'})]}

DASHBOARD = """
function display(){
  const r = selectRow();
  const other = rows.find(item=>keys.every(k=>k==='dispatch'?item[k]!==r[k]:item[k]===r[k]));
  const alt = other.dispatch==='reserve'?'letting the slot lapse':'reassigning a released slot';
  const recycle = r.dispatch==='recycle'?r:other;
  const table = [['Waiting for a partner',r.await_acceptance],['Accepted, minimum delay still running',r.await_lag],
    ['Ready, queued for an update',r.await_desk],['Update logged',r.updates]];
  const note = +r.target<=+r.review?'Backup decisions occur after this target.':'Backup offers take effect on day '+(+r.review+1)+'.';
  mount.innerHTML = '<h2>At the close of day '+r.target+'</h2><div class="cards">'+
    card('Accepted',r.accepted+' / 8')+card('Updates logged',r.updates+' / 8')+
    card('Unfinished updates',(8-r.updates)+' / 8')+'</div>'+
    '<h2>Where the eight tickets stand</h2><table><thead><tr><th scope="col">Current step</th><th scope="col">Count</th></tr></thead><tbody>'+
    table.map(([k,v])=>'<tr><td>'+k+'</td><td>'+v+'</td></tr>').join('')+'</tbody></table>'+
    '<aside>With the other policy, '+alt+', '+other.accepted+' are accepted and '+other.updates+' updates are logged by the same target. '
    +'Across these two policies, reassignment adds <b>'+recycle.gained+'</b> timely updates and displaces <b>'+recycle.displaced+'</b>.</aside>'+
    '<h2>Backup decisions over the full replay</h2><p>'+note+' '+r.filled+' slots filled, '+r.unused+' unused, '+r.recycled+
    ' reassigned. A filled slot records an accepting backup. The full replay can extend past the target.</p>';
}
"""

WORKSHOP = """
const tasks = TASKS;
const practice = [
 ['Which entrance should you use?', 'Practice Hall, north entrance.', 'Point to north on a paper sketch.'],
 ['Which session comes later in the week?', 'Tuesday at 10 am or Thursday at 2 pm.', 'Circle Thursday on a paper timetable.'],
 ['What should you bring?', 'A sample workshop card.', 'Rehearse asking your practice partner for a callback. Do not make a call.']
];
function display(){
  const r=selectRow();
  const digital=[r.locator,r.schedule,r.preparation];
  const cards=tasks.map(([name,alt],i)=>{
    const [question,answer,action]=practice[i];
    const label=digital[i]==='1'?'Digital route':'Alternative';
    return '<details><summary>'+(i+1)+' · '+name+' · '+label+'</summary><p><b>'+question+'</b></p>'+
    '<p>'+answer+'</p><p><b>'+alt+'</b> — '+action+'</p></details>';
  }).join('');
  mount.innerHTML='<h2>Your three-task route</h2><div class="cards">'+card('Digital tasks',r.digital+' / 3')+
    card('Alternatives',r.alternatives)+card('Wait used',Number(r.time_used)+' s')+card('Data used',Number(r.kb_used)+' kB')+'</div>'+
    '<aside>'+r.single_35+' of 3 tasks would fit individually with 35 seconds each and no data limit. Here they share one session. '
    +'Alternatives use no modeled digital budget. Their availability and completion are unknown.</aside>'+cards;
}
"""


def page(out,study):
    dashboard = study=='CP-03'
    title = 'Referral follow-up dashboard' if dashboard else 'A workshop on a slow phone'
    intro = ('Compare two ways of handling an unused partner slot. The school stays responsible until a partner accepts. '
             'Each scenario starts with the same eight fictional tickets.' if dashboard else
             'Practice on a phone or a sheet of paper. Choose a connection and predict which steps will fit. '
             'Open each task to reveal the practice prompt and a way to work without a connection.')
    rows = read(out/(study+'.csv'))
    controls = CONFIG[study]
    fields = []
    for k,label,default,aliases in controls:
        values = list(dict.fromkeys(r[k] for r in rows))
        opts = ''.join('<option value="'+escape(v)+'"'+(' selected' if v==default else '')+'>'+
                       escape(aliases.get(v,v))+'</option>' for v in values)
        fields.append('<label for="'+k+'">'+escape(label)+'<select id="'+k+'">'+opts+'</select></label>')
    script = DASHBOARD if dashboard else WORKSHOP.replace('TASKS',json.dumps([[r[0],r[3]] for r in data('HE-05')]))
    info = ('Updates are simulated ledger entries. They do not establish contact, a service visit or an outcome. '
            'Ask which stage would benefit from one more daily update slot.' if dashboard else
            'Each retry starts from scratch after a half transfer. Most tasks selects the largest number that fit. '
            'Prep first includes preparation whenever possible. Compare your two routes and explain what changed. '
            'No task requires signing in or contacting anyone.')
    html = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; form-action 'none'">
<title>{title}</title><style>{STYLE}</style></head>
<body><header>{study} &nbsp; / &nbsp; PRIVATE PRACTICE &nbsp; / &nbsp; OFFLINE</header>
<main><h1>{title}</h1><p>{intro}</p>
<form aria-label="Scenario controls">{''.join(fields)}</form>
<noscript>The control panel uses local JavaScript. The accompanying printed guide has worked examples and alternatives.</noscript>
<section aria-live="polite" aria-atomic="true" id="result"></section>
<h2>Discuss</h2><p>{info}</p></main>
<footer>Fictional teaching case. No personal information, live service requests or scores are collected.</footer>
<script id="records" type="application/json">{json.dumps(rows,separators=(',',':'))}</script>
<script>
const rows=JSON.parse(document.getElementById('records').textContent);
const keys={json.dumps([x[0] for x in controls])};
const mount=document.getElementById('result');
const controls=keys.map(k=>document.getElementById(k));
const selectRow=()=>rows.find(r=>keys.every((k,i)=>r[k]===controls[i].value));
const card=(title,n)=>'<article>'+title+'<strong>'+n+'</strong></article>';
{script}
controls.forEach(c=>c.addEventListener('change',display));
display();
</script></body></html>
"""
    (out/('dashboard.html' if dashboard else 'workshop.html')).write_text(html,encoding='utf-8')


def corridor(out):
    rows = read(out/'profiles.csv')
    lines = ['<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="612" viewBox="0 0 1080 612" '
             'role="img" aria-labelledby="title desc"><title id="title">Which neighborhood changes?</title>'
             '<desc id="desc">Fictional west-to-east strip map. Center has 12 hours with shared assumptions. '
             'Varying assumptions separately can reduce this to 10 or raise it to 14.</desc>'
             '<rect width="1080" height="612" fill="#faf9f5"/><g font-family="Arial, sans-serif">']

    def label(x,y,value,size=16,color='#123043',bold=False,anchor='start'):
        lines.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" '
                     f'font-weight="{700 if bold else 400}" text-anchor="{anchor}">{escape(str(value))}</text>')

    label(44,34,'PH-04    /    FICTIONAL CORRIDOR MAP',14,'#056862',True)
    label(44,76,'The middle neighborhood can gain or lose hours',33,bold=True)
    label(44,111,'Each row divides 40 weekly hours. The three scenarios blend population and need equally.',18)
    for i,a in enumerate(('West','Center','East')):
        label(410+i*245,157,a,20,bold=True,anchor='middle')
    cases = [(0,(0,0,0),'Population only'),(50,(0,0,0),'Documented only'),
             (50,(25,0,75),'Lower Center case'),(50,(0,100,0),'Higher Center case')]
    for j,(weight,percentages,title) in enumerate(cases):
        row, = [r for r in rows if tuple(map(int,list(r.values())[:5]))==(40,weight,*percentages)]
        assigned = [int(row[k]) for k in ('west_h','center_h','east_h')]
        if j==0:
            ref = assigned
        top = 175+87*j
        label(44,top+29,title,18,bold=True)
        label(44,top+56,' / '.join(f'{p}%' for p in percentages) if j else 'Reference split',16)
        for i,n in enumerate(assigned):
            x = 292+i*245
            gap = n-ref[i]
            fill = '#c7e6df' if gap>0 else '#f3ddc9' if gap<0 else '#e1e7ed'
            lines.append(f'<rect x="{x}" y="{top}" width="236" height="78" fill="{fill}"/>')
            label(x+118,top+33,f'{n} h',23,bold=True,anchor='middle')
            label(x+118,top+60,f'{gap:+} h' if gap else 'No change',16,anchor='middle')
    label(44,555,'Percentages show how many unresolved cases enter estimated need, ordered West / Center / East.',17)
    label(44,584,'Signed changes compare with population alone. Equal tile widths show corridor order, without geographic scale.',16)
    lines.extend(['</g></svg>',''])
    (out/'area_map.svg').write_text('\n'.join(lines),encoding='utf-8')


def render(out):
    corridor(out)
    page(out,'CP-03')
    page(out,'HE-05')
