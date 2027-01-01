"""Pack the local comparison and supporting tables in a single offline HTML file."""
import csv
import io
import json


def build(tables):
    data = {key[:-4]:list(csv.DictReader(io.StringIO(raw.decode()))) for key,raw in tables.items()}
    return TEMPLATE.replace('/*ROWS*/', json.dumps(data,separators=(',',':')).replace('<','\\u003c')).encode()


TEMPLATE = r'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'">
<title>Survey, service recovery and board review</title>
<style>
*{box-sizing:border-box} body{margin:0;font:16px/1.5 system-ui;color:#17334a;background:#f0f4f4}main{max-width:1150px;margin:auto;padding:22px}
header{background:#143249;border-radius:18px;color:white;padding:24px}header small{letter-spacing:.1em;color:#94e9db} h1{font-size:clamp(22px,3vw,33px);margin:.3em 0}
h2{font-size:21px;margin:0}button,select{font:inherit;cursor:pointer;border:1px solid #abbfc3;background:white;color:#143249;border-radius:8px;padding:8px 14px}
nav{display:flex;gap:8px;flex-wrap:wrap;margin-top:16px}button[aria-pressed=true]{background:#9de5d9;border-color:transparent;color:#123648;font-weight:650}
section{margin-top:15px;background:white;padding:20px;border-radius:14px;border:1px solid #d9e3e5}#controls{display:flex;gap:13px;align-items:end;flex-wrap:wrap}label{display:grid;font-size:14px;gap:4px;font-weight:600}
select{max-width:100%}#cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin-top:20px}article{padding:14px;background:#edf7f5;border-radius:10px;font-size:14px}
strong{font-size:26px;display:block;letter-spacing:-.02em;font-variant-numeric:tabular-nums}p{margin:.6em 0 1em}#note{border-left:4px solid #b77a20;padding:8px 12px;background:#fff6e8;margin-bottom:0}
.scroll{overflow:auto;max-height:430px;margin-top:12px}table{border-collapse:collapse;width:100%;font-size:14px;white-space:nowrap;font-variant-numeric:tabular-nums}
th{position:sticky;top:0;background:#254d62;color:#fff;text-align:left;font-weight:550}td,th{padding:8px 12px}tr:nth-child(even){background:#f2f6f6}footer{font-size:13px;padding:15px 4px;color:#37545c}
</style></head><body><main>
<header><small>PRIVATE LEARNING EXERCISES · FICTIONAL INPUTS</small><h1>Voice, response and executive review</h1>
<nav aria-label="Study"><button id="survey">PE-01 · Survey</button><button id="recovery">PE-04 · Complaints</button><button id="board">HS-05 · Board</button></nav></header>
<section><h2 id="title"></h2><p id="question"></p><div id="controls"></div><div id="cards" aria-live="polite"></div><p id="note"></p></section>
<section><h2 id="logtitle"></h2><div class="scroll" id="ledger"></div></section>
<footer>1 January 2027 · No personal information or service activity. All calculations are retained locally. Open the accompanying study note for assumptions and limits.</footer>
</main><script>
const data=/*ROWS*/;
const config={
survey:{first:['Both','Equal','most_missing','100'],keys:['wave','weighting','policy','checks'],
 title:'Whose responses are missing?',prompt:'Change the allocation rule with the check budget fixed. Compare the remaining width of the A minus B gap in percentage points.',
 cards:[['response_gap_pp','Gap among returns'],['remaining_width_pp','Remaining width'],['removed_width_pp','Width removed'],['checks_to_half','Checks to halve width']],
 note:'Each check assumes one missing answer becomes known. No answers are supplied. The final ranking remains unknown.',
 detail:'coverage',log:'Response coverage by cell',columns:['site','unit','invited','returned','favorable','missing','response_pct','equal_pp_per_answer','pooled_pp_per_answer']},
recovery:{first:['central','120','0','60','fifo'],keys:['route','A_start','transfer','extra_window','queue'],
 title:'Which missed responses still permit follow-up?',prompt:'Compare FIFO with feasible due dates. Original misses stay recorded. Agent start, transfer cost and extension are in minutes.',
 cards:[['first_late','First responses late'],['followup_on_time','Timely follow-ups'],['oracle_on_time','Hindsight ceiling'],['followup_staff_minutes','Extra work minutes']],
 note:'A 20-minute administrative task follows each miss. Actual resolution remains unknown. A dash means no task was due. Times use the synthetic work clock.',
 detail:'cases',log:'Case and follow-up log',columns:['case','unit','response_agent','first_due','response','first_late_min','followup_due','followup_start','followup_end','followup_on_time','resolution']},
board:{first:['rate','either','1','0','oldest'],keys:['view','trigger','slots','report_lag','priority'],
 title:'Can the board review the alert in time?',prompt:'Compare reporting delays in weeks. Then try two weekly slots and prioritize series with fewer prior reviews.',
 cards:[['detected','Episodes found of 5'],['ceiling','Hindsight ceiling'],['reviews','Review decisions'],['pending_series','Pending at week 8']],
 note:'Every scenario has two invalid inputs excluded from the agenda. Scripted context is used for scoring only. The log shows queue decisions and repeated reviews.',
 detail:'agenda',log:'Weekly decision log',columns:['week','series','trigger_weeks','peak','prior_reviews','position','decision','retrospective_hit']}
};
const $=id=>document.getElementById(id);
const text=(tag,content)=>{let e=document.createElement(tag);e.textContent=content;return e};
const label=x=>x.replaceAll('_',' ').replace(/^./,s=>s.toUpperCase());
const format=x=>x===''?'—':(/^-?\d+\.\d+$/.test(x)?Number(x).toFixed(3):x);
let current,key;
function openStudy(k){
 key=k;let spec=config[k];current=Object.fromEntries(spec.keys.map((x,i)=>[x,spec.first[i]]));
 for(let name of Object.keys(config)) $(name).setAttribute('aria-pressed',String(name===key));
 $('title').textContent=spec.title;$('question').textContent=spec.prompt;$('note').textContent=spec.note;$('logtitle').textContent=spec.log;
 render();
}
function render(focus){
 let spec=config[key],available=data[key];$('controls').replaceChildren();
 for(let field of spec.keys){
   let options=[...new Set(available.map(r=>r[field]))];let control=text('label',label(field));
   let sel=document.createElement('select');sel.id='control-'+field;
   for(let v of options){let opt=text('option',v.replaceAll('_',' '));opt.value=v;sel.append(opt)}
   if(!options.includes(current[field])) current[field]=options[0];
   sel.value=current[field];sel.onchange=()=>{current[field]=sel.value;render(field)};
   control.append(sel);$('controls').append(control);available=available.filter(r=>r[field]===current[field]);
 }
 if(available.length!==1)throw Error('Unresolved state');
 $('cards').replaceChildren();
 for(let [f,name] of spec.cards){let node=text('article',name);node.append(text('strong',format(available[0][f])));$('cards').append(node)}
 let rows=data[spec.detail].filter(row=>spec.keys.every(f=>!(f in row)||current[f]===row[f]));
 let table=document.createElement('table'),thead=document.createElement('thead'),h=document.createElement('tr');
 for(let col of spec.columns)h.append(text('th',label(col)));
 thead.append(h);table.append(thead);let body=document.createElement('tbody');
 for(let row of rows){let line=document.createElement('tr');for(let col of spec.columns)line.append(text('td',format(row[col])));body.append(line)}
 table.append(body);$('ledger').replaceChildren(table);
 if(focus)$('control-'+focus).focus();
}
for(let k of Object.keys(config))$(k).onclick=()=>openStudy(k);
openStudy('survey');
</script></body></html>'''
