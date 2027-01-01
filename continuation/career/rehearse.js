const hearing=$('hearing');
let phase=0,interval=null,elapsed=0,started=0;
const phrases=['State the decision','Defend the evidence','Answer the objection','Set the next test'];
function elapsedTime(){return elapsed+(interval!==null?(performance.now()-started):0)}
function clockFace(){
 const total= Math.floor(elapsedTime()/1000);
 $('timer').textContent=String(Math.floor(total/60)).padStart(2,'0')+':'+String(total%60).padStart(2,'0');
}
function pauseTimer(){
 if(interval!==null){elapsed=elapsedTime();clearInterval(interval);interval=null}
 $('tick').textContent=elapsed?'Resume':'Start timer';clockFace()
}
function renderCue(){
 const x=current,d=x.drill,box=$('cue');box.replaceChildren()
 $('hearing-id').textContent=x.id+'   /   '+x.evidence;
 $('phase').textContent=(phase+1)+' of 4   ·   '+['0–20 seconds','20–60 seconds','60–90 seconds','90–120 seconds'][phase];
 $('cue-title').textContent=phrases[phase]
 if(phase===0){
  el('h3',x.question,box);el('p','Ask for one decision. Name the person who could make it and one real alternative. Explain why the choice matters to the people who use the service.',box)
 }else if(phase===1){
  const j=x.names.length+x.labs.indexOf(d.field)
  el('h3',d.field.replaceAll('_',' '),box);
  for(const [order,i] of [d.start,d.finish].entries()){
   let section=el('section','',box);
   el('small',(order?'Second':'First')+' · comparison.csv line '+(i+2),section);
   el('strong',display(x.rows[i][j]),section);
   el('div',x.names.map((a,h)=>a.replaceAll('_',' ')+' '+x.rows[i][h]).join(' · '),section)
  }
  el('p','Explain the unit and denominator. Show how you obtained one value. The two teaching rows can differ in several inputs. State any further evidence your proposed action needs.',box)
 }else if(phase===2){
  el('h3',x.objection,box);el('p','Give the strongest counterargument. Separate staff time from cash, name one group missing from the evidence and explain how you would check the effect.',box)
 }else{
  el('h3','What result would reverse your recommendation?',box);
  el('p','Choose a measurement, an owner and a date for reconsideration. Identify any permission or budget decision that would be needed first.',box);
  el('p','After the rehearsal, open Board brief. Save your own reasoning, assistance and revisions in a separate private file. A timed run is not evidence of independent work.',box)
 }
 $('previous').disabled=phase===0;$('advance').textContent=phase===3?'Finish':'Next prompt';
 hearing.scrollTop=0
}
$('practice-talk').onclick=()=>{
 phase=0;pauseTimer();elapsed=0;clockFace();$('tick').textContent='Start timer';renderCue();hearing.showModal()
};
$('leave').onclick=()=>hearing.close();
$('tick').onclick=()=>{if(interval!==null){pauseTimer();return}started=performance.now();interval=setInterval(clockFace,250);$('tick').textContent='Pause'};
$('advance').onclick=()=>{if(phase===3){hearing.close();return}phase++;renderCue()};
$('previous').onclick=()=>{if(phase>0){phase--;renderCue()}};
hearing.addEventListener('close',pauseTimer)
