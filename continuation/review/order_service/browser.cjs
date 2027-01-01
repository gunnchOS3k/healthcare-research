const {chromium}=require('playwright'),path=require('path'),fs=require('fs'),assert=require('assert'),{pathToFileURL,fileURLToPath}=require('url')
;(async()=>{
 const app=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true})
 try{
 const page=await app.newPage({acceptDownloads:true})
 let errors=[];page.on('pageerror',e=>errors.push(e.message));page.on('request',r=>{if(!r.url().startsWith('file:'))errors.push(r.url())})
 await page.goto(pathToFileURL(path.join(__dirname,'index.html')).href)
 for(let width of [1366,390,320]){
  await page.setViewportSize({width,height:920})
  let out=await page.evaluate(width=>{
    function check(r,names){
     for(let [k,v] of Object.entries({cap:r.cap,copy:r.copy_pct,goal:r.target,lot:r.lot||40,stay:r.persist_pct||0,view:r.lot?'fresh':'original'}))$(k).value=v
     render()
     const cards=[...document.querySelectorAll('#choice section')]
     const rows=[...document.querySelectorAll('#rows tr')]
     if(rows.length!=10||cards.length!=2||document.documentElement.scrollWidth>width+1)throw Error('layout '+width+' '+JSON.stringify(r))
     if(document.querySelectorAll('circle,polygon').length!=10||document.querySelectorAll('polyline').length!=2)throw Error('plot')
     if(/NaN|undefined|Infinity/.test(document.querySelector('main').textContent))throw Error('number')
     for(let [i,k] of names.entries()){
      let [s,p]=k.split('-')
      let name=s==='none'?'No eligible option':(s==='single'?'Single':'Split')+' · '+p+' units'
      if(cards[i].querySelector('.number').textContent!==name)throw Error('choice')
      if(k==='none')continue
      let v=(r.lot?db.scores:db.historical).find(t=>t.policy===k&&t.cap===r.cap&&t.copy_pct===r.copy_pct&&(!r.lot||(t.target===r.target&&t.persist_pct===r.persist_pct&&t.lot===r.lot)))
      if(!cards[i].textContent.includes(v['pass'+r.target]+' / '+v.n.toLocaleString('en-US')+' seasons'))throw Error('score')
     }
     for(let [i,tr] of rows.entries()){
      if(tr.cells.length!==8||tr.cells[0].textContent.indexOf(' · '+(30+Math.floor(i/2)*20)+' units')<0)throw Error('point order')
      if(Math.abs(parseFloat(tr.cells[1].textContent)-current[i].fill)>.00501)throw Error('fill')
     }
    }
    for(let r of db.selection)check(r,[r.pooled,r.both])
    for(let r of db.old)check(r,[r.holding,r.days])
    for(let m of $('measure').options){
      $('measure').value=m.value;plot()
      if([...document.querySelectorAll('svg text')].some(n=>n.getBBox().x<-.1))throw Error('axis '+m.value)
    }
    return [db.selection.length,db.old.length,$('measure').length,[...document.links].map(a=>a.href)]
  },width)
  assert.deepStrictEqual(out.slice(0,3),[162,18,5])
  for(let p of out[3])assert(fs.existsSync(fileURLToPath(p)),p)
  console.log(width,'162 fresh screens, 18 original screens and 5 measures')
 }
 await page.click('#slow');assert((await page.locator('#difference').textContent()).includes('no paired'))
 await page.click('#joint');assert((await page.locator('#choice').textContent()).includes('Pooled target missed'))
 await page.click('#baseline');assert(await page.locator('#lot').isDisabled())
 await page.click('button[type=reset]');await page.waitForFunction(()=>document.getElementById('difference').textContent.includes('57 seasons'))
 assert(await page.locator('#stay').isEnabled())
 let links=await page.locator('[download]').all();assert.equal(links.length,3)
 for(let item of links){
  let [d]=await Promise.all([page.waitForEvent('download'),item.click()])
  assert(fs.readFileSync(await d.path()).equals(fs.readFileSync(fileURLToPath(await item.evaluate(a=>a.href)))))
 }
 assert.deepStrictEqual(errors,[]);console.log('Presets, reset and 3 downloads verified. No errors or external requests.')
 }finally{await app.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
