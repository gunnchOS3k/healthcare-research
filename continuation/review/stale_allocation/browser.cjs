const {chromium}=require('playwright'),fs=require('node:fs'),path=require('node:path'),assert=require('node:assert');
const {pathToFileURL,fileURLToPath}=require('node:url');
(async()=>{
 const browser=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true})
 try{
 const p=await browser.newPage({acceptDownloads:true}),fail=[]
 p.on('pageerror',e=>fail.push(e.message))
 await p.route('**/*',r=>{if(r.request().url().startsWith('file:'))return r.continue();fail.push('external');return r.abort()})
 const file=path.join(__dirname,'results/bounds.csv')
 const [columns,...records]=fs.readFileSync(file,'utf8').trim().split('\n').map(x=>x.split(','))
 const expected=records.map(row=>Object.fromEntries(columns.map((k,i)=>[k,row[i]])))
 await p.goto(pathToFileURL(path.join(__dirname,'index.html')).href)
 for(const width of [1366,390,320]){
   await p.setViewportSize({width,height:900})
   const n=await p.evaluate(recs=>{
    let count=0
    const el=t=>document.getElementById(t)
    const set=(id,val)=>{el(id).value=val;el(id).dispatchEvent(new Event('change',{bubbles:true}))}
    const opt=id=>Array.from(el(id).options,x=>x.value)
    for(let strategy of opt('choice'))for(let measure of opt('metric'))for(let a of opt('scope'))for(let rate of opt('rate')){
      set('choice',strategy);set('metric',measure);set('scope',a);set('rate',rate)
      let target=strategy+'_'+measure
      let hits=recs.filter(x=>x.objective===target&&x.percent===rate&&x.scope===a)
      if(hits.length!==2)throw Error('source coverage')
      let lower=hits.find(r=>r.endpoint==='minimum'),upper=hits.find(r=>r.endpoint==='maximum')
      let a1=+lower[target],b1=+upper[target]
      const expected=[a1,+lower.independent,b1]
      const tail=measure==='over60_pp'
      for(const [j,id] of ['lo','mid','hi'].entries()){
        const raw=el(id).innerText.replace('−','-')
        if(Math.abs(Number(raw)-expected[j]*(tail?1:60))>(tail?.00005001:.0005001))throw Error('incorrect '+id)
      }
      const text=el('verdict').innerText
      if((a1<0&&b1>0)!==text.includes('reverse'))throw Error('wrong direction')
      const bar=el('interval').getBoundingClientRect(),dot=el('average').getBoundingClientRect()
      if(dot.x+dot.width/2<bar.x-1||dot.x+dot.width/2>bar.right+1)throw Error('marker')
      if(document.documentElement.scrollWidth>innerWidth+1)throw Error('overflow')
      count++
    }
    return count
   },expected)
   assert.equal(n,135)
   await p.locator('#reset').focus();await p.keyboard.press('Enter')
   assert.equal(await p.locator('#mid').innerText(),'−5.940')
   for(const item of await p.locator('details summary').all())await item.click()
   assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1))
   for(const item of await p.locator('details summary').all())await item.click()
   await p.screenshot({path:path.join(process.env.CHECK_DIR,'rank-'+width+'.png'),fullPage:true})
   console.log(width,n,'views, keyboard reset and details')
 }
 for(const link of await p.locator('a').all())assert(fs.existsSync(fileURLToPath(await link.evaluate(x=>x.href))))
 const [d]=await Promise.all([p.waitForEvent('download'),p.locator('[download]').click()])
 assert(fs.readFileSync(await d.path()).equals(fs.readFileSync(file)))
 assert.deepEqual(fail,[]);console.log('4 local links, table matches, no external requests or errors')
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
