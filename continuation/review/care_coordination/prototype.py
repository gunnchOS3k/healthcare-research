"""English synthetic scheduling exercise. Display only enumerated choices."""
import json


def page(tables):
    data={k:tables[k] for k in ('scheduling','appointments')}
    return HTML.replace('/*TABLES*/',json.dumps(data,separators=(',',':')).replace('<','\\u003c'))


HTML=r'''<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; form-action 'none'">
<title>Family window planner • SP-05</title>
<style>
*{box-sizing:border-box}body{margin:0;font:16px/1.55 system-ui;color:#183543;background:#edf3f3;overflow-wrap:anywhere}
main{max-width:1040px;margin:auto;padding:clamp(10px,3vw,24px)}header,section{padding:clamp(14px,3vw,24px);background:white;border:1px solid #cedcdd;border-radius:16px;margin:12px 0}
header{background:#173a47;color:white}small{color:#9de5d5;letter-spacing:.11em}h1{font-size:clamp(24px,4vw,30px);margin:.35em 0}h2{font-size:20px;margin:0 0 .7em}
p{margin:.45em 0}#filters,#cards{display:grid;gap:12px;grid-template-columns:repeat(auto-fit,minmax(min(100%,155px),1fr))}
label{display:grid;gap:6px;font-size:.9rem;font-weight:620}select,button{border:1px solid #638187;padding:.65em .55em;background:white;color:#143846;border-radius:7px;font:inherit;max-width:100%}
button{color:white;background:#00645c;margin-top:13px;cursor:pointer}
:focus-visible{outline:3px solid #9e4800;outline-offset:3px}
#cards{margin-top:1.2rem}article{border-radius:10px;padding:14px;background:#e9f6f1;font-size:.9rem}
strong{display:block;font-size:1.55rem}#note{background:#fff4db;border-left:4px solid #a57112;padding:10px 14px;margin:1rem 0 0}
.log{overflow:auto;margin-top:15px}table{width:100%;border-collapse:collapse;font-size:.92rem;font-variant-numeric:tabular-nums;white-space:nowrap}
td,th{padding:10px;text-align:left}th{background:#244d5c;color:#fff}tr:nth-child(even){background:#eff5f4}
footer{font-size:.9rem;color:#34545b}
</style></head><body><main>
<header><small>SP-05 · PRIVATE SIMULATION</small><h1>Which families can keep their time?</h1>
<p>Choose two starts, with three places at each. Compare the original assignment with a plan chosen before bus delays are known. No bookings, personal details or real family preferences.</p></header>
<section><h2>Compare appointment offers</h2>
<div id="filters">
<label>Start pair<select id="windows"><option value="early_middle">09:00 + 10:00</option><option value="early_late">09:00 + 11:00</option><option value="middle_late" selected>10:00 + 11:00</option></select></label>
<label>Visit minutes<select id="duration"><option>45</option><option>60</option></select></label>
<label>Bus delay in minutes<select id="bus_delay"><option>0</option><option>20</option><option selected>45</option></select></label>
<label>Allowed moves<select id="move_limit"><option>0</option><option>1</option></select></label>
<label>Initial offer<select id="plan"><option value="historical">Historical</option><option value="robust">Robust</option></select></label>
</div><button id="reset">Reset comparison</button>
<div id="cards" role="status" aria-live="polite"></div><p id="note"></p></section>
<section><h2>Assignments before and after the delay</h2>
<p>Arrival includes the bus delay. Latest start allows time for the visit and trip home. A window is feasible if its start falls between those limits, inclusive. Each move assumes agreement.</p>
<div class="log" role="region" aria-label="Scroll family assignments" tabindex="0">
<table aria-label="Fictional family schedule"><thead><tr><th>Family</th><th>Mode</th><th>Arrival</th><th>Latest start</th><th>Original</th><th>After delay</th><th>Home</th><th>Home by</th><th>Status</th></tr></thead><tbody id="rows"></tbody></table></div>
</section><footer>1 January 2027 · Family IDs are independent of any transition roles. Feasibility does not establish acceptance or attendance.</footer>
</main><script>
const data=/*TABLES*/;
const get=id=>document.getElementById(id);
const defaults={windows:'middle_late',duration:'45',bus_delay:'45',move_limit:'0',plan:'historical'};
const fields={initial:'Initially placed',retained:'Kept a place',retained_bus:'Bus families kept',lost:'Lost a place',moves:'Moves used'};
const clock=t=>t===''?'—':String(8+Math.floor(t/60)).padStart(2,'0')+':'+String(t%60).padStart(2,'0');
const nameTime={early:'09:00',middle:'10:00',late:'11:00',unplaced:'—'};
function el(tag,text){const node=document.createElement(tag);if(text!==undefined)node.textContent=text;return node}
function draw(){
 const match=r=>Object.keys(defaults).every(k=>String(r[k])===get(k).value);
 const record=data.scheduling.find(match);
 get('cards').replaceChildren();get('rows').replaceChildren();
 for(const [key,title] of Object.entries(fields)){
  const tile=el('article');tile.append(el('strong',String(record[key])),el('span',title));get('cards').append(tile)
 }
 get('note').textContent='Across the three delay tests, the lowest number kept is '+record.worst_retained+
 '. With this delay known beforehand and a fresh choice of families, up to '+record.flexible_ceiling+' could fit.';
 const assignments=data.appointments.filter(match);
 for(const a of assignments){
  const tr=el('tr');
  for(const value of [a.family,a.mode,clock(a.earliest),clock(a.latest),nameTime[a.original],nameTime[a.final],
                       clock(a.return_at),clock(a.home_by),a.status==='outside initial'?'No original place':a.status])tr.append(el('td',value));
  get('rows').append(tr)
 }
}
for(const field of Object.keys(defaults))get(field).onchange=draw;
get('reset').onclick=()=>{for(const [k,v] of Object.entries(defaults))get(k).value=v;draw();get('windows').focus()};
draw();
</script></body></html>'''
