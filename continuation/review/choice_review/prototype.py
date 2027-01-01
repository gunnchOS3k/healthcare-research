"""Package a local, in-memory rehearsal and a separate fixed-job viewer."""
import json


def compose(tables):
    data={name:tables[name] for name in ('jobs','recipient_summary')}
    return PAGE.replace('/*ROWS*/',json.dumps(data,separators=(',',':')).replace('<','\\u003c'))


PAGE=r'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; form-action 'none'">
<title>Optional sharing • private rehearsal</title>
<style>
*{box-sizing:border-box}
body{margin:0;background:#eef3f1;color:#173443;font:1.0625rem/1.55 system-ui,sans-serif;overflow-wrap:anywhere}
main{width:min(100%,56rem);margin:auto;padding:clamp(.6rem,3vw,1.5rem)}
header,section{background:white;border-radius:1rem;border:1px solid #cfdedb;padding:clamp(.85rem,3vw,1.5rem);margin:.85rem 0}
header{background:#123940;color:white}header small{color:#aeefdf;letter-spacing:.08em;font-weight:670}
h1{font-size:clamp(1.55rem,4vw,2.1rem);line-height:1.2;margin:.35rem 0}h2{font-size:1.27rem;line-height:1.25;margin:0 0 .6rem}
p{margin:.5rem 0 .85rem}.strip{padding:.9rem;border-left:.36rem solid #087966;background:#e9f7f2;margin:1rem 0}
.notice{background:#fff3d8;border-left:.33rem solid #a47428;padding:.8rem;margin:.9rem 0;font-weight:590}
button,select{background:white;color:#163d4b;font:inherit;padding:.65em .8em;border-radius:.5rem;cursor:pointer;border:1px solid #568188;max-width:100%}
button:disabled{color:#546769;background:#e9eeed;cursor:default;border-color:#ccd8d5}
:focus-visible{outline:.2rem solid #a94605;outline-offset:.2rem;box-shadow:0 0 0 .18rem white}
.choice,.grid{display:grid;gap:.7rem;margin:.8rem 0;grid-template-columns:repeat(auto-fit,minmax(min(100%,10rem),1fr))}
.choice button{font-weight:660;color:white;background:#125e58;padding:.8rem}
.choice button[aria-pressed=true]{box-shadow:inset 0 0 0 .18rem #acf5db}
article{padding:.8rem;background:#edf5f5;border-radius:.75rem;font-size:.96rem}
strong{font-size:1.2rem;display:block}
label{display:grid;gap:.3rem;font-size:1rem;font-weight:570}
summary{color:#075a53;font-weight:650;cursor:pointer}ol{padding-inline-start:1.3rem}
li{margin:.4rem 0}footer{font-size:.9rem;color:#34535c}
</style></head><body><main>
<header><small>PRIVATE PRACTICE · FICTIONAL WORKFLOW</small><h1>Optional sharing</h1>
<p>No personal information, real choice, transfer or permission is recorded. This offline example clears on reset or reload.</p></header>
<section aria-labelledby="prompt"><h2 id="prompt">May the study team receive a movement summary for this one project?</h2>
<p>Only a fictional summary is involved. The primary service stays the same if you decline, withdraw or leave the choice open. A decision here affects only this exercise.</p>
<div class="choice" role="group" aria-label="Optional secondary use">
<button type="button" id="allow" aria-pressed="false">Allow</button>
<button type="button" id="decline" aria-pressed="false">Decline</button></div>
<div class="strip" id="state" role="status" aria-live="polite" aria-atomic="true"></div>
<button id="withdraw" disabled>Withdraw permission</button>
<p>Withdrawing stops later steps of the current example. Allowing again requires a fresh job. A copy already sent stays in the exercise log.</p></section>
<section aria-labelledby="exercise"><h2 id="exercise">Rehearse the handoff</h2>
<p>Try Allow, queue and send an example, then withdraw before use. Each action moves the practice clock ahead one minute. This rehearsal uses live checks and a continuous permission period.</p>
<div class="grid"><button id="queue">Queue example</button><button id="send">Simulate send</button><button id="use">Simulate use</button></div>
<div class="grid" id="summary"></div><div class="notice" id="feedback" role="status" aria-live="polite"></div>
<button id="ack">Simulate acknowledgment</button>
<p>This marks pending follow-ups as acknowledged. It cannot show whether earlier copies were deleted.</p>
<details><summary>Practice history and copies</summary>
<ol id="history"></ol><h3>Recipient copies</h3><ol id="copies"></ol></details>
<p><button id="reset">Reset rehearsal</button></p></section>
<section aria-labelledby="fixed"><h2 id="fixed">Compare the fixed job histories</h2>
<p>This separate viewer uses the original fictional cases only. For job 7, an allow at minute 3 ends at 12. A new allow starts at 22. Compare both rules with no delay, then change the time it takes each check to see an update.</p>
<div class="grid">
<label>Job<select id="job"><option>1</option><option>2</option><option>3</option><option>4</option><option>5</option><option>6</option><option selected>7</option><option>8</option><option>9</option><option>10</option></select></label>
<label>Send lag in minutes<select id="sendLag"><option>0</option><option>5</option><option>10</option></select></label>
<label>Use lag in minutes<select id="useLag"><option>0</option><option>5</option><option>10</option></select></label>
<label>Acknowledge after<select id="ackLag"><option value="0">0 minutes</option><option value="5">5 minutes</option><option value="10" selected>10 minutes</option><option value="never">Never</option></select></label></div>
<p id="facts"></p><div class="grid" id="comparison" aria-live="polite"></div>
<p>Current asks whether the visible choice says allow at each check. Continuous also requires the original period of permission. Pending counts cover all ten scripted jobs. The job’s timestamps are proposed times even when a step is blocked.</p></section>
<footer>1 January 2027 · Educational example only. The wording, usability and assumptions still need independent human review.</footer>
</main><script>
const data=/*ROWS*/;
const by=id=>document.getElementById(id);
function el(tag,value){const node=document.createElement(tag);if(value!==undefined)node.textContent=value;return node}
let minute,choice,choiceAt,episode,work,copies,trail;
function record(message){
 trail.push('Minute '+minute+' · '+message);
 by('feedback').textContent=message;render();
}
function render(){
 const pending=copies.filter(c=>c.pending).length;
 by('state').textContent='Minute '+minute+' · '+(choice==='Unknown'?'No choice selected':choice+' at minute '+choiceAt)+'. Primary service unchanged.';
 by('allow').setAttribute('aria-pressed',String(choice==='Allowed'));
 by('decline').setAttribute('aria-pressed',String(choice==='Declined'));
 by('withdraw').disabled=choice!=='Allowed';
 by('queue').disabled=choice!=='Allowed'||['Queued','Sent'].includes(work.status);
 by('send').disabled=choice!=='Allowed'||work.status!=='Queued'||work.episode!==episode;
 by('use').disabled=choice!=='Allowed'||work.status!=='Sent'||work.episode!==episode;
 by('ack').disabled=!pending;
 by('summary').replaceChildren();
 for(const [v,title] of [[work.status,'Job status'],[copies.length,'Copies sent'],[pending,'Pending follow-ups']]){
  const tile=el('article');tile.append(el('strong',String(v)),el('span',title));by('summary').append(tile);
 }
 by('history').replaceChildren(...trail.map(line=>el('li',line)));
 by('copies').replaceChildren(...copies.map(c=>el('li','Sent at minute '+c.sent+' · '+
  (c.pending?'Follow-up pending':c.ack!==null?'Acknowledged at minute '+c.ack:'No follow-up opened'))));
 if(!copies.length)by('copies').append(el('li','No copies sent.'));
}
function choose(next){
 minute++;
 if(next==='Allowed'&&choice!=='Allowed')episode=minute;
 let extra='';
 if(next!=='Allowed'){
  if(work.status==='Queued'||work.status==='Sent'){work.status='Stopped';extra=' The outstanding job stopped.'}
  for(const c of copies)if(c.episode===episode&&c.ack===null)c.pending=true;
  episode=null;
 }
 choice=next;choiceAt=minute;
 record(next+'.'+extra+' Pending follow-ups remain visible until acknowledged.');
}
by('allow').onclick=()=>choose('Allowed');by('decline').onclick=()=>choose('Declined');
by('withdraw').onclick=()=>{choose('Withdrawn');by('allow').focus()};
by('queue').onclick=()=>{minute++;work={episode,status:'Queued'};record('Example queued under the current choice.');by('send').focus()};
by('send').onclick=()=>{minute++;copies.push({sent:minute,episode,pending:false,ack:null});work.status='Sent';record('One simulated copy added. Nothing left this page.');by('use').focus()};
by('use').onclick=()=>{minute++;work.status='Used';record('Use simulated under the original permission period.');by('withdraw').focus()};
by('ack').onclick=()=>{minute++;for(const c of copies)if(c.pending){c.pending=false;c.ack=minute}
 record('Pending notices acknowledged in this rehearsal. No deletion established.');by('reset').focus()};
function reset(){
 minute=0;choice='Unknown';choiceAt=null;episode=null;work={status:'None'};copies=[];trail=[];
 record('No example is queued. Start with Allow or Decline.');
}
by('reset').onclick=()=>{reset();by('allow').focus()};
const describe=v=>v.startsWith('allow@')?'allow from minute '+v.split('@')[1]:v;
function compare(){
 const match=r=>String(r.send_lag)===by('sendLag').value&&String(r.use_lag)===by('useLag').value;
 const pair=data.jobs.filter(r=>match(r)&&r.job===by('job').value);
 const r=pair[0];
 by('facts').textContent='Case '+r.person+' · Queue '+r.queued+' ('+describe(r.at_queue)+'), send '+r.sent+
 ' ('+describe(r.at_send)+'), use '+r.used+' ('+describe(r.at_use)+'). Visible at send and use are '+describe(r.send_seen)+' and '+describe(r.use_seen)+'.';
 by('comparison').replaceChildren();
 for(const row of pair){
  const group=data.recipient_summary.find(x=>match(x)&&x.policy===row.policy&&x.ack_lag===by('ackLag').value);
  const tile=el('article');
  tile.append(el('strong',row.policy==='current'?'Current':'Continuous'),
    el('p',(row.send?'Sent':'Send blocked')+' · '+(row.use?'Used':'Use blocked')),
    el('p',[row.wrong_send?'Send lacks current allow.':'',row.renewed_send?'Send crosses a withdrawal.':'',
            row.wrong_use?'Use lacks current allow.':'',row.renewed_use?'Use crosses a withdrawal.':''].filter(Boolean).join(' ')||'Check the event history.'),
    el('span','All jobs · '+group.pending_at_30+' pending at minute 30'));
  by('comparison').append(tile);
 }
}
for(const id of ['job','sendLag','useLag','ackLag'])by(id).onchange=compare;
reset();compare();
</script></body></html>'''
