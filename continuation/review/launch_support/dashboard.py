"""One file, no dependencies or requests."""
import json


def html(tables):
    rows={k:v for k,v in tables.items() if k not in ('profiles','controls')}
    for k in ('remediation','scorecard','timeline'):
        rows[k]=[dict(r,floors=f"{r['training_floor']} / {r['quality_floor']}") for r in rows[k]]
    return VIEW.replace('/*DATA*/',json.dumps(rows,separators=(',',':')).replace('<','\\u003c'))


VIEW = r'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'">
<title>Launch planning workbench</title>
<style>
*{box-sizing:border-box}body{font:16px/1.5 system-ui;color:#172d3c;background:#eff4f3;margin:0}
main{max-width:1160px;margin:auto;padding:clamp(10px,2vw,24px)}header{background:#123640;color:white;padding:23px;border-radius:14px}
small{color:#a4ebda;letter-spacing:.12em;font-weight:600}h1{margin:.3em 0 .5em;font-size:clamp(22px,3vw,34px)}
nav,#form{display:flex;flex-wrap:wrap;gap:10px}button,select{font:inherit;padding:.6em .85em;color:#173141;border-radius:7px;background:white;cursor:pointer;border:1px solid #c5d2d2}
button[aria-pressed=true]{background:#97ead4;font-weight:bold}label{display:grid;gap:4px;font-size:14px;font-weight:600}
section{padding:20px;background:white;border-radius:13px;border:1px solid #d7e3e1;margin:14px 0}h2{font-size:20px;margin:0 0 12px}
p{margin:.3em 0 1em}#cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin-top:17px}
article{background:#ebf6f2;border-radius:8px;padding:13px;font-size:14px}strong{display:block;font-size:25px;font-variant-numeric:tabular-nums}
#note{border-left:4px solid #a86d11;padding:8px 13px;background:#fff6e5;margin:15px 0 0}
.log{overflow:auto}table{border-collapse:collapse;width:100%;white-space:nowrap;font-size:14px;font-variant-numeric:tabular-nums}
td,th{text-align:left;padding:9px 12px}th{background:#235164;color:white;font-weight:550}tr:nth-child(even){background:#f1f5f6}
footer{font-size:14px;color:#415960;margin-bottom:10px}a{color:#095f5d}
@media print{body{background:white}section{break-inside:avoid}.log{overflow:visible}td,th{white-space:normal;padding:3px;font-size:10px}nav{display:none}}
</style></head><body><main>
<header><small>PRIVATE EXERCISE · FICTIONAL DEPARTMENTS</small><h1>Launch planning workbench</h1>
<nav aria-label="Projects"><button id="remediation">HS-03 · Preparation</button><button id="coverage">HW-04 · Training</button><button id="rollout">DH-04 · Support</button></nav></header>
<section><h2 id="title"></h2><p id="question"></p><div id="form"></div><div id="cards" aria-live="polite"></div><p id="note"></p></section>
<div id="tables"></div>
<footer>1 January 2027 · All decisions depend on the assumptions in the <a href="../README.md">study notes</a>. No deployment or learner performance is recorded.</footer>
</main><script>
const data=/*DATA*/;
const configs={
 remediation:{keys:'floors training_weight crews records rule',start:['95 / 95',25,2,'none','score'],
 title:'Can the last department finish earlier?',prompt:'Each floor pair gives training then quality, in percent. Set Records to All or None for the share of pending records that turn out to be passes. Change the scheduling rule with both crews available.',
 cards:{raw_first:'Highest score',eligible_first:'Eligible first',team_weeks:'Team-weeks waiting',weeks_to_all:'Weeks until all clear'},
 note:'A crew can finish five training or quality items in a week. Week zero means already eligible. Minimum wait favors an earlier overall finish when total waiting ties.',
 details:[['scorecard','Readiness scorecard','team rank score confirmed passed training_needed quality_needed packets week_ready'],
 ['timeline','Weekly remediation timeline','week crew team focus items training_left quality_left clears']]},
 coverage:{keys:'course_seats night_relief dispatch',start:[1,1,'fixed'],
 title:'Who can launch through one absence?',prompt:'Switch the reserve from fixed placement to on call. The selected training posts can change when the reserve can move.',
 cards:{guaranteed:'Departments protected',sites:'Commitment',seats_used:'Courses used',nominal_ready:'Covered without loss'},
 note:'One means yes and zero means no. Night relief controls reserve eligibility. Read the eleven attendance checks before committing any department. One disruption at a time.',
 details:[['roster','Prelaunch training roster by post','team shift before course planned fixed_reserve protected'],
 ['checkpoints','Readiness checkpoints','loss reserve_at remaining covered_sites committed all_committed_covered']]},
 rollout:{keys:'first_repair loss_wave manual_capacity priority',start:['A',2,70,'volume'],
 title:'Who gets the next activation slot?',prompt:'A receives a connectivity fix and B an extra support post. Loss wave zero means no interruption. Compare prioritizing manual volume with first starts.',
 cards:{manual_tasks:'Tasks sent offline',peak:'Peak backlog',terminal:'End backlog',min_clear_by_end:'Capacity to clear by end',min_no_carry:'Capacity for no carry'},
 note:'A restart uses the same slot as a new activation. A held site adds a full batch each wave. Earlier tasks stay in the queue after a site starts.',
 details:[['phases','Phased rollout map','wave paused activated restart active opening arrivals processed backlog'],
 ['barriers','Adoption barriers register','wave team support success checks barrier active offline_arrivals']]}
};
const get=id=>document.getElementById(id);
function el(tag,value){const node=document.createElement(tag);if(value!==undefined) node.textContent=value;return node}
function words(value){return String(value).replaceAll('_',' ').replace(/^./,c=>c.toUpperCase())}
let state,current;
function openStudy(key){
 current=key;
 const spec=configs[key];
 state=Object.fromEntries(spec.keys.split(' ').map((k,i)=>[k,spec.start[i]]));
 for(const tab of Object.keys(configs)) get(tab).setAttribute('aria-pressed',String(key===tab));
 get('title').textContent=spec.title;get('question').textContent=spec.prompt;get('note').textContent=spec.note;
 get('form').replaceChildren();
 for(const field of Object.keys(state)){
   const box=el('label',words(field)),picker=el('select');
   picker.id='control-'+field;
   const values=[...new Set(data[key].map(r=>r[field]))];
   for(const v of values){const opt=el('option',words(v));opt.value=String(v);picker.append(opt)}
   picker.value=String(state[field]);
   picker.onchange=()=>{state[field]=values.find(v=>String(v)===picker.value);draw()};
   box.append(picker);get('form').append(box)
 }
 draw()
}
function draw(){
 const spec=configs[current],match=r=>Object.keys(state).every(k=>r[k]===state[k]);
 const row=data[current].find(match);
 get('cards').replaceChildren();get('tables').replaceChildren();
 for(const [key,label] of Object.entries(spec.cards)){
    const tile=el('article');tile.append(el('strong',String(row[key])),el('span',label));get('cards').append(tile)
 }
 for(const [table,label,fields] of spec.details){
    const wrap=el('section'),scroll=el('div'),grid=el('table'),head=el('thead'),body=el('tbody'),titles=el('tr');
    scroll.className='log';scroll.tabIndex=0;scroll.setAttribute('aria-label',label);grid.setAttribute('aria-label',label);
    const names=fields.split(' ');for(const name of names) titles.append(el('th',words(name)));
    for(const r of data[table].filter(match)){
      const tr=el('tr');for(const name of names) tr.append(el('td',String(r[name])));body.append(tr)
    }
    head.append(titles);grid.append(head,body);scroll.append(grid);wrap.append(el('h2',label),scroll);get('tables').append(wrap)
 }
}
for(const key in configs) get(key).onclick=()=>openStudy(key);
openStudy('remediation');
</script></body></html>'''
