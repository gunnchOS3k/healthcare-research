"""Three keyboard-first local exercises. No external resources or free-text fields."""
import json
from html import escape
from models import FIXES,LOSSES,SLOTS,MOMENTS

STYLE="""
*{box-sizing:border-box}
:root{font:110%/1.55 system-ui,-apple-system,sans-serif;color:#163541;background:#eef4f2}
body{margin:0;overflow-wrap:anywhere}
main,header,footer{width:min(100%,48rem);margin:auto;padding:0 clamp(.65rem,3vw,1.6rem)}
header{padding-top:1rem}
.skip{position:absolute;left:.5rem;top:-20rem;padding:.6rem;background:white;z-index:3}
.skip:focus{top:.5rem}
a{color:#005c54;text-decoration-thickness:.1em;text-underline-offset:.16em}
header strong{display:block;letter-spacing:.08em;font-size:.8rem;color:#315d65}
nav{display:flex;flex-wrap:wrap;gap:.35rem;margin:.6rem 0 1rem}
nav a{padding:.55em .85em;border:1px solid #9ebbb8;background:white;border-radius:.45rem;text-decoration:none}
nav a[aria-current]{background:#173745;color:white;font-weight:650}
h1{font-size:1.7rem;line-height:1.18;margin:0 0 .35em}
h2{font-size:1.21rem;margin:.5rem 0 .45rem}
p{margin:.55rem 0 1rem}
section{border-radius:.85rem;background:white;border:1px solid #cedcd9;padding:clamp(.7rem,3vw,1.5rem)}
fieldset{border:0;padding:0;margin:0;min-width:0}
legend{font-size:1.16rem;font-weight:680;margin-bottom:.5rem;padding:0}
label{display:block;margin:.55rem 0 .25rem;font-weight:600}
select,button{font:inherit;min-height:2.65rem;max-width:100%;padding:.5rem .65rem;border:1px solid #446d77;border-radius:.45rem}
select{width:100%;background:white;color:#163541}
button{display:block;margin:.75rem 0 .25rem;background:#006055;color:white;font-weight:650;cursor:pointer;text-align:start;overflow-wrap:anywhere}
.secondary{background:white;color:#154555}
button:disabled{color:#365962;background:#dfe8e7;cursor:default}
.radio{display:flex;align-items:center;gap:.5rem;border:1px solid #b7cccc;padding:.6em .7em;border-radius:.5rem;cursor:pointer}
.radio:has(:checked){background:#dbf4ed;border:2px solid #006055}
.radio:has(:disabled){background:#ebedec;color:#435353}
input{width:1.25rem;height:1.25rem;flex-shrink:0;accent-color:#006055}
:focus-visible{outline:.2rem solid #a1430b;outline-offset:.16rem;box-shadow:0 0 0 .15rem white}
[tabindex="-1"]:focus{outline:.16rem dashed #8c4717;outline-offset:.12rem}
[hidden]{display:none!important}
#status:not(:empty),.warn{border-left:.28rem solid #996118;background:#fff2d7;padding:.65rem .85rem;margin:.8rem 0}
.tip{background:#e3f5f0;border-left:.28rem solid #006358;padding:.7rem .9rem;margin:.65rem 0}
#word{font-size:1.32rem;font-weight:650}
small,footer{font-size:.91rem}
footer{padding-top:1rem;padding-bottom:1.4rem;color:#345662}
.controls{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,14rem),1fr));gap:.5rem}
details{margin:.8rem 0}
summary{cursor:pointer;color:#075950;font-weight:600}
"""

NAMES={'booking':'1 · Booking','guide':'2 · Guide','portal':'3 · Reschedule'}


