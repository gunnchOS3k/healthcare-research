const {chromium}=require('playwright')
const path=require('path'),assert=require('assert/strict'),fs=require('fs')
const {pathToFileURL}=require('url')
;(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'})
 try{
 const rows=fs.readFileSync(path.join(__dirname,'choices.csv'),'utf8').trim().split('\n').slice(1).map(x=>x.split(',')).filter(r=>r[0]==='heat'&&r[1]==='16'&&r[3]==='extended'&&r[4]==='100')
 assert.equal(rows.length,32)
 for(const [width,font] of [[1366,1],[390,1],[320,1],[320,2]]){
  let p=await browser.newPage({viewport:{width,height:930},offline:true}),errors=[]
  p.on('pageerror',e=>errors.push(String(e)))
  p.on('request',r=>{if(!r.url().startsWith('file:'))errors.push(r.url())})
  await p.goto(pathToFileURL(path.join(__dirname,'index.html')).href)
  await p.evaluate(f=>document.documentElement.style.fontSize=16*f+'px',font)
  await p.focus('#job00');await p.keyboard.press('Space')
  assert.equal(await p.isChecked('#job00'),true)
  await p.click('#sample')
  assert.equal(await p.locator('.bad').count(),2)
  let n=await p.evaluate(rows=>{
   let checked=0
   for(let r of rows){
    for(let [id,v] of [['sheet',r[2]],['temp',r[5]],['choice',r[6]]]){
     by(id).value=v;by(id).dispatchEvent(new Event('change',{bubbles:true}))
    }
    if(r[10]==='1'){
     apply(r[14].split(' ').map(Number))
     if(by('feedback').textContent!=='All minimums met within both limits.'||!by('totals').textContent.includes(r[11]+' service-hours'))throw Error('plan disagrees')
     checked++
    }
    apply([0,0,0,0,0,0])
    const out=Array.from(document.querySelectorAll('meter'),m=>m.max).join(' ')
    if(out!==r[8]||document.documentElement.scrollWidth>innerWidth)throw Error('layout or limit mismatch '+out)
   }
   return checked
  },rows)
  await p.click('#clear');assert.equal(await p.locator('input:checked').count(),0)
  assert.deepEqual(errors,[])
  console.log(width,font,rows.length,n)
  await p.close()
 }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
