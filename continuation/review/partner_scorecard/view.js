const el=id=>document.getElementById(id);
const set=(id,s)=>el(id).textContent=s;
const num=x=>x.toLocaleString("en-US");
const fixed=x=>x.toLocaleString("en-US",{minimumFractionDigits:2,maximumFractionDigits:2});
const pct=x=>fixed(x)+"%";
const usd=x=>"$"+num(x);
const label=n=>n==="none"?"No addition":n;
const bounds=(low,high)=>low===high?num(low):num(low)+" to "+num(high);
const delta=(n,fn)=>n===0?"unchanged":fn(Math.abs(n))+(n>0?" more":" less");
const fit=slack=>slack<0?usd(-slack)+" over budget":slack===0?"Exactly on budget":usd(slack)+" under budget";
function setup(first,second) {
  const rows=current();
  const lost=[];
  for(const [id,name] of [["first",first],["second",second]]) {
    const select=el(id);
    select.replaceChildren(...rows.map(r=>new Option(label(r.name),r.name)));
    if(rows.some(r=>r.name===name)) select.value=name;
    else {select.value="none";lost.push(name)}
  }
  set("notice",lost.length?lost.join(" and ")+" unavailable in this window. Affected selections reset to No addition.":"");
}
function current(){return data[el("window").value+el("cut").value]}
function card(id,p,pos) {
  const box=el(id);
  function append(parent,tag,value,cls=""){
    const node=document.createElement(tag);
    if(value!==null)node.textContent=value;
    if(cls)node.className=cls;
    parent.append(node);
    return node;
  }
  box.replaceChildren();
  append(box,"h3",pos+" · "+label(p.name));
  append(box,"div",fit(p.slack),p.slack<0?"flag over":"flag");
  append(box,"strong",num(p.add),"big");
  append(box,"p","additional households without a vehicle");
  const facts=append(box,"dl",null);
  const rows=[
    ["Committed",usd(p.cost)],
    ["Site counts added together",num(p.gross)],
    ["Repeated counts removed",num(p.repeat)],
    ["Additional per $10,000",p.eff===null?"Undefined":fixed(p.eff)],
    ["All households added",num(p.all)],
    ["Final no-vehicle reach",num(p.base+p.add)],
    ["County floor",pct(p.floor)]
  ];
  for(const [key,v] of rows){
    const row=append(facts,"div",null);
    append(row,"dt",key);
    append(row,"dd",v);
  }
  append(box,"div","Final no-vehicle coverage","counties-title");
  const strip=append(box,"div",null,"counties");
  ["Lake","Porter","LaPorte"].forEach((name,i)=>{
    const col=append(strip,"span",name);
    const lane=append(col,"span",null,"lane");
    lane.setAttribute("aria-hidden","true");
    append(lane,"i",null).style.width=p.counties[i]+"%";
    append(col,"strong",pct(p.counties[i]));
  });
}
function render(){
  const rate=Number(el("rate").value);
  const m=calculate(current(),el("first").value,el("second").value,Number(el("budget").value),rate);
  const {a,b,u}=m;
  set("sites",el("window").value==="day"?"All sites are open. No addition keeps only H1, H2 and H3.":"B and H2 are closed. No addition keeps only H1 and H3.");
  const eligible=[a,b].filter(p=>p.slack>=0).length;
  const fitText=["Neither choice fits the budget.","Only the "+(a.slack>=0?"first":"second")+" choice fits the budget.","Both choices fit the budget."][eligible];
  const more=m.delta===0?"the same number of":num(Math.abs(m.delta))+(m.delta>0?" more":" fewer");
  const price=m.costDelta===0?"the same amount":delta(m.costDelta,usd);
  set("summary",fitText+" The second choice adds "+more+" no-vehicle households and costs "+price+" compared with the first.");
  set("baseline","Existing sites already cover "+num(a.base)+" of 18,435 households without a vehicle under these assumptions. Both alternatives start there.");
  card("left",a,"First");
  card("right",b,"Second");
  const shown=r=>label(r.name)+": "+num(r.gross)+" − "+num(r.repeat)+" = "+num(r.add);
  let note="Within each plan, remove repeated no-vehicle counts before comparing cost. "+shown(a)+". "+shown(b)+".";
  if(a.cost&&b.cost){
    const raw=Math.sign(a.gross*b.cost-b.gross*a.cost),correct=Math.sign(a.add*b.cost-b.add*a.cost);
    const name=s=>s===0?"a tie":s>0?"the first plan":"the second plan";
    note+=" Counting repeats gives "+fixed(10000*a.gross/a.cost)+" versus "+fixed(10000*b.gross/b.cost)+" per $10,000. The higher rate goes from "+name(raw)+" to "+name(correct)+".";
    if(raw===correct) note=note.slice(0,note.indexOf(" The higher rate"))+(raw?" The same plan has the higher rate either way.":" Both comparisons tie.");
  } else note+=" A plan with zero commitment has no per-dollar rate.";
  set("within",note);
  [m.left,m.common,m.right].forEach((n,i)=>{
    set(["onlyA","both","onlyB"][i],num(n));
    document.querySelectorAll(".band i")[i].style.width=(u.add?100*n/u.add:0)+"%";
  });
  el("pool").className="callout"+(u.slack<0?" over":"");
  set("pool","Pooling the sites once ("+label(u.name)+") would add "+num(u.add)+" no-vehicle households for "+usd(u.cost)+". "+fit(u.slack)+".");
  set("equation","Shared reach = "+num(a.add)+" + "+num(b.add)+" − "+num(u.add)+" = "+num(m.common)+". This comparison removes the shared households across plans, including overlap between different sites.");
  set("participants","Assumed participation at "+rate+"% gives "+num(m.x)+" in the first plan and "+num(m.y)+" in the second. Each count rounds down.");
  set("shared",bounds(m.low,m.high));
  set("extra",bounds(m.newLow,m.newHigh));
  set("explain","At least "+num(m.low)+" must overlap because only "+num(u.add)+" households are in either additional catchment. At most "+num(m.high)+" can overlap, limited by the smaller participating group and the "+num(m.common)+" households in shared reach. Subtract those limits from "+num(m.y)+" to bound the second plan’s unique participants.");
}
function example(windowName,cut,budget,a,b,rate){
  el("window").value=windowName;
  el("cut").value=cut;
  el("budget").value=budget;
  el("rate").value=rate;
  setup(a,b);
  render();
}
for(let i=0;i<=100;i+=5)el("rate").add(new Option(i+"%",String(i)));
for(const id of ["window","cut","budget","first","second","rate"]){
  el(id).addEventListener("change",()=>{
    if(id==="window"||id==="cut")setup(el("first").value,el("second").value);
    else set("notice","");
    render();
  });
}
el("swap").onclick=()=>{setup(el("second").value,el("first").value);render()};
el("equity").onclick=()=>example("day",30,90000,"A+C","A+E",50);
el("closure").onclick=()=>example("evening",30,90000,"A+C","C+D",50);
el("reset").onclick=()=>example("day",30,90000,"B+C","A+C",50);
el("reset").onclick();
