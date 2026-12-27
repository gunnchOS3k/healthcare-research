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
 },
 "AI-01":{
   short:"Forecasting",heading:"Which prediction misses the most demand?",
   prompt:"Compare next-day forecasts on the same synthetic calendar. A small mean error can coexist with a large fraction of missed arrivals.",
   inputs:[["Service area",["all","low","high","Meadow","Harbor","Central","Market"]],["28-day window",["all","1","2","3","4"]],["Error measure",["absolute error","underforecast days","share of arrivals missed"]]],
   render(t,[group,block,metric]){
     const rows=(block==="all"?t.summary:t.windows).filter(x=>x.group===group&&(block==="all"||x.window===block))
     const field={"absolute error":"mae","underforecast days":"under_pct","share of arrivals missed":"shortfall_pct"}[metric]
     const label={"absolute error":"Mean absolute error · arrivals per area-day","underforecast days":"Percent of area-days with a forecast below demand","share of arrivals missed":"Total positive shortfall divided by all arrivals"}[metric]
     const best=rows.reduce((a,b)=>+a[field]<=+b[field]?a:b)
     const lows=rows.filter(r=>+r[field]===+best[field])
     const names={lag7:"Prior week",mean7:"7-day mean",weekday4:"4 weekdays",neighbors3:"3 matches"}
     return bars(label,rows.map(r=>names[r.model]),rows.map(r=>r[field]),field==="mae"?"":"%",2,true)+
       finding("Lowest across "+best.days+" area-days · "+lows.map(r=>names[r.model]).join(" and ")+".",
         "This selection includes "+Number(best.actual).toLocaleString("en-US")+" arrivals. Compare low and high volume using the same window. Group differences alone do not establish inequity.")
   },
   checks:[
     ["For Meadow on March 10, what is the mean of the previous seven days?","Use 7, 4, 6, 3, 5, 0 and 0. Include both zero days.",25/7,.01],
     ["What is the first Meadow absolute error when using the prior Monday?","Compare 7 predicted with 4 actual.",3,0],
     ["What percentage of low-volume arrivals were missed by the three-match model in aggregate?","Divide 275 total positive shortfall by 1,433 arrivals, then multiply by 100.",19.190509,.01]]
 },
 "HW-02":{
   short:"Staffing",heading:"When should the extra shifts overlap?",
   prompt:"Each fictional roster costs $1,040 before overtime. Compare the roles separately. The wait counts only work deferred to a later hour.",
   inputs:[["Department",["West","East"]],["Demand",["base","late wave"]],["Roster",["middle","late","early","split","RN focus","PCT focus"]]],
   render(t,[dept,wave,roster]){
     const chosen=r=>r.department===dept&&r.scenario===wave&&r.roster===roster
     const rows=t.summary.filter(chosen),both=rows.find(r=>r.role==="both")
     const shade=["RN","PCT"].map(role=>{
       const cells=t.coverage.filter(r=>chosen(r)&&r.role===role).map(r=>{
         const gap=+r.mean_gap_hours
         const color=gap>=.5?"#934012":gap>0?"#ffe6c7":"#e3f3ef"
         return '<span style="display:inline-block;padding:2px 3px;background:'+color+';color:'+(gap>=.5?"white":"#122f38")+'">'+fixed(gap,2)+'</span>'
       })
       return [role,...cells]
     })
     return grid(["Role","Gap h/day","Wait min","Overtime $"],rows.map(r=>[r.role,fixed(r.gap_hours),fixed(r.mean_wait_min),fixed(r.overtime_usd)]))+
       '<p class="muted">Average hours of new work beyond available slots by hour. Dark cells indicate a gap of at least 0.50 hour. Scroll for later hours.</p>'+
       grid(["Role",...Array.from({length:12},(_,i)=>String(i+1))],shade)+
       finding(fixed(both.done_pct)+"% of tasks finish by close. Total daily cost averages $"+fixed(both.total_usd)+".",
         "Compare middle and late overlap. Spare time in one role cannot clear the other queue. These invented task limits cannot establish safe staffing.")
   },
   checks:[
     ["What is the daily scheduled payroll in USD for the middle roster?","16 RN hours at $40 and 20 technician hours at $20.",1040,0],
     ["How many RN tasks wait at the end of West day 1, hour 6, under early coverage and base demand?","Start with 3 pending, add 9 arrivals and serve 4.",8,0],
     ["How many overtime hours are required to clear 13 RN tasks with four slots per hour?","Count whole paid hours, including a partial last block.",4,0]]
 },
 "SC-01":{
   short:"Supply chain",heading:"When does a second supplier help?",
   prompt:"Compare synthetic 60-day inventory policies. A split order costs more. The fill target applies to pooled units across 100 runs. A shortage day has any unmet demand.",
   inputs:[["Delay shocks",["independent","shared"]],["Purchase cap",[12000,11000,13000]," USD"],["Minimum fill",[98,95,99],"%"]],
   render(t,[shock,budget,target]){
     const group=t.policies.filter(r=>r.shock===shock&&r.budget_usd===budget)
     const eligible=group.filter(r=>+r.fill_pct>=+target)
     const winner=(a,b)=>{
       const r=[...eligible].sort((x,y)=>x[a]-y[a]||x[b]-y[b]||x.mean_committed_usd-y.mean_committed_usd||x.point-y.point||x.source.localeCompare(y.source))[0]
       return r.source+" at "+r.point
     }
     return grid(["Reorder at","Source","Fill","Shortage days","Holding cost","Meets target"],group.map(r=>[r.point,r.source,fixed(r.fill_pct)+"%",fixed(r.mean_shortage_days),"$"+fixed(r.mean_holding_usd),+r.fill_pct>=+target?"Yes":"No"]))+
       finding(eligible.length?"Fewest mean shortage days among eligible policies: "+winner("mean_shortage_days","mean_holding_usd")+".":"No policy on this grid meets the fill target.",
       eligible.length?"Lowest mean holding cost: "+winner("mean_holding_usd","mean_shortage_days")+". A small difference in means can reflect simulation noise.":"A higher funding cap or a different policy needs testing before making a recommendation.")
   },
   checks:[
     ["What is the cost in dollars of a 40-unit split order?","Price 20 units at $10 and 20 at $11.",420,0],
     ["How many whole split orders can a $12,000 budget fund?","Divide by $420, then round down.",28,0],
     ["At $12,000 and reorder point 110, how many more mean shortage days does split sourcing have than single sourcing under shared shocks?","Subtract 0.76 from 1.36.",.60,.01]]
 },
 "HI-05":{
   short:"Motion exchange",heading:"Can a receiving system tell zero from missing?",
   prompt:"Inspect a synthetic minute in a FHIR R4 message. Compare different writer and reader pairs, then test a change to the whole collection.",
   inputs:[["Minute",[7,1,2,3,4,5,6,8,9,10,11,12]],["Writer → reader",["AB","BA","AA","BB"]],
           ["Collection test",["plausible speed edit","absent to zero","zero to absent","wrong UCUM code","reverse components","wrong agent","inclusive end too late","drop missing minute","duplicate entry","plausible count edit"]]],
   render(t,[minute,path,trial]){
     const row=t.roundtrip.find(r=>r.path===path&&r.minute===minute)
     const stress=t.mutations.find(r=>r.path===path&&r.trial===trial)
     const shown=row.state==="missing"?"unknown · no quantity":row.speed_dps+" deg/s"
     const status={match:"Meaning preserved",mismatch:"Source reconciliation needed",reject:"Collection rejected"}
     const reason={match:"Packet components travel in a different order. Both readers use the codes to recover their meaning.",
      mismatch:"The change to minute 2 passes local field checks. Comparing reconstructed fields against the original exposes the edit.",
      reject:"This change breaks a rule of the local teaching agreement. The receiver stops before releasing any of the 12 observations."}
     return grid(["Original minute","Field or value"],[["Period start",row.start],["Inclusive end",row.end],
       ["Packets",row.received+" / "+row.expected],["Result",shown],["Result field",row.state==="missing"?"dataAbsentReason":"valueQuantity"],
       ["Device",row.device]])+finding("Separate collection test · "+status[stress.outcome],reason[stress.outcome])
   },
   checks:[
     ["How many of the twelve minutes have a numeric result, including measured zeros?","Only minute 7 lacks a value.",11,0],
     ["What percentage of the 60 packets arrive in minute 4?","Use 40 received packets and express the fraction as a percentage.",66.667,.01],
     ["Across the four writer and reader pairings, how many trials pass the field checks but differ from the original?","Two plausible edits per pairing pass local checks. They need comparison with source values.",8,0]]
 },
 "CP-02":{
   short:"Community benefit",heading:"Who gains when two partners overlap?",
   prompt:"Compare fictional outreach sites using public household counts. Each tract counts once. The county floor is the lowest final share of households without a vehicle within modeled reach.",
   inputs:[["Service window",["day","evening"]],["Travel limit",[30,20,45]," min"],["Funding cap",[90000,60000,120000]," USD"]],
   render(t,[window,cut,budget]){
     const eligible=t.plans.filter(r=>r.window===window&&r.cutoff_min===cut&&+r.cost_usd<=+budget)
     const goals=[["No vehicle","added_no_vehicle"],["All households","added_households"],["Per $10,000","per_10k"],["County floor","floor_pct"]]
     const wins=goals.map(([label,key])=>[label,[...eligible].sort((x,y)=>y[key]-x[key]||y.added_no_vehicle-x.added_no_vehicle||x.cost_usd-y.cost_usd||x.plan.localeCompare(y.plan))[0]])
     const best=wins[0][1], fair=wins[3][1]
     return grid(["Maximize","Sites","Cost","Added, all","Added, no vehicle","No vehicle / $10k","Floor"],wins.map(([name,r])=>[name,r.plan,"$"+(+r.cost_usd).toLocaleString("en-US"),r.added_households,r.added_no_vehicle,r.per_10k?fixed(r.per_10k,1):"—",fixed(r.floor_pct,1)+"%"]))+
       finding("The existing partners cover "+(+best.base_no_vehicle).toLocaleString("en-US")+" of 18,435 households without a vehicle under these assumptions.",
         "Prioritizing the county floor gives up "+(best.added_no_vehicle-fair.added_no_vehicle).toLocaleString("en-US")+" additional no-vehicle households versus maximizing their total. This exercise measures potential reach only.")
   },
   checks:[
     ["At 30 minutes during the day, how many new no-vehicle households do B and C cover together?","B adds 3,055 and C adds 1,707. Remove 98 repeated households.",4664,0],
     ["How many new no-vehicle households does B reach per $10,000 at the daytime 30-minute cutoff?","Divide 3,055 by four funding units.",763.75,.01],
     ["With $90,000 and 30 daytime minutes, how many new no-vehicle households are forgone by choosing A+E over A+C?","Subtract 4,991 from 5,608.",617,0]]
 },
 "EX-01":{
   short:"Hospital simulation",heading:"Does a free bay have a worker to reset it?",
   prompt:"Both models pay for the same shifts. The split model starts every reset immediately. The linked model queues resets for the workers on duty. Compare each plan on the same 40 simulated days.",
   inputs:[["Demand",["usual","surge"]],["Time per reset",[15,10,20]," min"],["Payroll limit",[3600,3500,3400,3200]," USD"]],
   render(t,[demand,minutes,cap]){
     const rows=t.summary.filter(r=>r.demand===demand&&r.reset_min===minutes)
     const rank=model=>rows.filter(r=>r.model===model&&+r.payroll_usd<=+cap).sort((a,b)=>a.wait_min-b.wait_min||a.payroll_usd-b.payroll_usd)[0]
     const split=rank("split"),linked=rank("linked")
     const replay=rows.find(r=>r.model==="linked"&&r.plan===split.plan)
     const names={base:"Current team",bay:"Extra bay",intake:"Extra intake",reset:"Extra reset worker"}
     const options=rows.filter(r=>r.model==="linked")
     return grid(["Plan","Payroll","Split wait","Linked wait","Linked overrun","In budget"],options.map(r=>[
       names[r.plan],"$"+r.payroll_usd,fixed(rows.find(x=>x.plan===r.plan&&x.model==="split").wait_min)+" min",fixed(r.wait_min)+" min",fixed(r.overrun_min)+" min",+r.payroll_usd<=+cap?"Yes":"No"]))+
       finding("Split choice · "+names[split.plan]+". Linked choice · "+names[linked.plan]+".",
         (split.plan===linked.plan?"Both models choose the same plan. ":"On the same roster rules, the linked choice saves "+fixed(replay.wait_min-linked.wait_min)+" min per visit. ")+
         "The split choice exceeds its available reset workers on "+split.conflict_days+" of 40 days. Overrun measures time after minute 600 until every bay is ready. Extra hours are unpriced.")
   },
   checks:[
     ["In the four-visit exercise, at which minute is the second bay ready with one worker?","Its reset starts at 16 and takes five minutes.",21,0],
     ["What is tracked spending in USD for 28 visits with one extra bay?","Pay $3,600 in shifts plus $8 for each visit.",3824,0],
     ["At usual demand, 15 minutes and $3,600, how many minutes per visit does the linked choice save in a linked replay?","Compare the extra bay with a second reset worker under the same worker constraint.",20.202811,.01]]
 },
}
function fixed(v,n=2){return (+v).toFixed(n)}
function finding(head,body){return '<div class="insight"><strong>'+head+'</strong><small>'+body+'</small></div>'}
function grid(headers,rows){
  const tr=(row,c)=>"<tr>"+row.map(x=>"<"+c+">"+x+"</"+c+">").join("")+"</tr>"
  return '<div class="scroll"><table>'+tr(headers,"th")+rows.map(r=>tr(r,"td")).join("")+"</table></div>"
}
function bars(title,labels,vals,unit,digits=2,highlightLow=false){
  const max=Math.max(...vals,1)
  return '<strong>'+title+'</strong>'+vals.map((v,i)=>'<div class="bar"><span>'+labels[i]+'</span><div class="track"><div style="'+(highlightLow?"background:"+(+v===Math.min(...vals)?"#00796e":"#92a7ae")+";":"")+'width:'+100*v/max+'%"></div></div><strong>'+fixed(v,digits)+unit+'</strong></div>').join("")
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
