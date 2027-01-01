const {chromium}=require('playwright'),path=require('path'),fs=require('fs'),assert=require('assert'),{pathToFileURL}=require('url')
;(async()=>{
 const chrome=await chromium.launch({headless:true,executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'})
 try{
  const page=await chrome.newPage(),errors=[]
  page.on('pageerror',e=>errors.push(e.message))
  page.on('request',r=>{if(!r.url().startsWith('file:'))errors.push(r.url())})
  const cases=fs.readFileSync(path.join(__dirname,'results/traces.csv'),'utf8').trim().split('\n').slice(1).map(x=>x.split(',')).filter(x=>x[4]==='protect'&&x[5]==='6')
  assert.equal(cases.length,288)
  for(const width of [1366,390,320]){
   await page.setViewportSize({width,height:925})
   await page.goto(pathToFileURL(path.join(__dirname,'index.html')).href)
   if(width===320)await page.addStyleTag({content:'html{font-size:200%}'})
   const actions=await page.evaluate(rows=>{
    const $=id=>document.getElementById(id)
    let n=0, observed=new Map()
    function fit(){if(document.documentElement.scrollWidth>innerWidth+1)throw Error('overflow '+innerWidth)}
    for(const row of rows){
     const [access,inspection,content,undo,,,world,obs,solved,path,steps]=row
     for(const [id,v] of Object.entries({access,inspection,content,undo,world}))$(id).value=v
     fit()
     $('start').click()
     if(!$('setup').hidden||$('run').hidden)throw Error('settings visible')
     const seq=[]
     while(!$('next').hidden){
      fit()
      if(seq.length>6||document.activeElement!==$('phase')||$('stop').hidden)throw Error('routing')
      const cmd=$('next').textContent
      if(!seq.length&&cmd!=='Inspect')throw Error('inspection')
      seq.push(cmd)
      $('next').click()
      if(cmd==='Inspect'){
       const key=[access,inspection,content,undo,obs].join('/')
       const seen=['phase','notice','next'].map(i=>$(i).textContent).join('/')
       if(observed.has(key)&&observed.get(key)!==seen)throw Error('hidden-state leak')
       observed.set(key,seen)
      }
     }
     document.querySelector('details').open=true
     fit()
     if($('phase').textContent!==(solved==='1'?'Completed':'Held')||seq.join('|')!==path||seq.length!==+steps||$('history').children.length!==+steps||$('count').textContent!==steps+' of 6 actions')throw Error('mismatch '+row.join()+' '+seq)
     n+=seq.length
     $('reset').click()
     if(document.activeElement!==$('start'))throw Error('reset')
    }
    return n
   },cases)
   await page.reload()
   const press=key=>page.keyboard.press(key)
   await page.locator('#start').focus()
   await press('Enter')
   for(const expected of ['Inspect','Undo','Set Gold','Review','Save','Finish']){
    await press('Tab')
    assert.equal(await page.evaluate(()=>document.activeElement.textContent),expected)
    await press('Enter')
   }
   assert.equal(await page.locator('#phase').innerText(),'Completed')
   await press('Tab');await press('Enter');await press('Enter')
   await press('Tab');await press('Tab');await press('Enter')
   assert.equal(await page.locator('#phase').innerText(),'Stopped')
   console.log(width,cases.length,'protected traces,',actions,'commands, matching observations, overflow, keyboard completion, reset and stop')
  }
  assert.deepEqual(errors,[])
 }finally{await chrome.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
