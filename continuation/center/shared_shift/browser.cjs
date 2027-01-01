const {chromium}=require('playwright'),fs=require('fs'),assert=require('assert'),path=require('path'),{pathToFileURL,fileURLToPath}=require('url')
;(async()=>{
const app=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true})
try{
 const page=await app.newPage({acceptDownloads:true}),errors=[]
 page.on('pageerror',e=>errors.push(e.message));page.on('request',r=>{if(r.url().startsWith('http'))errors.push(r.url())})
 await page.goto(pathToFileURL(path.join(__dirname,'index.html')).href)
 for(let width of [1366,390,320]){
  await page.setViewportSize({width,height:925})
  let stats=await page.evaluate(()=>{
   let n=0
   for(let cap of ['20','39'])for(let x of ['','7.5','-1','28',...Array.from({length:21},(_,i)=>String(7+i))]){
    el('cap').value=cap;el('limit').value=x;render()
    let p=db.plans[cap+'-'+x]
    if(!p&&(!el('status').textContent||!el('export').disabled||!el('grid').hidden||el('rows').children.length))throw Error('invalid '+x)
    if(p){
     if(el('grid').hidden||el('export').disabled||el('status').textContent)throw Error('hidden')
     if(!el('change').textContent.includes((-p.delta_mean).toFixed(2))||el('chart').children.length!==6)throw Error('chart')
     document.querySelector('details').open=true
     if(el('weekly').rows.length!==13||Math.abs([...el('weekly').rows].reduce((a,r)=>a+Number(r.cells[1].textContent),0)/13-p.delta_mean)>.0051)throw Error('weeks')
     if(el('rows').children.length!==13||document.querySelectorAll('#rows .w').length!=+p.ward)throw Error('table')
     if([...el('rows').rows].reduce((a,r)=>a+Number(r.cells[5].textContent),0)!==+p.delay)throw Error('queue')
     if(/NaN|undefined|Infinity/.test(document.body.innerText))throw Error('number')
    }
    if(document.documentElement.scrollWidth>innerWidth+1)throw Error('overflow '+innerWidth+' '+x)
    n++
   }
   return {n,links:[...document.links].map(a=>a.href.split('#')[0])}
  })
  for(let a of stats.links)assert(fs.existsSync(fileURLToPath(a)),a)
  await page.locator('#reset').focus();await page.keyboard.press('Enter')
  assert.equal(await page.locator('#limit').inputValue(),'11')
  await page.locator('#cap').selectOption('39');await page.locator('#limit').fill('10')
  assert((await page.locator('#change').innerText()).includes('23.53'))
  await page.keyboard.press('Tab');await page.keyboard.press('Tab')
  let [d]=await Promise.all([page.waitForEvent('download',{timeout:5000}),page.keyboard.press('Enter')])
  assert.equal(d.suggestedFilename(),'roster-39-10.csv')
  const wanted=fs.readFileSync(path.join(__dirname,'frontier/calendars.csv'),'utf8').split('\n').filter(s=>s.startsWith('39-10,')).map(s=>[1,13,14,15,8,9].map(i=>s.split(',')[i]).join(','))
  assert.equal(fs.readFileSync(await d.path(),'utf8'),['week,mon,tue,wed,done,open',...wanted,''].join('\n'))
  let [kit]=await Promise.all([page.waitForEvent('download',{timeout:5000}),page.locator('a[download]').click()])
  assert(fs.readFileSync(await kit.path()).equals(fs.readFileSync(path.join(__dirname,'Practice.zip'))))
  console.log(width,stats.n,'states, local links, keyboard reset, byte-exact roster and kit')
 }
 assert.deepEqual(errors,[])
}finally{await app.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