def page(current,title,intro,body,script):
    nav=''.join('<a href="'+k+'.html"'+(' aria-current="page"' if k==current else '')+'>'+v+'</a>'
                for k,v in NAMES.items())
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; form-action 'none'">
<title>{title} · Offline navigation workshop</title><style>{STYLE}</style></head>
<body><a class="skip" href="#task">Skip to exercise</a>
<header><strong>OFFLINE WORKSHOP · PRACTICE ONLY</strong><nav aria-label="Exercises">{nav}</nav></header>
<main id="task" tabindex="-1"><h1>{title}</h1><p>{intro}</p>
<noscript>This exercise needs JavaScript. Use the accompanying written guide if scripts are disabled.</noscript>
<section aria-label="Practice controls">
<div role="status" aria-live="polite" aria-atomic="true" id="status"></div>{body}
<button type="button" class="secondary" id="reset">Reset exercise</button>
</section></main><footer>No accounts, personal details, service requests or stored answers. All dates and times are fictional. Keyboard paths still need review with people who use assistive technology.</footer>
<script>
const by=id=>document.getElementById(id);
const say=text=>by('status').textContent=text;
const focusOn=id=>by(id).focus();
{script}
</script></body></html>'''


def options(key,label,values):
    opts=''.join(f'<option value="{escape(k)}">{escape(v)}</option>' for k,v in values)
    return f'<div><label for="{key}">{label}</label><select id="{key}">{opts}</select></div>'


def slots():
    return ''.join(f'<label class="radio" for="slot{i}"><input type="radio" name="slot" id="slot{i}" value="{t}" aria-describedby="status"><span>{t}<span id="lost{i}"></span></span></label>'
                   for i,t in enumerate(SLOTS))


def practice(reschedule):
    if reschedule:
        title='Change a practice visit'
        intro='Move the Tuesday 09:00 visit. Test what happens when a time disappears. Only an explicit choice can finish this exercise.'
        setup='<fieldset id="setup"><legend>Practice interruption</legend>'
        setup+=options('loss','Which time disappears?',zip(LOSSES,('Neither','Chosen time','Other time','Both times')))
        setup+=options('moment','When should it happen?',zip(MOMENTS,('Before review','At confirmation')))
        setup+=options('retry','If a different time remains',[('1','Let me choose again'),('0','Stop this attempt')])
        setup+='<p id="settings"></p><button id="start">Change Tuesday 09:00 visit</button></fieldset>'
    else:
        title='Practice a booking request'
        intro='Use Tab to move, arrow keys to choose and Enter to press a button. Pick a practice location and review the time before finishing.'
        setup='<fieldset id="setup"><legend>Step 1 · Choose a location</legend>'
        setup+=options('location','Location',[('','Select a location'),('practice','Practice location')])
        setup+='<button id="start">Open schedule</button></fieldset>'
    body=setup+'''<fieldset hidden id="choose"><legend>Choose an available time</legend>
    <p id="notice"></p>'''+slots()+'''
    <button id="review">Review selected time</button></fieldset>
    <fieldset hidden id="check"><legend>Review your practice choice</legend>
    <p class="tip" id="summary"></p>
    <button id="back" class="secondary">Return to time choices</button>
    <button id="confirm" aria-describedby="summary">Confirm practice change</button></fieldset>
    <div id="end" hidden><h2 id="result" tabindex="-1"></h2></div>'''
    script="const change="+json.dumps(reschedule)+";"+r'''
const slots=[by('slot0'),by('slot1')];
const selected=()=>slots.find(s=>s.checked&&!s.disabled);
let applied=false;
function describe(){
 if(change)by('settings').textContent=['loss','moment','retry'].map(k=>by(k).selectedOptions[0].textContent).join(' · ');
}
if(change)for(const node of document.querySelectorAll('select'))node.onchange=describe;
function display(panel){
 for(const id of ['setup','choose','check','end']) by(id).hidden=id!==panel;
}
function selectTime(message){
 display('choose');
 const picked=selected();
 by('notice').textContent=message;
 const first=picked||slots.find(s=>!s.disabled);
 say(message);first.focus();
}
function finish(message){
 display('end');say('');
 by('result').textContent=message+' Nothing booked.';
 focusOn('result');
}
function apply(point){
 if(!change||applied||point!==by('moment').value)return false;
 applied=true;
 const picked=selected(),loss=by('loss').value;
 for(const [i,radio] of slots.entries()){
   const gone=loss==='both'||(loss==='chosen'&&radio===picked)||(loss==='other'&&radio!==picked);
   radio.disabled=gone;
   if(gone)radio.checked=false;
   by('lost'+i).textContent=gone?' · Unavailable':'';
 }
 if(selected())return false;
 if(slots.every(s=>s.disabled)){finish('No times remain. Practice stopped.');return true}
 if(by('retry').value==='0'){finish('The chosen time is unavailable. Practice stopped.');return true}
 selectTime('Your previous choice is unavailable. Choose a different time and review it again.');
 return true;
}
by('start').onclick=()=>{
 if(!change&&!by('location').value){
   say('Choose a practice location before opening the schedule.');
   by('location').setAttribute('aria-invalid','true');focusOn('location');return;
 }
 if(!change)by('location').removeAttribute('aria-invalid');
 selectTime(change?'Original visit · Tuesday 09:00':'Practice location · Select one time.');
};
by('review').onclick=()=>{
 if(!selected()){say('Choose an available time before reviewing.');slots.find(s=>!s.disabled).focus();return}
 if(apply('review'))return;
 const t=selected().value;
 by('summary').textContent=(change?'Move Tuesday 09:00 to ':'Practice location · ')+t+'.';
 by('confirm').textContent=(change?'Confirm practice change to ':'Submit practice request for ')+t;
 display('check');say('Review your choice. '+by('summary').textContent);focusOn('back');
};
by('back').onclick=()=>selectTime('Check or change the time before reviewing again.');
by('confirm').onclick=()=>{
 if(apply('confirm'))return;
 if(selected())finish('Practice complete. '+selected().value+' selected.');
};
function reset(publish){
 for(const [i,s] of slots.entries()){s.checked=false;s.disabled=false;by('lost'+i).textContent=''}
 for(const picker of document.querySelectorAll('select'))picker.selectedIndex=0;
 if(!change){
   by('location').removeAttribute('aria-invalid');
   by('location').setAttribute('aria-describedby','status');
 }
 applied=false;describe();display('setup');say(publish?'Exercise reset.':'');
 by('notice').textContent=by('summary').textContent=by('result').textContent='';
 if(publish)focusOn(change?'loss':'location');
}
by('reset').onclick=()=>reset(true);reset(false);
'''
    return page('portal' if reschedule else 'booking',title,intro,body,script)


def guide(labels):
    intro='The controls are in English. Only the five example labels change language. Spanish and Arabic drafts await qualified review. No consent is requested and no helper is contacted.'
    body='<div class="controls">'
    body+=options('language','Example labels',[('english','English'),('spanish','Spanish'),('arabic','Arabic')])
    body+=options('repair','Labels restored',[(v,'No repair' if v=='Original' else 'Steps 2 and 3' if v=='Scheduling'
                                             else 'All five' if v=='All' else v) for v in FIXES])
    body+=options('contacts','Simulated help contacts',[(str(i),str(i)) for i in range(3)])
    body+=options('policy','When does a contact end?',[('single','After one missing label'),
                      ('run','At a local label'),('bridge','After two local labels')])
    body+='''</div>
    <p id="settings"></p><p>Changing any setting restarts the walkthrough. Moving back reviews earlier steps without spending another contact.</p>
    <div class="tip"><h2 id="position" tabindex="-1"></h2><p id="word"></p><p id="state"></p></div>
    <button id="previous" class="secondary">Previous label</button><button id="next">Next label</button>
    <details id="audit"><summary>Check all five steps</summary><ol id="report"></ol></details>'''
    script='const labels='+json.dumps(labels,ensure_ascii=False,separators=(',',':'))+';\n'
    script+='const repairMap='+json.dumps({k:sorted(v) for k,v in FIXES.items()})+';\n'+r'''
