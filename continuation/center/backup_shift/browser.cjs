const {chromium}=require('playwright'),path=require('path'),fs=require('fs'),assert=require('assert/strict'),{pathToFileURL}=require('url')
const rows=f=>{let [cols,...r]=fs.readFileSync(path.join(__dirname,f+'.csv'),'utf8').trim().split('\n').map(s=>s.split(','));return r.map(a=>Object.fromEntries(cols.map((k,i)=>[k,a[i]])))}
;(async()=>{
 const app=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true})
 try{
 for(const [width,size] of [[1366,1],[390,1],[320,1],[320,2]]){
  const p=await app.newPage({viewport:{width,height:920},offline:true})
  const errors=[]
  p.on('pageerror',e=>errors.push(String(e)))
  p.on('request',r=>{if(!r.url().startsWith('file:'))errors.push(r.url())})
  await p.goto(pathToFileURL(path.join(__dirname,'index.html')).href)
  await p.evaluate(size=>document.documentElement.style.fontSize=16*size+'px',size)
  await p.focus('#d1');await p.keyboard.press('Enter')
  assert.equal(await p.isDisabled('#prev'),true)
  await p.click('#next')
  assert.equal(await p.getAttribute('#d2','aria-pressed'),'true')
  await p.click('#d39');assert.equal(await p.isDisabled('#next'),true)
  let count=await p.evaluate(({summary,detail})=>{
   const expect=(v,msg)=>{if(!v)throw Error(msg)}
   let n=0
   for(let c of summary){
    by('calendar').value=c.name;by('rule').value=c.rule;by('margin').value=c.margin
    for(let fee of ['0','25','50']){
      by('fee').value=fee;by('fee').dispatchEvent(new Event('change'))
      const expected=c[fee==='25'?'worst_cost':fee==='0'?'free_retainer':'high_retainer']
      expect(by('cost').textContent.replace(/[^0-9]/g,'')===expected,'cost')
      expect(by('reserved').textContent===c.standby+' / 39'&&by('moves').textContent===c.retimed&&by('miss').textContent===c.mean_over_dates+' / 39','totals')
    }
    const match=detail.filter(x=>x.name===c.name&&x.rule===c.rule&&x.margin===c.margin)
    expect(match.length===39,'cases')
    for(let d of match){
     select(+d.date)
     expect(by('d'+d.date).getAttribute('aria-pressed')==='true','selection')
     expect(by('badge').textContent.startsWith('Date '+d.date+' / '),'date')
     expect(by('retest').textContent.includes(Number(d.mean_min).toFixed(2)+' minutes per request'),'mean')
     expect(by('exceed').textContent.startsWith(d.over_quarters+' of 128'),'exceed')
     expect(by('change').textContent.includes(d.standby==='1'?'substitute':d.move?'date '+d.move+' ':'uncovered'),'move')
     n++
    }
    expect(document.documentElement.scrollWidth<=innerWidth+1,'width')
   }
   return n
  },{summary:rows('summary'),detail:rows('detail')})
  await p.click('#reset')
  assert.equal(await p.innerText('#cost'),'$8,103')
  assert.equal(await p.getAttribute('#d6','aria-pressed'),'true')
  assert.equal(count,1170)
  assert.deepEqual(errors,[])
  console.log(width,size,count)
  if(size===1)await p.screenshot({path:path.join(process.env.CHECK_DIR,'backup-'+width+'.png')})
  await p.close()
 }
 }finally{await app.close()}
})().catch(e=>{console.error(e.message);process.exitCode=1})
