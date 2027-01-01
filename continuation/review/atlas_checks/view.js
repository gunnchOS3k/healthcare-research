const el=id=>document.getElementById(id);
const set=(id,text)=>el(id).textContent=text;
const pretty=x=>x.toLocaleString("en-US");
const pct=x=>x.toFixed(2)+"%";
const title=r=>r.county+" "+r.name;
const shortName={point_joint:"Original",lower_joint:"Lower",upper_joint:"Higher",point_device:"No device",point_broadband:"No broadband"};
const total=(seq,f)=>seq.reduce((n,r)=>n+r[f],0);
const chooser=el("tract");
for(const r of data.rows.slice().sort((a,b)=>a.county.localeCompare(b.county)||Number(a.name)-Number(b.name))){
  chooser.add(new Option(title(r)+(r.n?"":" · zero"),r.id));
}
let state=null,zoomed=false;
function make(parent,tag,text,cls="") {
  const node=document.createElement(tag);
  if(text!==null)node.textContent=text;
  if(cls)node.className=cls;
  parent.append(node);
  return node;
}
function detail(container,k,v){
  const line=make(container,"div",null);
  make(line,"dt",k);
  make(line,"dd",v);
}
function selected(r){return state.selected.includes(r)}
function original(r){return state.reference.includes(r)}
function status(r){
  if(!r.n)return "Zero household estimate";
  if(state.gaps.length)return original(r)?"Original list":"No feasible comparison";
  return selected(r)?(original(r)?"Both lists":"New to comparison"):(original(r)?"Original only":"Outside both lists");
}
function draw(r){
  const map=el("map");
  map.replaceChildren();
  function svg(tag,attrs,text){
    const n=document.createElementNS("http://www.w3.org/2000/svg",tag);
    for(const [key,value] of Object.entries(attrs))n.setAttribute(key,value);
    if(text)n.textContent=text;
    map.append(n);
    return n;
  }
  const cx=zoomed?r.lon:-87.045, cy=zoomed?r.lat:41.505;
  const yscale=zoomed?3460:725;
  const xscale=yscale*Math.cos(cy*Math.PI/180);
  const loc=p=>[346+(p.lon-cx)*xscale,224-(p.lat-cy)*yscale];
  const inside=([x,y])=>x>=73&&x<=618&&y>=24&&y<=422;
  const tick=zoomed?.04:.2;
  for(let j=-2;j<=2;j++){
    const lat=cy+j*tick/2,lon=cx+j*tick;
    const [x,y]=loc({lat,lon});
    svg("line",{x1:68,y1:y,x2:624,y2:y,stroke:"#c3d7d2"});
    svg("text",{x:64,y:y+6,"text-anchor":"end"},lat.toFixed(2)+"°");
    svg("line",{x1:x,y1:25,x2:x,y2:420,stroke:"#c3d7d2"});
    svg("text",{x:x,y:453,"text-anchor":"middle"},Math.abs(lon).toFixed(2)+"°");
  }
  svg("text",{x:346,y:482,"text-anchor":"middle"},"Longitude west");
  svg("text",{x:8,y:20},"Latitude north");
  const priority=p=>selected(p)||original(p)?1:0;
  let visible=0;
  for(const p of data.rows.slice().sort((a,b)=>priority(a)-priority(b))){
    const [x,y]=loc(p);
    if(!inside([x,y]))continue;
    visible++;
    const focus=selected(p),base=original(p);
    let mark;
    if(!p.n)mark=svg("path",{d:"M-5 -5L5 5M-5 5L5 -5",stroke:"#465965","stroke-width":2});
    else if(base&&!focus)mark=svg("path",{d:"M0 -8L8 0L0 8L-8 0Z",stroke:"#96391f",fill:"white","stroke-width":3});
    else if(!base&&focus)mark=svg("path",{d:"M0 -10L9 7L-9 7Z",fill:"#05655e",stroke:"white","stroke-width":1});
    else mark=svg("circle",{r:focus?7:3.6,fill:focus?"#112d42":"#809398",stroke:"white","stroke-width":1});
    mark.setAttribute("transform","translate("+x+" "+y+")");
    mark.setAttribute("class","mark");
    const hint=document.createElementNS("http://www.w3.org/2000/svg","title");
    hint.textContent=title(p)+" · "+status(p);
    mark.append(hint);
    mark.addEventListener("click",()=>{chooser.value=p.id;show()});
  }
  const [x,y]=loc(r);
  svg("circle",{cx:x,cy:y,r:13,stroke:"#a24f0c",fill:"none","stroke-width":3,"pointer-events":"none"});
  set("mapNote",(zoomed?"Close view. ":"Full region. ")+visible+" points visible. Inspecting "+title(r)+". Dots can overlap. Use the county and tract selector for every point. Positions use longitude scaled by the cosine of the center latitude.");
}
function show(){
  const r=data.rows.find(p=>p.id===chooser.value);
  draw(r);
  const box=el("facts");
  box.replaceChildren();
  const reason=r.n>0&&r.n<state.t?" · Below household threshold":"";
  set("focusInfo",title(r)+" · "+status(r)+reason+" · "+r.id);
  detail(box,"Latitude, longitude",r.lat.toFixed(4)+", "+r.lon.toFixed(4));
  detail(box,"Households ± margin",pretty(r.n)+" ± "+pretty(r.m));
  if(!r.n){
    set("warning","Zero estimated households. No rates or ranks are assigned. This estimate cannot establish that nobody lives here.");
    return;
  }
  const v=r.values, ranks=r.rank;
  detail(box,"No broadband",pretty(r.b)+" of "+pretty(r.n));
  detail(box,"Rate ± margin in points",pct(v.point_broadband)+" ± "+r.bm.toFixed(2));
  detail(box,"No device",pretty(r.d)+" of "+pretty(r.n));
  detail(box,"Rate ± margin in points",pct(v.point_device)+" ± "+r.dm.toFixed(2));
  detail(box,"Original score",v.point_joint.toFixed(3));
  detail(box,"Rank at lower / point / higher",[ranks.lower_joint,ranks.point_joint,ranks.upper_joint].join(" / "));
  const rule=state.rule;
  detail(box,shortName[rule]+" rule · value",rule.endsWith("joint")?v[rule].toFixed(3):pct(v[rule]));
  detail(box,"Rule rank before filters",ranks[rule]+" of 201");
  const ties=data.rows.filter(p=>p.n&&p.values[rule]===v[rule]).length;
  set("warning","At fixed counts the two tables allow "+pretty(Math.max(0,r.b+r.d-r.n))+" to "+pretty(Math.min(r.b,r.d))+
      " households with both gaps. "+(ties>1?ties+" tracts tie on this rule. Full geographic ID breaks ties. ":"")+
      "Margins apply separately. A lower rank number means a higher score.");
}
function panel(id,name,list,isCurrent){
  const parent=el(id);
  parent.replaceChildren();
  make(parent,"h3",name);
  if(!list.length){
    make(parent,"p","No feasible comparison list. "+state.gaps.join(". ")+".","note warn");
    return;
  }
  make(parent,"p",counties.map(c=>c+" "+list.filter(r=>r.county===c).length).join(" · "),"statline");
  const group=make(parent,"div",null,"chosen");
  for(const r of list){
    const added=isCurrent&&!original(r);
    const lost=!isCurrent&&state.selected.length&&!selected(r);
    const b=make(group,"button",title(r)+(added?" · new":lost?" · out":""),added?"new":lost?"lost":"");
    b.type="button";
    b.onclick=()=>{chooser.value=r.id;show();el("focus").focus()};
  }
  make(parent,"p",pretty(total(list,"n"))+" households · "+pretty(total(list,"b"))+" without broadband · "+pretty(total(list,"d"))+" without a device.");
}
function render(){
  const input=el("threshold");
  const t=input.valueAsNumber;
  const valid=input.validity.valid&&Number.isInteger(t)&&t>=1&&t<=3173;
  input.setAttribute("aria-invalid",String(!valid));
  for(const id of ["panels","lists","diagnostic","status"])el(id).hidden=!valid;
  set("notice",valid?"":"Enter a whole minimum from 1 to 3,173 or use Reset comparison.");
  if(!valid){state=null;el("next").disabled=true;set("status","");return}
  state=compareAtlas(data,t,Number(el("floor").value),el("rule").value);
  const {eligible,selected:chosen,retained,gaps,stop,next,removed,omitted,rule}=state;
  el("next").disabled=!chosen.length;
  el("next").textContent=next?(next===stop?"Show first infeasible minimum":"Next list change")+" · "+pretty(next):"Next list change";
  el("status").className=gaps.length?"note warn":"note";
  set("status",gaps.length?"No feasible list. "+gaps.join(". ")+". Reduce a minimum to try again.":
    eligible.length+" tracts qualify. "+retained+" of 10 original choices remain. "+
    (next===stop?"The list stays unchanged up to the feasibility limit.":"The first larger minimum changing membership is "+pretty(next)+" households.")+
    (rule==="point_joint"?"":" Only the comparison ranking changes. Counts stay at the original estimates."));
  set("thresholdNote",omitted.length+" populated tracts excluded at this minimum. The ten places first become infeasible at "+pretty(stop)+" households with the current county minimum. Excluded point totals follow.");
  const stats=el("removed");
  stats.replaceChildren();
  ["Households","No broadband","No device"].forEach((label,i)=>make(make(stats,"div",label),"strong",pretty(removed[i])));
  const details=el("counties");details.replaceChildren();
  for(const c of counties){
    const num=pool=>pool.filter(r=>r.n&&r.county===c).length;
    detail(details,c+" · "+num(eligible)+" of "+num(data.rows)+" eligible",chosen.length?num(chosen)+" places":"No list");
  }
  panel("base","Original ten",state.reference,false);
  panel("now",shortName[rule]+" rule with current filters",chosen,true);
  show();
}
function reset(){
  el("rule").value="point_joint";
  el("floor").value="0";
  el("threshold").value=1;
  chooser.value="1400000US18091042602";
  zoomed=false;
  render();
}
chooser.onchange=show;
el("rule").onchange=render;
el("floor").onchange=render;
el("threshold").oninput=render;
el("small").onclick=()=>{el("threshold").value=500;render()};
el("next").onclick=()=>{el("threshold").value=state.next;render()};
el("reset").onclick=reset;
el("zoom").onclick=()=>{zoomed=true;show()};
el("home").onclick=()=>{zoomed=false;show()};
reset();
