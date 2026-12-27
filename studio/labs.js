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
 "WR-01":{
   short:"Motion features",heading:"Does a stable midpoint hide a lost peak?",
   prompt:"Compare four features with the original intact signal. A burst removes 40 consecutive samples. Scattered loss removes the same number across the trace. Remount changes axes halfway through.",
   inputs:[["Motion",["pulse","cycle","mixed"]],["Channel",["gyro","accel"]],["Axes",["quarter","native","tilt","remount"]],["Signal",["burst","scattered","intact"]]],
   render(t,[motion,channel,frame,loss]){
     const rows=t.stability.filter(x=>x.motion===motion&&x.channel===channel&&x.frame===frame&&x.loss===loss)
     const labels=["X RMS","Vector RMS","Peak","Step RMS"]
     const f=["x_rms","vector_rms","peak","step_rms"].map(k=>rows.find(x=>x.feature===k))
     return motionTrace(t,motion,channel,loss)+bars("Worst absolute change from intact native values",labels,f.map(r=>r.worst_pct),"%",2,true)+
       grid(["Change (%)","Median","90th percentile","Maximum"],f.map((r,i)=>[labels[i],fixed(r.median_pct),fixed(r.p90_pct),fixed(r.worst_pct)]))+
       finding(loss==="intact"?"One intact trace per setting.":"Twenty matched masks each retain 160 of 200 samples.",
       (frame==="remount"?"A change of frame can alter adjacent differences even when every magnitude is unchanged. ":"A fixed rotation preserves vector lengths and distances. ")+(loss==="burst"?"A burst can hide the brief movement.":"Step RMS uses consecutive original sample numbers only."))
   },
   checks:[
     ["What is the length of a vector (3, 4, 0)?","Square each component, add and take the square root.",5,0],
     ["How many samples remain after 20% loss in four seconds at 50 Hz?","Multiply 200 by 0.80.",160,0],
     ["For pulse gyroscope data with a quarter turn and burst loss, what is the largest peak change in percent?","Use the maximum across the twenty loss masks, not the median.",94.89994,.01]]
 },
 "HI-03":{
   short:"Message quality",heading:"Can ten messages conceal a missing reading?",
   prompt:"Compare three admission rules over 48 synthetic minutes. The row-count rule counts every message. Strict rejects repeats and narrows time and unit tolerances. Reconcile groups by device and sequence.",
   inputs:[["Faults",["clock+gap+copy+unit","clean","clock","gap","copy","unit","clock+gap","clock+copy","clock+unit","gap+copy","gap+unit","copy+unit","clock+gap+copy","clock+gap+unit","clock+copy+unit","gap+copy+unit"]],["Minimum samples",[8,9,10]],["Inspect rule",["reconcile","rows","strict"]]],
   render(t,[scenario,minimum,rule]){
     const q=t.quality.filter(r=>r.scenario===scenario&&r.minimum===minimum)
     const r=q.find(x=>x.rule===rule)
     const d=t.detection.find(x=>x.scenario===scenario&&x.rule===rule&&x.fault==="any")
     return bars("Minutes released out of 48",["Usable by truth","Rows","Strict","Reconcile"],[r.usable,...["rows","strict","reconcile"].map(k=>q.find(x=>x.rule===k).released)],"",0)+
      grid(["Rule","False releases","False holds"],q.map(x=>[x.rule,x.false_release,x.false_hold]))+
      finding("Alarm audit for "+rule+" · "+d.tp+" detected, "+d.fn+" missed and "+d.fp+" false alarms.",
      "Alarms flag any defect. Release depends on the sample count. "+(rule==="reconcile"?"A switch between two allowed unit labels can evade the local checks.":rule==="strict"?"A legitimate radian label or allowed timing variation may trigger an alarm.":"An extra copy can hide a missing slot."))
   },
   checks:[
     ["For device A, minute 1 with all faults, how many messages arrive?","Begin with ten. Remove one slot and add one copy.",10,0],
     ["What percentage of the 48 clean minutes produces a strict-rule alarm?","Six valid radian minutes plus four allowed timing shifts, divided by 48.",20.8333,.01],
     ["At eight required samples with all faults, how many minutes does reconciliation release incorrectly?","It releases 21 minutes including all 18 truly usable ones.",3,0]]
 },
 "PH-02":{
   short:"Digital access",heading:"Do the same tracts lead on both gaps?",
   prompt:"Compare 2020–2024 Census household estimates. Joint ranking uses the smaller of two ratios to regional gap rates. Lower and upper views shift each local percentage by its approximate 90% margin, keeping regional rates fixed.",
   inputs:[["Rank by",["joint","broadband","device"]],["Tract estimates",["point","lower","upper"]],["Shortlist",[10,5,20]," tracts"]],
   render(t,[rule,view,size]){
     const key=view+"_"+rule+"_rank", k=+size
     const s=t.sensitivity.find(r=>r.rule===rule&&r.view===view&&+r.size===k)
     const rows=[...t.atlas].sort((a,b)=>a[key]-b[key])
     const lead=rows.slice(0,k)
     const format=n=>(+n).toLocaleString("en-US")
     const area=p=>p.county+" "+p.tract.replace("Census Tract ","")
     const X=lon=>14+(+lon+87.54)*83*3.33
     const Y=lat=>28+(41.77-lat)*111*3.33
     const point=(p,z)=>{
       const cx=z?313+(+p.lon+87.54)*83*7.1:X(p.lon)
       const cy=z?40+(41.70-p.lat)*111*7.1:Y(p.lat)
       const pick=+p[key]<=k
       const color=pick?"#00685b":"#93a9b4"
       const radius=(pick?3.2:2.2)*(z?1.35:1)
       const title=area(p)+" · rank "+p[key]+" · "+format(p.households)+" households · "+fixed(p[view+"_broadband"])+"% without broadband subscription · "+fixed(p[view+"_device"])+"% without device"
       return '<circle cx="'+fixed(cx)+'" cy="'+fixed(cy)+'" r="'+fixed(radius)+'" fill="'+color+'" stroke="white" stroke-width=".65"><title>'+title+'</title></circle>'
     }
     const layer=rows.slice().reverse()
     const zoom=layer.filter(p=>+p.lon>=-87.54&&+p.lon<=-87.27&&+p.lat>=41.50&&+p.lat<=41.70)
     const chart='<svg class="map" viewBox="0 0 490 242" role="img" aria-label="Northwest Indiana Census tract points. The top '+k+' regional tracts by this rule are dark green. A magnified view shows northern Lake County. North is up.">'+
       '<g fill="#244451" font-family="sans-serif" font-weight="600" font-size="12"><text x="12" y="17">Northwest Indiana</text><text x="309" y="17">Northern Lake County</text></g>'+
       '<rect x="304" y="30" width="176" height="178" rx="4" fill="#fff" stroke="#94aaa8"/>'+
       layer.map(p=>point(p,false)).join("")+
       '<rect x="'+X(-87.54)+'" y="'+Y(41.70)+'" width="'+(.27*83*3.33)+'" height="'+(.20*111*3.33)+'" fill="none" stroke="#b8632e" stroke-width="1.2" stroke-dasharray="3 2"/>'+
       zoom.map(p=>point(p,true)).join("")+
       '<g fill="#244451" font-family="sans-serif" font-size="11"><text x="14" y="233">N ↑</text><path d="M54 227v4h33.3v-4" stroke="#244451" fill="none"/><text x="94" y="234">10 km</text><text x="313" y="233">Inset</text><path d="M353 227v4h35.5v-4" stroke="#244451" fill="none"/><text x="395" y="234">5 km</text></g></svg>'
     const above=rows.filter(p=>+p[view+"_joint"]>1).length
     return chart+'<small>Green points mark the shortlist. Gray points show other populated tracts. The dashed box is enlarged on the right. Points may overlap.</small>'+
       finding(s.joint_point+" of "+size+" also appear in the joint point-estimate list.",
         "Lake "+s.Lake+" · Porter "+s.Porter+" · LaPorte "+s.LaPorte+". These tracts contain "+format(s.households)+" households in all. Across the region "+above+" of 201 tracts exceed both benchmarks in this view.")+
       grid(["Rank","County and tract","Households","No broadband","No device","Joint ratio"],lead.map(p=>[p[key],area(p),format(p.households),fixed(p[view+"_broadband"],1)+"%",fixed(p[view+"_device"],1)+"%",fixed(p[view+"_joint"])]))+
       '<small>Broadband refers to subscriptions of any type. A ratio above 1 means both local gap rates exceed their regional references. Household overlap and actual care use are unknown. Endpoint views are sensitivity checks.</small>'
   },
   checks:[
     ["In Lake tract 101, how many households lack a broadband subscription?","Subtract 1,554 subscribing households from 1,813 total households.",259,0],
     ["What percentage of households in the region have no computing device?","Use 16,438 divided by 307,402 times 100.",5.347395,.01],
     ["How many joint top-ten tracts change when moving from the point estimates to the lower endpoints?","The two lists share six of the ten tracts. Count positions requiring a replacement.",4,0]]
 },
 "OR-01":{
   short:"Room schedules",heading:"What happens after the procedure ends?",
   prompt:"Replay identical lists with different recovery capacity. A cancellation carries an invented weight in overtime minutes. Lower scores mean a smaller combined burden.",
   inputs:[["Recovery beds",[1,2,3]],["Recovery pairing",["linked","rotated"]],["Weight per cancellation",[60,15,120]," min"]],
   render(t,[beds,pair,weight]){
     const rows=t.frontier.filter(x=>x.beds===beds&&x.pairing===pair)
     const field="score"+weight
     const best=rows.reduce((a,b)=>+a[field]<=+b[field]?a:b)
     const note=pair==="linked"?"Longer procedures tend to have longer recoveries.":"Each slot uses the next recovery time on its list, wrapping to the first."
     return bars("Weighted minutes per scheduled case",rows.map(r=>r.buffer+" min gap"),rows.map(r=>+r[field]),"",2,true)+
       finding("The "+best.buffer+"-minute buffer has the lowest score on this grid.",best.cancelled+" of "+best.scheduled+" cases were cancelled and overtime totaled "+best.overtime+" minutes. "+note)+
       grid(["Buffer (min)","Cancelled (%)","Overtime per case (min)","Blocked per case (min)"],rows.map(x=>[x.buffer,fixed(x.cancel_pct),fixed(x.ot_per_case),fixed(x.block_per_case)]))
   },
   checks:[
     ["How many minutes is the room blocked after case two on day one with linked times, one bed and zero buffer?","The procedure ends at minute 182 and the bed is free at minute 282.",100,0],
     ["What percent of cases are cancelled with two beds, linked times and a 10-minute buffer?","Divide 95 by 1,023 and multiply by 100.",9.286413,.01],
     ["What is the score per scheduled case with the same settings and a weight of 60 minutes?","Add 222 minutes to 95 times 60. Divide by 1,023.",5.788856,.01]]
 },
 "VC-01":{
   short:"Payment timing",heading:"When does an earned dollar arrive?",
   prompt:"Compare the same 1,200 visits. Choose terms for the linked payment. The per-visit baseline always pays one month later. All dollars and rules are fictional.",
   inputs:[["Linked payment lag",[3,1,0]," mo"],["Risk share",[50,0,100],"%"],["Outside spend vs. base",[100,80,120],"%"]],
   render(t,[lag,share,scale]){
     const match=r=>r.plan==="linked"&&r.lag===lag&&r.share_pct===share&&r.outside_pct===scale
     const a=t.summary.find(r=>r.plan==="visit"),b=t.summary.find(match)
     const money=n=>(+n<0?"−":"")+"$"+Math.abs(+n).toLocaleString("en-US",{minimumFractionDigits:2,maximumFractionDigits:2})
     const end=t.cash.find(r=>match(r)&&+r.month===13+(+lag))
     const line=(name,r)=>{
       const v=+r.margin_pct
       return '<div class="bar"><span>'+name+'</span><div class="track" style="position:relative;background:linear-gradient(to right,#e5ecee 49.6%,#334e56 49.6%,#334e56 50.4%,#e5ecee 50.4%)"><div style="position:absolute;left:'+(50+Math.min(0,v)*2.5)+'%;width:'+Math.abs(v)*2.5+'%;background:'+(v<0?"#a84226":"#00796e")+'"></div></div><strong>'+fixed(v)+'%</strong></div>'
     }
     return cashTrace(t,match,b)+"<strong>Annual operating margin · zero at center</strong>"+line("Per visit",a)+line("Linked",b)+
       finding("Linked margin is "+money(b.margin)+". Month 12 cash is "+money(b.close12)+".","The signed settlement of "+money(end.adj_paid)+" changes cash in month "+end.month+". "+(+b.low_cash<0?"A negative balance marks a modeled funding gap.":"All linked month-end balances stay nonnegative."))+
       grid(["Dollars","Per visit","Linked"],[["Annual margin","margin"],["Lowest closing cash","low_cash"],["Cash at month 12","close12"],["Pending at month 12","pending12"],["Cash at month 16","close16"]].map(([label,k])=>[label,money(a[k]),money(b[k])]))
   },
   checks:[
     ["How many dollars of ordinary linked revenue are earned in month one?","Multiply 980 members by 14 dollars and by 0.96.",13171.20,.01],
     ["What is the signed settlement in dollars with 50% sharing and 120% outside spend?","Subtract 1.20 times 114,000 from 120,000 and take half.",-8400,.01],
     ["With a three-month lag, 50% sharing and 100% outside spend, what is the month 12 closing balance in dollars?","Start with 30,000, add 10,131.20 of margin and subtract 44,025.60 pending.",-3894.40,.01]]
 },
 "RA-02":{
   short:"Grant budgets",heading:"Which proposals can start on time?",
   prompt:"Choose a quarterly budget and a monthly limit on coordinator hours. Compare three screens for eight fictional grants. Each favors distinct priorities, then higher award value. A missed start means one grant must drop out even after rescheduling.",
   inputs:[["Internal budget",[130000,75000,100000,160000]," USD"],["Hours per month",[84,68,100]],["Files",["timely","delayed"]]],
   render(t,[budget,cap,files]){
     const match=r=>r.budget_usd===budget&&r.monthly_hours===cap
     const rows=t.decisions.filter(r=>match(r)&&r.files===files)
     const calendar=rows.find(r=>r.policy==="calendar")
     const fmt=v=>"$"+Number(v).toLocaleString("en-US")
     const stress=t.stress.filter(r=>match(r)&&r.policy==="calendar")
     const names={budget:"Budget only",pooled:"Quarterly hours",calendar:"Monthly calendar"}
     return grid(["Screen","Choice","Cost","Award","Missed","Kept","Kept award"],rows.map(r=>[names[r.policy],r.plan,fmt(r.internal_usd),fmt(r.award_usd),r.missed,r.retained,fmt(r.retained_usd)]))+
       bars("Coordinator hours for the calendar choice",["Month 1","Month 2","Month 3"],[calendar.m1,calendar.m2,calendar.m3]," h",0)+
       finding("Start months · "+calendar.schedule+". This covers "+calendar.priorities+" of 5 priorities.",
         (files==="delayed"?"B, C and E have one-month file delays. ":"Files arrive as planned. ")+
         "If the original timely choice "+stress[0].plan+" stays fixed, "+stress.filter(r=>+r.missed===0).length+" of 8 delay patterns allow every grant to start. These patterns have no assigned probabilities.")
   },
   checks:[
     ["How many coordinator hours do A, B, C and G require altogether?","Add 54, 52, 56 and 26.",188,0],
     ["At 84 hours a month, how many hours short is that group by the end of month two?","All four grants have deadlines by month two. Subtract two months of capacity from 188.",20,0],
     ["At $130,000 and 84 hours, how many delay patterns prevent the timely calendar choice from starting in full?","Both B and C must be late. E can arrive either way.",2,0]]
 },
}
// One point per original sample or month. The axis labels and the accompanying
// text are generated from the same records as the plotted lines.
function timeline(label,curves,ticks,limits,unit,highlights=""){
  const [lo,hi]=limits
  const X=t=>51+483*t
  const Y=v=>127-111*(v-lo)/(hi-lo)
  const money=v=>(v<0?"−":"")+"$"+Math.abs(v/1000)+"k"
  const value=v=>v===0?"0":unit==="USD"?money(v):fixed(v,1)
  const tick=(x,y,t,anchor)=>'<text x="'+fixed(x)+'" y="'+fixed(y)+'" fill="#3d5663" font-size="12" text-anchor="'+anchor+'">'+t+'</text>'
  const levels=lo<0?[lo,0,hi]:[0,hi/2,hi]
  const guides=levels.map(v=>'<path d="M51 '+fixed(Y(v))+'H534" stroke="'+(v===0?'#627a81':'#dce4e2')+'"/>'+tick(45,Y(v)+4,value(v),"end")).join("")
  const lines=curves.map(([points,color,dashed])=>{
    let gap=true,path=""
    for(const [x,v] of points){
      if(v===null){gap=true;continue}
      path+=(gap?"M":"L")+fixed(X(x))+" "+fixed(Y(v))+" "
      gap=false
    }
    const dots=points.filter(p=>p[1]!==null).map(([x,v])=>'<circle cx="'+fixed(X(x))+'" cy="'+fixed(Y(v))+'" r="'+(points.length>100?1.25:2.9)+'" fill="'+color+'"/>').join("")
    return '<path fill="none" stroke="'+color+'" stroke-width="2.1" '+(dashed?'stroke-dasharray="5 4"':'')+' d="'+path+'"/>'+dots
  }).join("")
  return '<svg viewBox="0 0 552 157" class="map" role="img" aria-label="'+label+'">'+highlights+guides+lines+
    ticks.map(([x,t])=>tick(X(x),146,t,"middle")).join("")+'</svg>'
}
function motionTrace(t,motion,channel,loss){
  const gyro=channel==="gyro",unit=gyro?"°/s":"m/s²"
  const trace=t.traces.filter(r=>r.motion===motion).map(r=>[+r.ms/4000,gyro?Math.hypot(+r.wx,+r.wy,+r.wz):Math.hypot(+r.ax,+r.ay,+r.az)])
  const peak=points=>Math.max(...points.map(p=>p[1]))
  // All rotations in this exercise preserve pointwise magnitudes.
  const versions=t.masks.filter(r=>r.loss===loss).map(r=>{
    const missing=new Set(r.missing?r.missing.split(" ").map(Number):[])
    const kept=trace.map(([x,v],i)=>[x,missing.has(i)?null:v])
    return {kept,missing,seed:r.seed,top:peak(kept)}
  })
  const worst=versions.reduce((a,b)=>a.top<=b.top?a:b)
  const shade=[...worst.missing].map(i=>'<rect x="'+fixed(51+483*i/200-1.2)+'" y="11" width="2.5" height="116" fill="#f4ddc9"/>').join("")
  const label="Peak magnitude · original "+fixed(peak(trace))+" "+unit+" · retained "+fixed(worst.top)+" "+unit
  return '<strong>'+label+'</strong>'+timeline(label,[[trace,"#b36130",true],[worst.kept,"#006c61",false]],
    [0,1,2,3,4].map(n=>[n/4,n+" s"]),[0,peak(trace)],unit,shade)+
    '<small>'+(loss==="intact"?"All 200 samples are present.":"Mask "+worst.seed+" has the lowest retained peak. Shading marks missing samples. Green shows retained readings over the original trace.")+
    " The vector length is independent of axis orientation.</small>"
}
function cashTrace(t,match,linked){
  const curves=[t.cash.filter(r=>r.plan==="visit"),t.cash.filter(match)].map(rows=>rows.map(r=>[(+r.month-1)/15,+r.closing]))
  const values=curves.flat().map(p=>p[1])
  const lo=Math.min(0,Math.floor(Math.min(...values)/10000)*10000)
  const hi=Math.ceil(Math.max(...values)/10000)*10000
  const label="Month-end cash balances in USD. The linked plan reaches its lowest balance in month "+linked.low_month+"."
  return '<strong>Month-end cash · USD</strong>'+timeline(label,[[curves[0],"#a95127",true],[curves[1],"#006c61",false]],
    [1,4,8,12,16].map(m=>[(m-1)/15,String(m)]),[lo,hi],"USD",
    '<rect x="421.3" y="11" width="113" height="116" fill="#e5eeed"/>')+
    '<small>Solid green shows linked payments. The dashed line shows payment per visit. Shading marks months 13–16, when earlier bills can still settle.</small>'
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
  for(const key of ["learn","challenge","check","answers",item.draft,"memo","README","limits","practice","protocol","A05-protocol"]){
    if(key==="check")area.append(checks(id))
    else if(DATA.guides[id][key])addGuide(id,key,key===requested)
  }
}
