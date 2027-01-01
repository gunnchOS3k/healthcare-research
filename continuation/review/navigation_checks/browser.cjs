// Optional local Playwright checks. All contexts are offline and use only local file URLs.
const {chromium}=require('playwright');
const {pathToFileURL}=require('node:url');
const {readFileSync}=require('node:fs');
const assert=require('node:assert/strict');
const root=__dirname+'/results/';
function read(name){
 const [head,...rows]=readFileSync(root+name+'.csv','utf8').trim().split('\n');
 return rows.map(line=>Object.fromEntries(line.split(',').map((v,i)=>[head.split(',')[i],v])));
}
async function run(){
 const chrome=await chromium.launch({channel:'chrome',headless:true});
 console.log('Headless Chrome',chrome.version());
 try{
  for(const [width,font] of [[1200,1],[320,1],[320,2]]){
   const page=await chrome.newPage({viewport:{width,height:850},offline:true});
   const problems=[];
   page.on('pageerror',e=>problems.push(String(e)));
   page.on('request',r=>{if(!r.url().startsWith('file:')) problems.push('nonlocal request')});
   const press=async keys=>{for(const k of keys.split(' '))await page.keyboard.press(k)};
   const focus=async id=>assert.equal(await page.evaluate(()=>document.activeElement.id),id,'Expected focus at '+id);
   const open=async name=>{
    await page.goto(pathToFileURL(root+name+'.html').href);
    await page.evaluate(f=>document.documentElement.style.fontSize=(110*f)+'%',font);
    await press('Tab Enter');await focus('task');
   };
   const fit=async()=>assert.deepEqual(await page.evaluate(()=>({
    page:document.documentElement.scrollWidth<=innerWidth,controls:[...document.querySelectorAll('button,section,label,select')].every(n=>n.getBoundingClientRect().right<=innerWidth+0.5)
   })),{page:true,controls:true});
   await open('booking');
   assert.equal(await page.getByRole('combobox',{name:'Location'}).count(),1);
   assert.equal(await page.getByRole('button',{name:'Open schedule'}).count(),1);
   await press('Tab Tab Enter');await focus('location');await fit();
   assert.match(await page.locator('#status').textContent(),/Choose a practice/);
   await press('p Tab Enter');await focus('slot0');
   await press('Tab Enter');await focus('slot0');
   assert.match(await page.locator('#status').textContent(),/Choose an available/);
   assert.equal(await page.getByRole('radio',{name:'Thursday 14:00'}).count(),1);
   await press('Space Tab Enter');await focus('back');await fit();
   assert.equal(await page.getByRole('button',{name:'Submit practice request for Thursday 14:00'}).count(),1);
   await press('Enter');await focus('slot0');
   await press('ArrowDown Tab Enter');await focus('back');
   await press('Tab Enter');await focus('result');
   assert.match(await page.locator('#result').textContent(),/Friday 10:00 selected. Nothing booked/);
   await press('Tab Enter');await focus('location');
   assert.equal(await page.locator('#location').inputValue(),'');
   await open('portal');
   assert.equal(await page.getByRole('button',{name:'Change Tuesday 09:00 visit'}).count(),1);
   await press('Tab c Tab a Tab Tab Enter');await focus('slot0');
   await press('Space Tab Enter');await focus('back');await press('Tab Enter');await focus('slot1');
   assert.equal(await page.locator('input:checked').count(),0,'No automatic substitution');
   await fit();
   await press('Space Tab Enter');await focus('back');await press('Tab Enter');await focus('result');
   assert.match(await page.locator('#result').textContent(),/Friday 10:00 selected. Nothing booked/);
   await press('Tab Enter');await focus('loss');
   const scenarios=read('portal').filter(r=>r.rule==='recheck');
   const actual=await page.evaluate(rows=>{
    const $=id=>document.getElementById(id);
    let n=0;
    for(const row of rows)for(const initial of [0,1]){
     $('reset').click();
     for(const field of ['loss','moment','retry'])$(field).value=row[field];
     $('start').click();$('slot'+initial).click();$('review').click();
     if(row.moment==='confirm')$('confirm').click();
     const selected=()=>document.querySelector('input:checked');
     if(row.withdrawn==='1'&&selected())throw Error('Stale choice retained');
     if(row.reselections==='1'){
      $('slot'+(1-initial)).click();$('review').click();
     }
     if(!$('check').hidden)$('confirm').click();
     const result=$('result').textContent;
     const expected=row.reselections==='1'?1-initial:initial;
     if($('end').hidden||!result.includes('Nothing booked.')||
       (row.valid==='1')!==result.includes('Practice complete.')||
       (row.valid==='1'&&!result.includes($('slot'+expected).value)))throw Error('Time mismatch '+JSON.stringify(row));
     if(document.documentElement.scrollWidth>innerWidth)throw Error('Time view overflows');
     n++;
    }
    return n;
   },scenarios);assert.equal(actual,32);
   await open('guide');await press('Tab a Tab Tab 2 Tab a');
   // Set a known keyboard walkthrough independently of native select type-ahead conventions.
   await page.locator('#policy').selectOption('run');
   await page.locator('#policy').focus();await press('Tab Enter');await focus('position');
   assert.equal(await page.locator('#language').inputValue(),'arabic');
   assert.equal(await page.locator('#contacts').inputValue(),'2');
   assert.match(await page.locator('#position').textContent(),/Step 2/);
   await fit();
   const paths=read('language_audit');
   const passed=await page.evaluate(rows=>{
    const $=id=>document.getElementById(id);
    let states=0;
    for(let i=0;i<rows.length;i+=5){
     const path=rows.slice(i,i+5),r=path[0];
     for(const name of ['language','repair','contacts','policy'])$(name).value=r[name];
     $('policy').dispatchEvent(new Event('change'));$('audit').open=true;
     const list=[...$('report').children];
     if(list.length!==5)throw Error('Missing labels');
     for(const [index,line] of path.entries()){
      const expected={unreached:'Not reached',local:'Local draft',assisted:'Help contact '+line.session,stop:'Blocked'}[line.status];
      if(!list[index].textContent.startsWith(expected))throw Error('Audit mismatch '+JSON.stringify(line));
      if(line.status==='unreached')continue;
      if($('position').textContent!=='Step '+line.step+' of 5')throw Error('Step mismatch');
      const lang=line.gap==='1'?'en':{english:'en',spanish:'es',arabic:'ar'}[line.language];
      if($('word').lang!==lang||$('word').dir!==(lang==='ar'?'rtl':'ltr'))throw Error('Language mismatch');
      if($('next').disabled!==(line.status==='stop'))throw Error('Progress mismatch');
      if(document.documentElement.scrollWidth>innerWidth)throw Error('Guide overflows');
      if(line.status!=='stop')$('next').click();
     }
     states++;
    }
    return states;
   },paths);
   assert.equal(passed,216);
   assert.deepEqual(problems,[]);
   console.log('Width',width,'text multiplier',font,'keyboard, back, retry, reset, booking errors, 32 time and 216 guide settings passed. No nonlocal request.');
   await page.close();
  }
 }finally{await chrome.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1});
