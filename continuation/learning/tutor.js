function setDrill(){
  const x=current,d=x.drill;
  $('reading').hidden=!d;
  $('reading').open=false;
  $('guess').value='';$('hint').textContent='';
  if(!d)return;
  $('tryA').textContent='1 · Pin row '+(d.start+2);
  $('tryB').textContent='2 · Show row '+(d.finish+2);
  $('task').textContent=(d.kind==='number'?'Calculate the second value minus the first for ':'Enter the second status for ')+d.field.replaceAll('_',' ')+'. Use both buttons in order. Row numbers include the header.';
}
function moveTo(first){
 const d=current.drill,r=current.rows[first?d.start:d.finish];
 if(!first && pin!==current.rows[d.start]){
   $('hint').textContent='Pin row '+(d.start+2)+' with step 1 before showing the second reading.';
   return;
 }
 pin=current.rows[d.start];selects.forEach((s,i)=>s.value=r[i]);result();
 $('hint').textContent=first?'First case saved. Predict the second value, then select step 2.':'Check the full setting labels and the named field above.';
}
function assess(){
 const d=current.drill,raw=$('guess').value.trim().replaceAll('−','-');
 const say=t=>$('hint').textContent=t;
 if(!shown)return say('No reading is selected. Use step 1 and then step 2 to restore the comparison.');
 if(pin!==current.rows[d.start])return say('Pin row '+(d.start+2)+' with step 1, then show row '+(d.finish+2)+' with step 2.');
 if(shown!==current.rows[d.finish])return say('Show row '+(d.finish+2)+' with step 2 before checking your answer.');
 if(!raw)return say('Enter a response to check your calculation.');
 if(d.kind==='label')return say(raw.toLowerCase()===d.answer.toLowerCase()?'The category matches. Explain the reason for the change.':'Recheck the second row. Use its status label, not its explanation.');
 if(!/^[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:e[+-]?\d+)?$/i.test(raw)||!Number.isFinite(Number(raw)))return say('Enter a number using a decimal point, without a unit or a thousands separator.');
 const a=Number(raw),b=Number(d.answer),tol=Math.min(Math.abs(b)*0.01,0.0000011);
 if(Math.abs(a-b)<=tol)return say('The difference matches. Explain the units and a condition that could change the decision.');
 if(Math.abs(a+b)<=tol)return say('Check the sign. Subtract the first reading from the second.');
 say('Recheck the named measure and rows. Compare unrounded CSV values. Keep up to eight decimal places and do not rescale percentages.');
}
$('tryA').onclick=()=>moveTo(true);$('tryB').onclick=()=>moveTo(false);$('check').onclick=assess;
$('guess').oninput=()=>{$('hint').textContent=''};
$('guess').onkeydown=e=>{if(e.key==='Enter')assess()};
