const $ = id => document.getElementById(id)
const all = [...DATA.projects,...DATA.papers]
const index = new Map(all.map(p=>[p.id,p]))
const starter = DATA.projects.filter(p=>p.priority).sort((a,b)=>a.priority-b.priority)
const prompts = [
  "Choose between a staffed bay and an intake station. See when the answer changes.",
  "Compare manual coordination, a subscription and a purchase in the investment calculator.",
  "Check whether the apparent relationship between overtime and exits survives a unit-by-unit comparison.",
  "Decide which checklist improves completeness without adding too much work.",
  "Choose how often to review an incomplete stream of synthetic motion data.",
  "Read public Census estimates and identify what they cannot tell you about reaching care.",
  ...DATA.manifest.slice(6).map(c=>labs[c.project].prompt)
]
const stages = ["Interested","1 · Explored","2 · Explained","3 · Reproduced","4 · Rebuilt with guidance","5 · Rebuilt independently","6 · Extended","7 · Designed and defended"]
const titles = {limits:"Sensor limitations",README:"Project setup and data dictionary",memo:"Executive decision memo",learn:"Step-by-step learning guide",challenge:"Independent rebuild assignment",answers:"Worked answers and troubleshooting",practice:"Additional practice",protocol:"Original protocol","A05-protocol":"Original protocol"}
const protocols = {}
const labGroups=["basics","advanced","third"]
for (const c of DATA.manifest) {
  titles[c.draft]=c.draft+(c.draft==="QI01"?" · Working draft for the G20 case study":" · Working manuscript")
  protocols[c.series_entry]=[c.project,c.draft]
  const b=document.createElement("button")
  b.dataset.open=c.project;b.textContent=labs[c.project].short
  $(labGroups[Math.floor((+index.get(c.project).priority-1)/6)]).append(b)
}
for (const [i,id] of labGroups.entries()){
  const range=[6*i+1,6*i+6].map(n=>String(n).padStart(2,"0")).join("-")
  const button=document.createElement("button")
  button.className="practice"
  button.textContent="Practice ZIP ↓"
  button.title="All six assignments and inputs without solutions"
  button.setAttribute("aria-label","Download practice files for labs "+range+" without solutions")
  button.onclick=()=>download("Healthcare-"+range+".zip",Uint8Array.from(atob(DATA.practice[i]),c=>c.charCodeAt(0)),"application/zip")
  $(id).append(button)
}
const storageKey="healthcareResearch.entries.v1"
let entries={}, persisted=true, page="start", selected=null, dirty=false
const statusOf = p=>p.technical_status||p.manuscript_status
const groupOf = p=>p.program||p.series
function validate(value){
  if(!value||Array.isArray(value)||typeof value!=="object") throw Error("Invalid notebook")
  for(const [id,v] of Object.entries(value)){
    if(!index.has(id)||!v||typeof v.note!=="string"||v.note.length>12000||!stages.includes(v.stage))throw Error("Invalid record")
  }
  return Object.fromEntries(Object.entries(value).map(([id,v])=>[id,{stage:v.stage,note:v.note}]))
}
try{entries=validate(JSON.parse(localStorage.getItem(storageKey)||"{}"))}catch{persisted=false}
function count(){$("savedCount").textContent=Object.keys(entries).length}
function persist(){
  try{localStorage.setItem(storageKey,JSON.stringify(entries));persisted=true}catch{persisted=false}
  count()
  if(page==="book") showBook()
  else if(page==="start") starters()
  else filter()
  return persisted?"Saved on this device.":"Temporary session only. Export your notebook before closing."
}
function chart(){
  const pick=name=>document.querySelector('input[name="'+name+'"]:checked').value
  const f=DATA.flow.find(x=>x.demand===pick("demand") && +x.stay_scale===+pick("mix"))
  const vals=["current","intake","bay"].map(k=>+f[k+"_total_min"])
  const labels=["Current setup","+ Intake station","+ Staffed bay"]
  const max=10*Math.ceil(Math.max(...vals)/10)
  $("plot").innerHTML=vals.map((v,i)=>'<div class="bar"><span>'+labels[i]+'</span><div class="track"><div style="width:'+100*v/max+'%"></div></div><strong>'+v.toFixed(2)+'</strong></div>').join("")
  const bay=+f.difference_min<0
  const wins=bay?f.better_days:f.worse_days
  $("takeaway").innerHTML="<strong>"+(bay?"The bay":"The intake station")+" saves "+Math.abs(+f.difference_min).toFixed(2)+" more minutes per visit</strong> than the other addition.<small>It wins on "+wins+" of "+f.days+" paired days. Staffing costs and patient outcomes are outside this model.</small>"
}
function row(p,subtitle,badge){
  const b=document.createElement("button")
  b.className="row"
  b.dataset.open=p.id
  b.innerHTML='<span class="ident"></span><span class="name"><b></b><span class="muted"></span></span><span class="tag"></span><span class="arrow" aria-hidden="true">→</span>'
  const get=sel=>b.querySelector(sel)
  get(".ident").textContent=p.id
  get("b").textContent=p.title
  get(".muted").textContent=subtitle||groupOf(p)
  get(".tag").textContent=badge||((entries[p.id]?"✓ ":"")+statusOf(p))
  if(p.priority||protocols[p.id])get(".tag").classList.add("active")
  return b
}
function starters(){$("starters").replaceChildren(...starter.map((p,i)=>row(p,prompts[i])))}
function showBook(){
  const list=Object.entries(entries).map(([id,v])=>row(index.get(id),v.note.slice(0,150)||"Open to record your next step.",v.stage))
  $("mine").replaceChildren(...list)
  $("shortlist").disabled=!list.length
  if(!list.length)$("mine").textContent="Open any project or manuscript and choose “Save to notebook” to start a shortlist."
  $("notice").textContent=persisted?"":"Browser storage is unavailable. Export before closing."
}
function filter(){
  const query=$("search").value.trim().toLowerCase()
  const list=DATA[page].filter(p=>(!$("group").value||groupOf(p)===$("group").value)&&
    (!$("status").value||statusOf(p)===$("status").value)&&
    [p.id,p.title,p.description,p.question,p.project_ids,p.artifact,p.flagship,groupOf(p),p.proposed_authors].join(" ").toLowerCase().includes(query))
  $("results").replaceChildren(...list.map(p=>row(p,p.question)))
  $("matches").textContent=list.length+" of "+DATA[page].length+(list.length?" shown":" shown. Clear the search or change filters.")
}
function show(next){
  page=next
  document.querySelectorAll("nav button").forEach(b=>{
    if(b.dataset.page===next)b.setAttribute("aria-current","page")
    else b.removeAttribute("aria-current")
  })
  $("start").hidden=next!=="start"
  $("book").hidden=next!=="book"
  $("catalog").hidden=["start","book"].includes(next)
  if(next==="book")showBook()
  else if(next==="start")starters()
  else{
    const projects=next==="projects"
    $("heading").textContent=projects?"Project library":"Manuscript ideas"
    $("category").textContent=projects?"120 projects · 24 programs":"50 proposals · 7 series"
    $("hint").textContent=projects?"Choose a decision you would enjoy explaining. Eighteen labs include interactive experiments, learning guides and independent assignments. The other 102 projects are plans.":"Seventeen entries have working drafts. G20 also includes the QI01 case study. All eighteen drafts are unreviewed. Proposed authors are Jordan A. McGee and Edmund Gunn, Jr."
    $("search").value=""
    for(const [id,func,title] of [["group",groupOf,projects?"All programs":"All series"],["status",statusOf,"All stages"]]){
      $(id).replaceChildren(new Option(title,""),...[...new Set(DATA[next].map(func))].map(v=>new Option(v,v)))
    }
    filter()
  }
  window.scrollTo(0,0)
}
function safeToLeave(){return !dirty||confirm("Discard your unsaved changes?")}
function addGuide(project,file,expanded){
  const block=document.createElement("details")
  block.dataset.doc=project+"/"+file
  const head=document.createElement("summary")
  head.textContent=titles[file]||file
  block.append(head)
  const body=document.createElement("div")
  body.innerHTML=DATA.guides[project][file]
  const print=document.createElement("button")
  print.className="print text"
  print.textContent="Print or save this section"
  print.onclick=()=>{
    const article=document.createElement("article")
    article.id="printcopy"
    article.innerHTML=body.innerHTML
    document.body.append(article)
    window.print()
    article.remove()
  }
  block.append(print,body)
  block.open=expanded
  $("details").append(block)
}
function openCase(id,write=false){
  if(!safeToLeave())return
  selected=id
  dirty=false
  const p=index.get(id),saved=entries[id]
  $("code").textContent=id+"   /   "+statusOf(p)
  $("itemName").textContent=p.title
  $("question").textContent=p.question
  $("note").value=saved?.note||""
  $("level").value=saved?.stage||stages[0]
  $("feedback").textContent=persisted?"":"Temporary session. Export your notes before closing."
  $("remove").hidden=!saved
  $("details").replaceChildren()
  const project=!!p.program
  const d=DATA.designs.find(r=>r.id===id)
  const fields=project?(p.priority?[]:[["Proposed output",p.artifact],["Program",p.program]]):
    [[id==="G20"?"Proposed authors for QI01":"Proposed authors",p.proposed_authors],["Proposed design",d.design],["Evidence needed",d.data_needed],["Main limitation",d.main_threat],["Check for overlap",d.overlap_ids.replaceAll("|",", ")]]
  for(const [label,val] of fields){
    if(!val)continue
    const line=document.createElement("p"),strong=document.createElement("strong")
    strong.textContent=label+" · "
    line.append(strong,val)
    $("details").append(line)
  }
  if(DATA.guides[id])caseRoom(id,write?"journal":null)
  else if(protocols[id]){
    if(id==="G20"){
      const sub=document.createElement("p")
      sub.textContent="G20 is still a proposal. QI01 below is its worked checklist study. A cross-project reproduction with independent reviewers remains future work."
      $("details").append(sub)
    }
    caseRoom(...protocols[id])
  }
  const sources=DATA.sources.filter(r=>r.project_id===(project?id:protocols[id]?.[0]))
  if(sources.length){
    const panel=document.createElement("details")
    panel.innerHTML="<summary>Reading and evidence limits</summary><p>External sources open online. These starting points still need a full literature and corrections review.</p>"
    for(const source of sources){
      const part=document.createElement("div")
      part.className="source"
      const title=document.createElement("a")
      title.href=source.url;title.textContent=source.title+" ↗";title.target="_blank";title.rel="noreferrer"
      const blurb=document.createElement("p")
      blurb.textContent=source.scope+" "+source.limitations
      const access=document.createElement("span")
      access.className="muted";access.textContent=source.verification
      part.append(title,blurb,access);panel.append(part)
    }
    $("details").append(panel)
  }
  $("related").replaceChildren()
  const links=project?DATA.papers.filter(r=>r.project_ids.split("|").includes(id)):p.project_ids.split("|").map(pid=>index.get(pid))
  if(links.length){
    const h=document.createElement("h3")
    h.textContent=project?"Manuscript connections":"Related projects"
    $("related").append(h)
    links.forEach(r=>{
      const b=document.createElement("button")
      b.dataset.open=r.id;b.textContent=r.id+" · "+r.title
      $("related").append(b)
    })
  }
  if(!$("item").open)$("item").showModal()
  $("item").scrollTop=0
  if(write){$("note").value=saved?.note||"My choice is …\nThe comparison that supports it is …\nI would change my recommendation if …";$("note").focus()}
  else {
    $("close").focus()
    if(protocols[id])$("details").querySelector('details[open]').scrollIntoView({block:"start"})
  }
}
document.addEventListener("click",e=>{
  const b=e.target.closest("button")
  if(!b)return
  if(b.dataset.page)show(b.dataset.page)
  if(b.dataset.open)openCase(b.dataset.open)
  if(b.hasAttribute("data-finance")){
    $("calc").showModal()
    $("calc").querySelector("iframe").srcdoc=DATA.finance
  }
  if(b.dataset.file){
    const file=DATA.downloads[b.dataset.file], name=b.dataset.file.split("/").pop()
    if(file.binary)download(name,Uint8Array.from(atob(file.binary),c=>c.charCodeAt(0)),"application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    else download(name,file)
  }
  if(b.dataset.article){
    if(b.closest("#onboard")){
      openCase(b.dataset.article.split("/")[0])
    }
    const target=[...document.querySelectorAll("details")].find(d=>d.dataset.doc===b.dataset.article)
    if(target){
      target.open=true
      target.querySelector("summary").focus({preventScroll:true})
      target.scrollIntoView({block:"start"})
    }
    else if(b.dataset.article==="docs/case-template"){
      $("template").parentElement.open=true
      $("template").scrollIntoView({block:"start"})
    }
  }
})
$("back").onclick=()=>$("calc").close()
$("close").onclick=()=>{if(safeToLeave()){dirty=false;$("item").close()}}
$("item").oncancel=e=>{if(!safeToLeave())e.preventDefault();else dirty=false}
$("level").replaceChildren(...stages.map(s=>new Option(s,s)))
for(const id of ["note","level"])$(id).oninput=()=>{dirty=true;$("feedback").textContent="Unsaved changes"}
$("save").onclick=()=>{
  entries[selected]={stage:$("level").value,note:$("note").value}
  dirty=false;$("remove").hidden=false;$("feedback").textContent=persist()
}
$("remove").onclick=()=>{
  if(confirm("Remove this entry and its notes from this browser?")){
    delete entries[selected];dirty=false;persist();$("item").close()
  }
}
$("writeFlow").onclick=()=>openCase("HA-01",true)
function download(name,content,type="text/plain;charset=utf-8"){
  const a=document.createElement("a")
  a.href=URL.createObjectURL(new Blob([content],{type}))
  a.download=name;a.click()
  setTimeout(()=>URL.revokeObjectURL(a.href),5000)
}
$("onboard").innerHTML=DATA.learn
$("career").innerHTML=DATA.career
$("template").innerHTML=DATA.template
$("backup").onclick=()=>download("research-notebook.private.json",JSON.stringify({version:1,entries},null,2),"application/json")
$("shortlist").onclick=()=>download("my-interests.txt",Object.keys(entries).map(id=>id+" · "+index.get(id).title).join("\n")+"\n")
$("restore").onclick=()=>$("upload").click()
$("upload").onchange=async e=>{
  const file=e.target.files[0]
  if(!file)return
  try{
    if(file.size>15000000)throw Error()
    const value=JSON.parse(await file.text())
    if(value.version!==1)throw Error()
    const imported=validate(value.entries)
    const ids=Object.keys(imported)
    if(ids.some(k=>entries[k])&&!confirm("Replace entries with matching IDs? Other notes will stay."))return
    entries={...entries,...imported}
    const msg=persist()
    $("notice").textContent="Imported "+ids.length+" entries. "+msg
  }catch{$("notice").textContent="Could not import this file. Choose a notebook JSON backup from this workspace."}
  finally{e.target.value=""}
}
document.querySelectorAll(".switch input").forEach(i=>i.onchange=chart)
for(const id of ["group","status","search"])$(id).oninput=filter
window.addEventListener("beforeunload",e=>{if(dirty){e.preventDefault();e.returnValue=""}})
count();chart();starters()
