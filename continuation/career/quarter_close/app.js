"use strict";
(() => {
const data = @@CASE@@;
const get = id => document.getElementById(id);
const fmt = new Intl.NumberFormat("en-US",{style:"currency",currency:"USD",maximumFractionDigits:0});
const money = n => fmt.format(n);
const fieldNames = {
  posted:"Local posted", open:"Open reservations", pending:"Pending additions",
  gap:"Absolute differences", headroom:"Your headroom"
};
const titles = ["First review","Second review","Quarter close","Revised close"];
const descriptions = [
  "Four grants have started. A proposed release still awaits its final document. Use only evidence received by today.",
  "The controller has issued another cumulative statement. Compare project by project and check for repeated records.",
  "Use the information available at the end of day 90. A vendor estimate is still open. Consider what price would change your answer.",
  "Keep day 90 as the period end. Rebuild that same close with documents received through day 96. Your earlier recommendation stays on record."
];
const explanations = [
  "C02 protects $1,800. G02 is only a proposed $2,700 release. Using it now would exaggerate the available balance.",
  "The controller shows $1,400 too much on B and $1,400 too little on C. Those differences cancel in the total. F10 and F11 carry the same C04 invoice. Ask for a corrected statement before referral.",
  "The new statement puts C04 on C. The B02 credit frees $900. E03 is a $2,100 estimate. Above a final E price of $2,500 the original request would no longer fit.",
  "E04 replaces $2,100 with $3,800 for the prior period. E05 moves $16,400 from open to posted. B04 belongs to day 92, outside the quarter. Escalate any shortfall on an already binding commitment."
];
const routes = {review:"Hold for controller review",funds:"Hold for funding or repricing",forward:"Forward for a separate decision"};
const kinds = {estimate_add:"Pending addition",estimate_release:"Tentative return",invoice:"Invoice",
  credit:"Credit",expand:"Final addition",release:"Final release"};
const columns = {posted:"Local posted",statement:"Controller posted",open:"Open reservations",
  pending_add:"Pending additions",pending_return:"Tentative returns"};
function element(tag,text,style) {
  const x=document.createElement(tag);
  if(text!==undefined)x.textContent=text;
  if(style)x.className=style;
  return x;
}
function set(id,text){get(id).textContent=text}
function focusAt(id) {
  const target=get(id);
  target.focus({preventScroll:true});
  target.scrollIntoView({block:"start"});
}
function route(answer,amount){
  return answer.gap ? "review" : (amount>answer.headroom ? "funds" : "forward");
}
function calculate(stage){
  const a={posted:0,open:0,pending:0,gap:0};
  if(stage.lines.map(x=>x.id).join("")!=="BCEG")throw Error("Incomplete accounts");
  for(const r of stage.lines){
    const posted=r.invoice_total-r.credits;
    const left=r.opening+r.expansions-r.releases-r.invoice_total;
    if(posted!==r.posted || left!==r.open || posted+left!==r.exposure ||
       r.statement-posted!==r.difference)throw Error("Account mismatch");
    a.posted+=posted;
    a.open+=left;
    a.pending+=r.pending_add;
    a.gap+=Math.abs(r.statement-posted);
  }
  a.headroom=data.limit-a.posted-a.open-a.pending;
  a.route=route(a,data.quote);
  if(!Object.keys(a).every(k=>a[k]===stage.answer[k]))throw Error("Frozen totals differ");
  return a;
}
let solutions;
try {
  if(data.stages.length!==4 || data.limit!==130000 || data.quote!==2500)throw Error("Case mismatch");
  solutions=data.stages.map(calculate);
}catch(e){get("fatal").hidden=false;return}
const initial = () => data.stages.map(()=>({attempts:[],draft:{},request:String(data.quote)}));
let memory=initial(), current=0;
const numeric=Object.keys(fieldNames);
function parseMoney(value,minimum,maximum){
  const raw=value.trim();
  if(!/^-?\$?(?:\d+|\d{1,3}(?:,\d{3})+)$/.test(raw))return null;
  if(minimum>=0&&raw.startsWith("-"))return null;
  const n=Number(raw.replace(/[$,]/g,""));
  return Number.isSafeInteger(n)&&n>=minimum&&n<=maximum?n:null;
}
function readValue(name){
  return parseMoney(get(name).value,name==="headroom"?-2*data.limit:0,
                    name==="gap"?2*data.limit:data.limit);
}
function updateSubtotal() {
  const parts=["posted","open","pending"].map(readValue);
  const ready=!parts.includes(null);
  const estimate=ready ? data.limit-parts[0]-parts[1]-parts[2] : null;
  set("estimate",ready ? [data.limit,...parts].map(money).join(" − ")+" = "+money(estimate)
                        : "Enter posted, open and pending.");
  get("copy").disabled=!ready;
  return estimate;
}
function clearProblem(){
  get("problem").hidden=true;
  set("problem","");
  get("work").querySelectorAll("[aria-invalid]").forEach(x=>x.removeAttribute("aria-invalid"));
}
function collect(){
  const draft={};
  numeric.forEach(k=>draft[k]=get(k).value);
  draft.route=get("work").elements.route.value;
  memory[current].draft=draft;
  memory[current].request=get("size").value;
}
function populate(){
  const record=memory[current];
  for(const k of numeric)get(k).value=record.draft[k]||"";
  get("work").elements.route.forEach(r=>r.checked=r.value===record.draft.route);
  get("size").value=record.request;
  updateSubtotal();
  clearProblem();
}
function fail(input,reason){
  set("problem",reason);
  get("problem").hidden=false;
  input.setAttribute("aria-invalid","true");
  input.focus();
}
function steps(){
  const nav=get("steps");
  nav.replaceChildren();
  titles.forEach((label,i)=>{
    const lock=i!==0&&!memory[i-1].attempts.length;
    const b=element("button");
    b.type="button";
    b.id="step"+i;
    b.disabled=lock;
    const number=element("b",String(i+1));
    const status=lock?"Locked":memory[i].attempts.length?"Checked":i===current?"In progress":"Available";
    const body=element("span",label);
    body.append(element("small",status));
    b.append(number,body);
    if(i===current)b.setAttribute("aria-current","step");
    b.addEventListener("click",()=>go(i));
    nav.append(b);
  });
}
function accounts(stage){
  const table=element("table");
  table.setAttribute("aria-label","Project balances in whole dollars");
  const row=table.createTHead().insertRow();
  for(const title of ["ID",...Object.values(columns)]){
    const th=element("th",title); th.scope="col"; row.append(th);
  }
  const body=table.createTBody();
  get("cards").replaceChildren();
  get("lines").replaceChildren();
  for(const line of stage.lines){
    const tr=body.insertRow();
    const id=element("th",line.id); id.scope="row"; tr.append(id);
    const card=element("section",undefined,"account");
    const dl=element("dl");
    card.append(element("h4","Project "+line.id),dl);
    for(const [field,label] of Object.entries(columns)){
      tr.insertCell().textContent=money(line[field]);
      const group=element("div");
      group.append(element("dt",label),element("dd",money(line[field])));
      dl.append(group);
    }
    get("cards").append(card);
    const trace=element("section",undefined,"line");
    trace.append(element("h4","Project "+line.id),
      element("p","Opening "+money(line.opening)+" · Invoices "+money(line.invoice_total)+
              " · Credits "+money(line.credits)+" · Additions "+money(line.expansions)+
              " · Returns "+money(line.releases)),
      element("p","Controller note — "+line.note+".","small"));
    get("lines").append(trace);
  }
  get("table").replaceChildren(table);
  get("quick").replaceChildren();
  for(const [name, title] of Object.entries(columns)){
    const row=element("p");
    row.append(element("strong",title),element("br"),
               document.createTextNode(stage.lines.map(r=>money(r[name])).join(" · ")));
    get("quick").append(row);
  }
  set("newTitle","New records ("+stage.news.length+")");
  get("events").replaceChildren();
  for(const r of stage.news){
    const line=element("li"), heading=element("div",undefined,"rowtop"), dates=element("div",undefined,"datepair");
    heading.append(element("span",r.feed+" · "+r.event+" · "+kinds[r.kind]),
                   element("span",money(Number(r.dollars))));
    dates.append(element("span","Effective day "+r.effective,"cut"),
                 element("span","Received day "+r.received,"received"));
    line.append(heading,element("p",r.source_note+(r.ref?" · Refers to "+r.ref:"")),dates);
    get("events").append(line);
  }
}
function trial(){
  const amount=parseMoney(get("size").value,1,data.limit);
  const box=get("compare");
  box.replaceChildren();
  box.className="";
  get("sizeError").hidden=amount!==null;
  get("size").setAttribute("aria-invalid",String(amount===null));
  if(amount===null){
    set("sizeError","Enter a whole dollar amount from $1 to $130,000.");
    return;
  }
  const a=solutions[current], action=route(a,amount), left=a.headroom-amount;
  const explanation=a.gap ? "A project discrepancy blocks referral at every request size."
    : "The referral limit is "+money(a.headroom)+". One dollar more requires a funding hold.";
  box.className=action==="forward"?"pass":"hold";
  box.append(element("strong",routes[action]),element("p",money(a.headroom)+" − "+money(amount)+" = "+
             money(left)+(left<0?" · Shortfall":" · Remaining")),element("p",explanation));
}
function attemptText(attempt){
  return "Posted "+money(attempt.posted)+" · Open "+money(attempt.open)+" · Pending "+
    money(attempt.pending)+" · Differences "+money(attempt.gap)+" · Headroom "+
    money(attempt.headroom)+". "+routes[attempt.route]+".";
}
function feedback(){
  const history=memory[current].attempts;
  get("review").hidden=!history.length;
  if(!history.length){
    for(const id of ["history","corrections","compare","attemptNo","feedback","why","verdict"])get(id).replaceChildren();
    return;
  }
  const a=solutions[current], last=history[history.length-1];
  const amountMatches=numeric.filter(k=>last[k]===a[k]).length;
  set("attemptNo","Report "+(current+1)+" · Last checked attempt "+history.length);
  set("feedback",last.route===a.route?"Recommendation matches":"Reconsider your recommendation");
  set("verdict",routes[a.route]+". "+money(a.headroom)+" available before the request. "+
    money(Math.abs(a.headroom-data.quote))+(a.headroom<data.quote?" short.":" remaining."));
  set("why",explanations[current]);
  const rows=get("corrections");
  rows.replaceChildren(element("strong",amountMatches+" of 5 calculations match"));
  for(const key of numeric){
    const ok=last[key]===a[key];
    rows.append(element("p",fieldNames[key]+" · "+(ok?"Matches "+money(a[key]):
                "Entered "+money(last[key])+" · Expected "+money(a[key])),ok?"pass":"hold"));
  }
  const old=get("history");
  old.replaceChildren(element("h4","Your first check"),element("p",attemptText(history[0])));
  if(history.length>1)old.append(element("h4","Your last check"),element("p",attemptText(last)));
  set("next",current===3?"Compare four decisions":"Next report →");
  set("nextHint",current===3?"Your first choices remain available for review.":
    "Your first check stays on this page when you move ahead.");
  trial();
}
function recap(){
  const section=get("recap");
  section.hidden=current!==3||!memory.every(x=>x.attempts.length);
  get("choices").replaceChildren();
  set("defense","");
  if(section.hidden)return;
  memory.forEach((m,i)=>{
    const first=m.attempts[0], ref=solutions[i], view=data.stages[i];
    const ok=first.route===ref.route && numeric.every(k=>first[k]===ref[k]);
    const item=element("section",undefined,"reviewLine "+(ok?"pass":"hold"));
    item.append(element("h4",titles[i]),element("p","Period "+view.report+" · Known "+view.received),
      element("p","First answer · "+money(first.headroom)+" · "+routes[first.route]),
      element("p","Verified · "+money(ref.headroom)+" · "+routes[ref.route]),
      element("strong",ok?"All checks match":"Review your first check"));
    get("choices").append(item);
  });
  set("defense","The same period changes from "+money(solutions[2].headroom-data.quote)+
    " remaining to a "+money(data.quote-solutions[3].headroom)+
    " shortfall if the request had become binding. No actual commitment was made.");
}
function display(){
  const s=data.stages[current];
  set("report",titles[current]);
  set("round","Report "+(current+1)+" of 4");
  set("period","Day "+s.report);
  set("known","Day "+s.received);
  set("lead",descriptions[current]);
  get("prior").hidden=!current;
  if(current){
    const prior=memory[current-1].attempts[0], prev=data.stages[current-1];
    set("prior","Your first check with records through day "+prev.received+" · "+
      money(prior.headroom)+" headroom · "+routes[prior.route]+".");
  }else set("prior","");
  steps();
  accounts(s);
  get("news").open=true;
  get("sourceDetail").open=false;
  get("reference").open=false;
  populate();
  feedback();
  recap();
}
function go(i){
  if(i<0||i>3||(i&&!memory[i-1].attempts.length))return;
  collect();
  current=i;
  display();
  focusAt("report");
}
function check(event){
  event.preventDefault();
  clearProblem();
  const response={};
  for(const k of numeric){
    const v=readValue(k);
    if(v===null){
      const limits=k==="gap"?"0 to 260,000":k==="headroom"?"−260,000 to 130,000":"0 to 130,000";
      return fail(get(k),"Check "+fieldNames[k].toLowerCase()+". Enter whole dollars from "+limits+".");
    }
    response[k]=v;
  }
  response.route=get("work").elements.route.value;
  if(!Object.hasOwn(routes,response.route))return fail(get("work").elements.route[0],"Choose one recommendation.");
  collect();
  memory[current].attempts.push(Object.freeze(response));
  steps();
  feedback();
  recap();
  focusAt("feedback");
}
function restartPrompt(show){
  get("confirm").hidden=!show;
  get("restart").setAttribute("aria-expanded",String(show));
}
function reset(){
  memory=initial();
  current=0;
  restartPrompt(false);
  display();
}
for(const k of numeric){
  const container=element("div"), input=element("input");
  input.type="text";
  input.id=k;
  input.maxLength=12;
  input.autocomplete="off";
  input.spellcheck=false;
  input.inputMode=k==="headroom"?"text":"numeric";
  input.setAttribute("aria-describedby","guide problem");
  const label=element("label",fieldNames[k]); label.htmlFor=k;
  container.append(label,input);
  get(k==="headroom"?"answerField":"fields").append(container);
}
get("work").addEventListener("submit",check);
get("work").addEventListener("input",()=>{clearProblem();updateSubtotal()});
get("copy").addEventListener("click",()=>{
  const total=updateSubtotal();
  if(total!==null){get("headroom").value=String(total);clearProblem();get("headroom").focus()}
});
get("size").addEventListener("input",trial);
for(const [id,delta] of [["limit",0],["over",1],["original",null]]){
  get(id).addEventListener("click",()=>{
    get("size").value=String(delta===null?data.quote:solutions[current].headroom+delta);
    trial();
  });
}
get("retry").addEventListener("click",()=>{
  memory[current].draft={};
  memory[current].request=get("size").value;
  populate();
  focusAt("posted");
});
get("next").addEventListener("click",()=>current<3?go(current+1):focusAt("summary"));
get("restart").addEventListener("click",()=>{restartPrompt(true);get("keep").focus()});
get("keep").addEventListener("click",()=>{restartPrompt(false);get("restart").focus()});
get("clear").addEventListener("click",()=>{reset();focusAt("report")});
window.addEventListener("pagehide",reset);
window.addEventListener("pageshow",event=>{if(event.persisted)reset()});
reset();
get("app").hidden=false;
})();
