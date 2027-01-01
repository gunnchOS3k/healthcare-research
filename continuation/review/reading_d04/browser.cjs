const {chromium}=require('playwright')
const fs=require('fs'),path=require('path'),assert=require('assert/strict')
const {pathToFileURL}=require('url')
const report=[]
;(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'})
 try {
 for(const [version,file] of [['prior','../navigation_checks/results/booking.html'],['revised','booking.html']]){
  for(const [width,font] of [[1366,1],[390,1],[320,1],[320,2]]){
   const page=await browser.newPage({viewport:{width,height:850},offline:true})
   const problems=[]
   page.on('request',r=>{if(!r.url().startsWith('file:'))problems.push('Unexpected external request')})
   page.on('pageerror',e=>problems.push(String(e)))
   const loc=id=>page.locator('#'+id),focus=()=>page.evaluate(()=>document.activeElement.id)
   const press=async keys=>{for(const key of keys.split(' '))await page.keyboard.press(key)}
   const load=async()=>{
    await page.goto(pathToFileURL(path.resolve(__dirname,file)).href)
    if(font==2)await page.addStyleTag({content:'html{font-size:220%}'})
    assert.equal(await page.getByRole('combobox',{name:'Location',exact:true}).count(),1)
    assert.equal(await loc('location').getAttribute('aria-invalid'),null)
    await press('Tab Enter Tab');assert.equal(await focus(),'location')
   }
   function add(rec){report.push({version,width,font,...rec})}
   const capture=async label=>{
    const state=await page.evaluate(()=>{
      const by=id=>document.getElementById(id)
      return {text:by('status').textContent,invalid:by('location').getAttribute('aria-invalid'),focus:document.activeElement.id,choice:document.querySelector('input:checked')?.id||'',overflow:document.documentElement.scrollWidth>innerWidth+1}
    })
    assert.equal(state.overflow,false,label+' overflow')
    return state
   }
   for(const mode of ['keyboard','pointer'])for(const choice of [0,1])for(const change of [false,true]){
    await load()
    const key=mode==='keyboard'
    const activate=async(id,keys)=>key?press(keys):loc(id).click()
    await activate('start','Tab Enter');const failed=await capture('blank')
    assert.equal(failed.invalid,'true');assert.equal(failed.focus,'location')
    assert.match(failed.text,/Choose a practice/)
    if(key)await press('p');else await loc('location').selectOption('practice')
    assert.equal(await loc('location').inputValue(),'practice')
    const fixed=await capture('corrected location')
    await activate('start','Tab Enter')
    assert.equal(await focus(),'slot0')
    await activate('review','Tab Enter')
    const timeError=await capture('no radio')
    assert.match(timeError.text,/Choose an available/)
    assert.equal(timeError.focus,'slot0')
    for(const name of ['Thursday 14:00','Friday 10:00'])assert.equal(await page.getByRole('radio',{name,exact:true}).count(),1)
    await activate('slot'+choice,choice?'ArrowDown':'Space')
    const timeFixed=await capture('corrected radio')
    assert.equal(timeFixed.choice,'slot'+choice)
    if(key)assert.equal(timeFixed.focus,timeFixed.choice)
    await activate('review','Tab Enter')
    assert.equal(await focus(),'back')
    if(change){
      await activate('back','Enter');assert.equal(await focus(),'slot'+choice)
      await activate('slot'+(1-choice),choice?'ArrowUp':'ArrowDown')
      await activate('review','Tab Enter');assert.equal(await focus(),'back')
    }
    const final=['Thursday 14:00','Friday 10:00'][change?1-choice:choice]
    assert.equal(await page.getByRole('button',{name:'Submit practice request for '+final,exact:true}).count(),1)
    await activate('confirm','Tab Enter')
    assert.equal(await focus(),'result')
    const end=await loc('result').innerText()
    assert.equal(end,'Practice complete. '+final+' selected. Nothing booked.')
    await capture('end')
    await activate('reset','Tab Enter')
    const reset=await capture('reset')
    assert.equal(reset.choice,'');assert.equal(reset.focus,'location');assert.equal(reset.invalid,null)
    assert.equal(await loc('location').inputValue(),'')
    add({mode,choice,change,fixed,timeFixed,end})
   }
   await load()
   await press('Tab Enter'); await loc('location').selectOption('practice'); await loc('location').selectOption('')
   assert.equal(await loc('location').inputValue(),'')
   const cleared=await capture('cleared')
   assert.equal(cleared.invalid,'true')
   await loc('location').selectOption('practice')
   const refilled=await capture('refilled')
   assert.equal(await loc('location').inputValue(),'practice')
   add({mode:'toggle',cleared,refilled})
   assert.deepEqual(problems,[])
   await page.close()
   console.log(version,width,font,report.length)
  }
 }
 const raw=JSON.stringify({browser:browser.version(),report},null,1)+'\n'
 const dst=path.join(__dirname,'browser.json')
 if(process.argv.includes('--record'))fs.writeFileSync(dst,raw,{flag:'wx'})
 else assert.deepEqual(report,JSON.parse(fs.readFileSync(dst,'utf8')).report)
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
