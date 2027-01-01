"""Offline display of supplied synthetic entry timing and selected illustrative rosters."""
import json
from common import read

PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; form-action 'none'">
<title>Repair a simulated booking</title>
<style>
*{box-sizing:border-box}body{font:1rem/1.5 system-ui,sans-serif;background:#f7f7f0;color:#173146;max-width:53rem;padding:1rem;margin:0 auto}
header{font-weight:750;letter-spacing:.08em;color:#075d59;font-size:.82rem;border-top:.35rem solid;padding-top:.75rem}
h1,h2{font-family:Georgia,serif;line-height:1.14}h1{font-size:clamp(2rem,5vw,3rem);margin:.9rem 0}h2{font-size:1.5rem}
nav,.choices{display:flex;flex-wrap:wrap;gap:.8rem}label{font-weight:650;flex:1 1 11rem}
select,button{font:inherit;min-height:3rem;border:1px solid #34536a;border-radius:.45rem;padding:.5rem .75rem;color:#173146;background:#fff}
select{display:block;width:100%;margin-top:.3rem}select:focus-visible,button:focus-visible{outline:3px solid #b75116;outline-offset:.15rem}
button{cursor:pointer;font-weight:700}button:last-child{color:white;background:#075d59}button:disabled{cursor:default;opacity:.65}
section{margin:1rem 0;background:white;border:1px solid #bdd1cd;padding:1rem;border-radius:.8rem;min-height:15rem}
strong{color:#075d59}small{font-size:.88rem}footer{border-top:1px solid #b1c6c4;margin-top:1.5rem;padding-top:.5rem}
</style></head>
<body>
<header>EX-03 &nbsp; / &nbsp; FICTIONAL OFFICE PRACTICE</header>
<main><h1>Repair a simulated booking</h1>
<p>Walk through the first interrupted mismatch at full intended uptake, every second mismatch interrupted. The example uses month 1, entry 2. Voice and text are simulated controls. No audio or typed information is collected.</p>
<div class="choices">
<label for="policy">Recovery route<select id="policy"><option value="checkpoint">Resume checkpoint</option><option value="restart">Discard and restart</option></select></label>
<label for="access">Available after interruption<select id="access"><option value="both">Voice and text</option><option value="voice">Voice only</option><option value="text">Text only</option><option value="none">Neither</option></select></label>
<label for="repair">Repair seconds<select id="repair"><option>20</option><option selected>60</option><option>180</option></select></label>
</div>
<section aria-live="polite" id="stage"></section>
<nav aria-label="Walkthrough"><button id="reset" type="button">Start over</button><button id="next" type="button">Start simulation</button></nav>
<p>Before the last step, predict whether the draft can be committed. Try the other route with only one input mode available. The time for the original manual entry was 83 seconds. Compare complete entries only.</p>
<noscript>Read the accompanying time budget for a paper walkthrough. This page requires local JavaScript.</noscript>
</main>
<footer>Offline, no live system. The illustrative room labels below are teaching placeholders. No actual record is created.</footer>
<script id="examples" type="application/json">ROWS</script>
<script>
const examples=JSON.parse(document.getElementById('examples').textContent);
const get=id=>document.getElementById(id);
let step=0;
function draw(){
 const row=examples.find(r=>r.policy===get('policy').value&&r.access===get('access').value&&r.repair_s===get('repair').value);
 const start=Number(row.capture_s),checked=start+Number(row.verify_s),paused=checked+Number(row.spent_repair_s);
 const ending={resume:'Text control resumes the draft. Spend eight seconds navigating, finish repair and verify again.',
 repeat:'Discard the old draft. Repeat capture and verification, then complete the full correction.',
 manual:'Discard the old draft. Complete one manual entry using the text control.',
 held:'No permitted recovery route is available. Keep the draft on hold. No record is committed.'};
 const states=[
 ['Before entry','The intended room is B. Start with an empty draft.',0,'Simulate capture'],
 ['Captured','The draft shows room A. The entry is still unverified.',start,'Verify draft'],
 ['Mismatch identified','Room A differs from intended room B. Do not commit the draft.',checked,'Begin repair'],
 ['Repair interrupted','Half the planned correction time has elapsed. Check available controls before proceeding.',paused,'Try recovery'],
 [row.committed==='1'?'Room B committed':'Draft on hold',ending[row.route],Number(row.elapsed_s),'End of replay']
 ];
 const [title,body,elapsed,label]=states[step];
 get('stage').innerHTML='<small>Step '+(step+1)+' of 5</small><h2>'+title+'</h2><p>'+body+'</p><strong>'+elapsed+' seconds elapsed</strong>'+
 (step===4&&row.committed==='1'?'<p>Complete entry. '+(elapsed-Number(row.manual_s))+' seconds over the manual baseline for this example.</p>':'');
 get('next').textContent=label;
 get('next').disabled=step===4;
}
function reset(){step=0; draw();}
['policy','access','repair'].forEach(id=>get(id).addEventListener('change',reset));
get('reset').addEventListener('click',reset);
get('next').addEventListener('click',()=>{step=Math.min(4,step+1);draw()});
draw();
</script></body></html>
"""


def render(out):
    examples = [r for r in read(out/'example.csv') if r['uptake']=='100' and r['interrupt_every']=='2']
    (out/'workflow.html').write_text(PAGE.replace('ROWS',json.dumps(examples,separators=(',',':'))),encoding='utf-8')
    calendar = read(out/'calendar.csv')
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="530" viewBox="0 0 1120 530" '
           'role="img" aria-labelledby="title desc"><title id="title">Two balanced rosters, six handoffs each</title>'
           '<desc id="desc">The same staffing and handoff effort can support two schedules, one minimizing pending '
           'tasks and the other minimizing the longest repetitive assignment.</desc>'
           '<rect width="1120" height="530" fill="#f9f8f4"/><g font-family="Arial, sans-serif" fill="#132f44">']
    def label(x,y,text,size=17,anchor='start',color='#132f44',bold=False):
        svg.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" fill="{color}" '
                   f'font-weight="{700 if bold else 400}">{text}</text>')
    label(48,34,'HW-05   /   SYNTHETIC OFFICE CALENDAR',14,color='#075d59',bold=True)
    label(48,77,'Same exchange budget, different scheduling runs',32,bold=True)
    label(48,111,'Six handoffs, two minutes lost by each worker per exchange. Each worker schedules for 14 productive blocks.',17)
    for j,(key,title) in enumerate([('throughput','Fewest tasks pending'),('short_run','Shortest assignment run')]):
        rows = [r for r in calendar if (r['handoffs'],r['loss_min'],r['priority'])==('6','2',key)]
        top = 186+j*157
        label(48,top-22,title,21,bold=True)
        for i,r in enumerate(rows):
            x = 48+32*i
            owner = int(r['owner'])
            fill = ['#dce3e8','#075e57','#66418a'][owner]
            svg.append(f'<rect x="{x}" y="{top}" width="30" height="41" fill="{fill}"/>')
            label(x+15,top+27,owner or '–',18,'middle','white' if owner else '#34495c',True)
            if int(r['swap']):
                svg.append(f'<rect x="{x}" y="{top-7}" width="30" height="5" fill="#993e11"/>')
            label(x+15,top+61,i+1,13,'middle')
        longest = max(int(r['assigned_run']) for r in rows)
        pending = sum(int(rows[-1][k]) for k in ('scheduling_left','review_left'))
        label(48,top+96,f'Longest assignment   {longest} min      /      Pending   {pending} tasks',17,bold=True)
    label(48,489,'Each column is a 15-minute block. The number in the tile is the scheduling worker. A dash marks a shared break.',16)
    label(48,513,'A short mark above a tile indicates a handoff. The other worker handles the separate review queue.',16)
    svg.extend(['</g></svg>',''])
    (out/'rotation.svg').write_text('\n'.join(svg),encoding='utf-8')