let step=0;
const code={english:'en',spanish:'es',arabic:'ar'};
function draw(focus,changed){
 const lang=by('language').value,fix=repairMap[by('repair').value],budget=Number(by('contacts').value);
 const kind=by('policy').value;
 by('settings').textContent=['language','repair','contacts','policy'].map(k=>by(k).selectedOptions[0].textContent).join(' · ');
 let used=0,active=false,clear=0,halt=false;
 const records=[];
 by('report').replaceChildren();
 for(const [i,r] of labels.entries()){
   const missing=lang!=='english'&&r['missing_'+lang]==='1'&&!fix.includes(i+1);
   let state='local';
   if(halt)state='unreached';
   else if(missing){
     if(!active){
       if(used===budget){halt=true;state='stop'}
       else{used++;active=true}
     }
     if(active)state='assisted';
     clear=0;
     if(kind==='single')active=false;
   }else{
     clear++;
     if(kind==='run'||clear>=2)active=false;
   }
   records.push({missing,state,used});
   const li=document.createElement('li');
   const status={local:'Local draft',assisted:'Help contact '+used,stop:'Blocked',unreached:'Not reached'}[state];
   li.textContent=status+(missing?' · Label missing':' · Label available');
   by('report').append(li);
 }
 const here=records[step];
 by('position').textContent='Step '+(step+1)+' of 5';
 by('word').lang=here.missing?'en':code[lang];
 by('word').dir=by('word').lang==='ar'?'rtl':'ltr';
 by('word').textContent=here.missing?'Local label missing':labels[step][lang];
 by('state').textContent=here.state==='stop'?'No help contact remains. Change a setting or go back.':
   here.state==='assisted'?'This step uses simulated help contact '+here.used+'. No translation is supplied.':
   'Draft label available. No contact needed here.';
 by('previous').disabled=step===0;
 by('next').disabled=here.state==='stop';
 by('next').textContent=step===4?'Finish walkthrough':'Next label';
 const status=(changed?'Restarted. ':'')+by('position').textContent+'. '+by('state').textContent;
 say(status);if(focus)focusOn('position');
}
for(const field of ['language','repair','contacts','policy']){
 by(field).onchange=()=>{step=0;draw(false,true)};
}
by('previous').onclick=()=>{if(step>0){step--;draw(true,false)}};
by('next').onclick=()=>{
 if(step<4){step++;draw(true,false)}
 else{say('Walkthrough complete. No consent or booking was recorded.');focusOn('reset')}
};
by('reset').onclick=()=>{
 for(const picker of document.querySelectorAll('select'))picker.selectedIndex=0;
 by('audit').open=false;step=0;draw(false,true);focusOn('language');
};
draw(false,false);
'''
    return page('guide','Explore five guide labels',intro,body,script)
