// Each scenario reads the published results. Narrative feedback is conditional on the selection.
const labs={
 "HA-01":{
   short:"Patient flow",heading:"Where would you add capacity?",
   prompt:"Choose an intake station or a staffed bay. Does your choice survive a different mix of visit lengths?",
   inputs:[["Demand",["usual","surge"]],["Duration vs. baseline",[100,95,90,85,80,75,70,65,60,55,50],"%"]],
   render(t,[demand,pct]){
     const matches=r=>r.demand===demand&&r.stay_pct===pct
     const r=t.frontier.find(matches),rep=t.recheck.find(matches)
     const diff=+r.difference_min
     return bars("Mean waiting per visit, averaged over days",["Extra intake","Extra bay"],[r.intake_min,r.bay_min]," min")+
       finding("Bay minus intake: "+fixed(diff)+" min. The 95% simulation interval runs from "+fixed(r.lower_min)+" to "+fixed(r.upper_min)+" min.",
         "Waits over one hour affected "+fixed(r.intake_long_pct)+"% of visits with extra intake and "+fixed(r.bay_long_pct)+"% with the extra bay. "+
         (rep?"With a new seed and 1,000 days the mean difference was "+fixed(rep.difference_min)+" min.":"Try 80% under usual demand to compare a second run."))
   },
   checks:[
     ["How many minutes did visit 20 wait in the usual, current day-one trace?","Subtract arrival from intake start and add bay start minus intake end.",13.5563,.01],
     ["How many minutes is the average wait in the three-visit hand exercise?","The three waits are 44, 0 and 88 minutes.",44,0],
     ["At 80% duration and usual demand, what is bay minus intake in minutes in the first run?","Subtract the intake alternative from the bay alternative, preserving the sign.",-.148122,.01]]
 },
 "HF-01":{
   short:"Finance",heading:"Which investment fits both budgets?",
   prompt:"Compare a subscription, a purchase and manual coordination. See how converting released hours to avoided overtime changes the choice.",
   inputs:[["Adoption",["expected","slow"]],["Capital limit",[70000,88000,90000]," USD"],["Annual operating limit",[35000,30000]," USD"]],
   render(t,[pace,cap,op]){
     const r=t.switches.find(x=>x.uptake===pace&&x.capital_limit===cap&&x.annual_operating_limit===op)
     return bars("Preferred option at 21 conversion settings",["Manual","Subscribe","Purchase"],[r.manual_cells,r.subscribe_cells,r.purchase_cells],"",0)+
       finding(r.first_investment==="none"?"Both digital contracts exceed at least one limit.":"First positive affordable investment: "+r.first_investment+" at "+r.first_positive_grid_pct+"% on this grid.",
        (r.break_even_pct?"Continuous break-even is "+r.break_even_pct+"%. ":"")+"The 21 equally spaced settings are scenarios, not probabilities.")+
       '<button class="outline" data-finance>Open the live investment calculator →</button>'
   },
   checks:[
     ["How many hours are released during year one with 50% adoption?","18,000 tasks × 6 minutes × 0.50, divided by 60.",900,.01],
     ["What is year-one net cash in USD for the base subscription?","Price 55% of 900 hours at $50, then subtract $30,000 and $4,000.",-9250,.01],
     ["At what conversion percentage does the base subscription break even?","Find the point at which five-year net present value reaches zero.",48.493,.01]]
 },
 "HW-01":{
   short:"Workforce",heading:"Does overtime explain the difference?",
   prompt:"Two units have different baseline exit rates. Give both groups the same unit mix and see what happens to the comparison.",
   inputs:[["North share of 0–4 h group",[20,0,10,30,40,50,60,70,80,90,100],"%"],["North share of 5+ h group",[80,0,10,20,30,40,50,60,70,90,100],"%"],["Within-unit difference",[-1,0,1]," pp"]],
   render(t,[a,b,g]){
     const r=t.exit_grid.find(x=>x.north_low_pct===a&&x.north_high_pct===b&&x.within_pp===g)
     return bars("Simulated 90-day voluntary exit rates",["0–4 hours","5+ hours"],[r.low_exit_pct,r.high_exit_pct],"%")+
       finding("The 5+ group differs by "+fixed(r.difference_pp)+" percentage points overall.", a===b?"Both groups now have a common unit mix. These comparisons cannot establish a causal effect.":"Unequal unit weights can change the sign. Set both North shares to 70% to standardize.")
   },
   checks:[
     ["What is the pooled exit difference in percentage points, 5+ minus 0–4?","Compare 39 of 500 with 26 of 500.",2.6,.01],
     ["At 70% North in each group, what is the 5+ exit percentage under the original rates?","Weight 9% by 0.7 and 3% by 0.3.",7.2,.01],
     ["If all missing 5+ responses were no, how many missing 0–4 responses would have to be yes to tie?","Both denominators are 500. Compare 161 with 110.",51,0]]
 },
 "HQ-05":{
   short:"Quality",heading:"Would the checklist pass an audit?",
   prompt:"Review the documentation targets, then check the follow-up forms for accuracy. Earlier phases have completeness data only.",
   inputs:[["Follow-up scoring",["as recorded","audited"]],["Target",[95,90,94,96,97,98,99,100],"%"],["Maximum extra time",[1,0,0.5,1.5,2,3.5]," min"]],
   render(t,[audit,target,limit]){
     const head=["Phase","Complete","Added min","Both goals"]
     const rows=t.phases.map(r=>{
       const pct=audit==="audited"&&r.audited_pct!==""?r.audited_pct:r.complete_pct
       return [r.phase,fixed(pct)+"%",fixed(r.change_min),+pct>=+target&&+r.change_min<=+limit?"Pass":"Miss"]
     })
     return grid(head,rows)+finding("Follow-up: "+rows[3][3].toLowerCase()+" under these rules.",audit==="audited"?"Three completed forms contained errors. Earlier phases have no comparable audit.":"Switch to audited scoring. A filled field can still be incorrect.")
   },
   checks:[
     ["How many minutes did the first prompt add to the baseline mean?","Divide 1,980 minutes by 120 forms and subtract 13.",3.5,.01],
     ["What percentage of revised-prompt forms were complete?","114 out of 120 forms.",95,.01],
     ["How many revised forms must be reclassified to drop below 95%?","The revised phase is exactly at the inclusive target.",1,0]]
 },
 "DH-01":{
   short:"Wearables",heading:"How often should a reviewer check?",
   prompt:"Explore a synthetic hour of motion telemetry. Delay includes batching and staff processing. The three-minute target is an administrative example.",
   inputs:[["Loss pattern",["burst","scattered","mixed","partial","clean"]],["Completeness",[95,90],"%"],["Setup per review",[45,15,0]," sec"]],
   render(t,[pattern,threshold,setup]){
     const rows=t.summary.filter(x=>x.pattern===pattern&&x.threshold_pct===threshold&&x.setup_sec===setup)
     const show=(v,unit,d)=>v===""?"N/A":fixed(v,d)+unit
     return grid(["Batch","Active work","Worst held delay","Held over 3 min"],rows.map(r=>[r.width_min+" min",fixed(+r.work_sec/60,2)+" min",show(r.worst_hold_sec," s",0),show(r.breach_pct,"%",1)]))+
       finding(rows[0].held+" of 60 windows held per session.",+rows[0].held?"Compare the three workloads against the delay limit across all 60 shifts of this loss pattern.":"No held windows means no hold-delay denominator. A zero reading is distinct from a missing packet.")
   },
   checks:[
     ["At 95%, how many of 60 packets are needed to accept a minute?","Multiply 60 by 0.95.",57,0],
     ["How many windows fail this rule in the short 12-minute trace?","Count received totals strictly below the cutoff.",4,0],
     ["What is the mean lag in minutes for the short trace with four-minute batches, excluding processing?","One batch gives waits of 3, 2, 1 and 0.",1.5,.01]]
 },
 "PH-01":{
   short:"Access",heading:"What changes when the shuttle waits?",
   prompt:"Use Census household estimates and three fictional hubs in Northwest Indiana. The routes below are hypothetical. Chicago is a separate comparison in the study.",
   inputs:[["Travel cutoff",[30,15,45,60]," min"],["Shuttle wait",[10,20]," min"]],
   render(t,[cut,wait]){
     const r=t.scenarios.find(x=>x.mode==="shuttle"&&x.wait_min===wait&&x.cutoff_min===cut)
     return mapTracts(t,+cut,+wait)+finding(r.eligible_tracts+" of 201 populated tracts meet the modeled cutoff.",
       fixed(r.no_vehicle_coverage_pct)+"% of households without vehicles fall inside, versus "+fixed(r.household_coverage_pct)+"% of all households. This model measures hypothetical reach only.")
   },
   checks:[
     ["What percentage of Lake County households have no vehicle available?","Divide 14,036 by 195,130 and multiply by 100.",7.1932,.01],
     ["How many households without vehicles are estimated in the three Indiana counties combined?","Add the three county counts and exclude Chicago.",18435,0],
     ["What is the combined no-vehicle percentage across those counties?","Divide the combined count by 307,402 and multiply by 100.",5.997,.01]]
 }
}
function fixed(v,n=2){return (+v).toFixed(n)}
function finding(head,body){return '<div class="insight"><strong>'+head+'</strong><small>'+body+'</small></div>'}
function grid(headers,rows){
  const tr=(row,c)=>"<tr>"+row.map(x=>"<"+c+">"+x+"</"+c+">").join("")+"</tr>"
  return '<div class="scroll"><table>'+tr(headers,"th")+rows.map(r=>tr(r,"td")).join("")+"</table></div>"
}
function bars(title,labels,vals,unit,digits=2){
  const max=Math.max(...vals,1)
  return '<strong>'+title+'</strong>'+vals.map((v,i)=>'<div class="bar"><span>'+labels[i]+'</span><div class="track"><div style="width:'+100*v/max+'%"></div></div><strong>'+fixed(v,digits)+unit+'</strong></div>').join("")
}
function mapTracts(t,cut,wait){
  const pts=t.routes
  const x=p=>83*(+p.lon),y=p=>-111*(+p.lat)
  const lowX=Math.min(...pts.map(x)),lowY=Math.min(...pts.map(y))
  const scale=Math.min(432/(Math.max(...pts.map(x))-lowX),188/(Math.max(...pts.map(y))-lowY))
  const xy=p=>' transform="translate('+fixed((x(p)-lowX)*scale+10)+' '+fixed((y(p)-lowY)*scale+10)+')"'
  let inside=0
  const dots=pts.map(p=>{
    const reached=wait+60*(+p.route_km)/24<=cut
    if(reached)inside++
    return '<circle'+xy(p)+' r="2.7" fill="'+(reached?"#007469":"#acb9bf")+'"><title>'+p.tract+" · "+fixed(+p.route_km*2.5+wait,1)+' min</title></circle>'
  }).join("")
  return '<svg class="map" data-inside="'+inside+'" viewBox="0 0 452 210" role="img" aria-label="Northwest Indiana tract internal points and fictional hubs. North is up.">'+dots+t.hubs.map(p=>'<path'+xy(p)+' d="M0 -6L6 0L0 6L-6 0Z" fill="#172f40" stroke="white"/>').join("")+'</svg><small>Green · within cutoff &nbsp; Grey · outside &nbsp; Diamonds · fictional hubs</small>'
}
function simulateCard(id){
  const data=labs[id]
  const lab=document.createElement("div")
  lab.className="lab"
  lab.innerHTML='<h3>'+data.heading+'</h3><p>'+data.prompt+'</p><div class="params"></div><div class="output" aria-live="polite"></div>'
  const inputs=[]
  for(const [label,options,unit] of data.inputs){
    const l=document.createElement("label"),s=document.createElement("select")
    l.textContent=label
    for(const v of options)s.add(new Option((typeof v==="number"?v.toLocaleString("en-US"):v)+(unit||""),v))
    l.append(s);lab.querySelector(".params").append(l);inputs.push(s)
  }
  const change=()=>lab.querySelector(".output").innerHTML=data.render(DATA.charts[id],inputs.map(s=>s.value))
  lab.addEventListener("change",change)
  change()
  return lab
}
function checks(id){
  const block=document.createElement("details")
  block.dataset.doc=id+"/check"
  block.innerHTML="<summary>Check your calculations</summary><p>Use the original case inputs. Enter percentages as numbers such as 12.5. These answers stay in this exercise and do not assign a learning stage.</p>"
  for(const [i,[q,hint,answer,tolerance]] of labs[id].checks.entries()){
    const form=document.createElement("form")
    form.className="check"
    form.innerHTML='<label>'+(i+1)+'. '+q+'<input required type="text" inputmode="text" autocomplete="off" placeholder="Your answer"></label><button class="outline">Check</button><small role="status"></small>'
    const input=form.querySelector("input")
    form.onsubmit=e=>{
      e.preventDefault()
      const raw=input.value.trim().replace(/−/g,"-").replace(/[$,%]/g,"")
      const pass=raw!==""&&Number.isFinite(Number(raw))&&Math.abs(Number(raw)-answer)<=tolerance+1e-10
      form.querySelector("small").textContent=pass?"Correct. Explain your denominator or unit before moving on.":"Try again. "+hint
      form.classList.toggle("pass",pass)
    }
    form.oninput=()=>{form.querySelector("small").textContent="";form.classList.remove("pass")}
    block.append(form)
  }
  return block
}
function caseRoom(id,requested){
  const item=DATA.manifest.find(c=>c.project===id)
  const area=$("details")
  const resources=document.createElement("div")
  resources.className="materials"
  resources.innerHTML='<button data-pack="1" class="outline">Independent kit ↓</button><button data-pack="0" class="outline">Full project ↓</button><small>ZIP files · The independent kit has the assignment and input data only.</small>'
  resources.querySelectorAll("button").forEach(b=>b.onclick=()=>{
    const mode=+b.dataset.pack
    const content=Uint8Array.from(atob(DATA.packs[id][mode]),c=>c.charCodeAt(0))
    download(id+(mode?"-independent":"-reference")+".zip",content,"application/zip")
  })
  const actions=document.createElement("div")
  actions.className="quick"
  for(const [key,label] of [["learn","Learning guide"],["challenge","Rebuild"],["check","Self-check"],[item.draft,"Manuscript"],["memo","Memo"]]){
    const btn=document.createElement("button")
    btn.dataset.article=id+"/"+key;btn.textContent=label;actions.append(btn)
  }
  area.append(actions)
  const play=document.createElement("details")
  play.dataset.doc=id+"/lab"
  play.innerHTML="<summary>Experiment with the inputs</summary>"
  play.append(simulateCard(id));play.open=!requested
  area.append(play,resources)
  for(const key of ["learn","challenge","check","answers",item.draft,"memo","README","practice","protocol","A05-protocol"]){
    if(key==="check")area.append(checks(id))
    else if(DATA.guides[id][key])addGuide(id,key,key===requested)
  }
}
